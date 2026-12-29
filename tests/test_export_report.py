# -*- coding: utf-8 -*-
"""Offline unit tests (plus optional real asyncua loopback test) for
scripts/export_report.py.

Runs with the Python standard library only when ``asyncua`` is not installed.
"""
import asyncio
import csv
import importlib.util
import io
import json
import os
import socket
import sys
import tempfile
import threading
import types
import unittest
import xml.etree.ElementTree as ET
from unittest import mock

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

HAS_ASYNCUA = importlib.util.find_spec("asyncua") is not None


def _sample_v230_report(with_failure=True):
    suites = [
        {
            "index": 1,
            "name": "Math_Basic",
            "total": 4,
            "passed": 4,
            "failed": 0,
            "skipped": 0,
            "durationMs": 12,
            "allPassed": True,
        },
        {
            "index": 2,
            "name": "Sensor_PartialSkip",
            "total": 3,
            "passed": 3,
            "failed": 0,
            "skipped": 2,
            "durationMs": 28,
            "allPassed": True,
        },
        {
            "index": 3,
            "name": "Hardware_AllSkipped",
            "total": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 3,
            "durationMs": 5,
            "allPassed": True,
        },
    ]
    if with_failure:
        suites.append({
            "index": 4,
            "name": 'Safety_<script>&"Check"',
            "total": 5,
            "passed": 4,
            "failed": 1,
            "skipped": 1,
            "durationMs": 45,
            "allPassed": False,
        })
    total = sum(s["total"] for s in suites)
    passed = sum(s["passed"] for s in suites)
    failed = sum(s["failed"] for s in suites)
    skipped = sum(s["skipped"] for s in suites)
    duration_ms = sum(s["durationMs"] for s in suites)
    return {
        "source": "PRG_UnitTests.stSummary",
        "done": True,
        "allPassed": failed == 0,
        "runCount": 1,
        "total": total,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "durationMs": duration_ms,
        "suiteCount": len(suites),
        "statusText": "FAIL" if failed > 0 else "ALL PASS",
        "firstFail": 'Safety_<script>&"Check": expected TRUE' if failed > 0 else "NONE",
        "suites": suites,
    }


