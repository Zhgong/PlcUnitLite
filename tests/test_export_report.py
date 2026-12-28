import csv
import io
import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import export_report as export
from opcua_client import OpcUaClient, _missing_node


class FakeVariables:
    def __init__(self, values):
        self.values = values

    def read_vars(self, expressions):
        return {key: self.values[key] for key in expressions if key in self.values}


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.summary = {
            "source": "App", "allPassed": True, "total": 4, "passed": 3,
            "failed": 0, "skipped": 1, "durationMs": 1250,
            "suites": [{"index": 1, "name": "<script>alert(1)</script>",
                        "total": 4, "passed": 3, "failed": 0, "skipped": 1,
                        "durationMs": 1250, "allPassed": True}],
        }
        self.report = export.build_report([self.summary])

    def test_junit_timing_and_skips(self):
        root = ET.fromstring(export.to_junit_xml(self.report))
        self.assertEqual(root.get("time"), "1.250")
        self.assertEqual(root.get("skipped"), "1")
        self.assertEqual(root.find("testsuite/testcase").get("time"), "1.250")

    def test_all_text_formats(self):
        self.assertIn("1.250", export.to_markdown(self.report))
        self.assertIn("skipped=1", export.to_tap(self.report))
        row = next(csv.DictReader(io.StringIO(export.to_csv(self.report))))
        self.assertEqual((row["skipped"], row["duration_ms"]), ("1", "1250"))

    def test_html_escapes_untrusted_names(self):
        page = export.to_html(self.report)
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn("<script>", page)
        self.assertIn("1.250 s", page)

    def test_optional_plc_fields_and_old_version(self):
        values = {"P.iSuiteCount": 1, "P.xDone": True, "P.xAllPassed": True, "P.iTotal": 3,
                  "P.arSuiteName[1]": "STRING#'Suite'", "P.arSuitePass[1]": True}
        old = export.read_summary_from_plc(FakeVariables(values), "P")
        self.assertEqual((old["skipped"], old["durationMs"]), (0, 0))
        self.assertEqual(old["suites"][0]["durationMs"], 0)
        values.update({"P.iSkipped": "INT#2", "P.udiDuration_Ms": 1500,
                       "P.arSuiteSkipped[1]": 2, "P.arSuiteDuration_Ms[1]": 1500})
        new = export.read_summary_from_plc(FakeVariables(values), "P")
        self.assertEqual((new["skipped"], new["durationMs"]), (2, 1500))
        self.assertEqual(new["suites"][0]["skipped"], 2)

    def test_missing_required_nodes_are_not_a_successful_empty_report(self):
        with self.assertRaises(RuntimeError):
            export.read_summary_from_plc(FakeVariables({}), "P")

    def test_json_cli_and_failure_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            source = path / "input.json"
            source.write_text(json.dumps(self.report), encoding="utf-8")
            cmd = [sys.executable, str(ROOT / "scripts/export_report.py"),
                   "--from-json", str(source), "--output-dir", str(path / "out"),
                   "--fail-on-error"]
            subprocess.run(cmd, check=True, capture_output=True)
            self.assertEqual(len(list((path / "out").iterdir())), 6)
            self.report["allPassed"] = False
            source.write_text(json.dumps(self.report), encoding="utf-8")
            self.assertEqual(subprocess.run(cmd, capture_output=True).returncode, 1)

    def test_node_ids_and_error_classification(self):
        self.assertEqual(OpcUaClient("opc.tcp://localhost", 3, "prefix.").node_id("P.xDone"),
                         "ns=3;s=prefix.P.xDone")
        missing = type("BadNodeIdUnknown", (Exception,), {})
        self.assertTrue(_missing_node(missing()))
        self.assertFalse(_missing_node(ConnectionError()))

    def test_optional_missing_does_not_hide_transport_failure(self):
        class OldClient:
            def read_vars(self, expressions):
                raise RuntimeError("unknown variable")
        class BrokenClient:
            def read_vars(self, expressions):
                raise RuntimeError("connection refused")
        self.assertEqual(export._read_optional(OldClient(), ["P.iSkipped"]), {})
        with self.assertRaises(RuntimeError):
            export._read_optional(BrokenClient(), ["P.iSkipped"])

    def test_legacy_backend_closes_on_failure(self):
        events = []
        class FakeClient:
            def __init__(self, url): pass
            def connect(self): events.append("connect")
            def disconnect(self): events.append("disconnect")
            def get_node(self, node): raise ConnectionError("offline")
        with self.assertRaises(ConnectionError):
            OpcUaClient("opc.tcp://localhost")._read_legacy(FakeClient, ["P"])
        self.assertEqual(events, ["connect", "disconnect"])

    def test_async_backend_reads_and_ignores_only_missing_nodes(self):
        missing = type("BadNodeIdUnknown", (Exception,), {})
        class FakeNode:
            def __init__(self, node): self.node = node
            async def read_value(self):
                if self.node.endswith("missing"): raise missing()
                if self.node.endswith("broken"): raise ConnectionError()
                return 42
        class FakeClient:
            def __init__(self, url): pass
            async def __aenter__(self): return self
            async def __aexit__(self, *args): return False
            def get_node(self, node): return FakeNode(node)
        import asyncio
        client = OpcUaClient("opc.tcp://localhost", 2)
        self.assertEqual(asyncio.run(client._read_async(FakeClient, ["ok", "missing"])), {"ok": 42})
        with self.assertRaises(ConnectionError):
            asyncio.run(client._read_async(FakeClient, ["broken"]))

    def test_async_backend_prefers_explicit_string_parser(self):
        class FakeNode:
            async def read_value(self):
                return 7
        class ModernClient:
            def __init__(self, url): pass
            async def __aenter__(self): return self
            async def __aexit__(self, *args): return False
            def get_node(self, node): raise TypeError("NodeId required")
            def get_node_from_string(self, node):
                self.last_node = node
                return FakeNode()
        import asyncio
        client = OpcUaClient("opc.tcp://localhost", 2)
        self.assertEqual(asyncio.run(client._read_async(ModernClient, ["P.xDone"])),
                         {"P.xDone": 7})


if __name__ == "__main__":
    unittest.main()
