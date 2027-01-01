#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-dependency repository hygiene and metadata checks for PlcUnitLite.

Checks:
1. VERSION matches SemVer (X.Y.Z), CHANGELOG.md top entry, and README badges.
2. Relative Markdown links in README.md, README.zh-CN.md, and docs/*.md exist.
3. IEC 61131-3 ST sources under src/:
   - Valid UTF-8 encoding
   - 1-to-1 *.decl.st <-> *.impl.st pairing
   - Leading (* ... *) LibDoc comment on *.decl.st and src/01_types/*.st
   - No hardcoded local/UNC absolute paths
"""
import argparse
import glob
import os
import re
import sys

DEFAULT_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
CHANGELOG_HEADER_RE = re.compile(r"^## \[([^\]]+)\]", re.MULTILINE)
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
ABS_PATH_PATTERNS = (
    re.compile(r"\\\\VBOXSVR", re.IGNORECASE),
    re.compile(r"[A-Za-z]:\\Users\\", re.IGNORECASE),
    re.compile(r"(?:^|[\s'\"])/(?:Users|home)/"),
)


def _read_text(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def check_version_and_metadata(repo_root):
    errors = []
    version_path = os.path.join(repo_root, "VERSION")
    if not os.path.isfile(version_path):
        return ["Missing VERSION file"]

    version = _read_text(version_path).strip()
    if not SEMVER_RE.match(version):
        errors.append("Invalid VERSION format: %r (expected X.Y.Z)" % (version,))
        return errors

    changelog_path = os.path.join(repo_root, "CHANGELOG.md")
    if not os.path.isfile(changelog_path):
        errors.append("Missing CHANGELOG.md")
    else:
        changelog = _read_text(changelog_path)
        m = CHANGELOG_HEADER_RE.search(changelog)
        if not m:
            errors.append("CHANGELOG.md has no '## [X.Y.Z]' release heading")
        elif m.group(1).strip() != version:
            errors.append(
                "CHANGELOG.md top version %r does not match VERSION %r"
                % (m.group(1).strip(), version)
            )

    expected_badge = "version-%s-green.svg" % version
    expected_release = "/releases/tag/v%s" % version
    for readme_name in ("README.md", "README.zh-CN.md"):
        readme_path = os.path.join(repo_root, readme_name)
        if not os.path.isfile(readme_path):
            errors.append("Missing %s" % readme_name)
            continue
        text = _read_text(readme_path)
        if expected_badge not in text:
            errors.append(
                "%s missing expected version badge %r" % (readme_name, expected_badge)
            )
        if expected_release not in text:
            errors.append(
                "%s missing expected release link %r" % (readme_name, expected_release)
            )

    return errors


def check_markdown_links(repo_root):
    errors = []
    md_files = []
    for name in ("README.md", "README.zh-CN.md"):
        p = os.path.join(repo_root, name)
        if os.path.isfile(p):
            md_files.append(p)
    md_files.extend(sorted(glob.glob(os.path.join(repo_root, "docs", "*.md"))))

    for md_path in md_files:
        text = _read_text(md_path)
        base = os.path.dirname(os.path.abspath(md_path))
        rel_md = os.path.relpath(md_path, repo_root)
        for raw in MD_LINK_RE.findall(text):
            target = raw.strip().split()[0]
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            path_part = target.split("#", 1)[0]
            if not path_part:
                continue
            resolved = os.path.normpath(os.path.join(base, path_part))
            if not os.path.exists(resolved):
                errors.append("%s: broken relative link %r" % (rel_md, target))

    return errors


def check_st_sources(repo_root):
    errors = []
    src_dir = os.path.join(repo_root, "src")
    if not os.path.isdir(src_dir):
        return ["Missing src/ directory"]

    st_files = []
    for dirpath, _, filenames in os.walk(src_dir):
        for fn in sorted(filenames):
            if fn.lower().endswith(".st"):
                st_files.append(os.path.join(dirpath, fn))

    if not st_files:
        return ["No .st files found under src/"]

    types_dir = os.path.normcase(os.path.abspath(os.path.join(src_dir, "01_types")))

    for path in sorted(st_files):
        rel = os.path.relpath(path, repo_root)
        try:
            with open(path, "rb") as bf:
                raw = bf.read()
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append("%s: invalid UTF-8 (%s)" % (rel, exc))
            continue

        # 1. Pairing check (*.decl.st <-> *.impl.st)
        if path.endswith(".decl.st"):
            impl_path = path[: -len(".decl.st")] + ".impl.st"
            if not os.path.isfile(impl_path):
                errors.append(
                    "%s: missing paired implementation file %s"
                    % (rel, os.path.relpath(impl_path, repo_root))
                )
        elif path.endswith(".impl.st"):
            decl_path = path[: -len(".impl.st")] + ".decl.st"
            if not os.path.isfile(decl_path):
                errors.append(
                    "%s: missing paired declaration file %s"
                    % (rel, os.path.relpath(decl_path, repo_root))
                )

        # 2. Leading LibDoc comment on declarations and 01_types/*.st
        in_types = os.path.normcase(os.path.dirname(os.path.abspath(path))) == types_dir
        if path.endswith(".decl.st") or in_types:
            stripped = text.lstrip("\ufeff \t\r\n")
            if not stripped.startswith("(*"):
                errors.append("%s: missing leading (* ... *) doc comment" % rel)

        # 3. Forbid hardcoded local/UNC absolute paths
        for pat in ABS_PATH_PATTERNS:
            m = pat.search(text)
            if m:
                errors.append(
                    "%s: contains hardcoded absolute path %r" % (rel, m.group(0).strip())
                )
                break

    return errors


def run_all_checks(repo_root=DEFAULT_REPO_ROOT):
    errors = []
    errors.extend(check_version_and_metadata(repo_root))
    errors.extend(check_markdown_links(repo_root))
    errors.extend(check_st_sources(repo_root))
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Run PlcUnitLite metadata, Markdown link, and ST hygiene checks."
    )
    parser.add_argument(
        "--repo-root",
        default=DEFAULT_REPO_ROOT,
        help="Repository root path (defaults to parent of scripts/).",
    )
    args = parser.parse_args(argv)

    errors = run_all_checks(os.path.abspath(args.repo_root))
    if errors:
        print("FAILED: %d issue(s) found:" % len(errors), file=sys.stderr)
        for err in errors:
            print("  - %s" % err, file=sys.stderr)
        return 1

    print("OK: version metadata, Markdown links, and src/ ST hygiene checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
