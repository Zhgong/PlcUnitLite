# Getting Started & Installation

This guide covers all supported ways to install **PlcUnitLite** (`v2.1.0.0`, namespace `PlcUnit`) into CODESYS V3.5 projects.

---

## 1. Install via CODESYS Library Download Server (Recommended)

`PlcUnitLite` hosts a static HTTPS `CODESYSLibs` directory on GitHub Pages so CODESYS Library Manager's **"Download Missing Libraries"** can fetch it automatically.

1. Open CODESYS V3.5 IDE.
2. Navigate to **`Tools` → `Options...` → `Libraries` → `Library Download`**.
3. Click **`Add...`** and enter:
   ```text
   https://zhgong.github.io/PlcUnitLite/CODESYSLibs/
   ```
4. Click **`OK`**.
5. Open any project that references `PlcUnitLite, 2.1.0.0 (Zhgong)` and open **Library Manager**.
6. Click **`Download Missing Libraries`** — CODESYS downloads and installs `PlcUnitLite.compiled-library` automatically.

> **Note:** CODESYS does not allow a `.project` file to silently register third-party download servers for security reasons. Each developer only needs to add the server URL once in IDE Options.

---

## 2. Manual Installation from GitHub Releases

If your engineering workstation is offline or behind a restricted proxy:

1. Download `PlcUnitLite-v2.1.0.compiled-library` (or `PlcUnitLite-v2.1.0.library`) from [GitHub Releases `v2.1.0`](https://github.com/Zhgong/PlcUnitLite/releases/tag/v2.1.0).
2. In CODESYS IDE, go to **`Tools` → `Library Repository...`**.
3. Click **`Install...`** and select the downloaded file.
4. In your project's **Library Manager**, click **`Add Library...`**, search for `PlcUnitLite`, and add it (`PlcUnitLite, 2.1.0.0 (Zhgong)`).

---

## 3. Run the QuickStart Example Project

1. Download `PlcUnitLite_Example-v2.1.0.project` from [GitHub Releases `v2.1.0`](https://github.com/Zhgong/PlcUnitLite/releases/tag/v2.1.0).
2. Open it in CODESYS V3.5 SP22 Patch 2 (or newer — if prompted, run **`Project` → `Project Environment` → `Set all to newest`**).
3. Double-click **`Device` → `Communication Settings` → `Scan Network`** and select your local **CODESYS Control Win V3 x64**.
4. **Login (Download)** and **Start** the PLC.
5. Open `http://127.0.0.1:8080/webvisu.htm` in any browser:
   - Tab 1 (`Visu_UnitTests`): shows **`ALL 8 / 8 PASSED`** (2 synchronous suites).
   - Tab 2 (`Visu_AsyncE2E`): shows **`ALL 5 / 5 PASSED`** (2 multi-cycle async E2E scenarios).

> The example uses **pure WebVisu** (no `TargetVisu` object required).

---

## 4. Build from ST Source (Optional)

If you use the [CODESYS MCP plugin](https://github.com/Zhgong/codesys-mcp-plugin):

```powershell
# Build, validate (check_all_pool_objects), export .compiled-library, and install locally
python scripts\build_library.py --pipe codesys_mcp_pipe

# Build without installing into the local Library Repository
python scripts\build_library.py --pipe codesys_mcp_pipe --no-install

# Output binaries to a custom folder
python scripts\build_library.py --pipe codesys_mcp_pipe --output-dir dist
```
