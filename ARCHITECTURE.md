# Architecture — AetherVault Studio (`v10.2.1 — Ether`)

AetherVault Studio uses a clean **4-module split** with independent Semantic Versions so human developers, fork maintainers, and compact local LLMs (4B–12B) can each reason about, update, or debug every layer independently:

```text
+-----------------------------------------------------------------------+
|  WINDSHIELD v1.0.0 (Official WMW Visualizer — "Where's My Windshield")|
|  ui_studio.html · avs/ui/* · avs/themes/* · custom_ui/<shell>/        |
|  Scrollable UEFI HUD · Theme Engine 2.0 · HF Gallery · Explorer 2.0   |
+-----------------------------------------------------------------------+
                                  |  HTTP / NDJSON SSE / X-AVS-Token
                                  v
+-----------------------------------------------------------------------+
|  ArVOS v1.0.0 (AetherVault OS — Agent Kernel & Policy Stage)          |
|  avs/kernel.py · avs/policy.py · avs/toolbox.py · avs/workbench.py    |
|  avs/model_gallery.py · avs/model_polish.py · avs/presets/*.json      |
|  ~250-token Dashboard · 7 Shallow Branches · S1->S2 Taint Guard       |
+-----------------------------------------------------------------------+
                                  |  10 Modular FastAPI Routers
                                  v
+-----------------------------------------------------------------------+
|  SPECPULSE v2.0.0 (Modular & Standalone Hardware Telemetry Engine)    |
|  avs/hardware_monitor.py · avs/specpulse_ui.py · specpulse_routes.py  |
|  60-FPS Living SVG · Vulkan/VRAM Diagnostics · python -m avs.specpulse_ui
+-----------------------------------------------------------------------+
                                  |  Mounted on Portable Host
                                  v
+-----------------------------------------------------------------------+
|  AVS RUNTIME v10.2.1 (Portable Engine Board & MYOF Foundation)        |
|  Launch.bat · Launch.sh · manager.py · assistant_server.py            |
|  avs/project_meta.py · avs/sqlite_wal.py · avs/strongbox.py           |
|  avs/file_hosts.py · avs/world_feeds.py · avs/job_queue.py            |
|  avs/workspace_rag.py · avs/mcp_bridge.py · avs/vram_guard.py         |
+-----------------------------------------------------------------------+
```

---

## 1. Plain-English Module Map (`avs/` & `MYOF/`)

