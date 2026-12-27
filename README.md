# PlcUnitLite

Zero-third-party-dependency native IEC 61131-3 ST unit & multi-cycle async E2E test library for CODESYS V3.5, with a built-in parameterized WebVisu dashboard Frame (`Visu_PlcUnitPanel`).

- Namespace: `PlcUnit`
- Version: `2.1.0.0` (depends only on system `Standard`)
- License: MIT

## Status

This repository is being extracted into a standalone public release:
- `#1` Repository initialization, ST sources & standalone build script
- `#2` Minimal runnable QuickStart example project (coming next)
- `#3` Bilingual README, full documentation, v2.1.0 Release & GitHub Pages `CODESYSLibs` server (coming next)

## Build from Source

Requires CODESYS V3.5 SP22 Patch 2 (or compatible) with the CODESYS MCP plugin running.

```powershell
python scripts\build_library.py --pipe codesys_mcp_pipe
```

Options:
- `--pipe <name>`: Target CODESYS IDE MCP named pipe (defaults to `$CODESYS_MCP_PIPE` or `codesys_mcp_pipe`)
- `--no-install`: Skip installing the compiled library into the local CODESYS Library Repository
- `--output-dir <dir>`: Custom output directory for `PlcUnitLite.library` and `PlcUnitLite.compiled-library`
- `--reopen-project <path>`: Re-open a `.project` file after building/installing
