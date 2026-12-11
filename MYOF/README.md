# 🛠️ MYOF — Make Your Own Fork (`Mini-Runtime Starter v2.0.0`)

**Browse the complete, self-contained "Hello World" fork starter right here — or download it pre-packed as [`MYOF_MiniRuntime_Starter_v2.0.0.zip`](https://github.com/EnZeeeRu/AetherVault-Studio/releases/tag/MYOF) from GitHub Releases.**

This `22`-file starter ships its own readable launcher (`myof_manager.py`), its own lean runtime (`myof_runtime.py` — runs **offline out of the box** with **zero pip packages** via Python stdlib!), and bundled **`ArVOS v1.0.0`** + **`SpecPulse v2.0.0`** + **`Hello WMW`** 4-layer canary debugger.

---

## ⚡ Quick Start (Zero Download Required)

* **Launch Hello MYOF + SpecPulse 2.0:**
  * **Windows:** Double-click **`Launch.bat`**
  * **macOS / Linux:** Run `chmod +x Launch.sh && ./Launch.sh`
  * Opens **`Hello MYOF`** at `http://127.0.0.1:8000/` and **`SpecPulse 2.0`** at `http://127.0.0.1:8000/specpulse`.
* **Launch SpecPulse 2.0 Standalone (Zero LLM Runtime):**
  ```bash
  python myof_manager.py --specpulse-only
  ```
* **Verify 4-Module Boot Banner Without Starting Server:**
  ```bash
  python myof_manager.py --boot-check-only
  ```
* **Connect Any LLM / API (Local `llama-server` / Ollama or Cloud BYOK):**
  Set `MYOF_OPENAI_URL`, `MYOF_OPENAI_KEY`, and `MYOF_MODEL` in your environment.
* **Want Full AetherVault Studio / Windshield Later?**
  ```bash
  python myof_manager.py --hydrate-avs
  ```
  Pulls the verified full **AVS Runtime** + **Windshield** while strictly preserving your `myof_manager.py`, `myof_runtime.py`, `avs/project_meta.py`, `custom_ui/`, `custom_tools/`, `custom_themes/`, `custom_modes/`, and `presets/`.

---

## 📂 What's Inside This Folder (`22` Files)

| File / Folder | Purpose |
| :--- | :--- |
| **`Launch.bat`, `Launch.sh`, `myof_manager.py`** | Dedicated, readable starter launcher, `--specpulse-only` mode, `--boot-check-only`, and fork-safe `--hydrate-avs` updater. |
| **`myof_runtime.py`** | Lean stdlib HTTP mini-runtime exposing `/`, `/status`, `/api/system/layer_health`, `/chat_stream`, `/v1/chat/completions`, `/specpulse`, and `/api/specpulse/*`. |
| **`avs/project_meta.py`** | 1-file fork identity (`PROJECT_NAME`, `UI_SHELL = "hello_wmw"`, `GITHUB_REPO`, `UPSTREAM_RUNTIME_REPO`, independent module versions). |
| **`avs/kernel.py`, `avs/policy.py`, `avs/model_polish.py`, `avs/contracts.py`, `avs/security.py`** | Bundled **ArVOS `v1.0.0`** Agent OS kernel & deterministic policy engine. |
| **`avs/hardware_monitor.py`, `avs/specpulse_ui.py`, `avs/routers/specpulse_routes.py`** | Bundled **SpecPulse `v2.0.0`** Living SVG hardware monitor, telemetry normalizer & benchmark engine. |
| **`custom_ui/hello_wmw/`** | Minimal custom WMW shell (`wmw.json`, `arvos_client.js`, `index.html`) with a built-in **4-Layer Fault Isolation Bar** (`Runtime · ArVOS · Shell/Windshield · SpecPulse`). |
| **`custom_tools/hello_fork_tool.py`** | 1-file drop-in `@hello` custom tool example. |
| **`LICENSE`** | **MIT License** (*"AS IS"*, zero warranty or liability). |

---

## 📖 Related Manuals
* **[`MYOF_MANUAL.md`](../MYOF_MANUAL.md)** — Complete exposed-wires reference, Basic Bootstrapper Guide, embedded Hello World snippets, and 4-layer debugging playbook.
* **[`ARCHITECTURE.md`](../ARCHITECTURE.md)** — 4-module system map (**AVS Runtime · ArVOS · Windshield · SpecPulse**) & 10 modular FastAPI routers.
* **[`AOCC.md`](../AOCC.md)** — *Any Owl Can Code* plugin & WMW builder guide.
* **[`README.md`](../README.md)** — Main AetherVault Studio flagship repository home ([Bootstrapper Release](https://github.com/EnZeeeRu/AetherVault-Studio/releases/tag/Bootstrapper)).
