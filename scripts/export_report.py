# -*- coding: utf-8 -*-
"""Export PlcUnitLite ST_UnitTestSummary results from a live PLC (via MCP or
OPC UA) or a JSON file into JUnit XML, JSON, Markdown, TAP v13, CSV, and/or
self-contained HTML reports.

MCP and JSON modes use the Python standard library only (zero third-party
dependencies). The OPC UA backend lazily imports ``asyncua`` (preferred) or
legacy ``opcua`` only when ``--backend opcua`` is used.
"""
import argparse
import asyncio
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
DEFAULT_OPCUA_URL = "opc.tcp://localhost:4840"
DEFAULT_OPCUA_NS = 4
DEFAULT_OPCUA_NODE_PREFIX = "|var|CODESYS Control Win V3 x64.Application."

_SCALAR_REQUIRED_FIELDS = [
    "xDone", "xAllPassed", "iRunCount",
    "iTotal", "iPassed", "iFailed", "iSuiteCount",
    "sStatusText", "sFirstFail",
]
_SCALAR_OPTIONAL_FIELDS = ["iSkipped", "udiDuration_Ms"]
_SUITE_REQUIRED_FIELDS = [
    "arSuiteName", "arSuiteTotal", "arSuitePassed", "arSuiteFailed", "arSuitePass",
]
_SUITE_OPTIONAL_FIELDS = ["arSuiteSkipped", "arSuiteDuration_Ms"]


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


def _suite_status(suite):
    """Return 'PASS', 'FAIL', or 'SKIP' for a single suite dict."""
    failed = _parse_int(suite.get("failed", 0))
    total = _parse_int(suite.get("total", 0))
    skipped = _parse_int(suite.get("skipped", 0))
    all_passed = _parse_bool(suite.get("allPassed", False))
    if failed > 0 or not all_passed:
        return "FAIL"
    if total == 0 and skipped > 0:
        return "SKIP"
    return "PASS"


def _normalize_suite(raw, default_index=0):
    return {
        "index": _parse_int(raw.get("index", default_index)),
        "name": _parse_str(raw.get("name", "")),
        "total": _parse_int(raw.get("total", 0)),
        "passed": _parse_int(raw.get("passed", 0)),
        "failed": _parse_int(raw.get("failed", 0)),
        "skipped": _parse_int(raw.get("skipped", 0)),
        "durationMs": max(0, _parse_int(raw.get("durationMs", 0))),
        "allPassed": _parse_bool(raw.get("allPassed", False)),
    }


def _normalize_summary(raw):
    raw_suites = raw.get("suites", []) or []
    suites = [_normalize_suite(s, i) for i, s in enumerate(raw_suites, start=1)]
    duration_ms = max(0, _parse_int(raw.get("durationMs", 0)))
    if duration_ms == 0 and suites:
        duration_ms = sum(s["durationMs"] for s in suites)
    return {
        "source": _parse_str(raw.get("source", "")),
        "done": _parse_bool(raw.get("done", False)),
        "allPassed": _parse_bool(raw.get("allPassed", False)),
        "runCount": _parse_int(raw.get("runCount", 0)),
        "total": _parse_int(raw.get("total", 0)),
        "passed": _parse_int(raw.get("passed", 0)),
        "failed": _parse_int(raw.get("failed", 0)),
        "skipped": _parse_int(raw.get("skipped", 0)),
        "durationMs": duration_ms,
        "suiteCount": _parse_int(raw.get("suiteCount", len(suites))),
        "statusText": _parse_str(raw.get("statusText", "")),
        "firstFail": _parse_str(raw.get("firstFail", "NONE")) or "NONE",
        "suites": suites,
    }


def _normalize_report(loaded, suite_name="PlcUnitLite"):
    if "summaries" in loaded:
        summaries = [_normalize_summary(s) for s in (loaded.get("summaries") or [])]
        total = _parse_int(loaded.get("total", sum(s["total"] for s in summaries)))
        passed = _parse_int(loaded.get("passed", sum(s["passed"] for s in summaries)))
        failed = _parse_int(loaded.get("failed", sum(s["failed"] for s in summaries)))
        skipped = _parse_int(loaded.get("skipped", sum(s["skipped"] for s in summaries)))
        duration_ms = max(0, _parse_int(
            loaded.get("durationMs", sum(s["durationMs"] for s in summaries))
        ))
        suite_count = _parse_int(
            loaded.get("suiteCount", sum(len(s["suites"]) for s in summaries))
        )
        all_passed = _parse_bool(loaded.get(
            "allPassed",
            bool(summaries) and (failed == 0) and (total > 0 or skipped > 0) and all(
                s["allPassed"] for s in summaries
            ),
        ))
        return {
            "suiteName": _parse_str(loaded.get("suiteName") or suite_name) or suite_name,
            "timestamp": _parse_str(loaded.get("timestamp", "")) or datetime.datetime.now(
                datetime.timezone.utc
            ).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "allPassed": all_passed,
            "total": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "durationMs": duration_ms,
            "suiteCount": suite_count,
            "summaries": summaries,
        }
    return build_report([_normalize_summary(loaded)], suite_name=suite_name)


