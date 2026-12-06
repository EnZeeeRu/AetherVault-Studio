# Architecture — AetherVault Studio (`v10.0.0 — Ether`)

AetherVault Studio uses a clean three-layer split so human developers, fork maintainers, and compact local LLMs (4B–12B) can each reason about the system without friction:

```text
+-----------------------------------------------------------------------+
|  WINDSHIELD (WMW Visualizer — "Where's My Windshield")                |
|  ui_studio.html · avs/ui/* · custom_ui/<shell>/ (arvos_client.js)     |
|  Browser Cockpit · Explorer 2.0 · World Pulse OSINT · SpecPulse HUD   |
+-----------------------------------------------------------------------+
                                  |  HTTP / NDJSON SSE / X-AVS-Token
                                  v
+-----------------------------------------------------------------------+
|  ArVOS (AetherVault OS — Agent Stage)                                 |
|  avs/kernel.py · avs/policy.py · avs/toolbox.py · avs/workbench.py    |
|  avs/presets/*.json · avs/legacy_compat.py (removable deprecated door)|
|  ~250-token Dashboard · 7 Shallow Branches · S1->S2 Taint Guard       |
+-----------------------------------------------------------------------+
                                  |  Modular FastAPI Routers (9)
                                  v
+-----------------------------------------------------------------------+
|  AVS (AetherVault Studio — Portable Engine Board)                     |
|  Launch.bat · Launch.sh · manager.py · assistant_server.py            |
|  avs/project_meta.py · avs/sqlite_wal.py · avs/strongbox.py           |
|  avs/file_hosts.py · avs/world_feeds.py · avs/job_queue.py            |
|  avs/workspace_rag.py · avs/mcp_bridge.py · avs/vram_guard.py         |
+-----------------------------------------------------------------------+
```

---

## 1. Plain-English Module Map (`avs/`)

| Module | Responsibility |
| :--- | :--- |
| `avs/project_meta.py` | **1-File Fork Identity:** `PROJECT_NAME`, `OS_NAME`, `UI_NAME`, `UI_SHELL`, `GITHUB_REPO`, `SUPPORT_EMAIL`, `BUG_REPORT_RELAY_URL`, `OTA_SIGNING_PUBKEY_B64`. |
| `avs/kernel.py` | **ArVOS Kernel:** ~250-token `[ArVOS | Ether v10.0.0]` Dashboard (post-prefix KV-safe), 7 shallow branches (`files`, `cloud`, `search`, `memory`, `manager`, `media`, `system`), progressive `toolbox.help()`, 1-line surgical self-repair hints, and `register_branch()`. |
| `avs/policy.py` | **Deterministic Policy Engine (PEP):** `chill` / `balanced` / `fortress` / `custom_experimental` profiles, secret denylist, canonical path jail, SSRF guard, outbound-share intent gate, and $S_1 \circ S_2$ compositional exfiltration taint tracker. |
| `avs/legacy_compat.py` | **Quarantined Deprecated Door:** Translates legacy `vault.*` calls onto native `ArVOSKernel` (`toolbox.<branch>.<method>`) with zero policy bypass seams. Invisible to the LLM. |
| `avs/file_hosts.py` | **11-Host File Engine:** Ephemeral drops (`Gofile`, `Litterbox`, `Pixeldrain`, `storage.to`, `Filebin`, `BuzzHeavier`, `Catbox`, `tmpfiles`) + 2-way mounts (`1Fichier`, pure-stdlib SigV4 `S3`, RFC 4918 `WebDAV`) backed by `stock_vault/file_hosts.db` (Strongbox-sealed). |
| `avs/world_feeds.py` | **World Pulse OSINT:** 0%-idle-CPU, TTL-cached public telemetry (`USGS Quakes`, `CelesTrak Satellites`, `adsb.fi Flights`, `GDELT 2.0 Events`, `Open-Meteo Weather`) + source-owner credits. |
| `avs/workspace_rag.py` | **Isolated Per-Workspace RAG & Master Presets:** FTS5/BM25 isolated per-workspace SQLite stores + 5 cascading stock Master Presets (`avs/presets/*.json`) + 1-click Reset. |
| `avs/strongbox.py` | **AES-256-GCM Strongbox:** Password + optional TOTP 2FA vault sealing keys, `memory_core.db`, `job_queue.db`, `vt_cache.db`, `file_hosts.db`, and `workspaces/*/rag_index.db`. |
| `avs/error_hub.py` | **Ticketed Error Hub & Opt-In Bug Reporter:** Deterministic `AVS-TKT-*` IDs, secret scrubbing, `mailto:`, pre-filled GitHub Issues, optional BYOK SMTP, and zero-secret Cloudflare Worker relay (`deploy/bug_report_worker.js`). |
| `avs/routers/` | **9 Modular FastAPI Routers:** `strongbox_routes`, `mcp_routes`, `workspace_routes`, `vram_routes`, `tree_routes`, `jobs_routes`, `error_ticket_routes`, `file_hosts`, `world_routes`. |

---

## 2. Dual-Model Local Architecture (Zero VRAM Thrashing)

ArVOS is tuned out of the box for a complementary **dual-model local pairing** (~4 GB VRAM active footprint each) backed by `avs/vram_guard.py`'s **RAM Warm Standby Preloader**:

- **Tools, Coding & Automation Specialist:** **NVIDIA Nemotron-3.5-Bolt-E4B** (`Q4_K_M`, official `temp=1.0`, `top_p=0.95`, `top_k=64`) — pinned to `pc_operator` and `cloud_research` presets.
- **General Chat, Roleplay & Lore Specialist:** **Google Gemma 4 E4B** (`gemma-4-E4B-it` for `everyday_companion`, **Gemma-4-E4B Uncensored** for `roleplay_lore` with `chill` policy and PC/Cloud tools locked out).

---

## 3. Contract & Verification Gates

- **RPC Contracts:** `avs/schemas/rpc_contracts.json` is the single source of truth for all **78** `/workbench/rpc` methods, **22** error codes, and auto-generated `avs/ui/rpc_contracts.js` + `avs/schemas/rpc_contracts.d.ts`.
- **Integrity Manifest:** `manifest.json` tracks SHA-256 checksums for every managed file (plus optional Ed25519 `manifest.sig` verification in `avs/updater.py`).
- **Verification Suites:** `tests/smoke.py` (7 gates), `tests/test_v10_integration.py` (8 pillars), `tests/test_v9_integration.py`, and `tests/test_dirty_upgrade.py`.
