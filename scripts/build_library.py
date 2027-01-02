# -*- coding: utf-8 -*-
"""Build, validate, export, and install PlcUnitLite.library via CODESYS MCP."""
import argparse
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
ST_ROOT = os.path.join(REPO_ROOT, "src")

sys.path.insert(0, SCRIPT_DIR)
from mcp_client import CodesysMcpClient, check_ok


def read_version():
    ver_file = os.path.join(REPO_ROOT, "VERSION")
    with open(ver_file, "r", encoding="utf-8") as f:
        ver = f.read().strip()
    parts = ver.split(".")
    if len(parts) == 3:
        ver = ver + ".0"
    return ver


def read_text(*parts):
    with open(os.path.join(ST_ROOT, *parts), "r", encoding="utf-8") as f:
        return f.read()


def build_visu_plcunit_panel():
    """Reusable parameterized unit-test dashboard Frame (1000x608 px)."""
    c = []
    # Background
    c.append({"type": "rectangle", "x": 0, "y": 0, "width": 1000, "height": 608,
              "fill_color": "#E2E8F0", "frame_color": "#CBD5E1"})

    # Summary Banner Card (0, 0, 1000, 108)
    c.append({"type": "rectangle", "x": 0, "y": 0, "width": 1000, "height": 108,
              "fill_color": "stSummary.dwBannerColor", "frame_color": "#64748B"})
    c.append({"type": "textfield", "x": 14, "y": 6, "width": 470, "height": 22,
              "text": "%s", "variable": "sTitle", "font_size": 9})
    c.append({"type": "textfield", "x": 492, "y": 6, "width": 144, "height": 22,
              "text": "Time: %d ms", "variable": "stSummary.udiDuration_Ms", "font_size": 8})
    c.append({"type": "button", "x": 644, "y": 5, "width": 104, "height": 24,
              "text": "Only Failed", "action": "st_code",
              "st_code": "xOnlyFailed := NOT xOnlyFailed;", "font_size": 8})
    c.append({"type": "lamp", "x": 752, "y": 9, "width": 16, "height": 16,
              "variable": "xOnlyFailed"})
    c.append({"type": "button", "x": 776, "y": 5, "width": 34, "height": 24,
              "text": "<", "action": "st_code",
              "st_code": "iPage := 1; iOffset := 0;", "font_size": 8})
    c.append({"type": "textfield", "x": 812, "y": 6, "width": 54, "height": 22,
              "text": "P%d/2", "variable": "iPage", "font_size": 8})
    c.append({"type": "button", "x": 868, "y": 5, "width": 34, "height": 24,
              "text": ">", "action": "st_code",
              "st_code": "IF stSummary.iSuiteCount > 8 THEN iPage := 2; iOffset := 8; END_IF", "font_size": 8})
    # Single auto-hide mask for pagination controls when <= 8 suites
    c.append({"type": "rectangle", "x": 774, "y": 4, "width": 130, "height": 26,
              "fill_color": "stSummary.dwBannerColor", "frame_color": "stSummary.dwBannerColor",
              "properties": {"State variables.Invisible": "stSummary.iSuiteCount > 8"}})
    c.append({"type": "textfield", "x": 910, "y": 6, "width": 78, "height": 22,
              "text": "Suites: %d", "variable": "stSummary.iSuiteCount", "font_size": 8})
    c.append({"type": "button", "x": 14, "y": 30, "width": 212, "height": 42,
              "text": "Run All Unit Tests", "action": "st_code",
              "st_code": "xRunReq := TRUE;", "font_size": 10})
    c.append({"type": "textfield", "x": 236, "y": 30, "width": 294, "height": 42,
              "text": "%s", "variable": "stSummary.sStatusText", "font_size": 11})
    c.append({"type": "textfield", "x": 538, "y": 30, "width": 102, "height": 42,
              "text": "Total: %d", "variable": "stSummary.iTotal", "font_size": 9})
    c.append({"type": "textfield", "x": 648, "y": 30, "width": 102, "height": 42,
              "text": "Pass: %d", "variable": "stSummary.iPassed", "font_size": 9})
    c.append({"type": "textfield", "x": 758, "y": 30, "width": 96, "height": 42,
              "text": "Fail: %d", "variable": "stSummary.iFailed", "font_size": 9})
    c.append({"type": "textfield", "x": 862, "y": 30, "width": 88, "height": 42,
              "text": "Run #%d", "variable": "stSummary.iRunCount", "font_size": 9})
    c.append({"type": "lamp", "x": 960, "y": 39, "width": 24, "height": 24,
              "variable": "stSummary.xAllPassed"})
    c.append({"type": "textfield", "x": 14, "y": 76, "width": 972, "height": 26,
              "text": "First Failure: %s", "variable": "stSummary.sFirstFail", "font_size": 9})

    # 8 Dynamic-Index Adaptive Suite Cards (sy = 114 + (s - 1) * 62, h = 56)
    for s in range(1, 9):
        sy = 114 + (s - 1) * 62
        idx = "iOffset + %d" % s
        c.append({"type": "rectangle", "x": 0, "y": sy, "width": 1000, "height": 56,
                  "fill_color": "#F8FAFC", "frame_color": "#94A3B8"})
        c.append({"type": "rectangle", "x": 0, "y": sy, "width": 14, "height": 56,
                  "fill_color": "stSummary.arSuiteColor[%s]" % idx, "frame_color": "#475569"})
        c.append({"type": "textfield", "x": 20, "y": sy + 14, "width": 36, "height": 28,
                  "text": "#%d", "variable": idx, "font_size": 9})
        c.append({"type": "textfield", "x": 60, "y": sy + 10, "width": 356, "height": 36,
                  "text": "%s", "variable": "stSummary.arSuiteName[%s]" % idx, "font_size": 10})
        c.append({"type": "textfield", "x": 424, "y": sy + 10, "width": 124, "height": 36,
                  "text": "Pass: %d", "variable": "stSummary.arSuitePassed[%s]" % idx, "font_size": 9})
        c.append({"type": "textfield", "x": 556, "y": sy + 10, "width": 120, "height": 36,
                  "text": "Total: %d", "variable": "stSummary.arSuiteTotal[%s]" % idx, "font_size": 9})
        c.append({"type": "textfield", "x": 684, "y": sy + 10, "width": 120, "height": 36,
                  "text": "Fail: %d", "variable": "stSummary.arSuiteFailed[%s]" % idx, "font_size": 9})
        c.append({"type": "textfield", "x": 812, "y": sy + 10, "width": 124, "height": 36,
                  "text": "%d ms", "variable": "stSummary.arSuiteDuration_Ms[%s]" % idx, "font_size": 9})
        c.append({"type": "lamp", "x": 950, "y": sy + 16, "width": 24, "height": 24,
                  "variable": "stSummary.arSuitePass[%s]" % idx})
        # Adaptive hide mask (distinct Invisible expression per card; also handles Only Failed filter)
        inv_expr = "(stSummary.iSuiteCount >= (%s)) AND ((NOT xOnlyFailed) OR (NOT stSummary.arSuitePass[%s]))" % (idx, idx)
        c.append({"type": "rectangle", "x": 0, "y": sy, "width": 1000, "height": 56,
                  "fill_color": "#E2E8F0", "frame_color": "#E2E8F0",
                  "properties": {"State variables.Invisible": inv_expr}})
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pipe", default=os.environ.get("CODESYS_MCP_PIPE", "codesys_mcp_pipe"),
                    help="Target CODESYS IDE MCP pipe name")
    ap.add_argument("--no-install", action="store_true",
                    help="Skip installing into local CODESYS Library Repository")
    ap.add_argument("--output-dir", default="",
                    help="Output directory for PlcUnitLite.library (default: repo root)")
    ap.add_argument("--reopen-project", default="",
                    help="Optional path to a .project file to re-open after build/install")
    args = ap.parse_args()

    version = read_version()
    out_dir = os.path.abspath(args.output_dir) if args.output_dir else REPO_ROOT
    os.makedirs(out_dir, exist_ok=True)
    lib_path = os.path.join(out_dir, "PlcUnitLite.library")

    c = CodesysMcpClient(pipe=args.pipe)
    try:
        print("=== [1/6] Create PlcUnitLite.library v%s on pipe=%s ===" % (version, args.pipe), flush=True)
        lib_description = (
            "PlcUnitLite\n"
            "===========\n"
            "\n"
            "Zero-third-party-dependency native IEC 61131-3 ST **synchronous unit** and "
            "**multi-cycle asynchronous E2E** test library for CODESYS V3.5, featuring a "
            "built-in parameterized **WebVisu dashboard Frame** (``Visu_PlcUnitPanel``, 1000x608 px).\n"
            "\n"
            "Key Features\n"
            "------------\n"
            "\n"
            "- **Zero External Dependencies**: Uses only system ``Standard`` (no ``CmpLog``, no ``SysFile``).\n"
            "- **Compact Footprint**: 9 POUs (~49 KB compiled) under namespace ``PlcUnit``.\n"
            "- **Assertions & Skip**: ``BOOL``, ``BYTE``, ``WORD``, ``INT`` (eq / range), ``DINT`` (eq / range), ``UDINT``, ``DWORD``, ``REAL``, "
            "``LREAL`` (near / range), ``TIME`` (near), ``STRING`` (eq / contains), and ``Skip()``.\n"
            "- **Multi-Cycle Async E2E**: ``FB_AsyncTestStep`` + ``FB_AsyncTestRunner`` sharing "
            "``ST_UnitTestSummary`` with automatic millisecond timing.\n"
            "- **Built-in WebVisu Dashboard**: ``PlcUnit.Visu_PlcUnitPanel`` with 16-suite pagination, "
            "``Only Failed`` filter, and per-suite timing.\n"
            "- **Report Export**: In-PLC ``FB_TestReportFormatter`` (TAP v13 / CSV) and host CLI "
            "``export_report.py`` (JUnit XML, HTML5 dashboard, JSON, Markdown, TAP, CSV via MCP or OPC UA).\n"
            "\n"
            "Quick Start (Sync Unit Test)\n"
            "----------------------------\n"
            "\n"
            ".. code-block:: none\n"
            "\n"
            "    fbAssert.Reset();\n"
            "    fbAssert.AssertLrealNear(FC_Clamp(142.0, 0.0, 100.0), 100.0, 1E-6, 'High clamp');\n"
            "    fbAssert.AssertTrue(FC_Clamp(50.0, 0.0, 100.0) = 50.0, 'Mid passthrough');\n"
            "    stRes := fbAssert.GetResult('Math Clamp');\n"
            "\n"
            "    fbRunner.BeginRun();\n"
            "    fbRunner.RecordSuiteResult(stRes);\n"
            "    fbRunner.FinishRun();\n"
            "    stSummary := fbRunner.stSummary;\n"
            "\n"
            "Quick Start (Multi-Cycle Async E2E)\n"
            "-----------------------------------\n"
            "\n"
            "``FB_AsyncTestStep.Begin()`` starts at ``iStep := 1`` (1-indexed).\n"
            "\n"
            ".. code-block:: none\n"
            "\n"
            "    CASE fbStep.iStep OF\n"
            "        1:\n"
            "            xOpenCmd := TRUE;\n"
            "            fbStep.WaitUntil(fbValve.xOpened, 2000, 20, 'Valve opened');\n"
            "        2:\n"
            "            fbStep.Delay(200, 20);\n"
            "        3:\n"
            "            fbStep.AssertNow(fbValve.rPosition_Pct >= 99.9, 'Position >= 99.9%');\n"
            "            IF fbStep.eState = PlcUnit.E_AsyncTestState.RUNNING THEN\n"
            "                fbStep.FinishPass();\n"
            "            END_IF\n"
            "    END_CASE\n"
            "\n"
            "Visu_PlcUnitPanel Frame Bindings\n"
            "--------------------------------\n"
            "\n"
            "- ``stSummary`` (``VAR_IN_OUT ST_UnitTestSummary``): Bind to runner summary.\n"
            "- ``xRunReq`` (``VAR_IN_OUT BOOL``): Pulse set TRUE by the Run All button.\n"
            "- ``sTitle`` (``VAR_INPUT STRING(40)``): Dashboard header title.\n"
            "\n"
            "Online Install & Links\n"
            "----------------------\n"
            "\n"
            "- CODESYS Library Download URL: ``https://justdong.net/PlcUnitLite/CODESYSLibs/``\n"
            "- Repository: https://github.com/Zhgong/PlcUnitLite\n"
        )
        cr = check_ok(c.call("create_library_project", {
            "path": lib_path,
            "company": "Zhgong",
            "title": "PlcUnitLite",
            "version": version,
            "default_namespace": "PlcUnit",
            "author": "Zhgong",
            "description": lib_description,
            "properties": {
                "DocFormat": "reStructuredText",
                "Placeholder": "PlcUnitLite",
                "IsEndUserLibrary": True,
            },
            "template": "empty",
            "close_existing": True,
        }), "create_library_project")
        print("  created:", cr.get("path"), "isLibrary=", cr.get("isLibrary"), flush=True)

        print("=== [2/6] Reference Standard library (scope=project) ===", flush=True)
        al = check_ok(c.call("add_library", {
            "name": "Standard",
            "scope": "project",
        }), "add_library(Standard)")
        print("  added Standard:", al.get("message", al.get("success")), flush=True)

        print("=== [3/6] Write library POUs & methods ===", flush=True)
        pous = [
            ("POUs/01_Types/PlcUnitConfig",        "GVL",           read_text("01_types", "PlcUnitConfig.st"), ""),
            ("POUs/01_Types/E_AsyncTestState",     "DUT",           read_text("01_types", "E_AsyncTestState.st"), ""),
            ("POUs/01_Types/ST_TestSuiteResult",   "DUT",           read_text("01_types", "ST_TestSuiteResult.st"), ""),
            ("POUs/01_Types/ST_UnitTestSummary",   "DUT",           read_text("01_types", "ST_UnitTestSummary.st"), ""),
            ("POUs/02_Assert/FB_TestAssert",       "FunctionBlock", read_text("02_assert", "FB_TestAssert.decl.st"), read_text("02_assert", "FB_TestAssert.impl.st")),
            ("POUs/03_Runner/FB_TestRunner",       "FunctionBlock", read_text("03_runner", "FB_TestRunner.decl.st"), read_text("03_runner", "FB_TestRunner.impl.st")),
            ("POUs/03_Runner/FB_AsyncTestStep",    "FunctionBlock", read_text("03_runner", "FB_AsyncTestStep.decl.st"), read_text("03_runner", "FB_AsyncTestStep.impl.st")),
            ("POUs/03_Runner/FB_AsyncTestRunner",  "FunctionBlock", read_text("03_runner", "FB_AsyncTestRunner.decl.st"), read_text("03_runner", "FB_AsyncTestRunner.impl.st")),
            ("POUs/04_Export/FB_TestReportFormatter", "FunctionBlock", read_text("04_export", "FB_TestReportFormatter.decl.st"), read_text("04_export", "FB_TestReportFormatter.impl.st")),
        ]
        for name, ptype, decl, impl in pous:
            check_ok(c.call("write_pou", {
                "name": name,
                "type": ptype,
                "declaration": decl,
                "implementation": impl,
            }), "write_pou " + name)
            print("  wrote %-36s (%s)" % (name, ptype), flush=True)

        methods = [
            ("FB_TestAssert",      "Reset",           None,                 "02_assert", "methods"),
            ("FB_TestAssert",      "AssertTrue",      "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "AssertFalse",     "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "AssertIntEq",     "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "AssertDintEq",    "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "AssertLrealNear",    "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "AssertRealNear",     "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "AssertLrealInRange", "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "AssertDwordEq",      "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "AssertUdintEq",      "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "AssertTimeNear",     "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "AssertStringEq",       "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "AssertByteEq",         "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "AssertWordEq",         "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "AssertIntInRange",     "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "AssertDintInRange",    "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "AssertStringContains", "BOOL",               "02_assert", "methods"),
            ("FB_TestAssert",      "Skip",               None,                 "02_assert", "methods"),
            ("FB_TestAssert",      "GetResult",          "ST_TestSuiteResult", "02_assert", "methods"),
            ("FB_TestRunner",      "BeginRun",           None,                 "03_runner", "methods"),
            ("FB_TestRunner",      "RecordSuite",        None,                 "03_runner", "methods"),
            ("FB_TestRunner",      "RecordSuiteResult",  None,                 "03_runner", "methods"),
            ("FB_TestRunner",      "FinishRun",          None,                 "03_runner", "methods"),
            ("FB_AsyncTestStep",   "Begin",           None,                 "03_runner", "FB_AsyncTestStep.methods"),
            ("FB_AsyncTestStep",   "WaitUntil",       "BOOL",               "03_runner", "FB_AsyncTestStep.methods"),
            ("FB_AsyncTestStep",   "Delay",           "BOOL",               "03_runner", "FB_AsyncTestStep.methods"),
            ("FB_AsyncTestStep",   "AssertNow",       "BOOL",               "03_runner", "FB_AsyncTestStep.methods"),
            ("FB_AsyncTestStep",   "AssertHold",      "BOOL",               "03_runner", "FB_AsyncTestStep.methods"),
            ("FB_AsyncTestStep",   "FinishPass",      None,                 "03_runner", "FB_AsyncTestStep.methods"),
            ("FB_AsyncTestStep",   "Abort",           None,                 "03_runner", "FB_AsyncTestStep.methods"),
            ("FB_AsyncTestRunner", "BeginRun",        None,                 "03_runner", "FB_AsyncTestRunner.methods"),
            ("FB_AsyncTestRunner", "MarkRunning",     None,                 "03_runner", "FB_AsyncTestRunner.methods"),
            ("FB_AsyncTestRunner", "RecordSlot",      None,                 "03_runner", "FB_AsyncTestRunner.methods"),
            ("FB_AsyncTestRunner",     "FinishRun",       None,                 "03_runner", "FB_AsyncTestRunner.methods"),
            ("FB_TestReportFormatter", "Clear",           None,                 "04_export", "FB_TestReportFormatter.methods"),
            ("FB_TestReportFormatter", "FormatTap",       "INT",                "04_export", "FB_TestReportFormatter.methods"),
            ("FB_TestReportFormatter", "FormatCsv",       "INT",                "04_export", "FB_TestReportFormatter.methods"),
        ]
        for parent, mname, ret, folder, msub in methods:
            payload = {
                "parent": parent,
                "name": mname,
                "declaration": read_text(folder, msub, mname + ".decl.st"),
                "implementation": read_text(folder, msub, mname + ".impl.st"),
            }
            if ret:
                payload["return_type"] = ret
            check_ok(c.call("create_method", payload), "create_method %s.%s" % (parent, mname))
            print("  method %s.%s -> %s" % (parent, mname, ret or "VOID"), flush=True)

        print("=== [4/6] Create reusable Visu_PlcUnitPanel Frame (1000x608) ===", flush=True)
        iface_decl = (
            "VAR_IN_OUT\n"
            "    (* Aggregated unit or async E2E test summary displayed by the panel. *)\n"
            "    stSummary : ST_UnitTestSummary;\n"
            "    (* Set TRUE when the operator clicks 'Run All Unit Tests'. *)\n"
            "    xRunReq : BOOL;\n"
            "END_VAR\n"
            "VAR_INPUT\n"
            "    (* Header title displayed at the top-left of the dashboard banner. *)\n"
            "    sTitle : STRING(40) := 'PLC Unit Tests';\n"
            "END_VAR\n"
            "VAR\n"
            "    iPage : INT := 1;\n"
            "    iOffset : INT := 0;\n"
            "    xOnlyFailed : BOOL := FALSE;\n"
            "END_VAR"
        )
        ctrls = build_visu_plcunit_panel()
        cv = check_ok(c.call("create_visualization", {
            "visu_name": "Visu_PlcUnitPanel",
            "width": 1000,
            "height": 608,
            "overwrite": True,
            "interface_declaration": iface_decl,
            "controls": ctrls,
        }), "create_visualization(Visu_PlcUnitPanel)")
        print("  mode=%s elementCount=%s warnings=%s" % (
            cv.get("creationMode"), cv.get("elementCount"), cv.get("warnings")), flush=True)
        real_warnings = [w for w in (cv.get("warnings") or []) if "used XML fallback" not in str(w)]
        if real_warnings:
            raise RuntimeError("Visu_PlcUnitPanel had warnings: %s" % real_warnings)

        ins = check_ok(c.call("inspect_visu_bindings", {"visu_name": "Visu_PlcUnitPanel"}), "inspect Visu_PlcUnitPanel")
        got_iface = ins.get("interfaceDeclaration") or ""
        print("  elementCount=%s bindingCount=%s" % (ins.get("elementCount"), ins.get("bindingCount")), flush=True)
        print("  interfaceDeclaration:\n" + got_iface, flush=True)
        for tok in ("stSummary", "xRunReq", "sTitle"):
            if tok not in got_iface:
                raise RuntimeError("Visu_PlcUnitPanel interfaceDeclaration missing '%s': %r" % (tok, got_iface))

        check_ok(c.call("save_project"), "save_project")

        print("=== [5/6] Validate all pool objects (0 errors, 0 warnings) ===", flush=True)
        chk = check_ok(c.call("check_all_pool_objects", {"min_severity": "Warning"}), "check_all_pool_objects")
        print("  check_all_pool_objects: errors=%s warnings=%s" % (
            chk.get("errorCount"), chk.get("warningCount")), flush=True)
        if chk.get("errorCount", 0) > 0 or chk.get("warningCount", 0) > 0:
            print(json.dumps(chk, indent=2, ensure_ascii=False), flush=True)
            raise RuntimeError("Pool check failed: %s errors, %s warnings" % (
                chk.get("errorCount"), chk.get("warningCount")))

        print("=== [6/6] Export .compiled-library & install into Repository ===", flush=True)
        sc = check_ok(c.call("save_compiled_library", {
            "check_before_export": True,
            "save_source_library": True,
        }), "save_compiled_library")
        print("  compiled:", sc.get("outputPath", json.dumps(sc, ensure_ascii=False)), flush=True)

        if not args.no_install:
            inst = check_ok(c.call("install_library", {
                "compiled": True,
                "overwrite": True,
                "check_before_export": True,
            }), "install_library")
            print("  installed:", json.dumps(inst, ensure_ascii=False), flush=True)

        if args.reopen_project:
            c.call("close_project")
            ro = check_ok(c.call("open_project", {"path": args.reopen_project}), "open_project")
            print("  reopened:", ro.get("path", json.dumps(ro, ensure_ascii=False)), flush=True)

        print("SUCCESS: PlcUnitLite %s (namespace PlcUnit) ready!" % version, flush=True)
    finally:
        c.close()


if __name__ == "__main__":
    main()