def _assemble_summary(var_prefix, vals):
    """Build a normalized summary dict from a flat field->value mapping."""
    suite_count = max(0, min(MAX_SUITES, _parse_int(vals.get("iSuiteCount", 0))))
    suites = []
    for i in range(1, suite_count + 1):
        suites.append({
            "index": i,
            "name": _parse_str(vals.get("arSuiteName[%d]" % i, "")),
            "total": _parse_int(vals.get("arSuiteTotal[%d]" % i, 0)),
            "passed": _parse_int(vals.get("arSuitePassed[%d]" % i, 0)),
            "failed": _parse_int(vals.get("arSuiteFailed[%d]" % i, 0)),
            "skipped": _parse_int(vals.get("arSuiteSkipped[%d]" % i, 0)),
            "durationMs": max(0, _parse_int(vals.get("arSuiteDuration_Ms[%d]" % i, 0))),
            "allPassed": _parse_bool(vals.get("arSuitePass[%d]" % i, False)),
        })
    duration_ms = max(0, _parse_int(vals.get("udiDuration_Ms", 0)))
    if duration_ms == 0 and suites:
        duration_ms = sum(s["durationMs"] for s in suites)
    return {
        "source": var_prefix,
        "done": _parse_bool(vals.get("xDone", False)),
        "allPassed": _parse_bool(vals.get("xAllPassed", False)),
        "runCount": _parse_int(vals.get("iRunCount", 0)),
        "total": _parse_int(vals.get("iTotal", 0)),
        "passed": _parse_int(vals.get("iPassed", 0)),
        "failed": _parse_int(vals.get("iFailed", 0)),
        "skipped": _parse_int(vals.get("iSkipped", 0)),
        "durationMs": duration_ms,
        "suiteCount": suite_count,
        "statusText": _parse_str(vals.get("sStatusText", "")),
        "firstFail": _parse_str(vals.get("sFirstFail", "NONE")) or "NONE",
        "suites": suites,
    }


def read_summary_from_plc(client, var_prefix):
    """Read a single ST_UnitTestSummary instance from a live PLC via CodesysMcpClient."""
    scalar_fields = _SCALAR_REQUIRED_FIELDS + _SCALAR_OPTIONAL_FIELDS
    exprs = ["%s.%s" % (var_prefix, f) for f in scalar_fields]
    raw_vals = client.read_vars(exprs)
    vals = {f: raw_vals.get("%s.%s" % (var_prefix, f), 0 if f in _SCALAR_OPTIONAL_FIELDS else "")
            for f in scalar_fields}

    suite_count = max(0, min(MAX_SUITES, _parse_int(vals.get("iSuiteCount", 0))))
    if suite_count > 0:
        suite_fields = _SUITE_REQUIRED_FIELDS + _SUITE_OPTIONAL_FIELDS
        suite_exprs = []
        for i in range(1, suite_count + 1):
            for field in suite_fields:
                suite_exprs.append("%s.%s[%d]" % (var_prefix, field, i))
        svals = client.read_vars(suite_exprs)
        for i in range(1, suite_count + 1):
            for field in suite_fields:
                key = "%s[%d]" % (field, i)
                default = 0 if field in _SUITE_OPTIONAL_FIELDS else ""
                vals[key] = svals.get("%s.%s" % (var_prefix, key), default)

    return _assemble_summary(var_prefix, vals)


def _build_opcua_node_id(ns, node_prefix, var_prefix, field):
    """Construct a CODESYS OPC UA NodeId string for a struct field."""
    vp = var_prefix.strip()
    if vp.startswith("ns="):
        return "%s.%s" % (vp, field)
    if vp.startswith("|var|"):
        return "ns=%d;s=%s.%s" % (ns, vp, field)
    prefix = (node_prefix or "").strip()
    if prefix and not prefix.endswith("."):
        prefix += "."
    return "ns=%d;s=%s%s.%s" % (ns, prefix, vp, field)


async def _read_summary_asyncua(asyncua_mod, url, var_prefix, ns, node_prefix, user, password):
    Client = asyncua_mod.Client
    async with Client(url=url) as client:
        if user:
            client.set_user(user)
            client.set_password(password or "")

        vals = {}
        for field in _SCALAR_REQUIRED_FIELDS:
            nid = _build_opcua_node_id(ns, node_prefix, var_prefix, field)
            vals[field] = await client.get_node(nid).read_value()

        for field in _SCALAR_OPTIONAL_FIELDS:
            nid = _build_opcua_node_id(ns, node_prefix, var_prefix, field)
            try:
                vals[field] = await client.get_node(nid).read_value()
            except Exception:
                vals[field] = 0

        suite_count = max(0, min(MAX_SUITES, _parse_int(vals.get("iSuiteCount", 0))))
        for i in range(1, suite_count + 1):
            for field in _SUITE_REQUIRED_FIELDS:
                key = "%s[%d]" % (field, i)
                nid = _build_opcua_node_id(ns, node_prefix, var_prefix, key)
                vals[key] = await client.get_node(nid).read_value()
            for field in _SUITE_OPTIONAL_FIELDS:
                key = "%s[%d]" % (field, i)
                nid = _build_opcua_node_id(ns, node_prefix, var_prefix, key)
                try:
                    vals[key] = await client.get_node(nid).read_value()
                except Exception:
                    vals[key] = 0

    return _assemble_summary(var_prefix, vals)


