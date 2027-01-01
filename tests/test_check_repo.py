# -*- coding: utf-8 -*-
"""Unit tests for scripts/check_repo.py (Python stdlib only)."""
import os
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import check_repo  # noqa: E402


def _write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def _create_minimal_valid_repo(root):
    _write(os.path.join(root, "VERSION"), "2.3.1\n")
    _write(
        os.path.join(root, "CHANGELOG.md"),
        "# Changelog\n\n## [2.3.1] - 2026-12-30\n\n- Initial\n",
    )
    badge = (
        "[![Version](https://img.shields.io/badge/version-2.3.1-green.svg)]"
        "(https://github.com/Zhgong/PlcUnitLite/releases/tag/v2.3.1)\n"
        "[Guide](docs/guide.md)\n"
    )
    _write(os.path.join(root, "README.md"), badge)
    _write(os.path.join(root, "README.zh-CN.md"), badge)
    _write(os.path.join(root, "docs", "guide.md"), "# Guide\n")
    _write(
        os.path.join(root, "src", "01_types", "PlcUnitConfig.st"),
        "(* Config *)\nVAR_GLOBAL CONSTANT\n    MAX_SUITES : INT := 16;\nEND_VAR\n",
    )
    _write(
        os.path.join(root, "src", "02_assert", "FB_Sample.decl.st"),
        "(* Sample FB *)\nFUNCTION_BLOCK FB_Sample\nEND_FUNCTION_BLOCK\n",
    )
    _write(
        os.path.join(root, "src", "02_assert", "FB_Sample.impl.st"),
        "(* no-op *)\n",
    )


class TestCheckRepo(unittest.TestCase):
    def test_real_repo_passes(self):
        errors = check_repo.run_all_checks(REPO_ROOT)
        self.assertEqual(errors, [], msg="Unexpected errors:\n" + "\n".join(errors))

    def test_version_mismatch_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            _create_minimal_valid_repo(tmp)
            _write(
                os.path.join(tmp, "CHANGELOG.md"),
                "# Changelog\n\n## [2.3.0] - 2026-12-29\n",
            )
            _write(
                os.path.join(tmp, "README.md"),
                "version-2.3.0-green.svg /releases/tag/v2.3.0\n",
            )
            errors = check_repo.check_version_and_metadata(tmp)
            joined = "\n".join(errors)
            self.assertIn("CHANGELOG.md", joined)
            self.assertIn("README.md", joined)

    def test_broken_markdown_link_detected(self):
        with tempfile.TemporaryDirectory() as tmp:
            _create_minimal_valid_repo(tmp)
            _write(
                os.path.join(tmp, "README.md"),
                "version-2.3.1-green.svg /releases/tag/v2.3.1\n[missing](docs/nope.md)\n",
            )
            errors = check_repo.check_markdown_links(tmp)
            self.assertTrue(any("docs/nope.md" in e for e in errors), errors)

    def test_st_pair_and_header_and_path_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            _create_minimal_valid_repo(tmp)
            _write(
                os.path.join(tmp, "src", "02_assert", "FB_Foo.decl.st"),
                "FUNCTION_BLOCK FB_Foo\nVAR\n    s : STRING := '\\\\VBOXSVR\\secret';\nEND_VAR\n",
            )
            errors = check_repo.check_st_sources(tmp)
            joined = "\n".join(errors)
            self.assertIn("missing paired implementation", joined)
            self.assertIn("missing leading (* ... *) doc comment", joined)
            self.assertIn("hardcoded absolute path", joined)


if __name__ == "__main__":
    unittest.main()
