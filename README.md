# PlcUnitLite

[English](README.md) | [中文文档](README.zh-CN.md)

[![License: Custom (Anthropic Excluded)](https://img.shields.io/badge/License-Custom%20(Anthropic%20Excluded)-orange.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-2.3.2-green.svg)](https://github.com/Zhgong/PlcUnitLite/releases/tag/v2.3.2)
[![CODESYS](https://img.shields.io/badge/CODESYS-V3.5%20SP20%2B%20%7C%20SP22-0052CC.svg)](https://www.codesys.com/)

**Zero-third-party-dependency native IEC 61131-3 ST unit & multi-cycle async E2E test library for CODESYS V3.5**, featuring a built-in parameterized **WebVisu dashboard Frame (`Visu_PlcUnitPanel`, `1000×608 px`)**.

- **Namespace**: `PlcUnit`
- **Dependencies**: Only system `Standard` (no `CmpLog`, no `SysFile`, no external test runners)
- **Footprint**: 9 POUs (~49 KB compiled)
- **License**: [Custom (MIT-based, Anthropic Excluded)](LICENSE)

---

## Screenshots (Live CODESYS Control Win WebVisu)

| Sync Unit Tests (`Visu_UnitTests`) | Multi-Cycle Async E2E (`Visu_AsyncE2E`) |
| :---: | :---: |
| ![Sync Unit Tests](docs/assets/quickstart-unit-tests.png) | ![Async E2E Tests](docs/assets/quickstart-async-e2e.png) |

---

## Why PlcUnitLite?

| Feature | **PlcUnitLite** | CfUnit / coUnit |
| :--- | :--- | :--- |
| **Third-party / Sys deps** | **None** (only `Standard`) | Requires `CmpLog` / `SysFile` / `SysTime` etc. |
| **Built-in WebVisu Dashboard** | **Yes** (`PlcUnit.Visu_PlcUnitPanel` `1000×608 px`, 16-suite pagination, `Only Failed`, timings) | No (IDE log / XML report) |
| **Multi-cycle Async E2E** | **First-class** (`FB_AsyncTestStep` + `FB_AsyncTestRunner`) | Possible via `TEST_FINISHED()` state machines |
| **Test Definition Style** | Composition (`FB_TestAssert` + `FB_TestRunner`) | OOP inheritance (`EXTENDS FB_TestSuite`) |
| **xUnit / JUnit XML Export** | **Yes** (in-PLC TAP/CSV + host CLI via **MCP / OPC UA** for JUnit XML with real timings, **HTML**, JSON, MD, TAP, CSV) | **Built-in** (`SysFile`) |
| **Array / `ANY` Assertions** | Focused core set (`BOOL`, `BYTE`, `WORD`, `INT`/`DINT` eq & range, `UDINT`, `DWORD`, `REAL`, `LREAL` near/range, `TIME`, `STRING` eq/contains, `Skip`) | Extensive (arrays, `ANY`, buffers) |
| **Library Size** | ~49 KB compiled (9 POUs) | Larger multi-module framework |

See the full comparison and selection guide in [docs/vs-cfunit-counit.md](docs/vs-cfunit-counit.md).

---

## Quick Install

### Option A: CODESYS Library Download Server (Recommended)

Add the free GitHub Pages download server **once** in CODESYS IDE:

1. Go to **`Tools` → `Options...` → `Libraries` → `Library Download`**.
2. Add the URL:
   ```text
   https://justdong.net/PlcUnitLite/CODESYSLibs/
   ```
3. In any project referencing `PlcUnitLite`, open **Library Manager** and click **`Download Missing Libraries`**.

### Option B: Manual Release Download

Download from [**GitHub Releases `v2.3.2`**](https://github.com/Zhgong/PlcUnitLite/releases/tag/v2.3.2):

- `PlcUnitLite-v2.3.2.compiled-library` — install via `Tools -> Library Repository -> Install...`
- `PlcUnitLite-v2.3.2.library` — editable source library (for inspection or modification)
- `PlcUnitLite-v2.3.2-libdoc.lmd` — offline CODESYS LibDoc HTML archive (also browsable online at [`docs/`](https://justdong.net/PlcUnitLite/docs/))
- `PlcUnitLite_Example-v2.3.0.project` — runnable WebVisu QuickStart example (available in [`v2.3.0`](https://github.com/Zhgong/PlcUnitLite/releases/tag/v2.3.0); pure WebVisu, no TargetVisu required)

### Option C: Build from Source

```powershell
python scripts\build_library.py --pipe codesys_mcp_pipe
python scripts\generate_libdoc.py --install
```

Full installation instructions (including source build options): [docs/getting-started.md](docs/getting-started.md).

---

## 5-Minute Quick Start

### 1. Synchronous Unit Test (`FB_TestAssert` + `FB_TestRunner`)

```iecst
(* Inside a test suite FB method *)
fbAssert.Reset();
fbAssert.AssertLrealNear(FC_Clamp(142.0, 0.0, 100.0), 100.0, 1E-6, 'High clamp');
fbAssert.AssertTrue(FC_Clamp(50.0, 0.0, 100.0) = 50.0, 'Mid passthrough');
RunMathSuite := fbAssert.GetResult('Math Clamp [FC_Clamp]');

(* Inside PRG_UnitTests *)
IF xRunAll THEN
    xRunAll := FALSE;
    fbRunner.BeginRun();
    stRes := fbSuites.RunMathSuite();
    fbRunner.RecordSuiteResult(stRes);
    fbRunner.FinishRun();
    stSummary := fbRunner.stSummary;
END_IF
```

### 2. Multi-Cycle Async E2E (`FB_AsyncTestStep` + `FB_AsyncTestRunner`)

> **Tip:** `FB_AsyncTestStep.Begin()` starts at **`iStep := 1`** (1-indexed).

```iecst
CASE fbStep.iStep OF
    1:
        xOpenCmd := TRUE;
        fbStep.WaitUntil(fbValve.xOpened, 2000, 20, 'Valve opened');
    2:
        fbStep.AssertHold(fbValve.xOpened AND NOT fbValve.xFault, 200, 20, 'Valve held open');
    3:
        fbStep.AssertNow(fbValve.rPosition_Pct >= 99.9, 'Position >= 99.9%');
        IF fbStep.eState = PlcUnit.E_AsyncTestState.RUNNING THEN
            fbStep.FinishPass();
        END_IF
END_CASE
```

### 3. Embed the Built-in WebVisu Dashboard

Drop a **Frame** element (`1000×608 px`) referencing `PlcUnit.Visu_PlcUnitPanel` and bind its 3 parameters:

| Parameter | Direction | Example Binding |
| :--- | :--- | :--- |
| `stSummary` | `VAR_IN_OUT` | `PRG_UnitTests.stSummary` |
| `xRunReq` | `VAR_IN_OUT` | `PRG_UnitTests.xRunAll` |
| `sTitle` | `VAR_INPUT` | `'QuickStart - Sync Unit Tests (2 Suites)'` |

### 4. Export Test Results (JUnit XML / HTML / JSON / Markdown / TAP v13 / CSV)

In-PLC zero-dep formatter (`Standard` only, no `SysFile`):

```iecst
iLines := fbReport.FormatTap(stSummary);   (* or fbReport.FormatCsv(stSummary) *)
(* Output stored in fbReport.arLines[1..iLines] *)
```

Host / CI CLI exporter (generates JUnit XML with real timings, self-contained HTML dashboard, JSON, Markdown, TAP, CSV via **MCP** or **OPC UA**):

```powershell
# Via CODESYS MCP plugin (zero third-party Python dependencies)
python scripts\export_report.py --pipe codesys_mcp_pipe `
  --var-prefix PRG_UnitTests.stSummary,PRG_AsyncE2ETests.stSummary `
  --format all --output-dir reports --fail-on-error

# Via OPC UA (no IDE plugin required; pip install asyncua)
python scripts\export_report.py --backend opcua `
  --opcua-url opc.tcp://127.0.0.1:4840 --opcua-ns 4 `
  --var-prefix PRG_UnitTests.stSummary `
  --format all --output-dir reports --fail-on-error
```

---

## Documentation

- [Getting Started & Installation](docs/getting-started.md)
- [API Reference](docs/api-reference.md)
- [WebVisu Panel Guide (`Visu_PlcUnitPanel`)](docs/webvisu-panel.md)
- [PlcUnitLite vs. CfUnit / coUnit](docs/vs-cfunit-counit.md)
- [QuickStart Example Project](examples/QuickStart/)
- [Changelog](CHANGELOG.md)

## License

[Custom MIT-based License (Excluding Anthropic, PBC)](LICENSE) © 2026 Zhgong.

This repository is source-available under a custom MIT-based license that explicitly excludes **Anthropic, PBC** (and its affiliates, subsidiaries, successors, and contractors acting on its behalf, including AI/ML model training, fine-tuning, and evaluation) unless separately licensed in writing. Note: GitHub displays this as `Custom / Other`, not standard OSI `MIT`. Previous release `v2.1.0` remains under its original published license.