def _read_summary_legacy_opcua(opcua_mod, url, var_prefix, ns, node_prefix, user, password):
    client = opcua_mod.Client(url)
    if user:
        client.set_user(user)
        client.set_password(password or "")
    client.connect()
    try:
        vals = {}
        for field in _SCALAR_REQUIRED_FIELDS:
            nid = _build_opcua_node_id(ns, node_prefix, var_prefix, field)
            vals[field] = client.get_node(nid).get_value()

        for field in _SCALAR_OPTIONAL_FIELDS:
            nid = _build_opcua_node_id(ns, node_prefix, var_prefix, field)
            try:
                vals[field] = client.get_node(nid).get_value()
            except Exception:
                vals[field] = 0

        suite_count = max(0, min(MAX_SUITES, _parse_int(vals.get("iSuiteCount", 0))))
        for i in range(1, suite_count + 1):
            for field in _SUITE_REQUIRED_FIELDS:
                key = "%s[%d]" % (field, i)
                nid = _build_opcua_node_id(ns, node_prefix, var_prefix, key)
                vals[key] = client.get_node(nid).get_value()
            for field in _SUITE_OPTIONAL_FIELDS:
                key = "%s[%d]" % (field, i)
                nid = _build_opcua_node_id(ns, node_prefix, var_prefix, key)
                try:
                    vals[key] = client.get_node(nid).get_value()
                except Exception:
                    vals[key] = 0
    finally:
        client.disconnect()

    return _assemble_summary(var_prefix, vals)


def read_summary_from_opcua(
    url,
    var_prefix,
    ns=DEFAULT_OPCUA_NS,
    node_prefix=DEFAULT_OPCUA_NODE_PREFIX,
    user="",
    password="",
):
    """Read a single ST_UnitTestSummary instance from a live PLC via OPC UA.

    Lazily imports ``asyncua`` (preferred) and falls back to legacy ``opcua``.
    Optional v2.3.0 fields (``iSkipped``, ``udiDuration_Ms``, ``arSuiteSkipped``,
    ``arSuiteDuration_Ms``) gracefully default to 0 when absent on v2.2.0 PLCs.
    """
    try:
        import asyncua  # type: ignore
    except ImportError:
        asyncua = None

    if asyncua is not None:
        return asyncio.run(
            _read_summary_asyncua(asyncua, url, var_prefix, ns, node_prefix, user, password)
        )

    try:
        import opcua  # type: ignore
    except ImportError:
        opcua = None

    if opcua is not None:
        return _read_summary_legacy_opcua(opcua, url, var_prefix, ns, node_prefix, user, password)

    raise RuntimeError(
        "OPC UA backend requires 'asyncua' (recommended: pip install asyncua) "
        "or legacy 'opcua'."
    )


def build_report(summaries, suite_name="PlcUnitLite"):
    """Aggregate one or more ST_UnitTestSummary dicts into a unified report dict."""
    norm = [_normalize_summary(s) for s in summaries]
    total = sum(s["total"] for s in norm)
    passed = sum(s["passed"] for s in norm)
    failed = sum(s["failed"] for s in norm)
    skipped = sum(s["skipped"] for s in norm)
    duration_ms = sum(s["durationMs"] for s in norm)
    suite_count = sum(len(s["suites"]) for s in norm)
    all_passed = bool(norm) and (failed == 0) and (total > 0 or skipped > 0) and all(
        s["allPassed"] for s in norm
    )
    return {
        "suiteName": suite_name,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "allPassed": all_passed,
        "total": total,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "durationMs": duration_ms,
        "suiteCount": suite_count,
        "summaries": norm,
    }


