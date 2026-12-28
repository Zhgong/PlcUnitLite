# -*- coding: utf-8 -*-
"""Export PlcUnitLite ST_UnitTestSummary results from a live PLC (via MCP) or JSON file
into JUnit XML, JSON, Markdown, TAP v13, and/or CSV reports.

Uses Python standard library only.
"""
import argparse
import csv
import datetime
import html
import io
import json
import os
import sys
import xml.etree.ElementTree as ET
from xml.dom import minidom

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MAX_SUITES = 16


def _strip_type_prefix(s):
    if "#" in s:
        prefix, rest = s.split("#", 1)
        if prefix.replace("_", "").isalnum():
            return rest
    return s


def _parse_bool(val):
    if isinstance(val, bool):
        return val
    s = _strip_type_prefix(str(val).strip()).upper()
    return s in ("TRUE", "1", "YES")


def _parse_int(val):
    if isinstance(val, int) and not isinstance(val, bool):
        return val
    s = _strip_type_prefix(str(val).strip())
    if not s:
        return 0
    try:
        return int(s)
    except ValueError:
        try:
            return int(float(s))
        except ValueError:
            return 0


def _parse_str(val):
    if val is None:
        return ""
    s = str(val).strip()
    if len(s) >= 2 and ((s[0] == "'" and s[-1] == "'") or (s[0] == '"' and s[-1] == '"')):
        s = s[1:-1]
    return s


def _read_optional(client, expressions):
    """Older PLC summaries may not expose these fields. Do not mask I/O errors."""
    try:
        return client.read_vars(expressions)
    except RuntimeError as exc:
        message = str(exc).lower()
        if not any(marker in message for marker in
                   ("not found", "unknown variable", "badnodeidunknown", "badnodeidinvalid")):
            raise
    result = {}
    for expression in expressions:
        try:
            result.update(client.read_vars([expression]))
        except RuntimeError as exc:
            message = str(exc).lower()
            if not any(marker in message for marker in
                       ("not found", "unknown variable", "badnodeidunknown", "badnodeidinvalid")):
                raise
    return result


def read_summary_from_plc(client, var_prefix):
    """Read a single ST_UnitTestSummary instance from a live PLC via CodesysMcpClient."""
    scalar_fields = [
        "xDone", "xAllPassed", "iRunCount",
        "iTotal", "iPassed", "iFailed", "iSuiteCount",
        "sStatusText", "sFirstFail",
    ]
    exprs = ["%s.%s" % (var_prefix, f) for f in scalar_fields]
    vals = client.read_vars(exprs)
    required = ["%s.%s" % (var_prefix, f) for f in ("xDone", "xAllPassed", "iTotal", "iSuiteCount")]
    if any(name not in vals for name in required):
        raise RuntimeError("Required PLC summary nodes are missing; check namespace and node prefix")
    optional = _read_optional(client, ["%s.%s" % (var_prefix, f)
                                 for f in ("iSkipped", "udiDuration_Ms")])

    suite_count = max(0, min(MAX_SUITES, _parse_int(vals.get("%s.iSuiteCount" % var_prefix, 0))))
    suites = []
    if suite_count > 0:
        suite_exprs = []
        for i in range(1, suite_count + 1):
            for field in ("arSuiteName", "arSuiteTotal", "arSuitePassed", "arSuiteFailed", "arSuitePass"):
                suite_exprs.append("%s.%s[%d]" % (var_prefix, field, i))
        svals = client.read_vars(suite_exprs)
        optional_exprs = ["%s.%s[%d]" % (var_prefix, field, i)
                          for i in range(1, suite_count + 1)
                          for field in ("arSuiteSkipped", "arSuiteDuration_Ms")]
        svals.update(_read_optional(client, optional_exprs))
        for i in range(1, suite_count + 1):
            suites.append({
                "index": i,
                "name": _parse_str(svals.get("%s.arSuiteName[%d]" % (var_prefix, i), "")),
                "total": _parse_int(svals.get("%s.arSuiteTotal[%d]" % (var_prefix, i), 0)),
                "passed": _parse_int(svals.get("%s.arSuitePassed[%d]" % (var_prefix, i), 0)),
                "failed": _parse_int(svals.get("%s.arSuiteFailed[%d]" % (var_prefix, i), 0)),
                "skipped": _parse_int(svals.get("%s.arSuiteSkipped[%d]" % (var_prefix, i), 0)),
                "durationMs": _parse_int(svals.get("%s.arSuiteDuration_Ms[%d]" % (var_prefix, i), 0)),
                "allPassed": _parse_bool(svals.get("%s.arSuitePass[%d]" % (var_prefix, i), False)),
            })

    return {
        "source": var_prefix,
        "done": _parse_bool(vals.get("%s.xDone" % var_prefix, False)),
        "allPassed": _parse_bool(vals.get("%s.xAllPassed" % var_prefix, False)),
        "runCount": _parse_int(vals.get("%s.iRunCount" % var_prefix, 0)),
        "total": _parse_int(vals.get("%s.iTotal" % var_prefix, 0)),
        "passed": _parse_int(vals.get("%s.iPassed" % var_prefix, 0)),
        "failed": _parse_int(vals.get("%s.iFailed" % var_prefix, 0)),
        "skipped": _parse_int(optional.get("%s.iSkipped" % var_prefix, 0)),
        "durationMs": _parse_int(optional.get("%s.udiDuration_Ms" % var_prefix, 0)),
        "suiteCount": suite_count,
        "statusText": _parse_str(vals.get("%s.sStatusText" % var_prefix, "")),
        "firstFail": _parse_str(vals.get("%s.sFirstFail" % var_prefix, "NONE")),
        "suites": suites,
    }


