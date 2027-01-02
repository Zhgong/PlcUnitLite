# -*- coding: utf-8 -*-
"""Build, compile, download, and verify the PlcUnitLite QuickStart example project."""
import argparse
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(SCRIPT_DIR))
ST_ROOT = os.path.join(SCRIPT_DIR, "src")
PROJ_PATH = os.path.join(SCRIPT_DIR, "PlcUnitLite_Example.project")

sys.path.insert(0, os.path.join(REPO_ROOT, "scripts"))
from mcp_client import CodesysMcpClient, check_ok


def read_version():
    with open(os.path.join(REPO_ROOT, "VERSION"), "r", encoding="utf-8") as f:
        ver = f.read().strip()
    parts = ver.split(".")
    if len(parts) == 3:
        ver = ver + ".0"
    return ver


def read_text(*parts):
    with open(os.path.join(ST_ROOT, *parts), "r", encoding="utf-8") as f:
        return f.read()


def build_header(active_tab):
    h = [
        {"type": "rectangle", "x": 12, "y": 8, "width": 1000, "height": 42,
         "fill_color": "#F8FAFC", "frame_color": "#64748B"},
        {"type": "label", "x": 24, "y": 13, "width": 230, "height": 32,
         "text": "PlcUnitLite v2.3 QuickStart", "font_size": 10},
    ]
    tabs = [
        (1, 268, 150, "1. Unit Tests", "[1] Unit Tests", "Visu_UnitTests"),
        (2, 428, 150, "2. Async E2E",  "[2] Async E2E",  "Visu_AsyncE2E"),
    ]
    for tid, tx, tw, lbl, active_lbl, target in tabs:
        if active_tab == tid:
            h.append({
                "type": "rectangle", "x": tx, "y": 13, "width": tw, "height": 32,
                "text": active_lbl, "fill_color": "#38BDF8", "frame_color": "#0369A1", "font_size": 9
            })
        else:
            h.append({
                "type": "button", "x": tx, "y": 13, "width": tw, "height": 32,
                "text": lbl, "action": "change_visu", "target_visu": target, "font_size": 9
            })
    return h