| Module | Responsibility |
| :--- | :--- |
| `avs/project_meta.py` | **1-File Fork Identity & Independent Versions:** `AVS_RUNTIME_VERSION (10.2.1)`, `ARVOS_VERSION (1.0.0)`, `WINDSHIELD_VERSION (1.0.0)`, `SPECPULSE_VERSION (2.0.0)`, `UI_SHELL`, `GITHUB_REPO`, `UPSTREAM_RUNTIME_REPO`, dynamic `wmw.json` shell readout & multi-module boot banner. |
| `avs/kernel.py` | **ArVOS Kernel (`v1.0.0`):** ~250-token post-prefix KV-safe Dashboard, 7 shallow branches (`files`, `cloud`, `search`, `memory`, `manager`, `media`, `system`), progressive `toolbox.help()`, 1-line surgical self-repair hints, and `register_branch()`. |
| `avs/policy.py` | **Deterministic Policy Engine (PEP):** `chill` / `balanced` / `fortress` / `custom_experimental` profiles, secret denylist, canonical path jail, SSRF guard, outbound-share intent gate, and $S_1 \circ S_2$ compositional exfiltration taint tracker. |
| `avs/model_gallery.py` & `avs/model_polish.py` | **Hugging Face Everything Box:** 27 curated LLMs across 6 open-source ecosystems (`NVIDIA Nemotron 3.5`, `Google Gemma 4`, `Alibaba Qwen 3.5`, `DeepSeek`, `Mistral/Devstral`, `Meta Llama`), live HF Hub search, local Image/LoRA (`.safetensors` + `/models/loras/`) & 7 Music/Audio engines. |
| `avs/hardware_monitor.py` & `avs/specpulse_ui.py` | **SpecPulse (`v2.0.0`):** 64-bit Windows Registry VRAM reader, living SVG hardware dashboard, Vulkan diagnostics, CPU/disk benchmark, and 100% stdlib standalone server (`python -m avs.specpulse_ui --port 8090 --open`). |
| `avs/theme_kit.py` | **Theme Engine 2.0:** 12 stock themes + drop-in `custom_themes/`, Window Shapes (`editorial_pill`, `sharp_bevel`, `glossy_aero`, `flat_holo`, `neon_chamfer`), Editorial/Bubble chat layouts, and OWASP-sanitized SVG backdrops. |
| `avs/file_hosts.py` | **11-Host File Engine (Explorer 2.0):** Ephemeral drops (`Gofile`, `Litterbox`, `Pixeldrain`, `storage.to`, `Filebin`, `BuzzHeavier`, `Catbox`, `tmpfiles`) + 2-way mounts (`1Fichier`, pure-stdlib SigV4 `S3`, RFC 4918 `WebDAV`) backed by Strongbox-sealed `stock_vault/file_hosts.db`. |
| `avs/world_feeds.py` | **World Pulse OSINT:** 0%-idle-CPU, TTL-cached public telemetry (`USGS Quakes`, `CelesTrak Satellites`, `adsb.fi Flights`, `GDELT 2.0 Events`, `Open-Meteo Weather`) + source-owner credits. |
| `avs/workspace_rag.py` | **Isolated Per-Workspace RAG & Master Presets:** FTS5/BM25 isolated per-workspace SQLite stores + 5 cascading stock Master Presets (`avs/presets/*.json`) + 1-click Reset. |
| `avs/strongbox.py` | **AES-256-GCM Strongbox:** Password + optional TOTP 2FA (with 100% stdlib pure-Python ISO/IEC 18004 QR SVG fallback) sealing keys, `memory_core.db`, `job_queue.db`, `vt_cache.db`, `file_hosts.db`, and `workspaces/*/rag_index.db`. |
| `avs/error_hub.py` | **Ticketed Error Hub & Opt-In Bug Reporter:** Deterministic `AVS-TKT-*` IDs, secret scrubbing, `mailto:`, pre-filled GitHub Issues, optional BYOK SMTP, and zero-secret Cloudflare Worker relay (`deploy/bug_report_worker.js`). |
| `avs/routers/` | **10 Modular FastAPI Routers:** `strongbox_routes`, `mcp_routes`, `workspace_routes`, `vram_routes`, `tree_routes`, `jobs_routes`, `error_ticket_routes`, `file_hosts`, `world_routes`, **`specpulse_routes`**. |
| `MYOF/` & `MYOF_MANUAL.md` | **Make Your Own Fork Kit:** Self-contained 22-file Mini-Runtime Starter (`myof_manager.py`, `myof_runtime.py`, bundled `ArVOS v1.0.0`, `SpecPulse v2.0.0`, `Hello WMW` 4-layer canary debugger) + full exposed-wires manual. |

---

## 2. Dual-Model Local Architecture & 4-Layer Fault Isolation

* **Dual-Model Local Pairing:** Tuned out of the box for **NVIDIA Nemotron-3.5-Bolt-E4B** (`Q4_K_M`, `temp=1.0`, `top_p=0.95`, `top_k=64`) for tools/coding + **Google Gemma 4 E4B / Uncensored** for general chat & roleplay, backed by `avs/vram_guard.py`'s **RAM Warm Standby Preloader**.
* **4-Layer Live Diagnostic Probe (`GET /api/system/layer_health`):** Independently verifies **`runtime`**, **`arvos`**, **`windshield`**, and **`specpulse`** in a single call—returning `ALL_LAYERS_OK` or pinpointing the exact `fault_layers` array.

---

## 3. Contract & Verification Gates

* **RPC Contracts:** `avs/schemas/rpc_contracts.json` is the single source of truth for all **82** `/workbench/rpc` methods, **22** error codes, and auto-generated `avs/ui/rpc_contracts.js` + `avs/schemas/rpc_contracts.d.ts`.
* **Dotfile-Free Integrity Manifest:** `manifest.json` tracks SHA-256 checksums for every managed runtime file (`0` hidden dotfiles so GitHub web uploads stay 100% hash-consistent) plus `modules` independent versions and optional Ed25519 `manifest.sig`.
* **Verification Suites:** `tests/smoke.py` (7 gates), `tests/test_v10_integration.py` (8 pillars), `tests/test_v9_integration.py`, `tests/test_dirty_upgrade.py`, and `python -m avs.specpulse_ui --self-test`.
