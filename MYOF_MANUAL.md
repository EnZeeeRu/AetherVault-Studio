# 🛠️ MYOF Manual — Make Your Own Fork (`AVS Runtime v10.2.1` · `ArVOS v1.0.0` · `Windshield v1.0.0`)

**MYOF ("Make Your Own Fork")** is the builder's guide to the exposed wires inside **AetherVault Studio**. You do not need to rewrite the backend or maintain 160 files to build your own local-first AI studio—plug into the exposed wires below, ship a tiny fork, and let the bootstrapper pull the verified **AVS Runtime** automatically.

---

## 1. Independent Module Versions (Printed on Boot & in `/status`)

Inside **`AVS Runtime` (`v10.2.1 — Ether`)**, each layer keeps its own Semantic Version so forks and users can see exactly what is running:

| Module | Current Version | Role |
| :--- | :---: | :--- |
| **`AVS Runtime`** | **`10.2.0`** (`Ether`) | Assembled runtime & bootstrapper release target (`assistant_server.py`, `manager.py`, `manifest.json`). |
| **`ArVOS`** | **`1.0.0`** | Headless Agent OS kernel (`avs/kernel.py`, `avs/policy.py`, `avs/strongbox.py`, `avs/model_gallery.py`, `avs/file_hosts.py`, `avs/world_feeds.py`, `avs/workspace_rag.py`, `avs/mcp_bridge.py`, 9 routers, 82 RPCs). |
| **`Windshield`** | **`1.0.0`** | Official WMW (*Where's My Windshield*) browser cockpit (`ui_studio.html`, `avs/ui/*`, Theme Engine 2.0 `avs/themes/*`, `locales/*`). |
| **`SpecPulse`** | **`2.0.0`** | Modular Living SVG Hardware Monitor, Vulkan/VRAM Diagnostics & Benchmark (`avs/hardware_monitor.py`, `avs/specpulse_ui.py`, `avs/routers/specpulse_routes.py`) — also runnable standalone via `python -m avs.specpulse_ui`. |
| **Your Custom Shell** | *From `wmw.json`* | Automatically detected from `custom_ui/<UI_SHELL>/wmw.json` (`name` + `version`). |

**Example Boot Output (Custom Fork):**
```text
[BOOT] Hello MYOF | AVS Runtime v10.2.1 (Ether) | ArVOS v1.0.0 | Shell: Hello MYOF v1.0.0 (Windshield v1.0.0 standby) | http://127.0.0.1:8000
```

---

## 2. The 6 Exposed Wires (Zero Core Edits Required)

| Wire | Path / Endpoint | What You Can Plug In |
| :--- | :--- | :--- |
| **1. Fork Identity & OTA Routing** | `avs/project_meta.py` | Set `PROJECT_NAME`, `UI_SHELL`, `GITHUB_REPO`, `UPSTREAM_RUNTIME_REPO`, and `SUPPORT_EMAIL` in one hashed file. |
| **2. Custom Frontend Shell (WMW)** | `custom_ui/<shell>/` | Drop `wmw.json`, `index.html`, and `arvos_client.js` here and set `UI_SHELL = "<shell>"`. ArVOS serves your UI at `/` with automatic `<meta name="avs-token">` auth injection while keeping stock Windshield reachable at `/windshield`. |
| **3. HTTP / SSE / OpenAI / MCP APIs** | `/status`, `/api/system/layer_health`, `/chat_stream`, `/v1/chat/completions`, `/mcp`, `/api/hf/*`, `/api/presets`, `/api/file_hosts/*`, `/api/world/*` | Talk to ArVOS via `arvos_client.js` or any HTTP/OpenAI/MCP client. Inspect all 82 RPC schemas at `GET /api/rpc/contracts`. |
| **4. Custom Tools & Kernel Branches** | `custom_tools/` + `avs/kernel.py` | Drop Python or Polyglot (`.js`, `.ps1`, `.sh`) plugins following `AOCC.md`, or register brand-new `toolbox.<branch>.*` namespaces via `kernel.register_branch()`. |
| **5. Theme Engine 2.0 & Modes** | `custom_themes/`, `custom_modes/` | Build Window Shapes (`editorial_pill`, `sharp_bevel`, `glossy_aero`, `flat_holo`, `neon_chamfer`), Chat Layouts (`editorial` vs. `bubbles`), and OWASP-sanitized SVG backdrops. |
| **6. Portable Presets & Languages** | `presets/`, `custom_locales/` | Ship secret-stripped JSON Master Presets (any Hugging Face GGUF + samplers + branches + policy) and drop-in JSON translations. |

---

## 3. Basic Bootstrapper Guide (`Launch.bat`, `Launch.sh`, `manager.py`)

AetherVault's [**3-File Bootstrapper**](https://github.com/EnZeeeRu/AetherVault-Studio/releases/tag/Bootstrapper) lets you distribute a tiny launcher instead of a multi-megabyte install:

1. **First Launch (Auto-Hydration):**
   * **Windows:** Double-click `Launch.bat` (auto-detects Python `3.12 → 3.11 → 3.10 → 3`, creates `.venv`, and launches `manager.py`).
   * **macOS / Linux:** Run `chmod +x Launch.sh && ./Launch.sh` (or `./Launch.sh --cli` on headless servers, or `./Launch.sh --boot-check-only` to verify without starting a server).
2. **How Fork Hydration Preserves Your Files:**
   * When `manager.py` sees a forked `avs/project_meta.py` (custom `PROJECT_NAME`, `UI_SHELL`, or `GITHUB_REPO`) and `assistant_server.py` is not on disk yet, it pulls the base **AVS Runtime** from `UPSTREAM_RUNTIME_REPO` (`EnZeeeRu/AetherVault-Studio`) while **never overwriting** your `avs/project_meta.py`, `custom_ui/`, `custom_tools/`, `custom_themes/`, `custom_modes/`, or `presets/`.
   * Every downloaded `.py` file passes an AST syntax gate before touching disk.
   * Once hydrated, routine OTA checks point to your fork's own `GITHUB_REPO` (with the **Ghost-Update Shield** preventing downgrades if your local dev build is ahead of GitHub).
3. **Shipping Your Fork:**
   * Zip just your fork's files (`Launch.bat`, `Launch.sh`, `manager.py`, `avs/project_meta.py`, `custom_ui/<shell>/`, `custom_tools/`, `LICENSE`, `README.md`) — usually **< 50 KB** total!

---

## 4. Embedded "Hello World of MYOF" Example (Copy-Paste Ready)

Browse the live unpacked starter right inside **[`MYOF/`](MYOF/README.md)** or grab the pre-packed **[`MYOF_MiniRuntime_Starter_v2.0.0.zip`](https://github.com/EnZeeeRu/AetherVault-Studio/releases/tag/MYOF)** (`22` self-contained files with its own `myof_manager.py`, `myof_runtime.py`, bundled `ArVOS v1.0.0`, and `SpecPulse v2.0.0`):

```text
Hello-MYOF/
├── Launch.bat / Launch.sh / manager.py     # Launcher & AVS Runtime Hydrator
├── avs/project_meta.py                     # 1-File Fork Identity
├── custom_ui/hello_wmw/
│   ├── wmw.json                            # Shell name & independent version
│   ├── arvos_client.js                     # Zero-dep ArVOS browser SDK
│   └── index.html                          # Minimal chat + 3-Layer Debugger UI
├── custom_tools/hello_fork_tool.py         # 1-File @hello custom tool
├── README.md
└── LICENSE                                 # MIT License
```

### 4.1 `avs/project_meta.py` (Key Constants to Edit)
```python
PROJECT_NAME = "Hello MYOF"
PROJECT_SHORT = "MYOF"
UI_NAME = "Hello WMW"
UI_SHELL = "hello_wmw"                            # Points '/' to custom_ui/hello_wmw/index.html
MAINTAINER_HANDLE = "YourHandle"
GITHUB_REPO = "YourHandle/Hello-MYOF"             # Your fork's OTA repo once hydrated
UPSTREAM_RUNTIME_REPO = "EnZeeeRu/AetherVault-Studio"  # Base AVS Runtime pulled on first launch
SUPPORT_EMAIL = "you@example.com"
```

### 4.2 `custom_ui/hello_wmw/wmw.json`
```json
{
  "id": "hello_wmw",
  "name": "Hello MYOF",
  "tagline": "Minimal WMW fork & 3-layer diagnostic canary for ArVOS",
  "author": "YourHandle",
  "version": "1.0.0",
  "arvos_api": "1.x",
  "entry": "index.html"
}
```

### 4.3 `custom_tools/hello_fork_tool.py`
```python
TOOL_META = {
    "name": "hello_fork_tool",
    "command": "hello",
    "description": "Minimal Hello-World MYOF fork tool example.",
    "trust_tier": "safe_auto",
}

def run(args: str = "", **_kwargs) -> str:
    who = (args or "").strip() or "Creator"
    return f"Hello {who}! Your custom MYOF tool is wired cleanly into ArVOS."
```

### 4.4 Minimal `custom_ui/hello_wmw/index.html` Wiring
```html
<script src="/custom_ui/hello_wmw/arvos_client.js"></script>
<script>
  const arvos = new window.ArVOSClient();
  // 1. Read independent module versions & 3-layer health:
  arvos.get("/api/system/layer_health").then(h => console.log(h.banner, h.verdict, h.layers));
  // 2. Stream a chat reply or call @hello:
  arvos.streamChat({ message: "@hello world", session_id: "session_main" }, evt => {
    if (evt.token) console.log(evt.token);
  });
</script>
```

---

## 5. Standalone SpecPulse 2.0 & 4-Layer Fault Isolation Playbook (Runtime · ArVOS · Windshield · SpecPulse)

Run **SpecPulse 2.0** by itself anywhere with zero LLM or FastAPI dependencies:
```bash
python -m avs.specpulse_ui --port 8090 --open
```

Or boot the self-contained **`MYOF_MiniRuntime_Starter_v2.0.0.zip`** (`myof_manager.py` + `myof_runtime.py` + bundled `ArVOS` + `SpecPulse 2.0` + `Hello WMW` — works offline out of the box with zero GitHub download required, and supports `--hydrate-avs` whenever you want full Windshield / AVS Runtime!).


Use **`MYOF_MiniRuntime_Starter_v2.0.0.zip`** (or **`GET /api/system/layer_health`**) as an independent canary whenever something breaks:

| Symptom | Faulty Layer | How to Confirm & Fix |
| :--- | :---: | :--- |
| **`Hello MYOF` shows `🔴 Runtime Offline`** and `GET /status` fails to connect | **Layer 1: AVS Runtime** | Run `Launch.sh --boot-check-only` (or check `manager.py` logs & `error_audit.log`). Usually a missing `.venv` dependency, port conflict, or broken `assistant_server.py`. |
| **`Runtime` is 🟢, `ArVOS` is 🔴** in `/api/system/layer_health` (or `@hello` / chat fails inside `Hello MYOF`) | **Layer 2: ArVOS Kernel** | Read `layers.arvos.issues` and `custom_tools_errors` in `/api/system/layer_health`. Run `python tests/smoke.py` to pinpoint the failing `avs/` module or plugin. |
| **`Hello MYOF` works cleanly (`Runtime` 🟢 + `ArVOS` 🟢)**, while `/windshield` glitches or `Windshield` shows 🟡/🔴 | **Layer 3: Windshield WMW** | Proves **AVS Runtime + ArVOS are 100% healthy** and the bug is strictly inside `ui_studio.html`, `avs/ui/*`, or a theme CSS file. Check Browser DevTools Console or switch themes. |

---

## 6. Licensing & Liability Separation

* **Source Code (`*.py`, `*.js`, `*.css`, `*.html`, `Launch.*`, JSON configs/schemas):** Licensed under the **[MIT License](LICENSE)** — free to fork, modify, redistribute, or build upon, provided **"AS IS"** without warranty or liability of any kind.
* **Brand Artwork & Manuals (`aethervault_logo.svg`, `release_emblem.svg`, `custom_assets/fang_kilroy.png`, `AetherVault_Studio_Manual.pdf`, `README.md`, `MYOF_MANUAL.md`):** Licensed under **[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)** — credit **Enzeru (`EnZeeeRu`)**; non-commercial use only. Replace AetherVault's personal logos/artwork with your own when publishing your fork.
