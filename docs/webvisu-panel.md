# WebVisu Panel Guide (`Visu_PlcUnitPanel`)

`PlcUnit.Visu_PlcUnitPanel` is a reusable, parameterized CODESYS Visualization Frame (**`1000×608 px`**) shipped inside `PlcUnitLite.library`.

---

## 1. Frame Interface

```iecst
VAR_IN_OUT
    stSummary : ST_UnitTestSummary;
    xRunReq   : BOOL;
END_VAR
VAR_INPUT
    sTitle    : STRING(40) := 'PLC Unit Tests';
END_VAR
```

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `stSummary` | `ST_UnitTestSummary` | Summary output from `FB_TestRunner.stSummary` or `FB_AsyncTestRunner.stSummary`. |
| `xRunReq` | `BOOL` | Pulsed `TRUE` when the operator clicks **`Run All Unit Tests`**. Your program should reset it to `FALSE` on rising edge. |
| `sTitle` | `STRING(40)` | Panel header text (keep `<= 40` characters to avoid C198 truncation warnings). |

---

## 2. Layout & Adaptive Suite Cards

- **Top Summary Banner** (`0, 0, 1000×108`): Title, `Suites: N`, `Run All Unit Tests` button, overall status text, `Total` / `Pass` / `Fail` / `Run #N`, status lamp, and `First Failure` readout.
- **8 Adaptive Suite/Scenario Cards** (`sy = 114 + (s - 1) * 62`, `h = 56`): Automatically hide unused slots when `s > stSummary.iSuiteCount`.

![Unit Tests Panel](assets/quickstart-unit-tests.png)

---

## 3. Multi-Instance Reuse

Because all state comes through `VAR_IN_OUT`, you can embed `PlcUnit.Visu_PlcUnitPanel` multiple times in the same project:

- **Tab 1 (`Visu_UnitTests`)** → bound to `PRG_UnitTests.stSummary`, `PRG_UnitTests.xRunAll`, `'QuickStart - Sync Unit Tests (2 Suites)'`
- **Tab 2 (`Visu_AsyncE2E`)** → bound to `PRG_AsyncE2ETests.stSummary`, `PRG_AsyncE2ETests.xRunAll`, `'QuickStart - Async E2E (2 Scenarios)'`

![Async E2E Panel](assets/quickstart-async-e2e.png)
