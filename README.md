<div align="center">
  <img src="aethervault_logo.svg" alt="AetherVault Studio Logo" width="126" />&nbsp;&nbsp;<img src="release_emblem.svg" alt="v8.0.0 Aries Release Emblem" width="126" />

  <h1>AetherVault Studio v8.0.0 — Aries</h1>
  <p><strong>100% Portable, Zero-Footprint Local AI, Vault Cloud &amp; DLNA Media Server, PC Workbench &amp; Hardware Telemetry Workstation</strong></p>

  <p>
    <a href="https://github.com/EnZeeeRu/AetherVault-Studio/releases">
      <img src="https://img.shields.io/badge/Release-v8.0.0%20Aries-f59e0b?style=for-the-badge&logo=github" alt="Release v8.0.0 Aries" />
    </a>
    <img src="https://img.shields.io/badge/Python-3.10%2B-38bdf8?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10+" />
    <img src="https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-64748b?style=for-the-badge" alt="Windows | macOS | Linux" />
    <img src="https://img.shields.io/badge/Code%20License-MIT-10b981?style=for-the-badge" alt="MIT License" />
    <img src="https://img.shields.io/badge/Assets%20%26%20Docs-CC%20BY--NC%204.0-f59e0b?style=for-the-badge" alt="CC BY-NC 4.0" />
  </p>

  <p>
    <a href="https://github.com/EnZeeeRu/AetherVault-Studio/releases">
      <img src="https://img.shields.io/badge/%E2%AC%87%EF%B8%8F%20Download%20Bootstrapper%20(3--File%20Launcher)-7c3aed?style=for-the-badge" alt="Download Bootstrapper" />
    </a>
    &nbsp;
    <a href="https://github.com/EnZeeeRu/AetherVault-Studio/raw/main/AetherVault_Studio_Manual.pdf">
      <img src="https://img.shields.io/badge/%F0%9F%93%96%20Download%20Manual%20(PDF)-0284c7?style=for-the-badge" alt="Download Manual PDF" />
    </a>
    &nbsp;
    <a href="DEVELOPER_GUIDE.md">
      <img src="https://img.shields.io/badge/%F0%9F%A7%A9%20Plugin%20Dev%20Guide-ec4899?style=for-the-badge" alt="Plugin Developer Guide" />
    </a>
  </p>

  <p>
    <a href="#features">Features</a>
    &nbsp;•&nbsp;
    <a href="#architecture">Modular Architecture</a>
    &nbsp;•&nbsp;
    <a href="DEVELOPER_GUIDE.md">Plugin Dev Guide</a>
    &nbsp;•&nbsp;
    <a href="custom_tools/README.md">Custom Tools</a>
    &nbsp;•&nbsp;
    <a href="#specpulse">SpecPulse</a>
    &nbsp;•&nbsp;
    <a href="#quick-start">Quick Start</a>
    &nbsp;•&nbsp;
    <a href="#console-commands">Console Commands</a>
    &nbsp;•&nbsp;
    <a href="#changelog">Changelog</a>
    &nbsp;•&nbsp;
    <a href="#transparency">Privacy &amp; Transparency</a>
    &nbsp;•&nbsp;
    <a href="#license">License</a>
  </p>
</div>

---

<a id="features"></a>
## ✨ Key Features (`v8.0.0 Aries`)

| Module | What It Does |
| :--- | :--- |
| **🧩 Aries Plugin SDK &amp; 🏛️ 5-Agent Council** | Drop any `.py` plugin with `@avs_tool` and declarative `CONFIG_SCHEMA` into [`custom_tools/`](custom_tools/README.md) to get auto-generated **⚙️ Configure** popups, lazy 4B discovery, lock-safe `vault.complete()`, and a 1-command CLI sandbox verifier. Ships with the 5-agent [`council.py`](custom_tools/council.py) debate plugin, [`_template_tool.py`](custom_tools/_template_tool.py), and the full [**Developer Guide**](DEVELOPER_GUIDE.md). |
| **🖥️ Headless Rack, 📊 SpecPulse 2.0 &amp; 🛡️ 3-Tier VRAM Guard** | Run headless via `AVS_HEADLESS=1` with Bearer/Basic keyfile auth, `/health/live` &amp; `/health/ready`, dedicated `dlna_media/` Drop Folder (+ Roku `.srt` XML), and toggleable `/webdav/` drive mounting. Features **SpecPulse 2.0** living SVG hardware telemetry (spinning fans &amp; animated CPU data buses), AMD Vulkan VRAM-first protection (`avs/vram_guard.py`), Stepped Partial Offload, and throttled SSD→OS Cache Warm Standby. |
| **✨ Modern Leo × Claude/Gemini UI (`avs/ui/`)** | Modular zero-build vanilla JS/CSS interface featuring a floating glassmorphic composer over your custom wallpaper, `/` Quick Actions &amp; custom `/skills` (`+ New`), unified `📎` media popover, inline multi-file thumbnail staging, full-window drag-and-drop + `Ctrl+V` paste, collapsible right controls drawer, and interactive zero-manual walkthroughs. |
| **🖼️ Full-Res Lossless Media &amp; Lightbox** | Preserves untouched full-resolution chat &amp; generated images in SQLite + `/custom_assets/chat_media/` across reloads, opens any image in a zoomable Media Lightbox, and upgrades Avatar (`512×512`) &amp; Wallpaper (`1920×1080+`) croppers with a **✨ Use Original** lossless bypass. |
| **☁️ Vault Cloud &amp; 📺 DLNA Media Server** | Built-in Nextcloud-style LAN file manager (`avs/cloud_files.py`) with Grid/List views, HTTP `206` byte-range streaming for every phone (iPhone Safari + Android Chrome), 1-click **Attach to Chat / Core / Lore**, and a toggleable pure-Python **DLNA / UPnP** server (`avs/dlna_server.py`) for **Roku Media Player** &amp; **VLC** (plus `.m3u` playlist fallback)—controllable from UI, Telegram, `manager.py`, or directly by the AI (`vault.toggle("dlna_enabled", True)`). |
| **✈️ Argo-Style Telegram Hub, Typing &amp; Stickers** | Guided 3-step setup (`Test &amp; Connect` + `Detect My Chat ID`), separated **✈️ Telegram Read-Only Mirror** (+ **↗️ Fork to Web Chat**), Argo-inspired compact in-place paginated menu &amp; chat switcher, 4-second context-aware `sendChatAction` animations (`typing`, `upload_photo`, `upload_document`, `record_voice`), emotion-mapped **Stickers** (`getStickerSet` pack import, `/addsticker`, anti-spam cooldown), and on-demand `🧠 Show Thought Process`. |
| **🧰 Robust FS Ops, App Relocation &amp; Introspect** | Cross-drive multi-threaded `robocopy`/`rsync` file ops (`avs/fs_ops.py`: `copy`, `move`, `rename`, `trash`, `relocate_app` with NTFS `mklink /J` junctions &amp; Windows `.lnk` shortcut rewriter) + live Workbench introspection (`avs/introspect.py`: `vault.inspect()`, `vault.api_probe()`, and automatic signature/method hints on errors). |
| **🧠 Evergreen-Speed Zero-Drop Brain** | Runs local `.gguf` models (**Gemma 4 E4B** default, native FP16 KV cache, static KV prefix lock, ~2.2 KB lean Operator prompt, post-turn background sync, Gear 1 Reflex) **or** BYOK Cloud API waterfall (Gemini, Groq, HF Router, OpenRouter, DeepSeek, Mistral, OpenAI, LAN rigs) with automatic local failsafe &amp; Idle Sleep RAM unloading. |
| **🌐 Cloud Lore Sync, i18n &amp; SpecPulse** | Sync `/priority_pdfs` via Nextcloud/WebDAV, Google Drive API v3, Google Doc/Drive URL pull, or local mirror; instant EN/ES localization + Lore-safe offline spellcheck + Argos Translate; and 60-FPS **SpecPulse** hardware telemetry + benchmark suite. |
| **🔄 Frozen 3-File Bootstrapper &amp; OTA Sync** | Distribute just 3 files (`Launch.bat`, `Launch.sh`, `manager.py`) with commit-pinned GitHub Tree Sync (ETag 304 + CRLF-safe + Python syntax gate) and SHA-256 `manifest.json` fallback. |