def build_report(summaries, suite_name="PlcUnitLite"):
    """Aggregate one or more ST_UnitTestSummary dicts into a unified report dict."""
    total = sum(s.get("total", 0) for s in summaries)
    passed = sum(s.get("passed", 0) for s in summaries)
    failed = sum(s.get("failed", 0) for s in summaries)
    suite_count = sum(len(s.get("suites", [])) for s in summaries)
    all_passed = bool(summaries) and (failed == 0) and (total > 0) and all(
        s.get("allPassed", False) for s in summaries
    )
    return {
        "suiteName": suite_name,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "allPassed": all_passed,
        "total": total,
        "passed": passed,
        "failed": failed,
        "skipped": sum(s.get("skipped", 0) for s in summaries),
        "durationMs": sum(s.get("durationMs", 0) for s in summaries),
        "suiteCount": suite_count,
        "summaries": summaries,
    }


def to_junit_xml(report):
    """Render unified report as standard JUnit XML (GitHub Actions / GitLab CI / Jenkins)."""
    root = ET.Element("testsuites", {
        "name": str(report.get("suiteName", "PlcUnitLite")),
        "tests": str(report.get("total", 0)),
        "failures": str(report.get("failed", 0)),
        "errors": "0",
        "skipped": str(report.get("skipped", 0)),
        "time": "%.3f" % (report.get("durationMs", 0) / 1000),
        "timestamp": str(report.get("timestamp", "")),
    })

    for summary in report.get("summaries", []):
        src = str(summary.get("source", "PlcUnit"))
        ts = ET.SubElement(root, "testsuite", {
            "name": src,
            "tests": str(summary.get("total", 0)),
            "failures": str(summary.get("failed", 0)),
            "errors": "0",
            "skipped": str(summary.get("skipped", 0)),
            "time": "%.3f" % (summary.get("durationMs", 0) / 1000),
        })
        first_fail = str(summary.get("firstFail", "NONE"))
        suites = summary.get("suites", [])
        if not suites:
            tc = ET.SubElement(ts, "testcase", {
                "classname": src,
                "name": summary.get("statusText") or "summary",
            })
            if not summary.get("allPassed", False) or summary.get("failed", 0) > 0:
                fail = ET.SubElement(tc, "failure", {
                    "message": first_fail if first_fail and first_fail != "NONE" else "Suite failed",
                })
                fail.text = "Status: %s (passed=%s, failed=%s, total=%s)" % (
                    summary.get("statusText", ""),
                    summary.get("passed", 0),
                    summary.get("failed", 0),
                    summary.get("total", 0),
                )
        else:
            for st in suites:
                tc = ET.SubElement(ts, "testcase", {
                    "classname": src,
                    "name": st.get("name") or ("Suite #%s" % st.get("index", "")),
                    "time": "%.3f" % (st.get("durationMs", 0) / 1000),
                })
                if not st.get("allPassed", False) or st.get("failed", 0) > 0:
                    msg = first_fail if first_fail and first_fail != "NONE" else (
                        "%d assertion(s) failed" % st.get("failed", 0)
                    )
                    fail = ET.SubElement(tc, "failure", {"message": msg})
                    fail.text = "passed=%s, failed=%s, total=%s, firstFail=%s" % (
                        st.get("passed", 0),
                        st.get("failed", 0),
                        st.get("total", 0),
                        first_fail,
                    )

    raw = ET.tostring(root, encoding="utf-8")
    pretty = minidom.parseString(raw).toprettyxml(indent="  ", encoding="utf-8")
    return pretty.decode("utf-8")


