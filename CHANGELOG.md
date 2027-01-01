# Changelog

All notable changes to **PlcUnitLite** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.3.2] - 2027-01-01

### Added
- **Zero-dependency CODESYS `LibDoc` HTML generator (`#12`)**:
  - Added `scripts/generate_libdoc.py` (Python stdlib only) parsing all **9 POUs**, **31 Methods**, **4 folders**, and `Visu_PlcUnitPanel` Frame parameters into CODESYS-compatible `manifest.json` (schema `0.0.0.6`), `index.html`, `info.html`, per-element HTML pages, and self-contained `_static/libdoc.css`.
  - Supports `--install` (installs both `Default/` and `en/` culture folders matching CODESYS Library Manager conventions) and `--lmd` (packages an offline `doc.lmd` ZIP archive).
  - Verified live rendering of `Overview` and POU/Method documentation pages in CODESYS V3.5 SP22 Patch 2 Library Manager (`DocFormat = reStructuredText` required).
  - Published browsable online API documentation to `https://justdong.net/PlcUnitLite/docs/`.
  - Added offline unit tests in `tests/test_generate_libdoc.py`.
- **Repository hygiene checker & CI hardening (`#17`)**:
  - Added `scripts/check_repo.py` verifying `VERSION` / `CHANGELOG.md` / README badge consistency, relative Markdown links, `src/` UTF-8 encoding, `*.decl.st` / `*.impl.st` pairing, leading `(* ... *)` LibDoc comments, and forbidding hardcoded absolute paths.
  - Added unit tests in `tests/test_check_repo.py` and wired `python scripts/check_repo.py` into `.github/workflows/ci.yml`.

## [2.3.1] - 2026-12-30

### Added
- **Full CODESYS Library Manager reStructuredText documentation (`#11`)**:
  - Set `Project Information -> Properties`: `DocFormat = reStructuredText`, `Placeholder = PlcUnitLite`, and `IsEndUserLibrary = TRUE` automatically via `scripts/build_library.py` (powered by `set_project_info` / `create_library_project` `properties` support).
  - Upgraded the library `Overview` `Description` to structured reStructuredText (key features, sync unit & multi-cycle async E2E Quick Start snippets, `Visu_PlcUnitPanel` Frame binding reference, online download server URL, and repository link).
  - Added CODESYS LibDoc reStructuredText comments to all **9 POUs** (`PlcUnitConfig`, `E_AsyncTestState`, `ST_TestSuiteResult`, `ST_UnitTestSummary`, `FB_TestAssert`, `FB_TestRunner`, `FB_AsyncTestStep`, `FB_AsyncTestRunner`, `FB_TestReportFormatter`), all **31 Methods**, their `VAR_INPUT` / `VAR_OUTPUT` / `VAR_IN_OUT` / struct fields / enum values, and `Visu_PlcUnitPanel` Frame parameters.

## [2.3.0] - 2026-12-29

### Added
- **Expanded assertions & skip support (`FB_TestAssert`)**:
  - `AssertRealNear(rActual, rExpected, rTol, sCaseName)`
  - `AssertLrealInRange(rActual, rMin, rMax, sCaseName)`
  - `AssertDwordEq(dwActual, dwExpected, sCaseName)`
  - `AssertUdintEq(udiActual, udiExpected, sCaseName)`
  - `AssertTimeNear(tActual, tExpected, tTol, sCaseName)` (unsigned-safe diff)
  - `Skip(sCaseName)` (increments `iSkipped` without marking suite failed or counting against `iTotal`)
- **Per-suite & total execution timing + skip counts**:
  - Appended `iSkipped` and `udiDuration_Ms` to `ST_TestSuiteResult` and `ST_UnitTestSummary`, plus `arSuiteSkipped[1..16]` and `arSuiteDuration_Ms[1..16]`.
  - Added `FB_TestRunner.RecordSuiteResult(stResult)` and optional defaulted `udiDuration_Ms`/`iSkipped` parameters on `RecordSuite`.
  - `FB_AsyncTestRunner` automatically measures per-scenario duration between `MarkRunning` and `RecordSlot`.
  - Updated `FB_TestReportFormatter.FormatTap()` and `FormatCsv()` to include `skipped` and `duration_ms`.