def to_junit_xml(report):
    """Render unified report as standard JUnit XML (GitHub Actions / GitLab CI / Jenkins)."""
    root = ET.Element("testsuites", {
        "name": str(report.get("suiteName", "PlcUnitLite")),
        "tests": str(_parse_int(report.get("total", 0))),
        "failures": str(_parse_int(report.get("failed", 0))),
        "skipped": str(_parse_int(report.get("skipped", 0))),
        "errors": "0",
        "time": "%.3f" % (max(0, _parse_int(report.get("durationMs", 0))) / 1000.0),
        "timestamp": str(report.get("timestamp", "")),
    })

    for summary in report.get("summaries", []):
        src = str(summary.get("source", "PlcUnit"))
        s_skipped = _parse_int(summary.get("skipped", 0))
        s_duration_ms = max(0, _parse_int(summary.get("durationMs", 0)))
        ts = ET.SubElement(root, "testsuite", {
            "name": src,
            "tests": str(_parse_int(summary.get("total", 0))),
            "failures": str(_parse_int(summary.get("failed", 0))),
            "skipped": str(s_skipped),
            "errors": "0",
            "time": "%.3f" % (s_duration_ms / 1000.0),
        })
        first_fail = str(summary.get("firstFail", "NONE"))
        suites = summary.get("suites", [])
        if not suites:
            s_total = _parse_int(summary.get("total", 0))
            s_failed = _parse_int(summary.get("failed", 0))
            s_passed = _parse_int(summary.get("passed", 0))
            tc = ET.SubElement(ts, "testcase", {
                "classname": src,
                "name": summary.get("statusText") or "summary",
                "time": "%.3f" % (s_duration_ms / 1000.0),
            })
            if not summary.get("allPassed", False) or s_failed > 0:
                fail = ET.SubElement(tc, "failure", {
                    "message": first_fail if first_fail and first_fail != "NONE" else "Suite failed",
                })
                fail.text = (
                    "Status: %s (passed=%d, failed=%d, skipped=%d, total=%d, duration_ms=%d)"
                    % (
                        summary.get("statusText", ""),
                        s_passed,
                        s_failed,
                        s_skipped,
                        s_total,
                        s_duration_ms,
                    )
                )
            elif s_skipped > 0 and s_total == 0:
                ET.SubElement(tc, "skipped", {
                    "message": "%d assertion(s) skipped" % s_skipped,
                })
            elif s_skipped > 0:
                so = ET.SubElement(tc, "system-out")
                so.text = "passed=%d, skipped=%d, duration_ms=%d" % (
                    s_passed, s_skipped, s_duration_ms
                )
        else:
            for st in suites:
                st_total = _parse_int(st.get("total", 0))
                st_passed = _parse_int(st.get("passed", 0))
                st_failed = _parse_int(st.get("failed", 0))
                st_skipped = _parse_int(st.get("skipped", 0))
                st_dur_ms = max(0, _parse_int(st.get("durationMs", 0)))
                tc = ET.SubElement(ts, "testcase", {
                    "classname": src,
                    "name": st.get("name") or ("Suite #%s" % st.get("index", "")),
                    "time": "%.3f" % (st_dur_ms / 1000.0),
                })
                if not st.get("allPassed", False) or st_failed > 0:
                    msg = first_fail if first_fail and first_fail != "NONE" else (
                        "%d assertion(s) failed" % st_failed
                    )
                    fail = ET.SubElement(tc, "failure", {"message": msg})
                    fail.text = (
                        "passed=%d, failed=%d, skipped=%d, total=%d, duration_ms=%d, firstFail=%s"
                        % (st_passed, st_failed, st_skipped, st_total, st_dur_ms, first_fail)
                    )
                elif st_skipped > 0 and st_total == 0:
                    ET.SubElement(tc, "skipped", {
                        "message": "%d assertion(s) skipped" % st_skipped,
                    })
                elif st_skipped > 0:
                    so = ET.SubElement(tc, "system-out")
                    so.text = "passed=%d, skipped=%d, duration_ms=%d" % (
                        st_passed, st_skipped, st_dur_ms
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
            _parse_int(report.get("total", 0)),
            _parse_int(report.get("passed", 0)),
            _parse_int(report.get("failed", 0)),
        ),
        "- **Skipped**: `%d`" % _parse_int(report.get("skipped", 0)),
        "- **Duration**: `%d ms`" % max(0, _parse_int(report.get("durationMs", 0))),
        "- **Suites**: `%d`" % _parse_int(report.get("suiteCount", 0)),
        "",
        "| Source | # | Suite | Passed | Total | Failed | Skipped | Duration (ms) | Status |",
        "| :--- | ---: | :--- | ---: | ---: | ---: | ---: | ---: | :---: |",
    ]
    for summary in report.get("summaries", []):
        src = summary.get("source", "")
        for st in summary.get("suites", []):
            st_status = _suite_status(st)
            lines.append("| `%s` | %d | %s | %d | %d | %d | %d | %d | %s |" % (
                src,
                _parse_int(st.get("index", 0)),
                st.get("name", ""),
                _parse_int(st.get("passed", 0)),
                _parse_int(st.get("total", 0)),
                _parse_int(st.get("failed", 0)),
                _parse_int(st.get("skipped", 0)),
                max(0, _parse_int(st.get("durationMs", 0))),
                st_status,
            ))
    lines.append("")
    fails = [
        (s.get("source", ""), s.get("firstFail", ""))
        for s in report.get("summaries", [])
        if _parse_int(s.get("failed", 0)) > 0 and s.get("firstFail", "NONE") not in ("", "NONE")
    ]
    if fails:
        lines.append("## First Failure Details")
        lines.append("")
        for src, reason in fails:
            lines.append("- `%s`: %s" % (src, reason))
        lines.append("")
    return "\n".join(lines)