def _find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class TestExportReport(unittest.TestCase):
    def test_zero_third_party_import_at_module_load(self):
        # Reload in a clean mocked environment where asyncua/opcua cannot be imported
        saved_asyncua = sys.modules.pop("asyncua", None)
        saved_opcua = sys.modules.pop("opcua", None)
        try:
            import export_report  # noqa: F401
            self.assertNotIn("asyncua", sys.modules)
            self.assertNotIn("opcua", sys.modules)
            with tempfile.TemporaryDirectory() as tmp:
                in_path = os.path.join(tmp, "in.json")
                with open(in_path, "w", encoding="utf-8") as f:
                    json.dump(_sample_v230_report(with_failure=False), f)
                rc = export_report.main([
                    "--from-json", in_path,
                    "--backend", "json",
                    "--format", "all",
                    "--output-dir", tmp,
                ])
                self.assertEqual(rc, 0)
            self.assertNotIn("asyncua", sys.modules)
            self.assertNotIn("opcua", sys.modules)
        finally:
            if saved_asyncua is not None:
                sys.modules["asyncua"] = saved_asyncua
            if saved_opcua is not None:
                sys.modules["opcua"] = saved_opcua

    def test_all_six_formats_and_junit_xml_schema(self):
        import export_report

        with tempfile.TemporaryDirectory() as tmp:
            in_path = os.path.join(tmp, "sample.json")
            with open(in_path, "w", encoding="utf-8") as f:
                json.dump(_sample_v230_report(with_failure=True), f)

            rc = export_report.main([
                "--from-json", in_path,
                "--suite-name", "DemoSuite",
                "--format", "all",
                "--output-dir", tmp,
                "--output-prefix", "report",
            ])
            self.assertEqual(rc, 0)

            expected_exts = [".junit.xml", ".json", ".md", ".tap", ".csv", ".html"]
            for ext in expected_exts:
                p = os.path.join(tmp, "report" + ext)
                self.assertTrue(os.path.isfile(p), "Missing output file: %s" % p)
                self.assertGreater(os.path.getsize(p), 0, "Empty output file: %s" % p)

            # JUnit XML validation
            xml_text = open(os.path.join(tmp, "report.junit.xml"), encoding="utf-8").read()
            root = ET.fromstring(xml_text)
            self.assertEqual(root.tag, "testsuites")
            self.assertEqual(root.attrib["name"], "DemoSuite")
            self.assertEqual(root.attrib["tests"], "12")
            self.assertEqual(root.attrib["failures"], "1")
            self.assertEqual(root.attrib["skipped"], "6")
            self.assertEqual(root.attrib["time"], "0.090")

            ts = root.find("testsuite")
            self.assertIsNotNone(ts)
            self.assertEqual(ts.attrib["time"], "0.090")
            self.assertEqual(ts.attrib["skipped"], "6")
            tcs = ts.findall("testcase")
            self.assertEqual(len(tcs), 4)
            self.assertEqual(tcs[0].attrib["time"], "0.012")
            self.assertIsNone(tcs[0].find("failure"))
            self.assertIsNone(tcs[0].find("skipped"))
            # Partial skip keeps pass status and logs to system-out
            self.assertIsNone(tcs[1].find("skipped"))
            self.assertIsNotNone(tcs[1].find("system-out"))
            self.assertIn("skipped=2", tcs[1].find("system-out").text)
            # All-skipped suite emits <skipped/>
            self.assertIsNotNone(tcs[2].find("skipped"))
            # Failing suite emits <failure>
            self.assertIsNotNone(tcs[3].find("failure"))
            self.assertIn("duration_ms=45", tcs[3].find("failure").text)

            # Markdown
            md_text = open(os.path.join(tmp, "report.md"), encoding="utf-8").read()
            self.assertIn("**Skipped**: `6`", md_text)
            self.assertIn("**Duration**: `90 ms`", md_text)
            self.assertIn("| SKIP |", md_text)
            self.assertIn("Duration (ms)", md_text)

            # TAP v13
            tap_text = open(os.path.join(tmp, "report.tap"), encoding="utf-8").read()
            self.assertIn("TAP version 13", tap_text)
            self.assertIn("skipped=2, 28ms", tap_text)
            self.assertIn("# summary: FAIL total=12 passed=11 failed=1 skipped=6 duration_ms=90", tap_text)

            # CSV
            csv_text = open(os.path.join(tmp, "report.csv"), encoding="utf-8").read()
            rows = list(csv.reader(io.StringIO(csv_text)))
            self.assertEqual(
                rows[0],
                ["source", "index", "suite", "total", "passed", "failed", "skipped", "duration_ms", "status"],
            )
            self.assertEqual(rows[-1][0], "SUMMARY")
            self.assertEqual(rows[-1][6], "6")
            self.assertEqual(rows[-1][7], "90")
            self.assertEqual(rows[-1][8], "FAIL")

            # HTML
            html_text = open(os.path.join(tmp, "report.html"), encoding="utf-8").read()
            self.assertIn("onlyFailedBtn", html_text)
            self.assertIn("Only Failed", html_text)
            self.assertIn("90 ms", html_text)
            self.assertNotIn("<script>&", html_text)
            self.assertIn("&lt;script&gt;&amp;&quot;Check&quot;", html_text)

    def test_v220_backward_compatibility(self):
        import export_report

        v220 = {
            "source": "PRG_Old.stSummary",
            "done": True,
            "allPassed": True,
            "runCount": 2,
            "total": 6,
            "passed": 6,
            "failed": 0,
            "suiteCount": 1,
            "statusText": "ALL PASS",
            "firstFail": "NONE",
            "suites": [
                {
                    "index": 1,
                    "name": "Legacy_Suite",
                    "total": 6,
                    "passed": 6,
                    "failed": 0,
                    "allPassed": True,
                }
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            in_path = os.path.join(tmp, "v220.json")
            with open(in_path, "w", encoding="utf-8") as f:
                json.dump(v220, f)
            rc = export_report.main([
                "--from-json", in_path,
                "--format", "all",
                "--output-dir", tmp,
                "--fail-on-error",
            ])
            self.assertEqual(rc, 0)
            out_json = json.loads(open(os.path.join(tmp, "plcunit-report.json"), encoding="utf-8").read())
            self.assertEqual(out_json["skipped"], 0)
            self.assertEqual(out_json["durationMs"], 0)
            self.assertEqual(out_json["summaries"][0]["suites"][0]["skipped"], 0)
            self.assertEqual(out_json["summaries"][0]["suites"][0]["durationMs"], 0)
            ET.fromstring(open(os.path.join(tmp, "plcunit-report.junit.xml"), encoding="utf-8").read())

    def test_fail_on_error_exit_codes(self):
        import export_report

        all_skipped = {
            "source": "PRG_Skip.stSummary",
            "done": True,
            "allPassed": True,
            "runCount": 1,
            "total": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 4,
            "durationMs": 3,
            "suiteCount": 1,
            "statusText": "ALL PASS",
            "firstFail": "NONE",
            "suites": [
                {
                    "index": 1,
                    "name": "Only_Skipped",
                    "total": 0,
                    "passed": 0,
                    "failed": 0,
                    "skipped": 4,
                    "durationMs": 3,
                    "allPassed": True,
                }
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            for name, payload, expected in [
                ("pass.json", _sample_v230_report(with_failure=False), 0),
                ("skip.json", all_skipped, 0),
                ("fail.json", _sample_v230_report(with_failure=True), 1),
            ]:
                p = os.path.join(tmp, name)
                with open(p, "w", encoding="utf-8") as f:
                    json.dump(payload, f)
                rc = export_report.main([
                    "--from-json", p,
                    "--format", "json",
                    "--output-dir", tmp,
                    "--fail-on-error",
                ])
                self.assertEqual(rc, expected, "Unexpected exit code for %s" % name)

    def test_opcua_mock_asyncua_and_legacy_fallback(self):
        import export_report

        node_values = {
            "ns=4;s=|var|Test.PRG_U.stSummary.xDone": True,
            "ns=4;s=|var|Test.PRG_U.stSummary.xAllPassed": True,
            "ns=4;s=|var|Test.PRG_U.stSummary.iRunCount": 1,
            "ns=4;s=|var|Test.PRG_U.stSummary.iTotal": 2,
            "ns=4;s=|var|Test.PRG_U.stSummary.iPassed": 2,
            "ns=4;s=|var|Test.PRG_U.stSummary.iFailed": 0,
            "ns=4;s=|var|Test.PRG_U.stSummary.iSuiteCount": 1,
            "ns=4;s=|var|Test.PRG_U.stSummary.sStatusText": "ALL PASS",
            "ns=4;s=|var|Test.PRG_U.stSummary.sFirstFail": "NONE",
            "ns=4;s=|var|Test.PRG_U.stSummary.arSuiteName[1]": "MockSuite",
            "ns=4;s=|var|Test.PRG_U.stSummary.arSuiteTotal[1]": 2,
            "ns=4;s=|var|Test.PRG_U.stSummary.arSuitePassed[1]": 2,
            "ns=4;s=|var|Test.PRG_U.stSummary.arSuiteFailed[1]": 0,
            "ns=4;s=|var|Test.PRG_U.stSummary.arSuitePass[1]": True,
            # Note: v2.3.0 optional fields intentionally omitted to simulate v2.2.0 PLC
        }

        class FakeAsyncNode:
            def __init__(self, nid):
                self._nid = nid

            async def read_value(self):
                if self._nid not in node_values:
                    raise RuntimeError("BadNodeIdUnknown: %s" % self._nid)
                return node_values[self._nid]

        class FakeAsyncClient:
            def __init__(self, url):
                self.url = url
                self.user = None
                self.password = None

            def set_user(self, u):
                self.user = u

            def set_password(self, p):
                self.password = p

            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

            def get_node(self, nid):
                return FakeAsyncNode(nid)

        fake_asyncua = types.SimpleNamespace(Client=FakeAsyncClient)
        with mock.patch.dict(sys.modules, {"asyncua": fake_asyncua}):
            summary = export_report.read_summary_from_opcua(
                "opc.tcp://127.0.0.1:4840",
                "PRG_U.stSummary",
                ns=4,
                node_prefix="|var|Test.",
                user="u",
                password="p",
            )
            self.assertTrue(summary["allPassed"])
            self.assertEqual(summary["skipped"], 0)
            self.assertEqual(summary["durationMs"], 0)
            self.assertEqual(summary["suites"][0]["name"], "MockSuite")

        # Legacy opcua fallback when asyncua is unavailable
        class FakeLegacyNode:
            def __init__(self, nid):
                self._nid = nid

            def get_value(self):
                if self._nid not in node_values:
                    raise RuntimeError("BadNodeIdUnknown: %s" % self._nid)
                return node_values[self._nid]

        class FakeLegacyClient:
            def __init__(self, url):
                self.url = url
                self.connected = False

            def set_user(self, u):
                pass

            def set_password(self, p):
                pass

            def connect(self):
                self.connected = True

            def disconnect(self):
                self.connected = False

            def get_node(self, nid):
                return FakeLegacyNode(nid)

        fake_legacy = types.SimpleNamespace(Client=FakeLegacyClient)
        with mock.patch.dict(sys.modules, {"asyncua": None, "opcua": fake_legacy}):
            summary = export_report.read_summary_from_opcua(
                "opc.tcp://127.0.0.1:4840",
                "PRG_U.stSummary",
                ns=4,
                node_prefix="|var|Test.",
            )
            self.assertEqual(summary["passed"], 2)
            self.assertEqual(summary["skipped"], 0)

        # Missing both dependencies raises a clear RuntimeError
        with mock.patch.dict(sys.modules, {"asyncua": None, "opcua": None}):
            with self.assertRaises(RuntimeError) as ctx:
                export_report.read_summary_from_opcua("opc.tcp://127.0.0.1:4840", "PRG_U.stSummary")
            self.assertIn("asyncua", str(ctx.exception))

    @unittest.skipUnless(HAS_ASYNCUA, "asyncua not installed")
    def test_opcua_real_asyncua_loopback(self):
        import export_report
        from asyncua import Server, ua

        port = _find_free_port()
        endpoint = "opc.tcp://127.0.0.1:%d/plcunit/server/" % port
        ready = threading.Event()
        stop_event = threading.Event()
        server_info = {"ns": None, "error": None}

        async def run_server():
            try:
                server = Server()
                await server.init()
                server.set_endpoint(endpoint)
                idx = await server.register_namespace("urn:plcunitlite:test")
                server_info["ns"] = idx
                objects = server.nodes.objects
                folder = await objects.add_object(idx, "PlcUnitTest")
                prefix = "|var|Test.PRG_Unit.stSummary."

                values = [
                    ("xDone", True, ua.VariantType.Boolean),
                    ("xAllPassed", True, ua.VariantType.Boolean),
                    ("iRunCount", 3, ua.VariantType.Int16),
                    ("iTotal", 5, ua.VariantType.Int16),
                    ("iPassed", 5, ua.VariantType.Int16),
                    ("iFailed", 0, ua.VariantType.Int16),
                    ("iSkipped", 1, ua.VariantType.Int16),
                    ("udiDuration_Ms", 37, ua.VariantType.UInt32),
                    ("iSuiteCount", 2, ua.VariantType.Int16),
                    ("sStatusText", "ALL PASS", ua.VariantType.String),
                    ("sFirstFail", "NONE", ua.VariantType.String),
                    ("arSuiteName[1]", "Loopback_Core", ua.VariantType.String),
                    ("arSuiteTotal[1]", 5, ua.VariantType.Int16),
                    ("arSuitePassed[1]", 5, ua.VariantType.Int16),
                    ("arSuiteFailed[1]", 0, ua.VariantType.Int16),
                    ("arSuiteSkipped[1]", 0, ua.VariantType.Int16),
                    ("arSuiteDuration_Ms[1]", 25, ua.VariantType.UInt32),
                    ("arSuitePass[1]", True, ua.VariantType.Boolean),
                    ("arSuiteName[2]", "Loopback_Skip", ua.VariantType.String),
                    ("arSuiteTotal[2]", 0, ua.VariantType.Int16),
                    ("arSuitePassed[2]", 0, ua.VariantType.Int16),
                    ("arSuiteFailed[2]", 0, ua.VariantType.Int16),
                    ("arSuiteSkipped[2]", 1, ua.VariantType.Int16),
                    ("arSuiteDuration_Ms[2]", 12, ua.VariantType.UInt32),
                    ("arSuitePass[2]", True, ua.VariantType.Boolean),
                ]
                for field, val, vtype in values:
                    nid = ua.NodeId(prefix + field, idx)
                    await folder.add_variable(nid, field, val, varianttype=vtype)

                async with server:
                    ready.set()
                    while not stop_event.is_set():
                        await asyncio.sleep(0.05)
            except Exception as exc:  # pragma: no cover
                server_info["error"] = exc
                ready.set()

        def thread_main():
            asyncio.run(run_server())

        t = threading.Thread(target=thread_main, daemon=True)
        t.start()
        try:
            self.assertTrue(ready.wait(timeout=15), "asyncua loopback server did not start in time")
            self.assertIsNone(server_info["error"], "asyncua server error: %r" % (server_info["error"],))

            with tempfile.TemporaryDirectory() as tmp:
                rc = export_report.main([
                    "--backend", "opcua",
                    "--opcua-url", endpoint,
                    "--opcua-ns", str(server_info["ns"]),
                    "--opcua-node-prefix", "|var|Test.",
                    "--var-prefix", "PRG_Unit.stSummary",
                    "--format", "all",
                    "--output-dir", tmp,
                    "--output-prefix", "loopback",
                    "--fail-on-error",
                ])
                self.assertEqual(rc, 0)
                data = json.loads(open(os.path.join(tmp, "loopback.json"), encoding="utf-8").read())
                self.assertTrue(data["allPassed"])
                self.assertEqual(data["total"], 5)
                self.assertEqual(data["passed"], 5)
                self.assertEqual(data["failed"], 0)
                self.assertEqual(data["skipped"], 1)
                self.assertEqual(data["durationMs"], 37)
                self.assertEqual(len(data["summaries"][0]["suites"]), 2)
                root = ET.fromstring(open(os.path.join(tmp, "loopback.junit.xml"), encoding="utf-8").read())
                self.assertEqual(root.attrib["time"], "0.037")
                self.assertEqual(root.attrib["skipped"], "1")
                tcs = root.findall("./testsuite/testcase")
                self.assertEqual(tcs[0].attrib["time"], "0.025")
                self.assertIsNotNone(tcs[1].find("skipped"))
        finally:
            stop_event.set()
            t.join(timeout=5)


if __name__ == "__main__":
    unittest.main()
