# -*- coding: utf-8 -*-
"""Unit tests for scripts/generate_libdoc.py (Python stdlib only)."""
import json
import os
import sys
import tempfile
import unittest
import zipfile

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import generate_libdoc  # noqa: E402


class TestGenerateLibDoc(unittest.TestCase):
    def test_generate_full_libdoc_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = generate_libdoc.generate_libdoc(REPO_ROOT, tmp)
            self.assertEqual(res["pou_count"], 9)
            self.assertEqual(res["method_count"], 37)

            manifest_path = os.path.join(tmp, "manifest.json")
            self.assertTrue(os.path.isfile(manifest_path))
            with open(manifest_path, "r", encoding="utf-8") as f:
                manifest = json.load(f)

            self.assertEqual(manifest["header"]["version"], "0.0.0.6")
            self.assertEqual(manifest["header"]["name"], "manifest.json")
            self.assertEqual(manifest["library"]["company"], "Zhgong")
            self.assertEqual(manifest["library"]["title"], "PlcUnitLite")
            self.assertEqual(manifest["library"]["version"], res["version"])

            std_doc = manifest["inventory"]["std:doc"]
            std_label = manifest["inventory"]["std:label"]

            for key in ("index", "info", "visu_plcunitpanel", "fb_testassert", "fb_testrunner",
                        "fb_asyncteststep", "fb_asynctestrunner", "fb_testreportformatter",
                        "plcunitconfig", "e_asyncteststate", "st_testsuiteresult", "st_unittestsummary",
                        "fb_testassert.assertlrealnear", "fb_testassert.assertbyteeq",
                        "fb_testassert.assertstringcontains", "fb_asyncteststep.waituntil",
                        "fb_asyncteststep.asserthold"):
                self.assertIn(key, std_label, msg="Missing std:label key: %s" % key)

            # Verify every referenced HTML file exists and is non-empty HTML
            for doc_key, entry in std_doc.items():
                rel = entry["location"].replace("/", os.sep)
                full = os.path.join(tmp, rel)
                self.assertTrue(os.path.isfile(full), msg="Missing HTML for %s: %s" % (doc_key, full))
                with open(full, "r", encoding="utf-8") as hf:
                    content = hf.read()
                self.assertIn("<!DOCTYPE html>", content)
                self.assertIn("libdoc.css", content)

            self.assertTrue(os.path.isfile(os.path.join(tmp, "_static", "libdoc.css")))

    def test_parsed_docstrings_and_parameters_rendered(self):
        with tempfile.TemporaryDirectory() as tmp:
            generate_libdoc.generate_libdoc(REPO_ROOT, tmp)

            def _read(rel):
                with open(os.path.join(tmp, rel.replace("/", os.sep)), "r", encoding="utf-8") as f:
                    return f.read()

            meth_html = _read("02_assert/fb_testassert/assertlrealnear.html")
            self.assertIn("rTol", meth_html)
            self.assertIn("sCaseName", meth_html)
            self.assertIn("Maximum allowed absolute difference", meth_html)

            struct_html = _read("01_types/st_testsuiteresult.html")
            self.assertIn("sFirstFail", struct_html)
            self.assertIn("udiDuration_Ms", struct_html)

            enum_html = _read("01_types/e_asyncteststate.html")
            self.assertIn("RUNNING", enum_html)
            self.assertIn("TIMEOUT", enum_html)

            gvl_html = _read("01_types/plcunitconfig.html")
            self.assertIn("MAX_SUITES", gvl_html)
            self.assertIn("MAX_REPORT_LINES", gvl_html)

            visu_html = _read("visu_plcunitpanel.html")
            self.assertIn("stSummary", visu_html)
            self.assertIn("xRunReq", visu_html)
            self.assertIn("sTitle", visu_html)

    def test_lmd_archive_generation(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = os.path.join(tmp, "doc")
            lmd_path = os.path.join(tmp, "doc.lmd")
            generate_libdoc.generate_libdoc(REPO_ROOT, out_dir)
            generate_libdoc.pack_lmd(out_dir, lmd_path)

            self.assertTrue(os.path.isfile(lmd_path))
            with zipfile.ZipFile(lmd_path, "r") as zf:
                names = set(zf.namelist())
            for required in (
                "manifest.json",
                "index.html",
                "info.html",
                "_static/libdoc.css",
                "02_assert/fb_testassert/assertlrealnear.html",
            ):
                self.assertIn(required, names)

    def test_install_into_custom_libdoc_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = os.path.join(tmp, "out")
            libdoc_root = os.path.join(tmp, "LibDocRoot")
            rc = generate_libdoc.main([
                "--repo-root", REPO_ROOT,
                "--output-dir", out_dir,
                "--libdoc-root", libdoc_root,
                "--version", "2.3.1",
                "--install",
            ])
            self.assertEqual(rc, 0)
            for culture in ("Default", "en"):
                installed = os.path.join(libdoc_root, "Zhgong", "PlcUnitLite", "2.3.1.0", culture)
                self.assertTrue(os.path.isfile(os.path.join(installed, "manifest.json")))
                self.assertTrue(os.path.isfile(os.path.join(installed, "index.html")))


if __name__ == "__main__":
    unittest.main()