def to_tap(report):
    """Render unified report in TAP v13 format (aligned with FB_TestReportFormatter.FormatTap)."""
    all_suites = []
    for summary in report.get("summaries", []):
        src = summary.get("source", "")
        for st in summary.get("suites", []):
            all_suites.append((src, st))
    lines = ["TAP version 13", "1..%d" % len(all_suites)]
    for idx, (src, st) in enumerate(all_suites, start=1):
        st_passed = _parse_int(st.get("passed", 0))
        st_total = _parse_int(st.get("total", 0))
        st_failed = _parse_int(st.get("failed", 0))
        st_skipped = _parse_int(st.get("skipped", 0))
        st_dur_ms = max(0, _parse_int(st.get("durationMs", 0)))
        ok = st.get("allPassed") and st_failed == 0
        prefix = "ok" if ok else "not ok"
        parts = ["%d/%d" % (st_passed, st_total)]
        if not ok:
            parts.append("failed=%d" % st_failed)
        if st_skipped > 0:
            parts.append("skipped=%d" % st_skipped)
        parts.append("%dms" % st_dur_ms)
        lines.append("%s %d - %s :: %s (%s)" % (
            prefix, idx, src, st.get("name", ""), ", ".join(parts)
        ))
    lines.append("# summary: %s total=%d passed=%d failed=%d skipped=%d duration_ms=%d" % (
        "PASS" if report.get("allPassed") else "FAIL",
        _parse_int(report.get("total", 0)),
        _parse_int(report.get("passed", 0)),
        _parse_int(report.get("failed", 0)),
        _parse_int(report.get("skipped", 0)),
        max(0, _parse_int(report.get("durationMs", 0))),
    ))
    return "\n".join(lines) + "\n"


