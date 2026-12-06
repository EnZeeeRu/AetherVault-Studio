# AGENTS.md — Coding Agent & Local LLM Operating Contract (ArVOS `v10.0.0 — Ether`)

This file tells AI coding agents (Claude Code, Gemini CLI, Codex, Cursor, or ArVOS's own Workbench agent) how to navigate, modify, and verify this repository safely.

---

## 1. Repository Identity & Golden Invariants

- **Product:** AetherVault Studio (`AVS`) | **Backend OS:** `ArVOS` | **Frontend Shell:** `Windshield (WMW)`
- **Fork Identity:** Edit **`avs/project_meta.py`** ONLY to change `GITHUB_REPO`, `SUPPORT_EMAIL`, `UI_SHELL`, `BUG_REPORT_RELAY_URL`, or `OTA_SIGNING_PUBKEY_B64`. Never hardcode maintainer emails or repo slugs across other files.
- **Zero-Dependency Core:** New modules in `avs/` must use **100% Python Standard Library** (optional third-party packages like `fastapi`, `cryptography`, `llama_cpp` must degrade gracefully or be guarded by `try/except ImportError`).
- **Zero `shell=True`:** Always pass argument lists to `subprocess.run` / `subprocess.Popen`.
- **Windows Tcl/Tk Guardrails (`manager.py`):** Zero non-BMP characters (`> U+FFFF`, e.g., emojis) in `manager.py`; integer Tk font sizes only; update Tk widgets via `root.after()`.
- **Line Endings:** `Launch.bat` = strict CRLF; `Launch.sh` = strict LF (`bash -n Launch.sh` must pass).

---

## 2. How to Extend Without Merge Conflicts (Preferred)

| Goal | Target Path | Core Files Touched |
| :--- | :--- | :--- |
| Add a new AI tool / plugin | `custom_tools/<name>.py` (`@avs_tool` + `get_toolbox()`) | **0** |
| Add a custom ArVOS branch | Call `avs.kernel.register_branch(...)` from your plugin/init | **0** |
| Build a custom Windshield UI | Copy `custom_ui/_template_wmw/` -> `custom_ui/<name>/` & set `UI_SHELL` in `avs/project_meta.py` | **1** (`project_meta.py`) |
| Add a custom theme or mode | `custom_themes/<name>/` or `custom_modes/<name>.json` | **0** |
| Add a new backend domain API | `avs/routers/<domain>.py` + mount in `avs/routers/__init__.py` | **1** (`routers/__init__.py`) |

---

## 3. Mandatory Verification Before Committing

Whenever you add or modify any tracked file:
1. Recompute its SHA-256 hash in `manifest.json` (and regenerate `avs/schemas/rpc_contracts.*` if `/workbench/rpc` actions changed).
2. Run all four verification gates from the repo root:
   ```bash
   python tests/smoke.py
   python tests/test_v10_integration.py
   python tests/test_v9_integration.py
   python tests/test_dirty_upgrade.py
   bash Launch.sh --boot-check-only
   ```
3. Never commit secrets, `api_keys_vault.json`, `strongbox.*`, `*.db*`, `.venv/`, or `models/` (enforced by `.gitignore`).
