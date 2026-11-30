# AetherVault Studio Custom Tools (`custom_tools/` · *Talons* — v8.0.0 Aries)

Drop any `.py` file into this folder (filenames starting with `_` are ignored) to hot-load custom tools into AetherVault Studio.
Plugins can declare an optional `"codename"` inside `PLUGIN_META` to display a clean codename badge in **Settings → 🧩 Plugins & Custom Tools** and become searchable by codename.

## Pre-Cut Shipped Plugins
* **`council.py` (`🪶 Parliament` — Flagship Custom Tool)** — 5-agent debate plugin (`Pros`, `Cons`, `Expansionist`, `Outsider`, `Executor`) with Tier 1 `CONFIG_SCHEMA` popup, rolling brief compression, parallel API mode, live step telemetry, and Stop handling.
* **`ftp_drop.py` (`🪶 Courier`)** — Optional on-demand LAN FTP drop server for FileZilla / legacy TV boxes (0% CPU when off; secrets routed safely to `api_keys_vault.json`).
* **`_template_tool.py` (`🪶 Feather`)** — Copy-paste starter template.

## Verify Any Plugin (or Run the Full `Wings` Sweep)
```bash
python -m avs.tool_sdk test custom_tools/council.py
```
Inside AetherVault Studio, run **`/wings`** (or simply ask your companion to **"test yourself"**) to sandbox-verify every active plugin alongside core tools, `/v1` APIs, Vulkan VRAM (`Perch`), and `tests/smoke.py`.

See **[`../DEVELOPER_GUIDE.md`](../DEVELOPER_GUIDE.md)** for the complete guide, `CONFIG_SCHEMA` field table, and AI trigger playbook.
