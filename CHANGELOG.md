# Changelog

All notable changes to **PlcUnitLite** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