---

<a id="architecture"></a>
## 🧱 Modular Architecture (`avs/`)

AetherVault Studio `v8.0.0 Aries` cleanly separates its **3-File Bootstrapper** (`Launch.bat`, `Launch.sh`, `manager.py`) from its **Live Runtime** (`assistant_server.py`, `ui_studio.html`, `avs/ui/*`, and the modular `avs/` Python engines):

* **[`custom_tools/`](custom_tools/README.md) &amp; [`DEVELOPER_GUIDE.md`](DEVELOPER_GUIDE.md)** — Hot-reload Aries Plugin SDK (`avs/tool_sdk.py`), starter template ([`_template_tool.py`](custom_tools/_template_tool.py)), 5-agent Council ([`council.py`](custom_tools/council.py)), and optional LAN FTP drop ([`ftp_drop.py`](custom_tools/ftp_drop.py)).
* **`avs/rack_ops.py` / `webdav.py` / `specpulse_ui.py` / `vram_guard.py` / `vibe_state.py`** — Headless Server-Rack hardening (`deploy/` templates), toggleable WebDAV Level 1 drive mount, SpecPulse 2.0 living SVG hardware architecture, 3-Tier VRAM failsafe &amp; Warm Standby preloader, and opt-in Roleplay Vibe state.
* **`avs/ui/`** — Zero-build browser ES/vanilla modules (`studio.css`, `media.js`, `composer.js`, `cloud.js`, `telegram.js`, `search.js`, `plugins.js`) served from `/avs_ui/` and synced automatically via OTA.
* **`avs/cloud_files.py` &amp; `avs/dlna_server.py`** — Nextcloud-style LAN drive with HTTP `206` byte-range streaming, `.m3u` playlist generator, and toggleable SSDP/UPnP `ContentDirectory:1` DLNA server for Roku TV &amp; VLC.
* **`avs/fs_ops.py` &amp; `avs/introspect.py`** — Native `robocopy`/`rsync` file operations, Recycle Bin trash, NTFS `mklink /J` app relocation, PowerShell `.lnk` shortcut engine, live Python/OpenAPI introspection, and automatic error signature hinting.
* **`avs/cloud_sync.py`** — Nextcloud/WebDAV, Google Drive API v3, 1-click Google Doc/Drive URL pull, and local mirror sync into `/priority_pdfs`.
* **`avs/contracts.py` / `memory_graph.py` / `referee.py` / `tool_registry.py` / `bridges.py` / `turn_pipeline.py` / `model_polish.py`** — Guardrail Blender, background SQLite memory compactor + 1-hop Keyword Mind-Map, Lore Attribution Referee, model-agnostic polisher, and Bluesky AT Protocol / Telegram helpers.
* **`avs/language_tools.py` / `manual_assets.py` / `platform_bridge.py` / `toolbox.py` / `workbench.py` / `hardware_monitor.py`** — EN/ES localization, Lore-safe offline spellcheck &amp; Argos Translate, illustrated bilingual manual, killable subprocess Workbench, and SpecPulse 60-FPS hardware telemetry.

---

<a id="specpulse"></a>
## 📊 SpecPulse 2.0 :: Living SVG Hardware Architecture &amp; VRAM Guard

Built directly into AetherVault Studio as a **zero-overhead on-demand overlay** (pauses automatically via `document.hidden` for **0% background CPU/GPU** when closed):

* **Living Vector Hardware Rig (`avs/specpulse_ui.py`):** Interactive PCB architecture with realistic SVG hardware — metallic CPU package with dynamic spinning cooler fan, dual counter-spinning axial GPU card with live GDDR VRAM bar, DDR RAM DIMMs, M.2 NVMe stick with activity LED, and animated CPU-to-component data buses (`PCIe x16`, `DDR`, `NVMe`, `GGUF`). Click any component to inspect specs.
* **Live Vulkan vs. System RAM Diagnostics &amp; 3-Tier VRAM Guard (`avs/vram_guard.py`):** Automatically probes `ggml-vulkan.dll`, sets `GGML_VK_DISABLE_HOST_VISIBLE_VIDMEM=1` on Windows AMD GPUs, defaults **🚀 VRAM-First (`use_mmap=False`)**, steps down partial GPU layers safely on tight 8 GB cards, and offers 1-click **❄️ Unload VRAM** (`llama.close()`) + **📋 Copy Vulkan Fix**.
* **True 64-Bit GPU VRAM Reader &amp; Benchmark Reactor:** Reads `HardwareInformation.qwMemorySize` from Windows Registry (bypassing the 4 GB WMI cap) and benchmarks Single-Core, Multi-Core, RAM bandwidth, and 128 MB storage R/W inside `.temp_cache`.

---

<a id="quick-start"></a>
## 🚀 Quick Start (Windows, macOS &amp; Linux / Unix)

