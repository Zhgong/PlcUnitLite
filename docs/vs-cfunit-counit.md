# PlcUnitLite vs. CfUnit / coUnit

Both **CfUnit** (the CODESYS port of TwinCAT's **TcUnit**) and **coUnit** (CfUnit's community continuation) are mature, battle-tested IEC 61131-3 test frameworks. **PlcUnitLite** intentionally solves a slightly different problem.

---

## Side-by-Side Comparison

| Dimension | **PlcUnitLite** | CfUnit / coUnit |
| :--- | :--- | :--- |
| **Core Paradigm** | Composition (`FB_TestAssert` + `FB_TestRunner`) | OOP inheritance (`EXTENDS FB_TestSuite`, `TEST()` / `TEST_FINISHED()`) |
| **Library Dependencies** | Only system **`Standard`** | `CmpLog`, `SysFile`, `SysTime`, `SysTypes2`, etc. |
| **Built-in WebVisu UI** | **Yes** — `Visu_PlcUnitPanel` (`1000×608 px`) Frame | No — IDE message log / file export |
| **Multi-Cycle Async E2E** | Dedicated `FB_AsyncTestStep` + `FB_AsyncTestRunner` | State machines calling `TEST_FINISHED()` |
| **xUnit / JUnit XML Export** | Not built-in (expose `ST_UnitTestSummary` over ADS/OPC-UA/MCP) | Built-in via `SysFile` |
| **Assertion Breadth** | Core set (`BOOL`, `INT`, `DINT`, `LREAL`, `STRING`) | Very broad (arrays, `ANY`, `LWORD`, `DATE_AND_TIME`, etc.) |
| **Compiled Footprint** | ~43 KB (8 POUs) | Significantly larger |

---

## Which One Should I Choose?

- **Choose `PlcUnitLite` if you want:**
  - Zero third-party library dependencies on embedded/constrained PLCs.
  - A ready-to-embed **live WebVisu test dashboard** for operators, commissioning engineers, or browser-based E2E tests.
  - Minimal boilerplate for small-to-medium projects and multi-cycle machine-sequence E2E scenarios.
- **Choose `CfUnit` / `coUnit` if you want:**
  - Native **xUnit/JUnit XML** file generation for classic Jenkins/GitLab CI pipelines.
  - Rich assertion coverage for arrays, `ANY` types, and large corporate test suites.
  - Familiarity with TwinCAT's `TcUnit` API style.
