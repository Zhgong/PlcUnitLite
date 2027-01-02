# API Reference (`PlcUnit`)

All symbols live under the default namespace **`PlcUnit`**.

---

## 1. Constants & Types (`01_Types`)

### `PlcUnitConfig` (GVL Constant, `qualified_only`)

| Constant | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `MAX_SUITES` | `INT` | `16` | Maximum suite/scenario slots stored in `ST_UnitTestSummary` arrays. |
| `MAX_REPORT_LINES` | `INT` | `32` | Maximum formatted text lines stored in `FB_TestReportFormatter.arLines`. |

### `E_AsyncTestState` (Enum, `qualified_only`)

| Value | Integer | Description |
| :--- | :--- | :--- |
| `IDLE` | `0` | Not started yet. |
| `RUNNING` | `1` | Actively executing across PLC scan cycles. |
| `PASSED` | `2` | Completed all steps without failure. |
| `FAILED` | `3` | Aborted by `AssertNow()` or `Abort()`. |
| `TIMEOUT` | `4` | Aborted because `WaitUntil()` exceeded `udiTimeout_Ms`. |

### `ST_TestSuiteResult` (STRUCT)

Returned by `FB_TestAssert.GetResult(sName)`.

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `sName` | `STRING(32)` | `''` | Display name of the suite. |
| `iTotal` | `INT` | `0` | Total assertions executed. |
| `iPassed` | `INT` | `0` | Assertions passed. |
| `iFailed` | `INT` | `0` | Assertions failed. |
| `xAllPassed` | `BOOL` | `FALSE` | `TRUE` when `iFailed = 0` and `iTotal > 0`. |
| `sFirstFail` | `STRING(100)` | `'NONE'` | Case name of the first failure. |
| `dwColor` | `DWORD` | `16#FFDBEAFE` | Status bar ARGB color (green/red/blue). |
| `iSkipped` | `INT` | `0` | Number of assertions skipped via `Skip()`. |
| `udiDuration_Ms` | `UDINT` | `0` | Suite execution duration in milliseconds. |

### `ST_UnitTestSummary` (STRUCT)

Shared summary structure written by both `FB_TestRunner` and `FB_AsyncTestRunner`, and bound directly to `Visu_PlcUnitPanel`.

| Field | Type | Description |
| :--- | :--- | :--- |
| `xDone` | `BOOL` | `TRUE` once `FinishRun()` completes. |
| `xAllPassed` | `BOOL` | `TRUE` when `iFailed = 0` and `iTotal > 0`. |
| `iRunCount` | `INT` | Incremented every time `FinishRun()` executes. |
| `iTotal` / `iPassed` / `iFailed` | `INT` | Aggregate assertion counts across all suites/slots. |
| `iSuiteCount` | `INT` | Number of suites/slots (drives adaptive card hiding on `Visu_PlcUnitPanel`). |
| `sStatusText` | `STRING(40)` | e.g. `'NOT RUN'`, `'ALL 8 / 8 PASSED'`, `'FAILED: 1 / 8'`. |
| `sFirstFail` | `STRING(100)` | First failing assertion or timeout description (`'NONE'` if all passed). |
| `dwBannerColor` | `DWORD` | ARGB banner background color. |
| `arSuiteName` | `ARRAY[1..MAX_SUITES] OF STRING(32)` | Per-slot display names. |
| `arSuiteTotal` / `arSuitePassed` / `arSuiteFailed` | `ARRAY[1..MAX_SUITES] OF INT` | Per-slot counts. |
| `arSuitePass` | `ARRAY[1..MAX_SUITES] OF BOOL` | Per-slot pass flag (drives indicator lamp). |
| `arSuiteColor` | `ARRAY[1..MAX_SUITES] OF DWORD` | Per-slot left accent bar ARGB color. |
| `iSkipped` | `INT` | Total skipped assertions across all suites/slots. |
| `udiDuration_Ms` | `UDINT` | Total run duration in milliseconds. |
| `arSuiteSkipped` | `ARRAY[1..MAX_SUITES] OF INT` | Per-slot skipped assertion count. |
| `arSuiteDuration_Ms` | `ARRAY[1..MAX_SUITES] OF UDINT` | Per-slot execution duration in milliseconds. |

---

## 2. Assertions (`02_Assert`)

### `FB_TestAssert`

Outputs: `iTotal : INT`, `iPassed : INT`, `iFailed : INT`, `iSkipped : INT`, `udiDuration_Ms : UDINT`, `xAllPassed : BOOL`, `sFirstFail : STRING(100)`.

Typed equality, tolerance, range, and string assertions automatically append expected/actual diagnostics to `sFirstFail` on first failure (`[exp=..., act=...]`, `[min=..., max=..., act=...]`, or `[sub=..., act=...]`).

