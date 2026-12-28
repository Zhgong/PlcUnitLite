import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class MetadataTests(unittest.TestCase):
    def test_readme_version_matches_version_file(self):
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        self.assertIn("version-" + version + "-", readme)

    def test_exporter_documentation_links_to_existing_files(self):
        for path in ("scripts/export_report.py", "scripts/opcua_client.py"):
            self.assertTrue((ROOT / path).is_file())
        doc = (ROOT / "docs/api-reference.md").read_text(encoding="utf-8")
        self.assertIn("scripts/export_report.py", doc)
        for link in re.findall(r"\]\((\.\./scripts/[^)]+)\)", doc):
            self.assertTrue((ROOT / "docs" / link).resolve().is_file(), link)
        self.assertIn("../scripts/opcua_client.py", doc)
