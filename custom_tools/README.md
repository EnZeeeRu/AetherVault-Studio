# AetherVault Studio Custom Tools (`custom_tools/` · *Talons* — v8.0.0 Aries)

Drop any `.py` file into this folder (filenames starting with `_` are ignored) to hot-load custom tools into AetherVault Studio.
Plugins can declare **`"codename"`** and **`"tag"`** inside `PLUGIN_META` (and optional `tag="..."` on `@avs_tool(...)`) to wire themselves directly into:
* **The Composer `@` Command Palette** (under the scrollable **🧩 Custom Scripts** submenu) via `@<tag>`
* **Direct `/` Execution** in both **Chat** and **Web Terminal** via `/<codename> [args]` or `/tool <codename|tag> [args]`
* **Plugin Cards** in **Settings → 🧩 Plugins & Custom Tools** (`🪶 Codename`, `@tag`, and `/codename` pills)

## Pre-Cut Shipped Plugins
* **`council.py` (`🪶 Parliament` · `@council` · `/parliament`)** — Flagship 5-agent debate plugin (`Pros`, `Cons`, `Expansionist`, `Outsider`, `Executor`) with Tier 1 `CONFIG_SCHEMA` popup, rolling brief compression, parallel API mode, live step telemetry, and Stop handling.
* **`ftp_drop.py` (`🪶 Courier` · `@courier` · `/courier`)** — Optional on-demand LAN FTP drop server for FileZilla / legacy TV boxes (`status`, `start`, `stop`; 0% CPU when off; secrets routed safely to `api_keys_vault.json`).
* **`_template_tool.py` (`🪶 Feather` · `@feather` · `/feather`)** — Copy-paste starter template showing `PLUGIN_META["tag"]`, `codename`, `@avs_tool`, `CONFIG_SCHEMA`, and `self_test()`.

## Verify & Run Any Plugin
```bash
python -m avs.tool_sdk test custom_tools/council.py
```
Inside AetherVault Studio:
* **In Chat:** Type **`@`** (or click the **`@`** button beside `/`) to browse built-in commands + the scrollable **🧩 Custom Scripts** submenu, or run **`/parliament <topic>`** directly.
* **In Web Terminal:** Run **`/parliament <topic>`**, **`/courier status`**, **`/tool <codename|tag> [args]`**, or **`/wings`** to sandbox-verify every active plugin alongside core tools, `/v1` APIs, Vulkan VRAM (`Perch`), and `tests/smoke.py`.

See **[`../DEVELOPER_GUIDE.md`](../DEVELOPER_GUIDE.md)** for the complete SDK reference, `PLUGIN_META["tag"]` rules, `CONFIG_SCHEMA` field table, and AI trigger playbook.