def to_markdown(report):
    """Render unified report as a GitHub-Flavored Markdown summary."""
    status = "PASS" if report.get("allPassed") else "FAIL"
    lines = [
        "# %s Test Report" % report.get("suiteName", "PlcUnitLite"),
        "",
        "- **Status**: **%s**" % status,
        "- **Timestamp (UTC)**: `%s`" % report.get("timestamp", ""),
        "- **Assertions**: `%d` total / `%d` passed / `%d` failed" % (
            report.get("total", 0), report.get("passed", 0), report.get("failed", 0)
        ),
        "- **Suites**: `%d`" % report.get("suiteCount", 0),
        "",
        "| Source | # | Suite | Passed | Total | Failed | Skipped | Time (s) | Status |",
        "| :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: | :---: |",
    ]
    for summary in report.get("summaries", []):
        src = summary.get("source", "")
        for st in summary.get("suites", []):
            st_status = "PASS" if st.get("allPassed") and st.get("failed", 0) == 0 else "FAIL"
            lines.append("| `%s` | %d | %s | %d | %d | %d | %d | %.3f | %s |" % (
                src,
                st.get("index", 0),
                st.get("name", ""),
                st.get("passed", 0),
                st.get("total", 0),
                st.get("failed", 0),
                st.get("skipped", 0),
                st.get("durationMs", 0) / 1000,
                st_status,
            ))
    lines.append("")
    fails = [
        (s.get("source", ""), s.get("firstFail", ""))
        for s in report.get("summaries", [])
        if s.get("failed", 0) > 0 and s.get("firstFail", "NONE") not in ("", "NONE")
    ]
    if fails:
        lines.append("## First Failure Details")
        lines.append("")
        for src, reason in fails:
            lines.append("- `%s`: %s" % (src, reason))
        lines.append("")
    return "\n".join(lines)


def to_tap(report):
    """Render unified report in TAP v13 format."""
    all_suites = []
    for summary in report.get("summaries", []):
        src = summary.get("source", "")
        for st in summary.get("suites", []):
            all_suites.append((src, st))
    lines = ["TAP version 13", "1..%d" % len(all_suites)]
    for idx, (src, st) in enumerate(all_suites, start=1):
        ok = st.get("allPassed") and st.get("failed", 0) == 0
        prefix = "ok" if ok else "not ok"
        if ok:
            lines.append("%s %d - %s :: %s (%d/%d, skipped=%d, time_ms=%d)" % (
                prefix, idx, src, st.get("name", ""), st.get("passed", 0), st.get("total", 0),
                st.get("skipped", 0), st.get("durationMs", 0)
            ))
        else:
            lines.append("%s %d - %s :: %s (%d/%d, failed=%d, skipped=%d, time_ms=%d)" % (
                prefix, idx, src, st.get("name", ""),
                st.get("passed", 0), st.get("total", 0), st.get("failed", 0),
                st.get("skipped", 0), st.get("durationMs", 0)
            ))
    lines.append("# summary: %s total=%d passed=%d failed=%d" % (
        "PASS" if report.get("allPassed") else "FAIL",
        report.get("total", 0), report.get("passed", 0), report.get("failed", 0),
    ))
    return "\n".join(lines) + "\n"


