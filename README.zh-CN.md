# PlcUnitLite

[English](README.md) | [中文文档](README.zh-CN.md)

[![License: Custom (Anthropic Excluded)](https://img.shields.io/badge/License-Custom%20(Anthropic%20Excluded)-orange.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-2.3.2-green.svg)](https://github.com/Zhgong/PlcUnitLite/releases/tag/v2.3.2)
[![CODESYS](https://img.shields.io/badge/CODESYS-V3.5%20SP20%2B%20%7C%20SP22-0052CC.svg)](https://www.codesys.com/)

面向 CODESYS V3.5 的**零第三方依赖**原生 IEC 61131-3 ST 单元测试与多周期异步 E2E 测试库，内置参数化 **WebVisu 可视化面板（`Visu_PlcUnitPanel`, `1000×608 px`）**。

- **命名空间**：`PlcUnit`
- **外部依赖**：仅依赖系统库 `Standard`（无需 `CmpLog`、`SysFile` 或任何第三方运行器）
- **体积**：9 个 POU（编译后约 49 KB）
- **协议**：[自定义协议（MIT-based，排除 Anthropic）](LICENSE)

---

## 实机运行效果图（CODESYS Control Win WebVisu）

| 同步单元测试（`Visu_UnitTests`） | 多周期异步 E2E（`Visu_AsyncE2E`） |
| :---: | :---: |
| ![Sync Unit Tests](docs/assets/quickstart-unit-tests.png) | ![Async E2E Tests](docs/assets/quickstart-async-e2e.png) |

---

## 为什么选择 PlcUnitLite？

| 维度 | **PlcUnitLite** | CfUnit / coUnit |
| :--- | :--- | :--- |
| **第三方/系统库依赖** | **零依赖**（仅 `Standard`） | 依赖 `CmpLog` / `SysFile` / `SysTime` 等 |
| **内置 WebVisu 仪表盘** | **支持**（`PlcUnit.Visu_PlcUnitPanel` `1000×608 px`，16 组翻页、`Only Failed`、耗时） | 无（依赖 IDE 日志 / XML） |
| **多周期异步 E2E** | **原生支持**（`FB_AsyncTestStep` + `FB_AsyncTestRunner`） | 需基于 `TEST_FINISHED()` 自行编排 |
| **编写风格** | 组合式（`FB_TestAssert` + `FB_TestRunner`） | 面向对象继承（`EXTENDS FB_TestSuite`） |
| **xUnit / JUnit XML 导出** | **支持**（PLC 内零依赖 TAP/CSV + 宿主机 CLI 支持 **MCP / OPC UA** 导出带真实耗时的 JUnit XML、**HTML**、JSON、MD、TAP、CSV） | **内置**（`SysFile`） |
| **断言类型覆盖** | 精简核心集（`BOOL`/`BYTE`/`WORD`/`INT`/`DINT` 相等与范围/`UDINT`/`DWORD`/`REAL`/`LREAL` 近似与范围/`TIME`/`STRING` 相等与包含/`Skip`） | 极广（数组、`ANY`、内存块等） |
| **库体积** | 编译后约 49 KB（9 个 POU） | 较大的多模块框架 |

完整对比与选型建议见 [docs/vs-cfunit-counit.md](docs/vs-cfunit-counit.md)。

---

## 快速安装

### 方式一：CODESYS 在线下载源（推荐）

在 CODESYS IDE 中**一次性**添加 GitHub Pages 静态下载源：

1. 打开 **`Tools` → `Options...` → `Libraries` → `Library Download`**。
2. 添加以下地址：
   ```text
   https://justdong.net/PlcUnitLite/CODESYSLibs/
   ```
3. 在任何引用了 `PlcUnitLite` 的工程中，打开 **Library Manager** 点击 **`Download Missing Libraries`** 即可自动拉取。

### 方式二：从 GitHub Release 手动下载

前往 [**GitHub Releases `v2.3.2`**](https://github.com/Zhgong/PlcUnitLite/releases/tag/v2.3.2) 下载：

- `PlcUnitLite-v2.3.2.compiled-library` — 通过 `Tools -> Library Repository -> Install...` 安装
- `PlcUnitLite-v2.3.2.library` — 可编辑源码库
- `PlcUnitLite-v2.3.2-libdoc.lmd` — 离线 CODESYS LibDoc HTML 文档归档（也可在线浏览 [`docs/`](https://justdong.net/PlcUnitLite/docs/)）
- `PlcUnitLite_Example-v2.3.0.project` — 可直接运行的 QuickStart 示例工程（见 [`v2.3.0`](https://github.com/Zhgong/PlcUnitLite/releases/tag/v2.3.0)；纯 WebVisu，无 TargetVisu）

### 方式三：从源码构建

```powershell
python scripts\build_library.py --pipe codesys_mcp_pipe
python scripts\generate_libdoc.py --install
```

详细安装步骤见 [docs/getting-started.md](docs/getting-started.md)。

---

## 5 分钟快速上手

### 1. 同步单元测试（`FB_TestAssert` + `FB_TestRunner`）

```iecst
(* 在测试套件 FB 方法中 *)
fbAssert.Reset();
fbAssert.AssertLrealNear(FC_Clamp(142.0, 0.0, 100.0), 100.0, 1E-6, 'High clamp');
fbAssert.AssertTrue(FC_Clamp(50.0, 0.0, 100.0) = 50.0, 'Mid passthrough');
RunMathSuite := fbAssert.GetResult('Math Clamp [FC_Clamp]');

(* 在 PRG_UnitTests 中 *)
IF xRunAll THEN
    xRunAll := FALSE;
    fbRunner.BeginRun();
    stRes := fbSuites.RunMathSuite();
    fbRunner.RecordSuiteResult(stRes);
    fbRunner.FinishRun();
    stSummary := fbRunner.stSummary;
END_IF
```

### 2. 多周期异步 E2E 测试（`FB_AsyncTestStep` + `FB_AsyncTestRunner`）

> **注意：** `FB_AsyncTestStep.Begin()` 默认从 **`iStep := 1`** 开始（1-based 编号）。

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

### 3. 嵌入内置 WebVisu 仪表盘

在画面中添加一个 **Frame** 控件（`1000×608 px`），引用 `PlcUnit.Visu_PlcUnitPanel` 并绑定以下 3 个参数：

| 参数 | 方向 | 绑定示例 |
| :--- | :--- | :--- |
| `stSummary` | `VAR_IN_OUT` | `PRG_UnitTests.stSummary` |
| `xRunReq` | `VAR_IN_OUT` | `PRG_UnitTests.xRunAll` |
| `sTitle` | `VAR_INPUT` | `'QuickStart - Sync Unit Tests (2 Suites)'` |

### 4. 导出测试结果（JUnit XML / HTML / JSON / Markdown / TAP v13 / CSV）

PLC 内零依赖格式化（仅依赖 `Standard`，无 `SysFile`）：

```iecst
iLines := fbReport.FormatTap(stSummary);   (* 或 fbReport.FormatCsv(stSummary) *)
(* 文本行存储在 fbReport.arLines[1..iLines] *)
```

宿主机 / CI CLI 导出脚本（支持 **MCP** 或 **OPC UA** 读取在线 PLC，导出带真实耗时的 JUnit XML、单文件 HTML 报告、JSON、Markdown、TAP、CSV）：

```powershell
# 通过 CODESYS MCP 插件（零第三方 Python 依赖）
python scripts\export_report.py --pipe codesys_mcp_pipe `
  --var-prefix PRG_UnitTests.stSummary,PRG_AsyncE2ETests.stSummary `
  --format all --output-dir reports --fail-on-error

# 通过 OPC UA（无需 IDE 插件；pip install asyncua）
python scripts\export_report.py --backend opcua `
  --opcua-url opc.tcp://127.0.0.1:4840 --opcua-ns 4 `
  --var-prefix PRG_UnitTests.stSummary `
  --format all --output-dir reports --fail-on-error
```

---

## 文档导航

- [快速入门与安装指南](docs/getting-started.md)
- [API 参考手册](docs/api-reference.md)
- [WebVisu 面板指南（`Visu_PlcUnitPanel`）](docs/webvisu-panel.md)
- [与 CfUnit / coUnit 对比与选型](docs/vs-cfunit-counit.md)
- [QuickStart 示例工程](examples/QuickStart/)
- [更新日志](CHANGELOG.md)

## 许可协议

[自定义 MIT-based 协议（排除 Anthropic, PBC）](LICENSE) © 2026 Zhgong。

本仓库采用基于 MIT 修改的自定义源码可用协议，明确排除 **Anthropic, PBC**（及其关联公司、子公司、继承实体和代表其行事的承包商），未经书面单独授权不得使用、分发或用于 AI/ML 模型训练、微调与评估。GitHub 页面会将其显示为 `Custom / Other`（非标准 OSI `MIT`）。历史版本 `v2.1.0` 仍适用其发布时的原协议。