def to_csv(report):
    """Render unified report as CSV (aligned with FB_TestReportFormatter.FormatCsv)."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["source", "index", "suite", "total", "passed", "failed", "skipped", "duration_ms", "status"])
    for summary in report.get("summaries", []):
        src = summary.get("source", "")
        for st in summary.get("suites", []):
            writer.writerow([
                src,
                _parse_int(st.get("index", 0)),
                st.get("name", ""),
                _parse_int(st.get("total", 0)),
                _parse_int(st.get("passed", 0)),
                _parse_int(st.get("failed", 0)),
                _parse_int(st.get("skipped", 0)),
                max(0, _parse_int(st.get("durationMs", 0))),
                _suite_status(st),
            ])
    writer.writerow([
        "SUMMARY", "", report.get("suiteName", "PlcUnitLite"),
        _parse_int(report.get("total", 0)),
        _parse_int(report.get("passed", 0)),
        _parse_int(report.get("failed", 0)),
        _parse_int(report.get("skipped", 0)),
        max(0, _parse_int(report.get("durationMs", 0))),
        "PASS" if report.get("allPassed") else "FAIL",
    ])
    return buf.getvalue()


def to_html(report):
    """Render unified report as a self-contained single-file HTML5 dashboard."""
    suite_name = html.escape(str(report.get("suiteName", "PlcUnitLite")), quote=True)
    timestamp = html.escape(str(report.get("timestamp", "")), quote=True)
    all_passed = bool(report.get("allPassed"))
    status_label = "PASS" if all_passed else "FAIL"
    status_cls = "pass" if all_passed else "fail"
    total = _parse_int(report.get("total", 0))
    passed = _parse_int(report.get("passed", 0))
    failed = _parse_int(report.get("failed", 0))
    skipped = _parse_int(report.get("skipped", 0))
    duration_ms = max(0, _parse_int(report.get("durationMs", 0)))
    suite_count = _parse_int(report.get("suiteCount", 0))

    rows_html = []
    fails_html = []
    for summary in report.get("summaries", []):
        src_raw = str(summary.get("source", ""))
        src = html.escape(src_raw, quote=True)
        first_fail = str(summary.get("firstFail", "NONE"))
        if _parse_int(summary.get("failed", 0)) > 0 and first_fail not in ("", "NONE"):
            fails_html.append(
                '<li><code>%s</code>: %s</li>'
                % (src, html.escape(first_fail, quote=True))
            )
        for st in summary.get("suites", []):
            st_name_raw = str(st.get("name", ""))
            st_name = html.escape(st_name_raw, quote=True)
            st_idx = _parse_int(st.get("index", 0))
            st_total = _parse_int(st.get("total", 0))
            st_passed = _parse_int(st.get("passed", 0))
            st_failed = _parse_int(st.get("failed", 0))
            st_skipped = _parse_int(st.get("skipped", 0))
            st_dur = max(0, _parse_int(st.get("durationMs", 0)))
            st_status = _suite_status(st)
            st_cls = st_status.lower()
            pct = 100.0 if (st_total == 0 and st_status == "PASS") else (
                (st_passed * 100.0 / st_total) if st_total > 0 else 0.0
            )
            bar_cls = "bar-pass" if st_status == "PASS" else (
                "bar-fail" if st_status == "FAIL" else "bar-skip"
            )
            search_key = html.escape((src_raw + " " + st_name_raw).lower(), quote=True)
            rows_html.append(
                '<tr data-status="{st_cls}" data-name="{search_key}">'
                '<td class="mono src">{src}</td>'
                '<td class="num">#{idx}</td>'
                '<td class="suite-name">{name}</td>'
                '<td class="rate-cell">'
                '<div class="bar-wrap"><div class="bar {bar_cls}" style="width:{pct:.1f}%"></div></div>'
                '<span class="mono">{passed}/{total}</span>'
                '</td>'
                '<td class="num">{failed}</td>'
                '<td class="num">{skipped}</td>'
                '<td class="num"><span class="dur">{dur} ms</span></td>'
                '<td class="center"><span class="pill pill-{st_cls}">{status}</span></td>'
                '</tr>'.format(
                    st_cls=st_cls,
                    search_key=search_key,
                    src=src,
                    idx=st_idx,
                    name=st_name,
                    bar_cls=bar_cls,
                    pct=pct,
                    passed=st_passed,
                    total=st_total,
                    failed=st_failed,
                    skipped=st_skipped,
                    dur=st_dur,
                    status=st_status,
                )
            )

    if not rows_html:
        rows_html.append(
            '<tr class="empty"><td colspan="8">No suites recorded.</td></tr>'
        )

    fail_box = ""
    if fails_html:
        fail_box = (
            '<section class="fail-box">'
            '<h2>First Failure Details</h2>'
            '<ul>%s</ul>'
            '</section>' % "".join(fails_html)
        )

    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{suite_name} Test Report</title>
<style>
  :root {{
    --bg: #f8fafc;
    --card: #ffffff;
    --text: #0f172a;
    --muted: #64748b;
    --border: #e2e8f0;
    --pass-bg: #dcfce7;
    --pass-fg: #166534;
    --pass-bar: #16a34a;
    --fail-bg: #fee2e2;
    --fail-fg: #991b1b;
    --fail-bar: #dc2626;
    --skip-bg: #fef3c7;
    --skip-fg: #92400e;
    --skip-bar: #d97706;
    --accent: #2563eb;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.5;
  }}
  .wrap {{ max-width: 1120px; margin: 0 auto; padding: 24px 20px 48px; }}
  header {{
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
    gap: 16px; margin-bottom: 20px;
  }}
  header h1 {{ margin: 0; font-size: 1.5rem; letter-spacing: -0.02em; }}
  .meta {{ color: var(--muted); font-size: 0.875rem; margin-top: 2px; }}
  .status-banner {{
    padding: 8px 18px; border-radius: 999px; font-weight: 700; font-size: 0.95rem;
    letter-spacing: 0.04em;
  }}
  .status-banner.pass {{ background: var(--pass-bg); color: var(--pass-fg); }}
  .status-banner.fail {{ background: var(--fail-bg); color: var(--fail-fg); }}
  .kpi-grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(145px, 1fr));
    gap: 12px; margin-bottom: 20px;
  }}
  .kpi {{
    background: var(--card); border: 1px solid var(--border); border-radius: 10px;
    padding: 14px 16px; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
  }}
  .kpi .label {{ font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); }}
  .kpi .value {{ font-size: 1.6rem; font-weight: 700; margin-top: 4px; }}
  .kpi.kpi-pass .value {{ color: var(--pass-fg); }}
  .kpi.kpi-fail .value {{ color: var(--fail-fg); }}
  .kpi.kpi-skip .value {{ color: var(--skip-fg); }}
  .fail-box {{
    background: #fef2f2; border: 1px solid #fecaca; border-left: 4px solid #dc2626;
    border-radius: 8px; padding: 14px 18px; margin-bottom: 20px;
  }}
  .fail-box h2 {{ margin: 0 0 8px; font-size: 0.95rem; color: var(--fail-fg); }}
  .fail-box ul {{ margin: 0; padding-left: 18px; font-size: 0.9rem; }}
  .toolbar {{
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
    margin-bottom: 12px;
  }}
  .toolbar input[type="search"] {{
    flex: 1 1 240px; max-width: 360px; padding: 8px 12px;
    border: 1px solid var(--border); border-radius: 8px; font-size: 0.9rem;
    background: var(--card); color: var(--text);
  }}
  .btn-toggle {{
    padding: 8px 14px; border-radius: 8px; border: 1px solid var(--border);
    background: var(--card); color: var(--text); font-size: 0.875rem; font-weight: 600;
    cursor: pointer;
  }}
  .btn-toggle.active {{
    background: var(--fail-bg); border-color: #fca5a5; color: var(--fail-fg);
  }}
  .count-hint {{ margin-left: auto; font-size: 0.85rem; color: var(--muted); }}
  .table-card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 10px;
    overflow-x: auto; box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
  }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.9rem; }}
  th, td {{ padding: 10px 12px; border-bottom: 1px solid var(--border); text-align: left; }}
  th {{
    background: #f1f5f9; font-size: 0.78rem; text-transform: uppercase;
    letter-spacing: 0.04em; color: var(--muted); white-space: nowrap;
  }}
  tbody tr:last-child td {{ border-bottom: none; }}
  tbody tr:hover {{ background: #f8fafc; }}
  tr.hidden {{ display: none; }}
  .mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.82rem; }}
  .src {{ color: var(--muted); }}
  .suite-name {{ font-weight: 600; }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }}
  .center {{ text-align: center; }}
  .rate-cell {{ display: flex; align-items: center; gap: 8px; min-width: 150px; }}
  .bar-wrap {{
    flex: 1; height: 8px; background: #e2e8f0; border-radius: 999px; overflow: hidden;
  }}
  .bar {{ height: 100%; border-radius: 999px; }}
  .bar-pass {{ background: var(--pass-bar); }}
  .bar-fail {{ background: var(--fail-bar); }}
  .bar-skip {{ background: var(--skip-bar); }}
  .dur {{
    display: inline-block; padding: 2px 7px; border-radius: 6px;
    background: #f1f5f9; color: #334155; font-size: 0.8rem;
  }}
  .pill {{
    display: inline-block; min-width: 52px; padding: 3px 9px; border-radius: 999px;
    font-size: 0.75rem; font-weight: 700; letter-spacing: 0.04em;
  }}
  .pill-pass {{ background: var(--pass-bg); color: var(--pass-fg); }}
  .pill-fail {{ background: var(--fail-bg); color: var(--fail-fg); }}
  .pill-skip {{ background: var(--skip-bg); color: var(--skip-fg); }}
  .empty td {{ text-align: center; color: var(--muted); padding: 24px; }}
  footer {{ margin-top: 20px; text-align: center; color: var(--muted); font-size: 0.8rem; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>{suite_name} Test Report</h1>
      <div class="meta">Generated (UTC): <code>{timestamp}</code></div>
    </div>
    <div class="status-banner {status_cls}">{status_label}</div>
  </header>

  <section class="kpi-grid">
    <div class="kpi"><div class="label">Total Assertions</div><div class="value">{total}</div></div>
    <div class="kpi kpi-pass"><div class="label">Passed</div><div class="value">{passed}</div></div>
    <div class="kpi kpi-fail"><div class="label">Failed</div><div class="value">{failed}</div></div>
    <div class="kpi kpi-skip"><div class="label">Skipped</div><div class="value">{skipped}</div></div>
    <div class="kpi"><div class="label">Suites</div><div class="value">{suite_count}</div></div>
    <div class="kpi"><div class="label">Duration</div><div class="value">{duration_ms} ms</div></div>
  </section>

  {fail_box}

  <div class="toolbar">
    <input id="searchBox" type="search" placeholder="Filter suites or sources..." aria-label="Filter suites">
    <button id="onlyFailedBtn" type="button" class="btn-toggle" aria-pressed="false">Only Failed</button>
    <span id="visibleCount" class="count-hint"></span>
  </div>

  <div class="table-card">
    <table>
      <thead>
        <tr>
          <th>Source</th>
          <th class="num">#</th>
          <th>Suite</th>
          <th>Passed / Total</th>
          <th class="num">Failed</th>
          <th class="num">Skipped</th>
          <th class="num">Duration</th>
          <th class="center">Status</th>
        </tr>
      </thead>
      <tbody id="suiteRows">
        {rows}
      </tbody>
    </table>
  </div>

  <footer>Generated by PlcUnitLite <code>export_report.py</code> (self-contained, zero external dependencies).</footer>
</div>
<script>
(function() {{
  var searchBox = document.getElementById("searchBox");
  var onlyFailedBtn = document.getElementById("onlyFailedBtn");
  var rows = Array.prototype.slice.call(document.querySelectorAll("#suiteRows tr[data-status]"));
  var countEl = document.getElementById("visibleCount");
  var onlyFailed = false;

  function applyFilters() {{
    var q = (searchBox.value || "").trim().toLowerCase();
    var shown = 0;
    rows.forEach(function(tr) {{
      var status = tr.getAttribute("data-status") || "";
      var name = tr.getAttribute("data-name") || "";
      var matchFail = !onlyFailed || status === "fail";
      var matchQuery = !q || name.indexOf(q) !== -1;
      var visible = matchFail && matchQuery;
      tr.classList.toggle("hidden", !visible);
      if (visible) shown += 1;
    }});
    if (countEl) countEl.textContent = shown + " / " + rows.length + " suite(s)";
  }}

  searchBox.addEventListener("input", applyFilters);
  onlyFailedBtn.addEventListener("click", function() {{
    onlyFailed = !onlyFailed;
    onlyFailedBtn.classList.toggle("active", onlyFailed);
    onlyFailedBtn.setAttribute("aria-pressed", onlyFailed ? "true" : "false");
    applyFilters();
  }});
  applyFilters();
}})();
</script>
</body>
</html>
""".format(
        suite_name=suite_name,
        timestamp=timestamp,
        status_cls=status_cls,
        status_label=status_label,
        total=total,
        passed=passed,
        failed=failed,
        skipped=skipped,
        suite_count=suite_count,
        duration_ms=duration_ms,
        fail_box=fail_box,
        rows="".join(rows_html),
    )


