#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-dependency CODESYS V3.5 LibDoc HTML generator for PlcUnitLite.

Parses ``src/**/*.st`` (9 POUs, 31 Methods, fields/params), ``VERSION``, and
the ``Visu_PlcUnitPanel`` Frame interface to emit a CODESYS-compatible LibDoc
HTML tree (``manifest.json`` schema ``0.0.0.6``, ``index.html``, ``info.html``,
per-folder/POU/Method/Visualization HTML pages, and ``_static/libdoc.css``).

Supports:
  --output-dir DIR    Output folder (default: <repo>/build/libdoc)
  --install           Copy output into <libdoc-root>/Zhgong/PlcUnitLite/<ver>/Default/
  --libdoc-root DIR   Override LibDoc root (default: C:\\ProgramData\\CODESYS\\LibDoc)
  --lmd PATH          Package output directory into a .lmd ZIP archive
  --version VER       Override version (defaults to VERSION normalized to 4 parts)
"""
import argparse
import datetime
import html
import json
import os
import re
import shutil
import sys
import zipfile

DEFAULT_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_LIBDOC_ROOT = r"C:\ProgramData\CODESYS\LibDoc"
MANIFEST_VERSION = "0.0.0.6"
COMPANY = "Zhgong"
TITLE = "PlcUnitLite"
NAMESPACE = "PlcUnit"
PLACEHOLDER = "PlcUnitLite"
AUTHOR = "Zhgong"
CATEGORIES = "Intern|Testing"
REPO_URL = "https://github.com/Zhgong/PlcUnitLite"
DOWNLOAD_URL = "https://justdong.net/PlcUnitLite/CODESYSLibs/"

LIB_DESCRIPTION = (
    "Zero-third-party-dependency native IEC 61131-3 ST **synchronous unit** and "
    "**multi-cycle asynchronous E2E** test library for CODESYS V3.5, featuring a "
    "built-in parameterized **WebVisu dashboard Frame** (``Visu_PlcUnitPanel``, "
    "1000x608 px). Uses only system ``Standard`` (no ``CmpLog``, no ``SysFile``)."
)

FOLDERS = [
    ("01_Types", "01_types", "Configuration constants, enums, and result structs."),
    ("02_Assert", "02_assert", "Lightweight synchronous assertion helper (FB_TestAssert)."),
    ("03_Runner", "03_runner", "Synchronous and multi-cycle asynchronous test runners."),
    ("04_Export", "04_export", "In-PLC TAP v13 and CSV report formatter."),
]

POU_DEFS = [
    # (folder_name, name, kind, rel_decl, methods_rel_dir)
    ("01_Types", "PlcUnitConfig", "GVL", "src/01_types/PlcUnitConfig.st", None),
    ("01_Types", "E_AsyncTestState", "ENUM", "src/01_types/E_AsyncTestState.st", None),
    ("01_Types", "ST_TestSuiteResult", "STRUCT", "src/01_types/ST_TestSuiteResult.st", None),
    ("01_Types", "ST_UnitTestSummary", "STRUCT", "src/01_types/ST_UnitTestSummary.st", None),
    ("02_Assert", "FB_TestAssert", "FB", "src/02_assert/FB_TestAssert.decl.st", "src/02_assert/methods"),
    ("03_Runner", "FB_TestRunner", "FB", "src/03_runner/FB_TestRunner.decl.st", "src/03_runner/methods"),
    ("03_Runner", "FB_AsyncTestStep", "FB", "src/03_runner/FB_AsyncTestStep.decl.st", "src/03_runner/FB_AsyncTestStep.methods"),
    ("03_Runner", "FB_AsyncTestRunner", "FB", "src/03_runner/FB_AsyncTestRunner.decl.st", "src/03_runner/FB_AsyncTestRunner.methods"),
    ("04_Export", "FB_TestReportFormatter", "FB", "src/04_export/FB_TestReportFormatter.decl.st", "src/04_export/FB_TestReportFormatter.methods"),
]

VISU_DEF = {
    "name": "Visu_PlcUnitPanel",
    "kind": "VISU",
    "doc": (
        "Reusable parameterized WebVisu dashboard Frame (`1000x608 px`) for live "
        "synchronous unit tests and multi-cycle async E2E scenarios. Includes "
        "16-suite pagination, ``Only Failed`` filter, and per-suite millisecond timing."
    ),
    "params": [
        ("VAR_IN_OUT", "stSummary", "ST_UnitTestSummary", "", "Bind to FB_TestRunner.stSummary or FB_AsyncTestRunner.stSummary."),
        ("VAR_IN_OUT", "xRunReq", "BOOL", "", "Pulse set TRUE when the operator clicks 'Run All Unit Tests'."),
        ("VAR_INPUT", "sTitle", "STRING(40)", "'Unit Tests'", "Header title displayed in the top banner card."),
    ],
}

CSS_CONTENT = """/* PlcUnitLite CODESYS LibDoc stylesheet (self-contained, zero external deps) */
body {
  font-family: "Segoe UI", Arial, Helvetica, sans-serif;
  font-size: 13px;
  line-height: 1.5;
  color: #1e293b;
  background: #ffffff;
  margin: 0;
  padding: 0;
}
.document {
  max-width: 960px;
  margin: 0 auto;
  padding: 18px 24px 36px 24px;
}
.breadcrumb {
  font-size: 11px;
  color: #64748b;
  margin-bottom: 10px;
}
.breadcrumb a {
  color: #0369a1;
  text-decoration: none;
}
.breadcrumb a:hover {
  text-decoration: underline;
}
h1 {
  font-size: 22px;
  font-weight: 700;
  color: #0f172a;
  border-bottom: 2px solid #0284c7;
  padding-bottom: 6px;
  margin: 0 0 12px 0;
}
h2 {
  font-size: 16px;
  font-weight: 600;
  color: #0f172a;
  border-bottom: 1px solid #cbd5e1;
  padding-bottom: 4px;
  margin: 20px 0 8px 0;
}
h3 {
  font-size: 14px;
  font-weight: 600;
  color: #334155;
  margin: 14px 0 6px 0;
}
.badge {
  display: inline-block;
  font-size: 11px;
  font-weight: 600;
  color: #0369a1;
  background: #e0f2fe;
  border: 1px solid #7dd3fc;
  border-radius: 3px;
  padding: 1px 6px;
  margin-left: 6px;
  vertical-align: middle;
}
table.docutils {
  border-collapse: collapse;
  width: 100%;
  margin: 8px 0 14px 0;
  font-size: 12.5px;
}
table.docutils th,
table.docutils td {
  border: 1px solid #cbd5e1;
  padding: 5px 8px;
  text-align: left;
  vertical-align: top;
}
table.docutils th {
  background: #f1f5f9;
  color: #0f172a;
  font-weight: 600;
}
table.field-list th {
  width: 140px;
  background: #f8fafc;
}
code, pre {
  font-family: Consolas, "Courier New", monospace;
  font-size: 12px;
}
code {
  background: #f1f5f9;
  padding: 1px 4px;
  border-radius: 3px;
  color: #0f172a;
}
pre {
  background: #f8fafc;
  border: 1px solid #cbd5e1;
  border-left: 3px solid #0284c7;
  padding: 8px 12px;
  overflow-x: auto;
  border-radius: 2px;
}
ul {
  margin: 6px 0 10px 0;
  padding-left: 22px;
}
li {
  margin: 2px 0;
}
a {
  color: #0369a1;
  text-decoration: none;
}
a:hover {
  text-decoration: underline;
}
.footer {
  margin-top: 24px;
  padding-top: 8px;
  border-top: 1px solid #e2e8f0;
  font-size: 11px;
  color: #64748b;
}
"""


def normalize_version(ver):
    ver = ver.strip()
    parts = ver.split(".")
    if len(parts) == 3:
        return ver + ".0"
    if len(parts) == 4:
        return ver
    raise ValueError("Invalid version format: %r (expected X.Y.Z or X.Y.Z.W)" % (ver,))


def read_version(repo_root, override=None):
    if override:
        return normalize_version(override)
    with open(os.path.join(repo_root, "VERSION"), "r", encoding="utf-8") as f:
        return normalize_version(f.read())


def _read_text(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _write_text(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def _slug(name):
    return name.lower().replace(" ", "-")


def _rst_inline(text):
    """Escape HTML and convert lightweight reStructuredText inline markup."""
    escaped = html.escape(text)
    escaped = re.sub(r"``([^`]+)``", r"<code>\1</code>", escaped)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    return escaped


def _rst_block(text):
    """Convert plain/reST doc comment text into simple HTML paragraphs & lists."""
    if not text or not text.strip():
        return "<p><em>No description provided.</em></p>"
    lines = text.strip().splitlines()
    out = []
    para = []
    bullets = []

    def flush_para():
        if para:
            out.append("<p>%s</p>" % _rst_inline(" ".join(para)))
            para.clear()

    def flush_bullets():
        if bullets:
            items = "".join("<li>%s</li>" % _rst_inline(b) for b in bullets)
            out.append("<ul>%s</ul>" % items)
            bullets.clear()

    for raw in lines:
        s = raw.strip()
        if not s:
            flush_para()
            flush_bullets()
            continue
        m_num = re.match(r"^(?:\d+\.|-|\*)\s+(.*)$", s)
        if m_num:
            flush_para()
            bullets.append(m_num.group(1).strip())
        else:
            flush_bullets()
            para.append(s)

    flush_para()
    flush_bullets()
    return "\n".join(out)


def _extract_leading_comment(text):
    """Return (header_comment_text, remainder_text)."""
    s = text.lstrip("\ufeff \t\r\n")
    if s.startswith("(*"):
        end = s.find("*)")
        if end != -1:
            comment = s[2:end].strip()
            rest = s[end + 2 :]
            return comment, rest
    return "", text


def _parse_var_entries(block_text):
    """Parse declarations like `name : TYPE := default;` with preceding (* doc *)."""
    entries = []
    pending_comment = []
    in_comment = False
    comment_buf = []

    for raw_line in block_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if in_comment:
            end = line.find("*)")
            if end != -1:
                comment_buf.append(line[:end].strip())
                pending_comment.append(" ".join(p for p in comment_buf if p))
                comment_buf = []
                in_comment = False
                line = line[end + 2 :].strip()
                if not line:
                    continue
            else:
                comment_buf.append(line)
                continue

        if line.startswith("(*"):
            end = line.find("*)")
            if end != -1:
                pending_comment.append(line[2:end].strip())
                line = line[end + 2 :].strip()
                if not line:
                    continue
            else:
                in_comment = True
                comment_buf.append(line[2:].strip())
                continue

        if line.startswith("{attribute"):
            continue

        # Strip trailing inline comment if present
        inline_comment = ""
        m_inline = re.search(r"\(\*(.*?)\*\)", line)
        if m_inline:
            inline_comment = m_inline.group(1).strip()
            line = (line[: m_inline.start()] + line[m_inline.end() :]).strip()

        m_decl = re.match(
            r"^([A-Za-z_][A-Za-z0-9_]*)\s*:\s*([^;=]+?)(?:\s*:=\s*([^;]+))?\s*;?$",
            line,
        )
        if m_decl:
            name = m_decl.group(1)
            typ = m_decl.group(2).strip()
            default = (m_decl.group(3) or "").strip()
            doc = " ".join(pending_comment) if pending_comment else inline_comment
            pending_comment = []
            entries.append((name, typ, default, doc))

    return entries


def _parse_enum_entries(block_text):
    """Parse enum members like `RUNNING := 1,` with preceding (* doc *)."""
    entries = []
    pending_comment = []
    for raw_line in block_text.splitlines():
        line = raw_line.strip()
        if not line or line in ("(", ")"):
            continue
        if line.startswith("(*") and line.endswith("*)"):
            pending_comment.append(line[2:-2].strip())
            continue
        m_enum = re.match(
            r"^([A-Za-z_][A-Za-z0-9_]*)\s*(?::=\s*([^,)]+))?\s*,?$",
            line,
        )
        if m_enum:
            name = m_enum.group(1)
            val = (m_enum.group(2) or "").strip()
            doc = " ".join(pending_comment)
            pending_comment = []
            entries.append((name, val, doc))
    return entries


def parse_st_declaration(path, kind):
    """Parse a single ST declaration file into structured metadata."""
    raw = _read_text(path)
    doc, rest = _extract_leading_comment(raw)
    signature = ""
    return_type = ""
    sections = []

    if kind == "ENUM":
        m_sig = re.search(r"TYPE\s+([A-Za-z_][A-Za-z0-9_]*)\s*:", rest)
        signature = "TYPE %s" % (m_sig.group(1) if m_sig else os.path.basename(path))
        m_body = re.search(r"\((.*?)\)\s*(?::=[^;]+)?;", rest, re.S)
        if m_body:
            enum_items = _parse_enum_entries(m_body.group(1))
            if enum_items:
                sections.append(("ENUM", enum_items))
        return {"doc": doc, "signature": signature, "return_type": "", "sections": sections, "raw": raw.strip()}

    if kind == "STRUCT":
        m_sig = re.search(r"TYPE\s+([A-Za-z_][A-Za-z0-9_]*)\s*:", rest)
        signature = "TYPE %s : STRUCT" % (m_sig.group(1) if m_sig else os.path.basename(path))
        m_body = re.search(r"STRUCT(.*?)END_STRUCT", rest, re.S)
        if m_body:
            fields = _parse_var_entries(m_body.group(1))
            if fields:
                sections.append(("FIELDS", fields))
        return {"doc": doc, "signature": signature, "return_type": "", "sections": sections, "raw": raw.strip()}

    if kind == "METHOD":
        m_sig = re.search(
            r"^\s*(METHOD\s+(?:PUBLIC\s+|PRIVATE\s+|INTERNAL\s+|PROTECTED\s+)?([A-Za-z_][A-Za-z0-9_]*)(?:\s*:\s*([^\r\n]+))?)",
            rest,
            re.M,
        )
        if m_sig:
            signature = m_sig.group(1).strip()
            return_type = (m_sig.group(3) or "").strip()
    elif kind == "FB":
        m_sig = re.search(r"^\s*(FUNCTION_BLOCK\s+[A-Za-z_][A-Za-z0-9_]*)", rest, re.M)
        if m_sig:
            signature = m_sig.group(1).strip()
    elif kind == "GVL":
        signature = "VAR_GLOBAL CONSTANT"

    for m_var in re.finditer(
        r"\b(VAR_GLOBAL(?:\s+CONSTANT)?|VAR_INPUT|VAR_OUTPUT|VAR_IN_OUT)\b(.*?)\bEND_VAR\b",
        rest,
        re.S,
    ):
        sec_name = " ".join(m_var.group(1).split())
        entries = _parse_var_entries(m_var.group(2))
        if entries:
            sections.append((sec_name, entries))

    return {
        "doc": doc,
        "signature": signature,
        "return_type": return_type,
        "sections": sections,
        "raw": raw.strip(),
    }


def _page_shell(title, rel_root, anchor_id, breadcrumb_html, body_html, version):
    css_href = rel_root + "_static/libdoc.css"
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '  <meta charset="utf-8" />\n'
        "  <title>%s &mdash; %s V%s</title>\n"
        '  <link rel="stylesheet" href="%s" type="text/css" />\n'
        "</head>\n"
        "<body>\n"
        '  <div class="document">\n'
        '    <div class="breadcrumb">%s</div>\n'
        '    <span id="%s"></span>\n'
        "    %s\n"
        '    <div class="footer">%s %s (%s) &middot; Generated by scripts/generate_libdoc.py</div>\n'
        "  </div>\n"
        "</body>\n"
        "</html>\n"
    ) % (
        html.escape(title),
        html.escape(TITLE),
        html.escape(version),
        html.escape(css_href),
        breadcrumb_html,
        html.escape(anchor_id),
        body_html,
        html.escape(TITLE),
        html.escape(version),
        html.escape(COMPANY),
    )


def _render_sections_html(sections):
    parts = []
    for sec_name, entries in sections:
        if sec_name == "ENUM":
            parts.append("<h2>Enumeration Values</h2>")
            parts.append(
                '<table class="docutils">'
                "<thead><tr><th>Member</th><th>Value</th><th>Description</th></tr></thead><tbody>"
            )
            for name, val, doc in entries:
                parts.append(
                    "<tr><td><code>%s</code></td><td><code>%s</code></td><td>%s</td></tr>"
                    % (html.escape(name), html.escape(val), _rst_inline(doc) if doc else "")
                )
            parts.append("</tbody></table>")
        else:
            heading = "Struct Fields" if sec_name == "FIELDS" else sec_name
            parts.append("<h2>%s</h2>" % html.escape(heading))
            parts.append(
                '<table class="docutils">'
                "<thead><tr><th>Name</th><th>Type</th><th>Default</th><th>Description</th></tr></thead><tbody>"
            )
            for name, typ, default, doc in entries:
                parts.append(
                    "<tr><td><code>%s</code></td><td><code>%s</code></td><td><code>%s</code></td><td>%s</td></tr>"
                    % (
                        html.escape(name),
                        html.escape(typ),
                        html.escape(default),
                        _rst_inline(doc) if doc else "",
                    )
                )
            parts.append("</tbody></table>")
    return "\n".join(parts)


def collect_library_model(repo_root):
    """Collect folders, POUs, and methods from src/**/*.st."""
    folders = []
    folder_by_name = {}
    for fname, fdir, fdesc in FOLDERS:
        fobj = {
            "name": fname,
            "slug": _slug(fname),
            "dir": fdir,
            "desc": fdesc,
            "pous": [],
        }
        folders.append(fobj)
        folder_by_name[fname] = fobj

    pou_count = 0
    method_count = 0
    for fname, pname, pkind, rel_decl, meth_rel_dir in POU_DEFS:
        decl_path = os.path.join(repo_root, rel_decl)
        if not os.path.isfile(decl_path):
            raise FileNotFoundError("Missing declaration file: %s" % decl_path)
        parsed = parse_st_declaration(decl_path, pkind)
        methods = []
        if meth_rel_dir:
            meth_dir = os.path.join(repo_root, meth_rel_dir)
            if os.path.isdir(meth_dir):
                for fn in sorted(os.listdir(meth_dir)):
                    if fn.endswith(".decl.st"):
                        mname = fn[: -len(".decl.st")]
                        mparsed = parse_st_declaration(os.path.join(meth_dir, fn), "METHOD")
                        methods.append({
                            "name": mname,
                            "slug": _slug(mname),
                            "parsed": mparsed,
                        })
                        method_count += 1
        pobj = {
            "folder": fname,
            "folder_slug": _slug(fname),
            "name": pname,
            "slug": _slug(pname),
            "kind": pkind,
            "parsed": parsed,
            "methods": methods,
        }
        folder_by_name[fname]["pous"].append(pobj)
        pou_count += 1

    return folders, pou_count, method_count


def generate_libdoc(repo_root, output_dir, version=None):
    """Generate the full CODESYS LibDoc HTML tree into output_dir."""
    ver = read_version(repo_root, version)
    folders, pou_count, method_count = collect_library_model(repo_root)

    if os.path.isdir(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir, exist_ok=True)
    _write_text(os.path.join(output_dir, "_static", "libdoc.css"), CSS_CONTENT)

    std_doc = {}
    std_label = {}
    mapping = {}

    # Index & Info entries
    std_doc["index"] = {"location": "index.html", "name": "%s Library Documentation" % TITLE}
    std_label["index"] = {"location": "index.html#index", "name": "%s Library Documentation" % TITLE}
    std_doc["info"] = {"location": "info.html", "name": "File and Project Information"}
    std_label["info"] = {"location": "info.html#info", "name": "File and Project Information"}

    toc_html_parts = ['<ul>']

    for fobj in folders:
        fname = fobj["name"]
        fslug = fobj["slug"]
        fld_rel = "%s/fld-%s.html" % (fslug, fslug)
        fld_anchor = "fld-%s" % fslug
        mapping[fslug] = fname
        mapping["%s\\%s" % (fname, fname)] = "%s\\fld-%s" % (fslug, fslug)
        std_doc["%s/fld-%s" % (fslug, fslug)] = {"location": fld_rel, "name": fname}
        std_label[fld_anchor] = {"location": "%s#%s" % (fld_rel, fld_anchor), "name": fname}
        std_label[".%s" % fld_anchor] = {"location": "%s#%s" % (fld_rel, fld_anchor), "name": "-"}

        fld_list_items = []
        toc_html_parts.append(
            '<li><a href="%s"><code>%s</code></a><ul>'
            % (html.escape(fld_rel), html.escape(fname))
        )

        for pobj in fobj["pous"]:
            pname = pobj["name"]
            pslug = pobj["slug"]
            pkind = pobj["kind"]
            pou_rel = "%s/%s.html" % (fslug, pslug)
            disp = "%s (%s)" % (pname, pkind)

            std_doc["%s/%s" % (fslug, pslug)] = {"location": pou_rel, "name": disp}
            std_label[pslug] = {"location": "%s#%s" % (pou_rel, pslug), "name": disp}
            std_label[".%s.%s" % (fld_anchor, pslug)] = {
                "location": "%s#%s" % (pou_rel, pslug),
                "name": "-",
            }
            mapping["%s\\%s" % (fname, pname)] = "%s\\%s" % (fslug, pslug)

            toc_html_parts.append(
                '<li><a href="%s"><code>%s</code> (%s)</a>'
                % (html.escape(pou_rel), html.escape(pname), html.escape(pkind))
            )
            fld_list_items.append(
                '<li><a href="%s.html"><code>%s</code> (%s)</a></li>'
                % (html.escape(pslug), html.escape(pname), html.escape(pkind))
            )

            meth_rows = []
            if pobj["methods"]:
                toc_html_parts.append("<ul>")
            for mobj in pobj["methods"]:
                mname = mobj["name"]
                mslug = mobj["slug"]
                mrel = "%s/%s/%s.html" % (fslug, pslug, mslug)
                mkey = "%s.%s" % (pslug, mslug)
                mdisp = "%s.%s (METH)" % (pname, mname)
                manchor = "%s-%s" % (pslug, mslug)

                std_doc["%s/%s/%s" % (fslug, pslug, mslug)] = {"location": mrel, "name": mdisp}
                std_label[mkey] = {"location": "%s#%s" % (mrel, manchor), "name": mdisp}
                std_label[".%s.%s.%s" % (fld_anchor, pslug, mslug)] = {
                    "location": "%s#%s" % (mrel, manchor),
                    "name": "-",
                }

                toc_html_parts.append(
                    '<li><a href="%s"><code>%s.%s</code> (METH)</a></li>'
                    % (html.escape(mrel), html.escape(pname), html.escape(mname))
                )
                first_line = (mobj["parsed"]["doc"].splitlines() or [""])[0]
                meth_rows.append(
                    '<tr><td><a href="%s/%s.html"><code>%s</code></a></td><td><code>%s</code></td><td>%s</td></tr>'
                    % (
                        html.escape(pslug),
                        html.escape(mslug),
                        html.escape(mname),
                        html.escape(mobj["parsed"]["return_type"] or "VOID"),
                        _rst_inline(first_line),
                    )
                )

                # Write Method HTML page
                mbread = (
                    '<a href="../../index.html">%s</a> &raquo; '
                    '<a href="../fld-%s.html">%s</a> &raquo; '
                    '<a href="../%s.html">%s</a> &raquo; %s'
                ) % (
                    html.escape(TITLE),
                    html.escape(fslug),
                    html.escape(fname),
                    html.escape(pslug),
                    html.escape(pname),
                    html.escape(mname),
                )
                mbody = (
                    '<h1>%s.%s <span class="badge">METH</span></h1>\n'
                    "<h2>Description</h2>\n%s\n"
                    "%s\n"
                    "<h2>Declaration</h2>\n<pre>%s</pre>\n"
                ) % (
                    html.escape(pname),
                    html.escape(mname),
                    _rst_block(mobj["parsed"]["doc"]),
                    _render_sections_html(mobj["parsed"]["sections"]),
                    html.escape(mobj["parsed"]["raw"]),
                )
                _write_text(
                    os.path.join(output_dir, mrel.replace("/", os.sep)),
                    _page_shell(mdisp, "../../", manchor, mbread, mbody, ver),
                )

            if pobj["methods"]:
                toc_html_parts.append("</ul>")
            toc_html_parts.append("</li>")

            # Write POU HTML page
            pbread = (
                '<a href="../index.html">%s</a> &raquo; '
                '<a href="fld-%s.html">%s</a> &raquo; %s'
            ) % (html.escape(TITLE), html.escape(fslug), html.escape(fname), html.escape(pname))
            meth_table_html = ""
            if meth_rows:
                meth_table_html = (
                    '<h2>Methods</h2>\n<table class="docutils">'
                    "<thead><tr><th>Method</th><th>Return</th><th>Summary</th></tr></thead>"
                    "<tbody>%s</tbody></table>\n"
                ) % "".join(meth_rows)
            pbody = (
                '<h1>%s <span class="badge">%s</span></h1>\n'
                "<h2>Description</h2>\n%s\n"
                "%s\n"
                "%s"
                "<h2>Declaration</h2>\n<pre>%s</pre>\n"
            ) % (
                html.escape(pname),
                html.escape(pkind),
                _rst_block(pobj["parsed"]["doc"]),
                _render_sections_html(pobj["parsed"]["sections"]),
                meth_table_html,
                html.escape(pobj["parsed"]["raw"]),
            )
            _write_text(
                os.path.join(output_dir, pou_rel.replace("/", os.sep)),
                _page_shell(disp, "../", pslug, pbread, pbody, ver),
            )

        toc_html_parts.append("</ul></li>")

        # Write Folder HTML page
        fbread = '<a href="../index.html">%s</a> &raquo; %s' % (html.escape(TITLE), html.escape(fname))
        fbody = (
            '<h1>%s <span class="badge">FOLDER</span></h1>\n'
            "<p>%s</p>\n"
            "<h2>Contents</h2>\n<ul>%s</ul>\n"
        ) % (html.escape(fname), _rst_inline(fobj["desc"]), "".join(fld_list_items))
        _write_text(
            os.path.join(output_dir, fld_rel.replace("/", os.sep)),
            _page_shell(fname, "../", fld_anchor, fbread, fbody, ver),
        )

    # Visualization page
    vname = VISU_DEF["name"]
    vslug = _slug(vname)
    vrel = "%s.html" % vslug
    vdisp = "%s (VISU)" % vname
    std_doc[vslug] = {"location": vrel, "name": vdisp}
    std_label[vslug] = {"location": "%s#%s" % (vrel, vslug), "name": vdisp}
    std_label[".%s" % vslug] = {"location": "%s#%s" % (vrel, vslug), "name": "-"}
    mapping[vname] = vslug

    toc_html_parts.append(
        '<li><a href="%s"><code>%s</code> (VISU)</a></li>'
        % (html.escape(vrel), html.escape(vname))
    )
    toc_html_parts.append("</ul>")

    vrows = []
    for direction, pname, ptyp, pdefault, pdesc in VISU_DEF["params"]:
        vrows.append(
            "<tr><td><code>%s</code></td><td><code>%s</code></td><td><code>%s</code></td><td><code>%s</code></td><td>%s</td></tr>"
            % (
                html.escape(direction),
                html.escape(pname),
                html.escape(ptyp),
                html.escape(pdefault),
                _rst_inline(pdesc),
            )
        )
    vbody = (
        '<h1>%s <span class="badge">VISU</span></h1>\n'
        "<h2>Description</h2>\n%s\n"
        "<h2>Frame Interface Parameters</h2>\n"
        '<table class="docutils">'
        "<thead><tr><th>Scope</th><th>Name</th><th>Type</th><th>Default</th><th>Description</th></tr></thead>"
        "<tbody>%s</tbody></table>\n"
    ) % (html.escape(vname), _rst_block(VISU_DEF["doc"]), "".join(vrows))
    _write_text(
        os.path.join(output_dir, vrel),
        _page_shell(
            vdisp,
            "",
            vslug,
            '<a href="index.html">%s</a> &raquo; %s' % (html.escape(TITLE), html.escape(vname)),
            vbody,
            ver,
        ),
    )

    # index.html
    index_body = (
        "<h1>%s Library Documentation</h1>\n"
        '<table class="docutils field-list">\n'
        "<tbody>\n"
        "<tr><th>Company:</th><td>%s</td></tr>\n"
        "<tr><th>Title:</th><td>%s</td></tr>\n"
        "<tr><th>Version:</th><td>%s</td></tr>\n"
        "<tr><th>Categories:</th><td>%s</td></tr>\n"
        "<tr><th>Author:</th><td>%s</td></tr>\n"
        "<tr><th>Namespace:</th><td><code>%s</code></td></tr>\n"
        "<tr><th>Placeholder:</th><td><code>%s</code></td></tr>\n"
        "</tbody>\n</table>\n"
        "<h2>Description</h2>\n%s\n"
        "<h2>Quick Links</h2>\n"
        "<ul>\n"
        '  <li><a href="info.html">File and Project Information</a></li>\n'
        '  <li>Download Server: <code>%s</code></li>\n'
        '  <li>Repository: <a href="%s">%s</a></li>\n'
        "</ul>\n"
        "<h2>Contents</h2>\n%s\n"
    ) % (
        html.escape(TITLE),
        html.escape(COMPANY),
        html.escape(TITLE),
        html.escape(ver),
        html.escape(CATEGORIES),
        html.escape(AUTHOR),
        html.escape(NAMESPACE),
        html.escape(PLACEHOLDER),
        _rst_block(LIB_DESCRIPTION),
        html.escape(DOWNLOAD_URL),
        html.escape(REPO_URL),
        html.escape(REPO_URL),
        "\n".join(toc_html_parts),
    )
    _write_text(
        os.path.join(output_dir, "index.html"),
        _page_shell("%s Library Documentation" % TITLE, "", "index", "Overview", index_body, ver),
    )

    # info.html
    info_body = (
        "<h1>File and Project Information</h1>\n"
        '<table class="docutils">\n'
        "<thead><tr><th>Scope</th><th>Name</th><th>Type</th><th>Content</th></tr></thead>\n"
        "<tbody>\n"
        "<tr><td>ProjectInformation</td><td><code>Company</code></td><td><code>string</code></td><td>%s</td></tr>\n"
        "<tr><td>ProjectInformation</td><td><code>Title</code></td><td><code>string</code></td><td>%s</td></tr>\n"
        "<tr><td>ProjectInformation</td><td><code>Version</code></td><td><code>version</code></td><td>%s</td></tr>\n"
        "<tr><td>ProjectInformation</td><td><code>Author</code></td><td><code>string</code></td><td>%s</td></tr>\n"
        "<tr><td>ProjectInformation</td><td><code>DefaultNamespace</code></td><td><code>string</code></td><td>%s</td></tr>\n"
        "<tr><td>ProjectInformation</td><td><code>Placeholder</code></td><td><code>string</code></td><td>%s</td></tr>\n"
        "<tr><td>ProjectInformation</td><td><code>DocFormat</code></td><td><code>string</code></td><td>reStructuredText</td></tr>\n"
        "<tr><td>ProjectInformation</td><td><code>IsEndUserLibrary</code></td><td><code>bool</code></td><td>True</td></tr>\n"
        "<tr><td>ProjectInformation</td><td><code>Categories</code></td><td><code>string</code></td><td>%s</td></tr>\n"
        "<tr><td>Summary</td><td><code>POUs</code></td><td><code>int</code></td><td>%d</td></tr>\n"
        "<tr><td>Summary</td><td><code>Methods</code></td><td><code>int</code></td><td>%d</td></tr>\n"
        "</tbody>\n</table>\n"
    ) % (
        html.escape(COMPANY),
        html.escape(TITLE),
        html.escape(ver),
        html.escape(AUTHOR),
        html.escape(NAMESPACE),
        html.escape(PLACEHOLDER),
        html.escape(CATEGORIES),
        pou_count,
        method_count,
    )
    _write_text(
        os.path.join(output_dir, "info.html"),
        _page_shell(
            "File and Project Information",
            "",
            "info",
            '<a href="index.html">%s</a> &raquo; Project Information' % html.escape(TITLE),
            info_body,
            ver,
        ),
    )

    # manifest.json (CODESYS schema 0.0.0.6)
    manifest = {
        "header": {
            "created": datetime.datetime.now().replace(microsecond=0).isoformat(),
            "name": "manifest.json",
            "version": MANIFEST_VERSION,
        },
        "inventory": {
            "std:doc": dict(sorted(std_doc.items())),
            "std:label": dict(sorted(std_label.items())),
        },
        "library": {
            "company": COMPANY,
            "title": TITLE,
            "version": ver,
        },
        "mapping": dict(sorted(mapping.items())),
    }
    _write_text(
        os.path.join(output_dir, "manifest.json"),
        json.dumps(manifest, indent=4, sort_keys=True) + "\n",
    )

    return {
        "version": ver,
        "output_dir": output_dir,
        "pou_count": pou_count,
        "method_count": method_count,
        "doc_count": len(std_doc),
        "label_count": len(std_label),
    }


def pack_lmd(source_dir, lmd_path):
    """Package generated LibDoc directory into a .lmd ZIP archive."""
    parent = os.path.dirname(os.path.abspath(lmd_path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with zipfile.ZipFile(lmd_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for dirpath, _, filenames in os.walk(source_dir):
            for fn in sorted(filenames):
                full = os.path.join(dirpath, fn)
                arc = os.path.relpath(full, source_dir).replace(os.sep, "/")
                zf.write(full, arc)
    return lmd_path


def install_libdoc(source_dir, libdoc_root, version):
    """Copy generated LibDoc into <libdoc_root>/<Company>/<Title>/<Version>/{Default,en}/."""
    base = os.path.join(libdoc_root, COMPANY, TITLE, version)
    for culture in ("Default", "en"):
        target = os.path.join(base, culture)
        if os.path.isdir(target):
            shutil.rmtree(target)
        shutil.copytree(source_dir, target)
    return os.path.join(base, "Default")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Generate CODESYS V3.5 LibDoc HTML documentation for PlcUnitLite."
    )
    parser.add_argument(
        "--repo-root",
        default=DEFAULT_REPO_ROOT,
        help="PlcUnitLite repository root (default: parent of scripts/).",
    )
    parser.add_argument(
        "--output-dir",
        default="",
        help="Output directory for generated LibDoc HTML (default: <repo>/build/libdoc).",
    )
    parser.add_argument(
        "--version",
        default="",
        help="Override library version (default: VERSION normalized to 4 parts).",
    )
    parser.add_argument(
        "--install",
        action="store_true",
        help="Install generated LibDoc into CODESYS LibDoc repository.",
    )
    parser.add_argument(
        "--libdoc-root",
        default=DEFAULT_LIBDOC_ROOT,
        help="Override CODESYS LibDoc root directory for --install.",
    )
    parser.add_argument(
        "--lmd",
        default="",
        help="Optional output path to package a doc.lmd ZIP archive.",
    )
    args = parser.parse_args(argv)

    repo_root = os.path.abspath(args.repo_root)
    output_dir = os.path.abspath(args.output_dir) if args.output_dir else os.path.join(repo_root, "build", "libdoc")
    res = generate_libdoc(repo_root, output_dir, version=args.version or None)
    print(
        "Generated LibDoc %s v%s -> %s (%d POUs, %d Methods, %d docs, %d labels)"
        % (TITLE, res["version"], res["output_dir"], res["pou_count"], res["method_count"], res["doc_count"], res["label_count"])
    )

    if args.lmd:
        lmd_path = pack_lmd(output_dir, os.path.abspath(args.lmd))
        print("Packed LMD archive -> %s" % lmd_path)

    if args.install:
        installed = install_libdoc(output_dir, os.path.abspath(args.libdoc_root), res["version"])
        print("Installed LibDoc -> %s" % installed)

    return 0


if __name__ == "__main__":
    sys.exit(main())