| Method | Signature | Description |
| :--- | :--- | :--- |
| `Reset` | `Reset()` | Clears counters (including `iSkipped`), captures `tStart := TIME()`, resets `xAllPassed := TRUE`, `sFirstFail := 'NONE'`. |
| `AssertTrue` | `AssertTrue(xCond : BOOL; sCaseName : STRING(100)) : BOOL` | Passes if `xCond` is `TRUE`. |
| `AssertFalse` | `AssertFalse(xCond : BOOL; sCaseName : STRING(80)) : BOOL` | Passes if `xCond` is `FALSE`. |
| `AssertByteEq` | `AssertByteEq(bExpected, bActual : BYTE; sCaseName : STRING(80)) : BOOL` | Passes if `bExpected = bActual`. |
| `AssertWordEq` | `AssertWordEq(wExpected, wActual : WORD; sCaseName : STRING(80)) : BOOL` | Passes if `wExpected = wActual`. |
| `AssertIntEq` | `AssertIntEq(iExpected, iActual : INT; sCaseName : STRING(80)) : BOOL` | Passes if `iExpected = iActual`. |
| `AssertIntInRange` | `AssertIntInRange(iActual, iMin, iMax : INT; sCaseName : STRING(80)) : BOOL` | Passes if `iMin <= iActual <= iMax`. |
| `AssertDintEq` | `AssertDintEq(diExpected, diActual : DINT; sCaseName : STRING(80)) : BOOL` | Passes if `diExpected = diActual`. |
| `AssertDintInRange` | `AssertDintInRange(diActual, diMin, diMax : DINT; sCaseName : STRING(80)) : BOOL` | Passes if `diMin <= diActual <= diMax`. |
| `AssertUdintEq` | `AssertUdintEq(udiExpected, udiActual : UDINT; sCaseName : STRING(80)) : BOOL` | Passes if `udiExpected = udiActual`. |
| `AssertDwordEq` | `AssertDwordEq(dwExpected, dwActual : DWORD; sCaseName : STRING(80)) : BOOL` | Passes if `dwExpected = dwActual`. |
| `AssertRealNear` | `AssertRealNear(rExpected, rActual, rTol : REAL; sCaseName : STRING(80)) : BOOL` | Passes if `ABS(rActual - rExpected) <= rTol`. |
| `AssertLrealNear` | `AssertLrealNear(rExpected, rActual, rTol : LREAL; sCaseName : STRING(80)) : BOOL` | Passes if `ABS(rActual - rExpected) <= rTol`. |
| `AssertLrealInRange` | `AssertLrealInRange(rActual, rMin, rMax : LREAL; sCaseName : STRING(80)) : BOOL` | Passes if `rMin <= rActual <= rMax`. |
| `AssertTimeNear` | `AssertTimeNear(tExpected, tActual, tTol : TIME; sCaseName : STRING(80)) : BOOL` | Unsigned-safe check: passes if `|tActual - tExpected| <= tTol`. |
| `AssertStringEq` | `AssertStringEq(sExpected, sActual : STRING(100); sCaseName : STRING(80)) : BOOL` | Passes if `sExpected = sActual`. |
| `AssertStringContains` | `AssertStringContains(sActual : STRING(100); sSubstring, sCaseName : STRING(80)) : BOOL` | Passes if `sSubstring` is empty or found in `sActual` via `Standard.FIND`. |
| `Skip` | `Skip(sCaseName : STRING(80))` | Increments `iSkipped` without incrementing `iTotal` or clearing `xAllPassed`. |
| `GetResult` | `GetResult(sName : STRING(32)) : ST_TestSuiteResult` | Snapshots counters, `iSkipped`, and elapsed `udiDuration_Ms` into `ST_TestSuiteResult`. |

---

## 3. Sync & Async Runners (`03_Runner`)

### `FB_TestRunner`

Output: `stSummary : ST_UnitTestSummary`.

| Method | Signature | Description |
| :--- | :--- | :--- |
| `BeginRun` | `BeginRun()` | Resets summary counters before recording suites (preserves `iRunCount`). |
| `RecordSuite` | `RecordSuite(sName : STRING(32); iTotal, iPassed, iFailed : INT; sFirstFail : STRING(100); udiDuration_Ms : UDINT := 0; iSkipped : INT := 0)` | Appends one suite result into the next slot. |
| `RecordSuiteResult` | `RecordSuiteResult(stResult : ST_TestSuiteResult)` | Convenience overload accepting `ST_TestSuiteResult` directly (copies `iSkipped` and `udiDuration_Ms`). |
| `FinishRun` | `FinishRun()` | Computes `xDone`, `xAllPassed`, `sStatusText`, `dwBannerColor`, and increments `iRunCount`. |