def build_page(active_tab, summary_expr, run_req_expr, title_literal):
    c = [
        {"type": "rectangle", "x": 0, "y": 0, "width": 1024, "height": 680,
         "fill_color": "#E2E8F0", "frame_color": "#CBD5E1"},
    ]
    c.extend(build_header(active_tab))
    c.append({
        "type": "frame",
        "x": 12, "y": 56, "width": 1000, "height": 608,
        "frame_references": ["PlcUnit.Visu_PlcUnitPanel"],
        "frame_reference_parameters": {
            "PlcUnit.Visu_PlcUnitPanel": {
                "stSummary": summary_expr,
                "xRunReq": run_req_expr,
                "sTitle": title_literal,
            }
        }
    })
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pipe", default=os.environ.get("CODESYS_MCP_PIPE", "codesys_mcp_pipe"),
                    help="Target CODESYS IDE MCP pipe name")
    ap.add_argument("--no-download", action="store_true",
                    help="Skip downloading to CODESYS Control Win")
    ap.add_argument("--recreate", action="store_true",
                    help="Force recreate PlcUnitLite_Example.project instead of opening existing")
    args = ap.parse_args()

    c = CodesysMcpClient(pipe=args.pipe)
    try:
        if args.recreate or not os.path.isfile(PROJ_PATH):
            print("=== [1/6] Create PlcUnitLite_Example.project on pipe=%s ===" % args.pipe, flush=True)
            cr = check_ok(c.call("create_project", {
                "path": PROJ_PATH,
                "device_preset": "control_win_x64",
                "close_existing": True,
            }), "create_project")
            print("  created:", cr.get("path", PROJ_PATH), flush=True)
        else:
            print("=== [1/6] Open existing PlcUnitLite_Example.project on pipe=%s ===" % args.pipe, flush=True)
            try:
                c.call("close_project", {"save": False})
            except Exception:
                pass
            op = check_ok(c.call("open_project", {
                "path": PROJ_PATH,
                "close_existing": True,
            }), "open_project")
            print("  opened:", op.get("path", PROJ_PATH), flush=True)

        lib_version = read_version()
        print("=== [2/6] Ensure PlcUnitLite %s library ===" % lib_version, flush=True)
        try:
            c.call("remove_library", {"name": "PlcUnitLite", "scope": "application"})
        except Exception:
            pass
        al = check_ok(c.call("add_library", {
            "name": "PlcUnitLite",
            "version": lib_version,
            "company": "Zhgong",
            "scope": "application",
        }), "add_library(PlcUnitLite)")
        print("  added:", al.get("message", al.get("success")), flush=True)

        print("=== [3/6] Write QuickStart POUs & methods ===", flush=True)
        pous = [
            ("FC_Clamp",                  "Function",      read_text("FC_Clamp.decl.st"),                  read_text("FC_Clamp.impl.st")),
            ("FB_ValveController",        "FunctionBlock", read_text("FB_ValveController.decl.st"),        read_text("FB_ValveController.impl.st")),
            ("FB_TestSuite_MathAndValve", "FunctionBlock", read_text("FB_TestSuite_MathAndValve.decl.st"), read_text("FB_TestSuite_MathAndValve.impl.st")),
            ("PRG_UnitTests",             "Program",       read_text("PRG_UnitTests.decl.st"),             read_text("PRG_UnitTests.impl.st")),
            ("PRG_AsyncE2ETests",         "Program",       read_text("PRG_AsyncE2ETests.decl.st"),         read_text("PRG_AsyncE2ETests.impl.st")),
            ("PLC_PRG",                   "Program",       read_text("PLC_PRG.decl.st"),                   read_text("PLC_PRG.impl.st")),
        ]
        for name, ptype, decl, impl in pous:
            check_ok(c.call("write_pou", {
                "name": name,
                "type": ptype,
                "declaration": decl,
                "implementation": impl,
            }), "write_pou " + name)
            print("  wrote %-28s (%s)" % (name, ptype), flush=True)

        methods = [
            ("FB_TestSuite_MathAndValve", "RunMathSuite",  "PlcUnit.ST_TestSuiteResult"),
            ("FB_TestSuite_MathAndValve", "RunValveSuite", "PlcUnit.ST_TestSuiteResult"),
        ]
        for parent, mname, ret in methods:
            mdecl = read_text(parent + ".methods", mname + ".decl.st")
            mimpl = read_text(parent + ".methods", mname + ".impl.st")
            raw = c.call("create_method", {
                "parent": parent,
                "name": mname,
                "return_type": ret,
                "declaration": mdecl,
                "implementation": mimpl,
            })
            if "already exists" in str(raw):
                check_ok(c.call("write_pou", {
                    "name": "%s.%s" % (parent, mname),
                    "type": "Method",
                    "declaration": mdecl,
                    "implementation": mimpl,
                }), "write_pou %s.%s" % (parent, mname))
                print("  updated method %s.%s -> %s" % (parent, mname, ret), flush=True)
            else:
                check_ok(raw, "create_method %s.%s" % (parent, mname))
                print("  method %s.%s -> %s" % (parent, mname, ret), flush=True)

        print("=== [4/6] Create dual-tab WebVisu pages ===", flush=True)
        pages = [
            ("Visu_UnitTests", build_page(
                1, "PRG_UnitTests.stSummary", "PRG_UnitTests.xRunAll",
                "'QuickStart - Sync Unit Tests (2 Suites)'"
            )),
            ("Visu_AsyncE2E", build_page(
                2, "PRG_AsyncE2ETests.stSummary", "PRG_AsyncE2ETests.xRunAll",
                "'QuickStart - Async E2E (2 Scenarios)'"
            )),
        ]
        for vname, ctrls in pages:
            cv = check_ok(c.call("create_visualization", {
                "visu_name": vname,
                "width": 1024,
                "height": 680,
                "overwrite": True,
                "controls": ctrls,
            }), "create " + vname)
            print("  %s: mode=%s elementCount=%s warnings=%s" % (
                vname, cv.get("creationMode"), cv.get("elementCount"), cv.get("warnings")), flush=True)
            if cv.get("creationMode") != "native_api":
                print("  retrying %s with overwrite=True for native_api frame bindings..." % vname, flush=True)
                cv = check_ok(c.call("create_visualization", {
                    "visu_name": vname,
                    "width": 1024,
                    "height": 680,
                    "overwrite": True,
                    "controls": ctrls,
                }), "create retry " + vname)
                print("  %s retry: mode=%s elementCount=%s warnings=%s" % (
                    vname, cv.get("creationMode"), cv.get("elementCount"), cv.get("warnings")), flush=True)
                if cv.get("creationMode") != "native_api":
                    raise RuntimeError("%s must use native_api, got %r" % (vname, cv.get("creationMode")))
            real_warnings = [w for w in (cv.get("warnings") or []) if "used XML fallback" not in str(w)]
            if real_warnings:
                raise RuntimeError("%s had warnings: %s" % (vname, real_warnings))

        print("=== [5/6] Remove TargetVisu, configure WebVisu & compile ===", flush=True)
        try:
            c.call("delete_pou", {"name": "TargetVisu"})
        except Exception:
            pass
        wv = check_ok(c.call("configure_webvisu", {
            "start_visualization": "Visu_UnitTests",
            "htm_file_name": "webvisu",
        }), "configure_webvisu")
        print("  WebVisu:", wv.get("startVisualization"), "available:", wv.get("availableVisualizations"), flush=True)

        cp = check_ok(c.call("compile_project", {"clean": True, "rebuild": True}), "compile_project")
        print("  Compile:", json.dumps(cp, ensure_ascii=False), flush=True)
        if cp.get("errorCount", 0) > 0 or cp.get("warningCount", 0) > 0:
            raise RuntimeError("Compile gate failed: %s" % cp)

        check_ok(c.call("save_project"), "save_project")

        if not args.no_download:
            print("=== [6/6] Download & start in CODESYS Control Win ===", flush=True)
            lg = check_ok(c.call("plc_login", {
                "mode": "download",
                "delete_foreign_apps": True,
                "ensure_running": True,
                "auto_recover_exception": True,
            }), "plc_login")
            print("  Online:", lg.get("isLoggedIn"), lg.get("applicationState"), flush=True)
        else:
            print("=== [6/6] Download skipped (--no-download) ===", flush=True)

        print("SUCCESS: PlcUnitLite_Example.project ready!", flush=True)
    finally:
        c.close()


if __name__ == "__main__":
    main()