def to_csv(report):
    """Render unified report as CSV."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["source", "index", "suite", "total", "passed", "failed", "skipped", "duration_ms", "status"])
    for summary in report.get("summaries", []):
        src = summary.get("source", "")
        for st in summary.get("suites", []):
            status = "PASS" if st.get("allPassed") and st.get("failed", 0) == 0 else "FAIL"
            writer.writerow([
                src, st.get("index", 0), st.get("name", ""),
                st.get("total", 0), st.get("passed", 0), st.get("failed", 0),
                st.get("skipped", 0), st.get("durationMs", 0), status,
            ])
    writer.writerow([
        "SUMMARY", "", report.get("suiteName", "PlcUnitLite"),
        report.get("total", 0), report.get("passed", 0), report.get("failed", 0),
        report.get("skipped", 0), report.get("durationMs", 0),
        "PASS" if report.get("allPassed") else "FAIL",
    ])
    return buf.getvalue()


def _expand_prefixes(raw_list):
    prefixes = []
    for item in raw_list or []:
        for part in item.split(","):
            p = part.strip()
            if p:
                prefixes.append(p)
    return prefixes


def to_html(report):
    """Render a self-contained HTML report; escape all PLC-provided strings."""
    esc = lambda value: html.escape(str(value), quote=True)
    rows = []
    for summary in report.get("summaries", []):
        for suite in summary.get("suites", []):
            values = [summary.get("source", ""), suite.get("name", ""),
                      suite.get("passed", 0), suite.get("failed", 0),
                      suite.get("skipped", 0), suite.get("durationMs", 0)]
            rows.append("<tr>" + "".join("<td>%s</td>" % esc(v) for v in values) + "</tr>")
    return ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<title>%s</title><style>body{font:16px system-ui;margin:2rem}"
            "table{border-collapse:collapse}th,td{border:1px solid #bbb;padding:.4rem}"
            "</style></head><body><h1>%s</h1><p>Status: %s; time: %.3f s; skipped: %d</p>"
            "<table><thead><tr><th>Source</th><th>Suite</th><th>Passed</th><th>Failed</th>"
            "<th>Skipped</th><th>Time (ms)</th></tr></thead><tbody>%s</tbody></table>"
            "</body></html>\n") % (esc(report.get("suiteName", "PlcUnitLite")),
                esc(report.get("suiteName", "PlcUnitLite")),
                "PASS" if report.get("allPassed") else "FAIL",
                report.get("durationMs", 0) / 1000, report.get("skipped", 0), "".join(rows))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Export PlcUnitLite test summaries from a live PLC or JSON.")
    ap.add_argument("--pipe", default=os.environ.get("CODESYS_MCP_PIPE", "codesys_mcp_pipe"),
                    help="Target CODESYS IDE MCP pipe name")
    ap.add_argument("--var-prefix", action="append", default=[],
                    help="PLC ST_UnitTestSummary variable path (repeatable or comma-separated)")
    ap.add_argument("--from-json", default="",
                    help="Optional JSON report file (offline re-render / self-test)")
    ap.add_argument("--backend", choices=["mcp", "opcua", "json"], default="mcp")
    ap.add_argument("--opcua-url", default="opc.tcp://localhost:4840")
    ap.add_argument("--opcua-ns", type=int, default=4)
    ap.add_argument("--opcua-node-prefix", default="")
    ap.add_argument("--opcua-user")
    ap.add_argument("--opcua-password", default=os.environ.get("OPCUA_PASSWORD"))
    ap.add_argument("--suite-name", default="PlcUnitLite",
                    help="Top-level report/testsuites name")
    ap.add_argument("--format", dest="fmt", default="all",
                    choices=["junit", "json", "md", "tap", "csv", "html", "all"],
                    help="Output format(s)")
    ap.add_argument("--output-dir", default="reports",
                    help="Directory for exported files")
    ap.add_argument("--output-prefix", default="plcunit-report",
                    help="Base filename without extension")
    ap.add_argument("--fail-on-error", action="store_true",
                    help="Exit with code 1 if any test failed")
    args = ap.parse_args(argv)
    backend = "json" if args.from_json else args.backend
    if backend == "json" and not args.from_json:
        ap.error("--backend json requires --from-json")

    if args.from_json:
        with open(args.from_json, "r", encoding="utf-8") as f:
            loaded = json.load(f)
        if "summaries" in loaded:
            report = loaded
            if args.suite_name and not loaded.get("suiteName"):
                report["suiteName"] = args.suite_name
        else:
            report = build_report([loaded], suite_name=args.suite_name)
    else:
        prefixes = _expand_prefixes(args.var_prefix)
        if not prefixes:
            ap.error("Provide --var-prefix (e.g. Application.PRG_UnitTests.stSummary) or --from-json")
        sys.path.insert(0, SCRIPT_DIR)
        if backend == "opcua":
            from opcua_client import OpcUaClient
            client = OpcUaClient(args.opcua_url, args.opcua_ns, args.opcua_node_prefix,
                                args.opcua_user, args.opcua_password)
        else:
            from mcp_client import CodesysMcpClient
            client = CodesysMcpClient(pipe=args.pipe)
        try:
            summaries = [read_summary_from_plc(client, p) for p in prefixes]
        finally:
            if backend == "mcp":
                client.close()
        report = build_report(summaries, suite_name=args.suite_name)

    os.makedirs(args.output_dir, exist_ok=True)
    fmts = ["junit", "json", "md", "tap", "csv", "html"] if args.fmt == "all" else [args.fmt]
    ext_map = {
        "junit": (".junit.xml", to_junit_xml),
        "json":  (".json", lambda r: json.dumps(r, indent=2, ensure_ascii=False) + "\n"),
        "md":    (".md", to_markdown),
        "tap":   (".tap", to_tap),
        "csv":   (".csv", to_csv),
    }
    ext_map["html"] = (".html", to_html)
    for key in fmts:
        ext, fn = ext_map[key]
        out_path = os.path.join(args.output_dir, args.output_prefix + ext)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(fn(report))
        print("Wrote %s" % out_path, flush=True)

    print("Summary: %s (total=%d passed=%d failed=%d suites=%d)" % (
        "PASS" if report.get("allPassed") else "FAIL",
        report.get("total", 0),
        report.get("passed", 0),
        report.get("failed", 0),
        report.get("suiteCount", 0),
    ), flush=True)

    if args.fail_on_error and not report.get("allPassed", False):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