1. Download **`AetherVault_Studio_v8.0.0_Aries_Bootstrapper.zip`** (`Launch.bat`, `Launch.sh`, `manager.py`) from the [Releases Page](https://github.com/EnZeeeRu/AetherVault-Studio/releases) — or grab the full repo archive.
2. Extract into any portable folder.
3. Launch using the command for your operating system:

| Platform | How to Start | Notes |
| :--- | :--- | :--- |
| **🪟 Windows** | Double-click **`Launch.bat`** | Auto-detects Python 3.10+ (or offers `winget` install) and opens the Bootstrapper &amp; Control Center. |
| **🍎 macOS** | Open Terminal and run:<br>`chmod +x Launch.sh && ./Launch.sh` | Auto-detects Python 3.10+ (or offers `brew install python@3.11`) and launches `manager.py`. |
| **🐧 Linux / Unix** | Open Terminal and run:<br>`chmod +x Launch.sh && ./Launch.sh` | Supports `apt`, `dnf`, `pacman`, and `zypper`. On headless servers/SSH, run `./Launch.sh --cli`. |

4. Click **1. Launch AetherVault Server**—`manager.py` auto-hydrates any missing runtime files from GitHub, builds `.venv`, and prints your ready-to-click URLs:
   * **💻 This PC (Click to Open/Re-Open):** `http://127.0.0.1:8000`
   * **📱 Phone / Tablet on Same Wi-Fi:** `http://<LAN_IP>:8000` *(also shown anytime via the **📱 LAN / PC** topbar chip & QR code)*
5. Run `python tests/smoke.py` (or Option `9` in `manager.py`) anytime to run the full automated integrity suite.

---

<a id="console-commands"></a>
## 💻 Bootstrapper, Web Terminal &amp; Telegram Commands

| Command | Action |
| :--- | :--- |
| `/help` / `⌨️ Cmds` | Show searchable command cheat sheet (Terminal, Telegram, `vault.*`, Hotkeys) |
| `/status` / `/specs` / `/gpu` | Live model, GPU/CPU, RAM, LAN URL, SpecPulse specs, Vulkan DLL &amp; 3-Tier VRAM status |
| `/wings [active\|plugins\|smoke]` | Full-spectrum surgical self-check (17/21 tools, all `custom_tools/`, `/v1` API, Vulkan `Perch` &amp; `tests/smoke.py`) |
| `@<tag>` / `/<codename>` / `/tool <name>` | Invoke built-in commands (`@council`, `@web`, `@pc`, `@py`) or any enabled `custom_tools/` script via its developer `@tag` or `/codename` (e.g. `/parliament <topic>`, `/courier status`) |
| `/plugins [reload]` / `/rack` | Manage Aries [`custom_tools/`](custom_tools/README.md) plugins (showing `@tag` &amp; `/codename`) or check Headless Rack `/health` probes |
| `/dlna on\|off\|drop` / `/webdav on\|off` | Toggle Roku/VLC DLNA (`dlna_media/` Drop-Only) or mountable `/webdav/` drive |
| `/unload` / `/wake` / `/sleep N` / `/cooldown on\|off` | Explicitly `llama.close()` VRAM, wake GGUF, set idle timer, or unload after every turn |
| `/vibe on\|off\|reset` | Inspect, toggle, or reset the opt-in Roleplay Character-State / Vibe module |
| `/inject <cat> \| <fact>` | Save a fact directly into Priority #1 SQLite Memory Vault |
| `/toggle <key> <val>` | Flip Studio toggles live (`workspace_mode`, `workbench_trust`, `dlna_enabled`, `cloud_enabled`, `theme_preset`) |
| `/py <code>` / `/pip <pkg>` | Run isolated subprocess Python or install a PyPI library into `.venv` |
| `/files` / `/getfile` / `/sync` / `/pullurl` | Manage `/priority_pdfs`, sync Nextcloud/Google Drive, or pull a shared link |
| `/menu` / `/thought` / `/addsticker <mood>` | Open Argo-style Telegram Hub, view thought trace on demand, or capture a Telegram sticker |
| `/update` / `/restart` / `/log` | Commit-pinned GitHub OTA sync, clean server restart, or offline `error_audit.log` tail |

---

<a id="changelog"></a>
## 📜 Changelog

### ♈ `v8.0.0 — Aries` (Current Major Release — Aries Plugin SDK, 5-Agent Council POC, Headless Rack Mode, DLNA Drop/WebDAV & Opt-In Vibe Module)
* **🧩 Aries Plugin SDK, `🧩 Plugins & Custom Tools` Tab & Tier 1 Config Popups (`avs/tool_sdk.py`, `avs/ui/plugins.js`, [`DEVELOPER_GUIDE.md`](DEVELOPER_GUIDE.md)):** Drop any `.py` plugin with `@avs_tool(...)`, optional developer `PLUGIN_META["tag"]` &amp; `codename`, and declarative `CONFIG_SCHEMA` into [`custom_tools/`](custom_tools/README.md) to get automatic `UNIFIED_TOOL_REGISTRY` wiring, direct **`@` Command Palette** (scrollable **🧩 Custom Scripts** submenu) &amp; **`/<codename>`** execution in Chat + Web Terminal, lazy 4B discovery (`vault.toolbox.search/schema`), sub-LLM primitives (`vault.complete`, `vault.emit_step`, `vault.stop_requested`, `vault.plugin_config`), a 1-command CLI sandbox verifier (`python -m avs.tool_sdk test`), and automatic **⚙️ Configure** popups (non-secrets in `custom_tools_config.json`, masked secrets in `api_keys_vault.json`).
* **🏛️ Flagship Pre-Cut Custom Tool — The Council (`🪶 Parliament`, [`custom_tools/council.py`](custom_tools/council.py)):** 5 orthogonal advisors (**Pros, Cons, Expansionist, Outsider, Executor**) running Stage 1 opening pitches + configurable Stage 2 cross-exam rounds (1–3) with rolling brief compression for 4B local GGUFs, parallel Smart API mode, optional 0ms dual-resident casting, live step streaming, and Stop awareness.
* **🖥️ Headless Server-Rack Mode, Dedicated DLNA Drop Folder & Toggleable WebDAV (`avs/rack_ops.py`, `avs/webdav.py`, `deploy/`):** `AVS_HEADLESS=1` / `--headless` cleanly disables desktop-only OS calls; adds `.env` overrides (`AVS_HOST`, `AVS_PORT`, `AVS_DATA_DIR`, `AVS_API_KEY_FILE`, `AVS_TRUSTED_PROXIES`), optional persistent Bearer auth, `X-Accel-Buffering: no`, `/health/live` & `/health/ready`, bounded `503 Retry-After` local inference guard, `SIGTERM` drain + WAL checkpoint, `dlna_media/` Cast & DLNA Drop folder + **🎯 Drop Folder Only** toggle + Roku `.srt`/`.vtt` `<sec:CaptionInfoEx>` subtitle tags, toggleable `/webdav/` drive mount, optional [`custom_tools/ftp_drop.py`](custom_tools/ftp_drop.py), and `deploy/` (`systemd`, non-root `Dockerfile`, Nginx).
* **📊 SpecPulse 2.0 Living SVG Hardware Architecture & AMD Vulkan VRAM-First Guard (`avs/specpulse_ui.py`):** Upgraded `/specpulse` with detailed interactive SVG hardware components (CPU cooler with dynamic spinning fan, dual-fan dedicated graphics card with live GDDR VRAM bar, DDR RAM DIMMs, M.2 NVMe stick, animated CPU-to-component data buses, and live Vulkan vs. RAM offload diagnostics via `/api/specpulse/gpu_diag` & `/gpu`). Auto-sets `GGML_VK_DISABLE_HOST_VISIBLE_VIDMEM=1` before importing `llama_cpp`, adds **🚀 VRAM-First (`use_mmap=False`)**, explicit `llama.close()` VRAM release, and **❄️ Cool-Down After Turn**.
* **🛡️ 3-Tier Memory Router & Hardware Failsafes (`avs/vram_guard.py`):** Pre-flight **Stepped Partial GPU Offload** (`Auto Stepped Failsafe` steps down layers instead of crashing 7 GB models onto 100% CPU), optional **🧠 KV Cache in RAM** (`offload_kqv=False`) to save ~1–2 GB of VRAM on 8 GB cards, **VRAM-aware Dual-Preload** startup protection, and throttled **⚡ Warm Standby (SSD → OS Standby RAM Cache)** with a hard 70% RAM / 6 GB free safety ceiling.
* **♈ Opt-In Roleplay Character-State / Vibe Module (`avs/vibe_state.py`):** OFF by default and strictly Roleplay-only (bypassed in Assistant/Tool mode). Tracks 4 capped numeric pacing drives (`energy`, `warmth`, `curiosity`, `tension`) with automatic homeostatic baseline decay every turn, live UI readout, and 1-click **Reset Vibe**.

#### Previous `v7.15.3 — Lamppost`
* **🔒 Lock-Safe Torch Return-to-Post (`assistant_server.py`):** Hardened `_return_torch_to_post()` with `LLM_LOCK` and exception isolation so returning from a specialist tool relay never corrupts `STATE['current_model']` or `STATE['llm']`.
* **🧹 Complete Pool Cleanup on Specialist VRAM Swap (`run_with_specialist_swap`):** Clears `STATE['llm_pool']` alongside `STATE['llm']` under `LLM_LOCK` whenever a specialist swap parks VRAM.
* **🛡️ HTTP Status & JSON Error Resilience (`avs/ui/explorer_player.js`, `ui_studio.html`):** Checked `r.ok` on Explorer preview fetches and surfaced `detail` or clean text snippets on non-OK `XMLHttpRequest` responses.

#### Included from `v7.15.2 — Lamppost`
* **🔐 Fixed `.ZIP` Import `403 Missing X-AVS-Token` (`ui_studio.html`):** The `v7.15` upload progress bar switched `.ZIP` import from `fetch()` to `XMLHttpRequest`, which bypassed the `window.fetch` session-token interceptor. Patched `XMLHttpRequest.prototype.open/send` alongside `window.fetch` so every same-origin `XMLHttpRequest` automatically attaches `X-AVS-Token`.

#### Included from `v7.15.1 — Lamppost`
* **📐 Official Versioning & Delta-Patch Standard (`MAJOR.MINOR.PATCH`):**
  * **`MAJOR` (with Codename, e.g. `v7 — Lamppost`):** Big architectural reworks or generation leaps.
  * **`MINOR` (e.g. `v7.15`):** Feature updates and new capabilities.
  * **`PATCH` (e.g. `v7.15.1`):** Hotfixes, debugging, documentation/manual sync, and QoL improvements (shipped as surgical delta patches touching only modified files).
* **📖 Full Manual & PDF Sync (`avs/manual_assets.py`, `AetherVault_Studio_Manual.pdf`):** Added Section 11 (EN + ES) documenting Dual-Model Torch Relay, the 5-Tab Telegram Pocket Remote, Modular Multimedia Explorer & Crop Popup, Context Crusher CCR, Smart API `/v1/messages` Gateway, Live Backup Progress Bars, and the new versioning rules, and regenerated `AetherVault_Studio_Manual.pdf`.

#### Included from `v7.15 — Lamppost`
* **📊 Live Transfer Progress Telemetry (`GET /workspace/transfer_status`, `ui_studio.html`):** Added live animated progress bars, phase labels, file counters (`N/M files`), final MB size, and elapsed timers to **Export Workspace .ZIP** (replaces blind browser redirect with tracked Blob download), **Import Workspace .ZIP** (real `XMLHttpRequest` upload percentage `0–45%` + live server extraction/indexing `45–100%`), and **Import Prototype Folder** (backup → copy → migrate progress).

#### Included from `v7.14 — Lamppost`
* **🤝 Automatic Torch Relay & Return-to-Post (`assistant_server.py`):** When chatting in **🎭 Roleplay** (Gemma 4) and a turn escalates to **Operator / Tool / Deep mode** (files, web search, code, or `[[DEEP]]` / `[[HANDOFF:assistant]]`), AVS now automatically hands the torch to your pinned **🛠️ Assistant** specialist (**Nemotron 3.5 Bolt E4B**, **0 ms** when dual-preloaded!) to execute the tools, and then **automatically returns the torch back to Gemma 4's post** once the turn finishes (unless mode was explicitly flipped).
* **⚡ Nemotron & Gemma Smart Auto-Defaults (`auto_detect_default_mode_models`):** Automatically assigns installed **Nemotron / Bolt** as the default **Assistant & Tools** model and **Gemma** as the default **Roleplay & Lore** model until customized.
* **🛡️ Multi-Round Context Window Overflow Guard (`_trim_messages_to_ctx_budget`):** Automatically trims older turns or oversized tool outputs before every Workbench round so local 4K/8K models never crash with `Requested tokens exceed context window`.

#### Included from `v7.13 — Lamppost`
* **🧠 Per-Mode Specialist Models & 2-Slot `llm_pool` (`assistant_server.py`, `ui_studio.html`):** Pin separate local GGUFs for **🛠️ Assistant & Tools** (e.g. Nemotron 3.5 Bolt E4B) and **🎭 Roleplay & Lore** (e.g. Gemma 4 E4B). Choose between **Single-Slot Hot-Swap** (default, VRAM-safe) or opt-in **Dual-Resident Preload** (`POST /api/models/preload_dual`, RAM-checked) to keep both models locked in memory for **0 ms** instant mode switching.
* **🤝 Model-Initiated Tag-Team Handoff (`vault.handoff`, `vault.load_model`, `vault.models`):** Active models can hand off tasks across Assistant ↔ Roleplay modes with a built-in **1-handoff-per-turn Anti-Ping-Pong Guardrail**.
* **✈️ Streamlined 5-Tab In-Place Telegram Pocket Remote (`/menu`, `/models`, `/load`, `/mode`, `/toggles`, `/sendfile`):** Replaces the flat button wall with an in-place editing (`editMessageText`) Pocket Remote featuring **🏠 Home**, **🧠 Mode & Models**, **🎛️ Studio Toggles**, **⚡ Quick Actions**, and **💬 Chats**, plus `/sendfile <path>` to pull local Vault/Explorer files straight into Telegram.
* **✨ UI Artifact Cleanup (`avs/ui/studio.css`):** Replaced bright white OS scrollbars with thin theme-matched dark scrollbars, converted Settings `.modal-tabs` into a clean wrapped pill bar (eliminating the horizontal scrollbar artifact), and dark-themed Leaflet map zoom & attribution controls.

#### Included from `v7.12 — Lamppost`
* **✂️ Universal Interactive Crop & Position Popup (`#avs-asset-crop-modal`, `avs/ui/media.js`, `POST /upload_asset`):** Clicking **👤 Set Avatar** or **🌄 Set Wallpaper** from **Explorer**, **Image Lightbox** (including Chat Media & Generated Images), or **Web Search** now pops open an interactive Crop & Position window with live drag-to-pan canvas preview, **Zoom / Crop Size**, **Horizontal/Vertical Pan (X/Y)**, **Live Wallpaper Opacity** slider, **✂️ Crop & Apply**, and **✨ Use Original (Lossless)** — routing every source cleanly through the battle-tested `POST /upload_asset` pipeline!

#### Included from `v7.11 — Lamppost`
* **🖼️ Fixed Broken `/custom_assets/` 404 Route on Set-as-Wallpaper & Set-as-PFP (`assistant_server.py`):** `_apply_cloud_file_as_asset()` previously returned plural `/custom_assets/...` while FastAPI served singular `/custom_asset/{filename}` — causing every Explorer, Lightbox, and Search avatar/wallpaper pick to 404. Fixed to emit canonical `/custom_asset/...`, added a plural `/custom_assets/{filename}` compatibility alias + `Cache-Control: no-cache` + MIME headers, and auto-healed any previously broken `/custom_assets/` URLs on config load.
* **✨ Universal Lightbox & Instant Visual Refresh (`avs/ui/media.js`, `avs/ui/search.js`, `ui_studio.html`):** Setting PFP/Wallpaper now works from **every** image source (Explorer, Search, Chat Media, Generated Images, Cropper), updates ALL chat-bubble avatars (including text-initial bubbles), prevents portrait aspect-ratio squishing via `ImageOps.fit`, raises default wallpaper opacity floor to `0.38` (slider up to `90%`), and syncs Settings Cropper previews immediately.

#### Included from `v7.10 — Lamppost`
* **💾 Modular Multimedia Explorer Revamp (`avs/ui/explorer_player.js`, `avs/ui/cloud.js`, `avs/cloud_files.py`):** Fixed the unclosed `try {` JS parse bug that disabled `cloud.js` & `telegram.js`, and rebuilt Explorer as a modular multimedia studio: **Docked Persistent Audio Player Bar** (playlist auto-advance, seek, loop, volume), **Video Studio Modal** (HTTP 206 byte-range seeking, 0.75x–2x speed, Picture-in-Picture, Prev/Next video), **Gallery Lightbox** (keyboard `←`/`→` cycling, instant lossless **Set as Avatar** & **Set as Wallpaper** with immediate live UI update, Send to Chat), **Inline Text/Code Editor** (`POST /api/cloud_files/save_text`, Anti-Ouroboros guarded), **Sorting** (`Name`, `Newest`, `Largest`, `Media Type`), **Inline Rename**, **Up/Refresh**, and live media count badges.
* **✈️ Telegram Mirror Fixed & Enhanced (`avs/ui/telegram.js`):** Fixed JS parsing, added automatic fresh `/status` fetch on open + **🔄 Refresh** button + live **Bot Connected/Configured** status pill, plus inline audio/image playback in mirrored threads.
* **🌐 Installed Chromium-Based Browser First + Default Browser Failsafe (`avs/platform_bridge.py`, `manager.py`):** Defaults cleanly to `system_chromium` (Chrome → Edge → Chromium → Vivaldi → Brave → Opera in quiet `--app=` mode, zero forced downloads & zero testing banners), automatically falling back to the OS **default browser** (Firefox/any) if no Chromium browser is installed. Optional `native_webview` & `ungoogled_chromium` remain selectable.
* **🛡️ Permanent Strict JavaScript Syntax Gate (`tests/smoke.py`):** Added a full JS tokenizer checking balanced `()`, `[]`, `{}`, strings, template literals, and `try/catch/finally` pairing across every `avs/ui/*.js` file and every inline `<script>` in `ui_studio.html`.

#### Included from `v7.9 — Lamppost`
* **🪟 Native `pywebview` Standalone Window + Optional Ungoogled Chromium & Firefox (`avs/desktop_client.py`, `avs/platform_bridge.py`, `manager.py`):** Replaced Google's Chrome for Testing (eliminating the 160 MB download, testing warning banner, and Windows 11 blank grey window bug permanently) with a native **BSD-3-Clause `pywebview`** desktop window (~0.2 MB, uses OS WebView2/WebKit, persistent localStorage, and native Win32 opacity + Win11 Mica/Acrylic). Also supports **Firefox** (zero Chromium) and optional open-source **Ungoogled Chromium** (`ungoogled-software/ungoogled-chromium-windows`).
* **🗜️ Built-In Headroom-Style Context Crusher Guardrail & Reversible CCR (`avs/context_crusher.py`):** Content-aware live-zone compression for noisy logs, tracebacks, and JSON payloads (50–80% smaller without touching AVS's locked KV-cache prefix!), storing exact untouched raw outputs under short 6-char IDs (`[CCR #a4f2]`) retrievable anytime via `vault.retrieve(ref_id, query='...')`. Toggleable in the **Guardrails Wall** (`context_crusher`).
* **🧠 Project-Scoped Memory (`vault.coder.remember` / `recall`) & Frontend Design Craft (`avs/coder.py`):** Scoped per-project architecture/decision memory (`coded_projects/<slug>/.avs_project_memory.json`, automatically excluded from `.zip` exports) plus a toggleable high-craft UI engineering prompt (`frontend_design_craft`) for HTML/CSS/JS builds.

#### Included from `v7.8 — Lamppost`
* **⚡ NVIDIA NIM, Cerebras, SambaNova & FCC Local Proxy in BYOK Vault (`assistant_server.py`, `ui_studio.html`):** 1-click provider templates for **NVIDIA NIM** (`https://integrate.api.nvidia.com/v1`), **Cerebras** (`https://api.cerebras.ai/v1`), **SambaNova** (`https://api.sambanova.ai/v1`), and **Local FCC Proxy** (`127.0.0.1:8082/v1`) directly in AVS's Smart API Waterfall & Key Ring.
* **🔌 Clean-Room Dual API Gateway (`avs/api_gateway.py` — `POST /v1/messages` & upgraded `POST /v1/chat/completions`):** 100% original stdlib protocol translator enabling **Claude Code, Cline, OpenCode, Aider, and VS Code** to route through AVS's Zero-Drop Waterfall & Local GGUFs with full Anthropic SSE (`message_start` → `thinking_delta` / `text_delta` / `input_json_delta` → `message_delta` → `message_stop`), OpenAI SSE, and full `tool_use` / `tool_result` round-trips.
* **🛡️ Waterfall Reliability Hardening (3 Real Bugs Caught & Fixed):** Auto-retries without `stream_options` if an upstream rejects it with HTTP 400, preserves `reasoning_content` / `reasoning` deltas from Nemotron/DeepSeek/Kimi models, honors `Retry-After` headers during multi-key rotation, and adds a 1-click **🧪 Test Gateway** conformance verifier (`POST /api/gateway/conformance_test`) plus Health Diagnostics Check #9.

#### Included from `v7.7 — Lamppost`
* **🔧 Launcher & Backend Deep Audit (6 Fixes):** Added `client_engine` (`portable_chromium` default) so Brave being installed no longer hijacks standalone app launches or pops up Brave welcome dialogs (plus pre-seeded `First Run` profile & quiet flags); fixed `/api/system/restart` port-bind race & console flash with a detached respawn helper updating `server.pid`/`server.port` & `server.log`; updated `/system/shutdown` to stop `DLNA_SERVER`, checkpoint SQLite WAL & clean PID/port files; persisted auto-recovered daemon ports in `stock_vault/server.port`; added 2 MB `server.log` rotation; and removed the final 2 `shell=True` subprocess calls from `assistant_server.py` (enforced permanently by `tests/smoke.py`).
* **🎨 Special Themes (`🌴 Vaporwave`, `🫧 Frutiger Aero`, `🧊 Crystal Glass`) & Native OS Window Transparency:** Added full atmospheric CSS themes (retro sunset scanlines/neon glow for Vaporwave; 2007 glossy translucent sky-to-grass specular glass for Frutiger Aero; smoked frosted glass for Crystal Glass) plus a live **Windows Desktop Window Opacity slider (65%–100%)** & **Windows 11 DWM Mica/Acrylic Titlebar** selector via Win32 `ctypes` (`POST /api/system/window_transparency`).

#### Included from `v7.6 — Lamppost`
* **💻 Coding Agent Workspace, Isolated Sandbox Tester & `.ZIP` Packager (`avs/coder.py`, `vault.coder.*`, `coder_project` tool):** Ask your companion to write single or multi-file code projects (Python, HTML/CSS/JS, CLI tools, utilities) in `coded_projects/<name>/`, automatically run AST + `py_compile` + JSON/HTML checks + isolated `unittest`/script execution (`shell=False` with hard timeout), pack into CRC/SHA-256-verified `.zip` archives, and render sleek inline **📦 Project Artifact Cards** right in chat (**⬇️ Download .ZIP** · **▶️ Test** · **✨ Live Preview** · **📂 Explorer**) — plus auto-sending packed `.zip` projects on Telegram and adding **📦 Save & .ZIP** to every fenced code block in chat!
* **⚡ Native NVIDIA Nemotron 3.5 Bolt E4B Support (`nvidia/NVIDIA-Nemotron-3.5-Bolt-E4B-4GB`):** Added 1-click download for `Nemotron-3.5-Bolt-E4B-Q4_K_M.gguf` (6.18 GB / ~4 GB active VRAM, 64K ctx) in both Studio `MODEL_BAG` and `manager.py` `QUICK_MODELS`, plus single-file 1-click download for its 992 MB `Nemotron-3.5-Bolt-E4B-mmproj-BF16.gguf` vision/audio projector, Gemma-4 KV-cache & system-prompt template recognition, and NVIDIA's official recommended sampling (`temperature=1.0`, `top_p=0.95`).
* **🐛 Known-Bug & Security Sweep:** Fixed instant chat-bubble avatar refresh targeting wrong class (`.msg-avatar` → `.avatar-circle`), fixed HTML/SVG auto-preview detection on escaped `&lt;html`/`&lt;svg` code blocks, upgraded `BOOT_SESSION_TOKEN` & `WORKBENCH_TOKEN` checks to constant-time `secrets.compare_digest()`, exposed `coded_projects/` in Explorer + Web & `manager.py` `.ZIP` backups, and added `vault.coder.*` + `vault.toggles()` to the isolated subprocess RPC shim.

#### Included from `v7.5 — Lamppost`
* **🌐 Sandboxed Live Proxy Mini-Browser + Smart Omnibox (`avs/web_explorer.py`, `avs/ui/search.js`):** Added SSRF-guarded `GET /api/web_search/proxy?url=...` so Live mode loads real sites like DuckDuckGo, Wikipedia, and docs without `X-Frame-Options` `refused to connect` errors while running inside an opaque-origin sandbox (`sandbox="allow-scripts allow-forms"`, zero AVS API access). Typing a query in the URL bar auto-triggers multi-engine search.
* **🔑 Auto-Recovering `X-AVS-Token` (`GET /api/auth/token`, `ui_studio.html`):** Open Studio windows now transparently refresh their security token if the backend restarts—preventing silent `403` failures across settings, explorer, and OTA routes.
* **🖥️ Auto-Wide Search / Explorer / Telegram + Zero Topbar Clipping (`avs/ui/composer.js`, `avs/ui/studio.css`):** Auto-hides the right Control Sidebar outside Chat (+330px space), preserves the crisp 16px SVG toggle button, eliminates clipped top-bar pills, tidies the Search engine/type bar, restores the Cloud preview Download button after Source Chip previews, and adds **🩺 1-Click Live System Health Diagnostics** (`GET /api/diagnostics/health_check`).

#### Included from `v7.4 — Lamppost`
* **🗺️ OpenStreetMap 403 Blocked Tiles Fixed Permanently (`avs/security.py`, `assistant_server.py`, `ui_studio.html`):** Switched `Referrer-Policy` from `no-referrer` to `strict-origin-when-cross-origin`, added OSM-compliant cached local tile proxy `GET /api/map_tile/{z}/{x}/{y}.png` (proper `User-Agent`, 7-day `stock_vault/tile_cache/` disk cache), and wired automatic Leaflet fallback so map pin-drop works across Portable Chromium, Firefox, and Brave shields.
* **⚙️ FastAPI Route Signature Hardening (9 Routes Fixed + Permanent Smoke Guard):** Replaced all `request: Request = None` and untyped `payload: dict = None` route signatures across OTA, Cloud Explorer, Media Downloader, and Portable Chromium endpoints with canonical `request: Request` and `Optional[dict] = Body(default=None)` (plus internal helpers), eliminating Pydantic/FastAPI 422 traps permanently.
* **🔒 Explorer LAN Isolation, Daemon Stability & Modal UI Polish:** Added `is_local_client` guards to all Cloud Explorer mutating routes (`mkdir`/`rename`/`delete`/`upload`/`to_lore`), closed parent `server.log` handle in `manager.py` after spawning the detached daemon, protected `.temp_cache` from cleanup while the daemon is live, fixed squished Settings modal header/tabs wrapping, synced modal live heartbeat, and enabled instant chat-bubble avatar refresh.

#### Included from `v7.3 — Lamppost`
* **🖥️ Standalone Portable Chromium Client + Zero-Console Detached Daemon (`avs/platform_bridge.py`, `manager.py`, `Launch.bat`):** Keep Firefox (or any browser) untouched! Auto-downloads official Google **Chrome for Testing** into `stock_vault/chromium/` for a chromeless standalone desktop window (or open in your default browser tab anytime). Server runs as a **detached background daemon** (`stock_vault/server.pid` + `server.log`) with zero lingering CMD window on Windows (`pythonw.exe`) and instant window reopen on relaunch, plus Steam-style pre-launch eternal self-updating.
* **💾 Computer-Wide Cross-Platform Multimedia Explorer (`avs/cloud_files.py`, `avs/ui/cloud.js`):** Browse Windows drives (`C:\`, `D:\`), macOS `/Volumes`, and Linux/Unix `/mnt` & `/media` right inside Studio (localhost-private by default) with media filter pills (**Images / Video / Audio / Docs**) and 1-click **👤 Set as Avatar**, **🌄 Set as Wallpaper**, **💬 Send to Chat**, and **📂 Open in File Explorer / Finder**.
* **🎬 Search Mini-Browser Multimedia Downloader & Grounded AI Overviews (`avs/web_explorer.py`, `avs/ui/search.js`):** Harvests images/video/audio from opened pages (`🎬 Media (N)` tray) and Image Search cards to save into `downloaded_media/` (included in Vault Cloud, DLNA & portable `.ZIP` exports/imports), send to Chat, or apply directly as Avatar/Wallpaper; AI Overviews now read top full pages in parallel.
* **🎛️ Full AI Prompt Self-Toggle Control (`vault.toggle`):** Tell your companion in plain English to switch speed presets, 4K/8K context, individual guardrails, live streaming vs. status updates, search engine, language, standalone app mode, background daemon, or DLNA/Cloud.

#### Included from `v7.2 — Lamppost`
* **🔄 Self-Updating Smart OTA (Bootstrapper Included):** Both **⚡ Smart Update** (`/update`) and **📦 Full Update Download** (`/update full`) now automatically update `Launch.bat`, `Launch.sh`, and `manager.py` alongside runtime files—protected by pre-flight Python AST/syntax verification, atomic swaps, and automatic `stock_vault/*.good` golden backups (opt-out checkbox available anytime).

#### Included from `v7.1 — Lamppost` Base
* **🏎️ Flagship Cockpit Chassis, Evergreen-Speed Hot Path & Guardrails Toggle Wall (`avs/security.py`, `avs/ui/studio.css`):** Sleek 48px single-row glass top bar with crisp 16px SVG iconography & floating Live Telemetry Popover (preserving 100% custom wallpaper/avatar/theme paintjob freedom); ultra-light zero-I/O `/heartbeat` polling during generation; O(1) token accumulation; VRAM-safe `4096` default context (`4K/8K/12K` selectable); **⚖️ Balanced (Default) / 🏎️ Evergreen Raw / 🛡️ Full Guardrails** speed presets + full **Guardrails Toggle Wall**; **Inline AI Source Chips** (web links, local files & Lore chunks) persisted under every reply; and zero-friction **Mainframe Security Hardening** (DNS-Rebinding `Host`/`Origin` guard, auto-injected per-boot `X-AVS-Token`, and SSRF protection).
* **🔎 Multi-Engine Search (Google, DuckDuckGo, Bing, Yahoo, Brave, Wikipedia) & Safe Mini-Browser (`avs/web_explorer.py`, `avs/ui/search.js`):** Real SERP results with favicons, Web/News/Images/Videos tabs, optional SearXNG & Brave API slots, 1-click `ddgs` installer/upgrader, collapsible cited **AI Overview**, and a locked-down sandboxed mini-browser + Clean Interactive Reader.
* **🔄 GitHub Version Checker & Full Update Download (`avs/updater.py`):** Read-only **`🔍 Check for Updates`** (`GET /api/ota/check`, `/checkupdate`, optional quiet startup check with `X-GitHub-Api-Version: 2026-03-10` & ETag `304` caching) comparing local vs. GitHub Releases, commits & file hashes, plus one-click **Smart Delta Update** and **📦 Full Update Download** (`POST /api/ota/full_download`, `/update full`, `manager.py` Update Center) that downloads the full GitHub archive, stages & verifies SHA-256 + Python AST syntax BEFORE touching live files, optionally updates the Bootstrapper (`Launch.bat`, `Launch.sh`, `manager.py`), and never touches user data.
* **🔍 Leo-Style Online Search Mode & Contained Mini-Browser (`avs/web_explorer.py`, `avs/ui/search.js`):** Live Web/News search with cited **AI Overview** (`[1]`, `[2]` source jump buttons), a contained small-scale browser letting you shuffle through pages (`◀ Prev` / `Next ▶`), follow links inside a clean reader (works even on `X-Frame-Options`-blocked sites) or raw iframe, attach pages straight to chat, or click **↗️ Default Browser**.
* **⚡ Status-First Replies, Prominent Stream Toggle, Telegram `/cancel` & Windows-Style Config Search:** Defaults to crisp `Thinking...` / `Generating response...` status cards instead of sluggish token crawling (with a prominent **📋 Status / 🌊 Stream** pill in both the Governor card and Composer), adds non-blocking mid-generation Telegram **`/cancel`** (with `"Press /cancel to stop generation."` & inline button), adds a **Windows-style Config Search Bar** across all Studio Settings tabs, and guarantees 100% custom data parity (`telegram_stickers.json`, `custom_skills.json`, `custom_tools/`, `vault_files/`, full-res `chat_media/`) in both Web & `manager.py` `.ZIP` exports/imports.
* **Modern Flagship UI (`avs/ui/`):** Modular zero-build vanilla JS/CSS layer introducing a **Brave Leo-style floating glassmorphic composer** over your custom wallpaper, **`/` Quick Actions &amp; custom `/skills`** (`+ New`), unified **`📎`** media popover, inline multi-file thumbnail staging, full-window drag-and-drop &amp; `Ctrl+V` paste, collapsible desktop Studio Controls drawer, and interactive zero-manual walkthrough cards.
* **Lossless Full-Res Media &amp; Lightbox:** Untouched full-resolution chat &amp; generated images persisted in `/custom_assets/chat_media/` and SQLite across reloads, zoomable full-screen **Media Lightbox**, hi-DPI **`512×512`** Avatar &amp; **`1920×1080+`** Wallpaper croppers, plus **✨ Use Original** lossless bypass.
* **☁️ Vault Cloud &amp; 📺 Toggleable DLNA/UPnP (`avs/cloud_files.py`, `avs/dlna_server.py`):** Built-in Nextcloud-style LAN file server with Grid/List views, custom PC folder mounts, true **HTTP `206` Byte-Range** streaming for iOS Safari / Android Chrome / VLC, `.m3u` playlists, and a pure-Python **DLNA / UPnP Media Server** (`ssdp:alive` / `ssdp:byebye`) for **Roku Media Player &amp; VLC**—toggleable from UI, Telegram, `manager.py`, or directly by the AI (`vault.toggle("dlna_enabled", True/False)`).
* **✈️ Telegram Hub Overhaul:** Guided 3-step setup (`Test &amp; Connect` via `getMe`, 1-click `Detect My Chat ID`), separated **✈️ Telegram Read-Only Mirror** (+ **↗️ Fork to Web Chat**), **Argo-style compact paginated inline menu &amp; multi-thread chat switcher** (`editMessageText` in-place), 4-second context-aware `sendChatAction` animation heartbeat (`typing`, `upload_photo`, `upload_document`, `record_voice`), emotion-mapped **Telegram Stickers** (`getStickerSet` pack import, `/addsticker <mood>`, anti-spam cooldown), and inbound photo/document/lore drops.
* **🧰 Robust Filesystem, App Relocation &amp; Smarter Workbench (`avs/fs_ops.py`, `avs/introspect.py`):** Multi-threaded `robocopy`/`rsync` cross-drive copy/move, Recycle Bin trash, `relocate_app` with NTFS `mklink /J` junctions &amp; Windows PowerShell `.lnk` shortcut creator/rewriter, background job tracking, plus `vault.inspect()`, `vault.api_probe()`, and automatic nested signature/method hints on Workbench errors.
* **⚡ Evergreen-Speed Hot Path &amp; Cloud Lore Sync (`avs/cloud_sync.py`):** Native FP16 KV decode (`flash_attn=False`, `kv_cache_q8=False` defaults + config auto-heal), ~2.2 KB lean Operator prompt, static KV prefix lock, post-turn background memory sync, Gear 1 Reflex fast-path, Nextcloud/WebDAV + Google Drive + 1-click URL pull into `/priority_pdfs`, searchable `⌨️ Commands` tab, and custom `release_emblem.svg`.

<details>
<summary><strong>🦋 v6.0 – v6.8 — Bluesky (Modular Runtime, Guardrails, AT Protocol &amp; i18n)</strong></summary>

* Split runtime into modular `avs/` engines (`contracts`, `memory_graph`, `referee`, `tool_registry`, `bridges`, `turn_pipeline`, `model_polish`, `language_tools`, `manual_assets`).
* Added **Bluesky AT Protocol Bridge** (300-char post publishing &amp; optional mention auto-reply).
* Added **Background Memory Compactor &amp; 1-hop Keyword Mind-Map** (`AetherMemoryCompactor` with `active = 1` deduplication/superseding).
* Added **Guardrail Blender**, Lore Attribution Referee, and **Model-Agnostic Polisher** preserving Roleplay voice while keeping Assistant mode grounded.
* Added **Universal EN/ES Localization** (`locales/en.json`, `locales/es.json`), **Lore-Safe Offline Spellcheck** (`pyspellchecker` + `langid`), **Argos Translate** portable offline packs (`models/translate/`), and illustrated bilingual Visual Manual + 4-page vector PDF.
* Upgraded **User Profile Card** with OpenStreetMap/Leaflet pin-drop &amp; auto-cycling Pinned Facts rotator; removed deprecated `Manager.ps1` and `Windows_Defender_Patch.bat`.

</details>

<details>
<summary><strong>🌲 v5.0 – v5.6 — Evergreen (3-File Bootstrapper, SpecPulse &amp; Mobile/Telegram)</strong></summary>

* Introduced the permanent **3-File Bootstrapper** (`Launch.bat`, `Launch.sh`, `manager.py`) with auto-hydration, Stock Offline Vault, and SHA-256 GitHub OTA updates.
* Built **SpecPulse** 60-FPS PCB hardware telemetry monitor with true 64-bit Windows Registry VRAM detection and isolated CPU/RAM/Storage benchmark reactor.
* Added responsive mobile drawers (swipe-to-close + backdrop), integrated **Web Terminal &amp; 1-Click OTA Reload**, **Idle Sleep** automatic RAM/VRAM model unloading (`/unload`, `/wake`, `/sleep`), and native Telegram `/` slash commands + inline control panel.

</details>

<details>
<summary><strong>🏗️ v3.0 – v4.20 — Foundation &amp; Studio Core</strong></summary>

* Built **Two-Gear Adaptive Router** (Gear 1 Reflex vs. Gear 2 Deep), **Live Python Workbench (`vault.*`)** with killable subprocess isolation and Safe Auto vs. Full PC trust tiers, and hot-reload `custom_tools/` plugins.
* Added **Zero-Drop Smart API Waterfall** with rotating BYOK Key Rings, **OpenAI `/v1`** &amp; **MCP `/mcp`** servers, **Gemma 4** starter presets, **OSWorld** desktop agent, 5-tier zero-key web/news search, Spotify bridge, offline **Kokoro-ONNX TTS** &amp; **Whisper STT**, Anti-Ouroboros staged Self-Heal, official `aethervault_logo.svg`, and 1-file portable `.ZIP` workspace migration.

</details>

---

<a id="transparency"></a>
## 🛡️ Privacy, Transparency &amp; Disclaimer

AetherVault Studio is built to be **100% yours**.

* **Zero Telemetry &amp; No Phone-Home:** There are **no** analytics, tracking pixels, crash reporters, or hidden connections back to the creator (`EnZeeeRu`). Your chats, memories (`memory_core.db`), profile card, models, Vault Cloud files, and custom tools stay strictly on your local machine.
* **Transparent Network Access:** The only outbound network requests the app ever makes are the ones **you** explicitly trigger or configure—such as downloading models from Hugging Face, running `/update` against this public GitHub repo, using live web/weather search, or connecting your own BYOK API keys / Spotify / Telegram / Bluesky. Flip **Offline Mode** ON in the Studio UI to cut all outbound network calls completely.
* **No Liability ("AS IS"):** Per the **MIT License**, this software is provided *"as is"*, without warranty of any kind. You are solely responsible for what you run and build with it.

---

<a id="license"></a>
## 📜 License &amp; Attribution

* **Source Code:** Licensed under the **[MIT License](LICENSE)**.
* **Branding, Artwork (`aethervault_logo.svg`, `release_emblem.svg`), Manual PDF &amp; Documentation:** Licensed under **[Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)](https://creativecommons.org/licenses/by-nc/4.0/)** — credit **Enzeru (`EnZeeeRu`)**; non-commercial use only.
* **Third-Party Packages &amp; Models:** All Python libraries, APIs, and downloaded `.gguf` weights remain the property of their respective authors and license holders.

<div align="center">
  <sub>Made with ❤️ in Argentina by <strong>Enzeru</strong>, in collaboration with Google Gemini.</sub>
</div>