### `FB_AsyncTestStep`

Outputs: `eState : E_AsyncTestState`, `iStep : INT`, `udiStepElapsed_Ms : UDINT`, `iTotal : INT`, `iPassed : INT`, `iFailed : INT`, `sFirstFail : STRING(100)`.

| Method | Signature | Description |
| :--- | :--- | :--- |
| `Begin` | `Begin()` | Resets counters, sets **`iStep := 1`**, `udiStepElapsed_Ms := 0`, `eState := RUNNING`. |
| `WaitUntil` | `WaitUntil(xCond : BOOL; udiTimeout_Ms, udiDt_Ms : UDINT; sCaseName : STRING(80)) : BOOL` | Advances `iStep` on `xCond = TRUE`; otherwise accumulates `udiDt_Ms` until `TIMEOUT`. |
| `Delay` | `Delay(udiDelay_Ms, udiDt_Ms : UDINT) : BOOL` | Non-blocking wait; advances `iStep` once elapsed `>= udiDelay_Ms`. |
| `AssertNow` | `AssertNow(xCond : BOOL; sCaseName : STRING(80)) : BOOL` | Immediate assertion; sets `eState := FAILED` if `FALSE`. |
| `AssertHold` | `AssertHold(xCond : BOOL; udiDuration_Ms, udiCycle_Ms : UDINT; sLabel : STRING(80)) : BOOL` | Fails immediately (`FAILED`) if `xCond` drops `FALSE` on any scan; advances `iStep` once `xCond` stays continuously `TRUE` for `udiDuration_Ms`. |
| `FinishPass` | `FinishPass()` | Marks `eState := PASSED`. |
| `Abort` | `Abort(sReason : STRING(80))` | Marks `eState := FAILED` and records `sReason` if no prior failure exists. |

### `FB_AsyncTestRunner`

Output: `stSummary : ST_UnitTestSummary`.

| Method | Signature | Description |
| :--- | :--- | :--- |
| `BeginRun` | `BeginRun(iPlannedSuites : INT)` | Initializes summary for `iPlannedSuites` scenario slots. |
| `MarkRunning` | `MarkRunning(iSlot : INT; sName : STRING(32))` | Updates `sStatusText` and highlights slot `iSlot` while executing. |
| `RecordSlot` | `RecordSlot(iSlot : INT; sName : STRING(32); iTotal, iPassed, iFailed : INT; sFirstFail : STRING(100); udiDuration_Ms : UDINT := 0; iSkipped : INT := 0)` | Writes a completed scenario's metrics into slot `iSlot` (auto-computes duration from `MarkRunning` when `udiDuration_Ms = 0`). |
| `FinishRun` | `FinishRun()` | Finalizes banner color, status text, `xDone`, `xAllPassed`, and increments `iRunCount`. |

---

## 4. Test Report Export (`04_Export`)

### `FB_TestReportFormatter`

Zero-dependency in-PLC formatter (`Standard` only, no `SysFile`).

Outputs: `arLines : ARRAY[1..PlcUnitConfig.MAX_REPORT_LINES] OF STRING(255)`, `iLineCount : INT`, `sFormat : STRING(16)`.

| Method | Signature | Description |
| :--- | :--- | :--- |
| `Clear` | `Clear()` | Resets `iLineCount := 0`, `sFormat := 'NONE'`, and clears `arLines`. |
| `FormatTap` | `FormatTap(VAR_IN_OUT stSummary : ST_UnitTestSummary) : INT` | Formats summary into **TAP v13** text lines and returns line count. |
| `FormatCsv` | `FormatCsv(VAR_IN_OUT stSummary : ST_UnitTestSummary) : INT` | Formats summary into **CSV** text lines (`index,suite,total,passed,failed,skipped,duration_ms,status`) and returns line count. |

### Host/CI Exporter (`scripts/export_report.py`)

Reads one or more `ST_UnitTestSummary` instances from a live PLC over **MCP** (`--backend mcp`, default, zero third-party deps) or **OPC UA** (`--backend opcua`, lazy `asyncua` with legacy `opcua` fallback), or from `--from-json` (`--backend json`). Writes standard **JUnit XML** (`.junit.xml` with real `time` & `skipped`), **HTML** (`.html`, self-contained interactive dashboard), **JSON** (`.json`), **Markdown** (`.md`), **TAP v13** (`.tap`), and **CSV** (`.csv`). Supports `--fail-on-error` for CI gates and falls back gracefully to `0` for `v2.2.0` PLCs.