- **Upgraded `Visu_PlcUnitPanel` (`1000×608 px`)**:
  - Kept the public Frame interface 100% unchanged (`stSummary`, `xRunReq`, `sTitle`).
  - Added total `Time: %d ms` readout and per-suite `%d ms` badges.
  - Added **`Only Failed`** filter button + synced indicator lamp.
  - Added `<` / `P%d/2` / `>` pagination over 8 dynamic-index suite cards (supports all 16 suites; auto-hides pagination controls when `iSuiteCount <= 8`).
- **OPC UA backend, real JUnit timings, HTML report, tests & CI (`scripts/export_report.py`)**:
  - Added `--backend {mcp,opcua,json}` with lazy `asyncua` import (preferred) and legacy `opcua` fallback; `mcp` / `json` remain 100% Python stdlib zero-dependency.
  - Graceful fallback to `0` when reading `v2.2.0` PLCs or legacy JSON fixtures missing skipped/duration fields.
  - JUnit XML now emits real `time="%.3f"` and `skipped="%d"` attributes (`<skipped/>` for all-skipped suites, `<system-out>` for partial skips).
  - Added self-contained single-file HTML5 dashboard (`--format html`, included in `--format all`) with KPI cards, **Only Failed** toggle, and search filter.
  - Added `tests/test_export_report.py` (`unittest` + optional real in-process `asyncua` loopback test) and `.github/workflows/ci.yml` (Python `3.11` & `3.13` matrix).

## [2.2.0] - 2026-12-27

### Added
- Zero-dependency in-PLC report formatter `FB_TestReportFormatter` (`src/04_export/`):
  - `Clear()`, `FormatTap(stSummary)`, `FormatCsv(stSummary)`
  - Added `PlcUnitConfig.MAX_REPORT_LINES : INT := 32`
  - Uses only system `Standard` (no `SysFile`)
- Host/CI CLI exporter `scripts/export_report.py`:
  - Reads `ST_UnitTestSummary` over MCP (or `--from-json`) and writes **JUnit XML**, **JSON**, **Markdown**, **TAP v13**, and **CSV**
  - Supports `--fail-on-error` for CI gates
- Updated `examples/QuickStart` (`PRG_UnitTests`) to demonstrate `FB_TestReportFormatter.FormatTap()`.

### Changed
- Switched `LICENSE` to a custom MIT-based source-available license explicitly excluding **Anthropic, PBC** (and its affiliates, subsidiaries, successors, and contractors acting on its behalf, including AI/ML model training, fine-tuning, and evaluation). Release `v2.1.0` remains under its original published license.

## [2.1.0] - 2026-12-26

### Added
- Multi-cycle async E2E test engine alongside synchronous unit testing:
  - `E_AsyncTestState` (`IDLE`, `RUNNING`, `PASSED`, `FAILED`, `TIMEOUT`)
  - `FB_AsyncTestStep` (`Begin`, `WaitUntil`, `Delay`, `AssertNow`, `FinishPass`, `Abort`)
  - `FB_AsyncTestRunner` (`BeginRun`, `MarkRunning`, `RecordSlot`, `FinishRun`)
- Reuses `ST_UnitTestSummary` and `Visu_PlcUnitPanel` with zero breaking changes.

## [2.0.0] - 2026-12-26

### Added
- Parameterized reusable native WebVisu Frame `Visu_PlcUnitPanel` (`1000x608 px`):
  - `VAR_IN_OUT`: `stSummary : ST_UnitTestSummary`, `xRunReq : BOOL`
  - `VAR_INPUT`: `sTitle : STRING(40) := 'PLC Unit Tests'`
  - 8 adaptive suite cards driven by `stSummary.iSuiteCount`.

## [1.0.0] - 2026-12-25

### Added
- Initial zero-third-party-dependency native IEC 61131-3 ST unit test library (only system `Standard`):
  - `PlcUnitConfig` GVL constants
  - `ST_TestSuiteResult` and `ST_UnitTestSummary` DUTs
  - `FB_TestAssert` (`Reset`, `AssertTrue`, `AssertFalse`, `AssertIntEq`, `AssertDintEq`, `AssertLrealNear`, `AssertStringEq`, `GetResult`)
  - `FB_TestRunner` (`BeginRun`, `RecordSuite`, `FinishRun`)
