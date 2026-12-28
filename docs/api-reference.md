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

---

## 2. Assertions (`02_Assert`)

### `FB_TestAssert`

Outputs: `iTotal : INT`, `iPassed : INT`, `iFailed : INT`, `xAllPassed : BOOL`, `sFirstFail : STRING(100)`.

| Method | Signature | Description |
| :--- | :--- | :--- |
| `Reset` | `Reset()` | Clears counters, resets `xAllPassed := TRUE`, `sFirstFail := 'NONE'`. |
| `AssertTrue` | `AssertTrue(xCond : BOOL; sCaseName : STRING(80)) : BOOL` | Passes if `xCond` is `TRUE`. |
| `AssertFalse` | `AssertFalse(xCond : BOOL; sCaseName : STRING(80)) : BOOL` | Passes if `xCond` is `FALSE`. |
| `AssertIntEq` | `AssertIntEq(iActual : INT; iExpected : INT; sCaseName : STRING(80)) : BOOL` | Passes if `iActual = iExpected`. |
| `AssertDintEq` | `AssertDintEq(diActual : DINT; diExpected : DINT; sCaseName : STRING(80)) : BOOL` | Passes if `diActual = diExpected`. |
| `AssertLrealNear` | `AssertLrealNear(rActual, rExpected, rTol : LREAL; sCaseName : STRING(80)) : BOOL` | Passes if `ABS(rActual - rExpected) <= rTol`. |
| `AssertStringEq` | `AssertStringEq(sActual, sExpected : STRING(80); sCaseName : STRING(80)) : BOOL` | Passes if `sActual = sExpected`. |
| `GetResult` | `GetResult(sName : STRING(32)) : ST_TestSuiteResult` | Snapshots current counters into `ST_TestSuiteResult`. |

---

## 3. Sync & Async Runners (`03_Runner`)

### `FB_TestRunner`

Output: `stSummary : ST_UnitTestSummary`.

| Method | Signature | Description |
| :--- | :--- | :--- |
| `BeginRun` | `BeginRun()` | Resets summary counters before recording suites (preserves `iRunCount`). |
| `RecordSuite` | `RecordSuite(sName : STRING(32); iTotal, iPassed, iFailed : INT; sFirstFail : STRING(100))` | Appends one suite result into the next slot. |
| `FinishRun` | `FinishRun()` | Computes `xDone`, `xAllPassed`, `sStatusText`, `dwBannerColor`, and increments `iRunCount`. |

### `FB_AsyncTestStep`

Outputs: `eState : E_AsyncTestState`, `iStep : INT`, `udiStepElapsed_Ms : UDINT`, `iTotal : INT`, `iPassed : INT`, `iFailed : INT`, `sFirstFail : STRING(100)`.

| Method | Signature | Description |
| :--- | :--- | :--- |
| `Begin` | `Begin()` | Resets counters, sets **`iStep := 1`**, `udiStepElapsed_Ms := 0`, `eState := RUNNING`. |
| `WaitUntil` | `WaitUntil(xCond : BOOL; udiTimeout_Ms, udiDt_Ms : UDINT; sCaseName : STRING(80)) : BOOL` | Advances `iStep` on `xCond = TRUE`; otherwise accumulates `udiDt_Ms` until `TIMEOUT`. |
| `Delay` | `Delay(udiDelay_Ms, udiDt_Ms : UDINT) : BOOL` | Non-blocking wait; advances `iStep` once elapsed `>= udiDelay_Ms`. |
| `AssertNow` | `AssertNow(xCond : BOOL; sCaseName : STRING(80)) : BOOL` | Immediate assertion; sets `eState := FAILED` if `FALSE`. |
| `FinishPass` | `FinishPass()` | Marks `eState := PASSED`. |
| `Abort` | `Abort(sReason : STRING(80))` | Marks `eState := FAILED` and records `sReason` if no prior failure exists. |

### `FB_AsyncTestRunner`

Output: `stSummary : ST_UnitTestSummary`.

| Method | Signature | Description |
| :--- | :--- | :--- |
| `BeginRun` | `BeginRun(iPlannedSuites : INT)` | Initializes summary for `iPlannedSuites` scenario slots. |
| `MarkRunning` | `MarkRunning(iSlot : INT; sName : STRING(32))` | Updates `sStatusText` and highlights slot `iSlot` while executing. |
| `RecordSlot` | `RecordSlot(iSlot : INT; sName : STRING(32); iTotal, iPassed, iFailed : INT; sFirstFail : STRING(100))` | Writes a completed scenario's metrics into slot `iSlot`. |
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
| `FormatCsv` | `FormatCsv(VAR_IN_OUT stSummary : ST_UnitTestSummary) : INT` | Formats summary into **CSV** text lines (`index,suite,total,passed,failed,status`) and returns line count. |

### Host/CI Exporter (`scripts/export_report.py`)

Reads one or more `ST_UnitTestSummary` instances from a live PLC over MCP (or from `--from-json`) and writes standard **JUnit XML** (`.junit.xml`), **JSON** (`.json`), **Markdown** (`.md`), **TAP v13** (`.tap`), and **CSV** (`.csv`). Supports `--fail-on-error` for CI gates.

The [host exporter](../scripts/export_report.py) also supports `--format html` and includes a self-contained
HTML file in `--format all`. It reads optional `iSkipped`, `udiDuration_Ms`,
`arSuiteSkipped` and `arSuiteDuration_Ms` fields when available. Missing
fields default to zero for older summaries, which does not establish that
the PLC measured zero elapsed time.

For OPC UA, the [read adapter](../scripts/opcua_client.py) requires `asyncua` (preferred) or `opcua` in the host Python
environment and select `--backend opcua`. MCP remains the default; passing
`--from-json` selects the dependency-free JSON path. For example:

    python scripts/export_report.py --backend opcua --opcua-url opc.tcp://localhost:4840 --opcua-ns 4 --var-prefix Application.PRG_UnitTests.stSummary --format all

The adapter constructs string node IDs as
`ns=<namespace>;s=<node-prefix><variable-path>`. Set
`--opcua-node-prefix` to match the server's published symbols and namespace.
Use `--opcua-user` and the `OPCUA_PASSWORD` environment variable if required.
The adapter only reads values. Configure the server's endpoint security and
access permissions appropriately before connecting. No physical PLC is
required for the mocked tests.