def _expand_prefixes(raw_list):
    prefixes = []
    for item in raw_list or []:
        for part in item.split(","):
            p = part.strip()
            if p:
                prefixes.append(p)
    return prefixes


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Export PlcUnitLite test summaries from a live PLC (MCP / OPC UA) or JSON."
    )
    ap.add_argument(
        "--backend",
        choices=["mcp", "opcua", "json"],
        default=None,
        help="Read backend (default: 'json' when --from-json is given, otherwise 'mcp')",
    )
    ap.add_argument(
        "--pipe",
        default=os.environ.get("CODESYS_MCP_PIPE", "codesys_mcp_pipe"),
        help="Target CODESYS IDE MCP pipe name (--backend mcp)",
    )
    ap.add_argument(
        "--opcua-url",
        default=os.environ.get("PLCUNIT_OPCUA_URL", DEFAULT_OPCUA_URL),
        help="OPC UA endpoint URL (--backend opcua)",
    )
    ap.add_argument(
        "--opcua-ns",
        type=int,
        default=int(os.environ.get("PLCUNIT_OPCUA_NS", str(DEFAULT_OPCUA_NS))),
        help="OPC UA namespace index (default: 4)",
    )
    ap.add_argument(
        "--opcua-node-prefix",
        default=os.environ.get("PLCUNIT_OPCUA_NODE_PREFIX", DEFAULT_OPCUA_NODE_PREFIX),
        help="OPC UA NodeId prefix prepended to --var-prefix",
    )
    ap.add_argument(
        "--opcua-user",
        default=os.environ.get("PLCUNIT_OPCUA_USER", ""),
        help="Optional OPC UA username",
    )
    ap.add_argument(
        "--opcua-password",
        default=os.environ.get("PLCUNIT_OPCUA_PASSWORD", ""),
        help="Optional OPC UA password",
    )
    ap.add_argument(
        "--var-prefix",
        action="append",
        default=[],
        help="PLC ST_UnitTestSummary variable path (repeatable or comma-separated)",
    )
    ap.add_argument(
        "--from-json",
        default="",
        help="Optional JSON report file (offline re-render / self-test)",
    )
    ap.add_argument(
        "--suite-name",
        default="PlcUnitLite",
        help="Top-level report/testsuites name",
    )
    ap.add_argument(
        "--format",
        dest="fmt",
        default="all",
        choices=["junit", "json", "md", "tap", "csv", "html", "all"],
        help="Output format(s)",
    )
    ap.add_argument(
        "--output-dir",
        default="reports",
        help="Directory for exported files",
    )
    ap.add_argument(
        "--output-prefix",
        default="plcunit-report",
        help="Base filename without extension",
    )
    ap.add_argument(
        "--fail-on-error",
        action="store_true",
        help="Exit with code 1 if any test failed",
    )
    args = ap.parse_args(argv)

    backend = args.backend or ("json" if args.from_json else "mcp")

    if backend == "json":
        if not args.from_json:
            ap.error("--backend json requires --from-json <path>")
        with open(args.from_json, "r", encoding="utf-8-sig") as f:
            loaded = json.load(f)
        report = _normalize_report(loaded, suite_name=args.suite_name)
    elif backend == "opcua":
        prefixes = _expand_prefixes(args.var_prefix)
        if not prefixes:
            ap.error("--backend opcua requires --var-prefix (e.g. PRG_UnitTests.stSummary)")
        summaries = [
            read_summary_from_opcua(
                url=args.opcua_url,
                var_prefix=p,
                ns=args.opcua_ns,
                node_prefix=args.opcua_node_prefix,
                user=args.opcua_user,
                password=args.opcua_password,
            )
            for p in prefixes
        ]
        report = build_report(summaries, suite_name=args.suite_name)
    else:
        prefixes = _expand_prefixes(args.var_prefix)
        if not prefixes:
            ap.error("Provide --var-prefix (e.g. Application.PRG_UnitTests.stSummary) or --from-json")
        sys.path.insert(0, SCRIPT_DIR)
        from mcp_client import CodesysMcpClient
        client = CodesysMcpClient(pipe=args.pipe)
        try:
            summaries = [read_summary_from_plc(client, p) for p in prefixes]
        finally:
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
        "html":  (".html", to_html),
    }
    for key in fmts:
        ext, fn = ext_map[key]
        out_path = os.path.join(args.output_dir, args.output_prefix + ext)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(fn(report))
        print("Wrote %s" % out_path, flush=True)

    print("Summary: %s (total=%d passed=%d failed=%d skipped=%d duration_ms=%d suites=%d)" % (
        "PASS" if report.get("allPassed") else "FAIL",
        _parse_int(report.get("total", 0)),
        _parse_int(report.get("passed", 0)),
        _parse_int(report.get("failed", 0)),
        _parse_int(report.get("skipped", 0)),
        max(0, _parse_int(report.get("durationMs", 0))),
        _parse_int(report.get("suiteCount", 0)),
    ), flush=True)

    if args.fail_on_error and not report.get("allPassed", False):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
