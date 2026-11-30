# ♈ AetherVault Studio `v8.0.0 — Aries` Developer Guide
### *"Any Owl Can Build a Tool — And Make AVS Poke It Reliably"*

AetherVault Studio's **Aries Plugin SDK** (`avs/tool_sdk.py`) lets any Python developer drop a single `.py` file into [`custom_tools/`](custom_tools/README.md) and immediately get:
1. **Automatic discovery & hot-reload** into `UNIFIED_TOOL_REGISTRY` and `vault.plugins.<module>`.
2. **Automatic JSON parameter schemas** derived directly from your Python type hints.
3. **A native, theme-matched Settings Popup** (`Settings → 🧩 Plugins & Custom Tools → ⚙️ Configure`) with zero HTML/JS required.
4. **Safe `ToolResult` envelopes** so exceptions never crash a chat turn or leak raw stack traces.
5. **1-command isolated sandbox verification** before touching live runtime (`python -m avs.tool_sdk test custom_tools/<file>.py`).

---

## 1. 5-Minute Quickstart

1. Copy [`custom_tools/_template_tool.py`](custom_tools/_template_tool.py) to `custom_tools/dice_oracle.py` *(files starting with `_` are ignored by the auto-loader)*.
2. Add `PLUGIN_META`, optional `CONFIG_SCHEMA`, `@avs_tool(...)`, and an offline `self_test()`:

```python
from avs.tool_sdk import avs_tool, get_vault

PLUGIN_META = {
    "title": "Dice & Oracle",
    "codename": "Oracle",
    "tag": "dice",
    "version": "1.0.0",
    "author": "Your Handle",
    "icon": "🎲",
    "category": "roleplay",
    "description": "Roll RPG dice cleanly inside chat, Telegram, or Python Workbench.",
}

CONFIG_SCHEMA = [
    {"key": "default_sides", "type": "slider", "label": "Default Dice Sides", "min": 4, "max": 100, "step": 1, "default": 20},
]

@avs_tool(
    name="roll_dice",
    description="Roll N dice with S sides and return individual rolls plus total. Call whenever the user asks to roll dice.",
    trust_tier="safe_auto",
    aliases=("dice", "roll"),
    category="roleplay",
    timeout=15,
    tag="dice",
)
def roll_dice(count: int = 1, sides: int = 0, vault=None) -> dict:
    import random
    v = vault or get_vault()
    cfg = v.plugin_config("dice_oracle") if (v and hasattr(v, "plugin_config")) else {}
    s = max(2, int(sides or cfg.get("default_sides") or 20))
    n = max(1, min(20, int(count or 1)))
    rolls = [random.randint(1, s) for _ in range(n)]
    return {
        "ok": True,
        "rolls": rolls,
        "total": sum(rolls),
        "summary": f"Rolled {n}d{s}: {rolls} (Total: {sum(rolls)})",
    }

def self_test() -> str:
    res = roll_dice(count=2, sides=6)
    assert res["ok"] and len(res["rolls"]) == 2
    return "DICE_ORACLE_OK"
```

3. Verify offline in an isolated subprocess:
```bash
python -m avs.tool_sdk test custom_tools/dice_oracle.py
```
4. Load live (zero restart needed): open **Settings → 🧩 Plugins & Custom Tools** and click **🔄 Rescan custom_tools/**, or type `/plugins reload` in Web Terminal.

---

## 2. Anatomy of an Aries Plugin

### `PLUGIN_META` (Optional Dict — Developer Custom `tag` & `codename`!)
Controls how your plugin card renders inside **Settings → 🧩 Plugins & Custom Tools** and how users invoke it from Chat or Web Terminal:
* `title`, `version`, `author`, `icon`, `category`, `description`
* `codename` — Optional short badge shown as `🪶 <Codename>` on the plugin card and automatically wired as a direct **`/<codename> [args]`** execution command in both Chat and Web Terminal (e.g., `/parliament <topic>` for `council.py`, `/courier status` for `ftp_drop.py`, `/feather` for `_template_tool.py`).
* `tag` — Optional developer-defined command tag (normalized lowercase `[a-z0-9_-]`) that registers your script under **`@<tag>`** in the Composer **`@` Command Palette** (inside the scrollable **🧩 Custom Scripts** submenu) and as `/<tag>`. Defaults cleanly to `codename.lower()` or the filename stem if omitted.

### `@avs_tool(...)` Decorator Options
| Parameter | Default | Purpose |
| :--- | :--- | :--- |
| `name` | function name | Canonical tool name registered in `UNIFIED_TOOL_REGISTRY`. |
| `description` | docstring | **Critical for AI triggering:** write a crisp 1-sentence *"What it does + when to call it"* description. |
| `trust_tier` | `"safe_auto"` | `"safe_auto"` for read-only/safe utilities; `"full_pc"` for host OS/network-server actions. |
| `aliases` | `()` | Short alternate names the AI might guess (e.g., `("council", "debate")`). |
| `category` | `"custom"` | Keyword bucket searched by `vault.toolbox.search("keyword")`. |
| `timeout` | `15` | Execution ceiling in seconds (`5`–`300`; raise for multi-round LLM tools like `council.py`). |
| `tag` | `""` | Optional per-tool `@<tag>` / `/<tag>` trigger for multi-tool plugins (defaults to `PLUGIN_META["tag"]` for single-tool scripts). |

### Tier 1 Declarative `CONFIG_SCHEMA` Popup Fields
Declare a `CONFIG_SCHEMA = [...]` list to automatically generate a **⚙️ Configure** popup in Studio:

| `type` | Extra Props | Storage Location |
| :--- | :--- | :--- |
| `text` / `textarea` | `placeholder`, `default` | `custom_tools_config.json` *(auto-included in `.ZIP` backups)* |
| `number` / `slider` | `min`, `max`, `step`, `default` | `custom_tools_config.json` |
| `toggle` | `default` (`True`/`False`) | `custom_tools_config.json` |
| `select` | `options` (`["a", "b"]` or `[{"value", "label"}]`) | `custom_tools_config.json` |
| `model_picker` | `default` *(auto-lists installed local GGUFs + pins)* | `custom_tools_config.json` |
| `folder_picker` | `default` | `custom_tools_config.json` |
| `secret` | Masked password input in UI | **`api_keys_vault.json`** *(masked in UI; excluded from `.ZIP` backups by default)* |

---

## 3. Using the `vault` SDK Context Safely

Accept `vault=None` as a parameter **or** call `from avs.tool_sdk import get_vault` (which works whether invoked via `vault.call_tool(...)`, `<tool_call>`, or direct `vault.plugins.<file>.<func>()`):

* **`vault.plugin_config("<filename_stem>")`** — merged defaults + user-saved values (with secrets resolved at runtime).
* **`vault.complete(prompt, system="", max_tokens=256, role="auto", model_hint="", temperature=0.72)`** — lock-safe sub-LLM completion routed through the active local model pool or Smart API.
* **`vault.emit_step("🏛️ Working...")`** — pushes live phase updates to the Web UI trace and Telegram status bar.
* **`vault.stop_requested()`** — returns `True` if the user clicked **⏹️ Stop** so multi-step loops exit cleanly.
* **`vault.brain_is_parallel_safe()`** — returns `True` when Smart API / Hybrid is active and concurrent calls are safe.
* **`vault.toolbox.search("keyword")` & `vault.toolbox.schema("tool_name")`** — lazy discovery helpers so 4B models stay sharp inside 4K/8K context windows.

---

## 4. How to Make AVS Poke & Trigger Your Tool Successfully

Understanding how AetherVault Studio connects your Python function to the running AI guarantees it works on the first try:

### A. Five Ways AVS Invokes Your Plugin
0. **Direct `@<tag>` Command Palette & `/<codename>` Execution (Zero LLM Guesswork!):**
   * Type **`@`** in Chat (or click the **`@`** button beside `/`) to pick your script from the scrollable **🧩 Custom Scripts** submenu (`@council <topic>`, `@courier status`, `@dice 2`), **or** type **`/<codename> [args]`** (`/parliament <topic>`, `/oracle 2`, `/tool oracle 2`) in **Chat or Web Terminal**.
   * AVS automatically routes directly to Operator Mode, maps plain text or JSON `{...}` onto your declared parameter schema, executes the plugin deterministically, and feeds the real output straight into synthesis!
1. **Recommended (Python Workbench via `vault.call_tool`):**
   ```python
   print(vault.call_tool("roll_dice", {"count": 2, "sides": 20}))
   ```
   Returns your clean `summary` string, enforces `trust_tier`, wraps exceptions safely, and injects `vault` automatically.
2. **Direct Module Call (`vault.plugins.<file_stem>.<func>`):**
   ```python
   print(vault.plugins.dice_oracle.roll_dice(count=2, sides=20))
   ```
   Also injects the live `vault` bridge automatically via `get_vault()`.
3. **Lazy AI Discovery (Zero Prompt Bloat for 4B Models):**
   When the AI doesn't remember a custom plugin's exact signature, it searches first and inspects only the blade it needs:
   ```python
   print(vault.toolbox.search("dice"))
   print(vault.toolbox.schema("roll_dice"))
   ```
4. **Native Inline Tool Call (for Smart API / tool-calling models):**
   Models emitting `<tool_call>{"name": "roll_dice", "arguments": {"count": 2}}</tool_call>` are dispatched directly into `UNIFIED_TOOL_REGISTRY` (including all registered `aliases`).

### B. Deterministic Test Loop Before Chatting
1. **Verify syntax & `self_test()`:** `python -m avs.tool_sdk test custom_tools/my_tool.py`
2. **Verify registration in Web Terminal:** `/plugins reload` → confirm your plugin shows `ON | OK | tools: N`.
3. **Verify live execution without waking the LLM:** `/py print(vault.call_tool("roll_dice", {"count": 3, "sides": 6}))`
4. **Trigger naturally in Assistant mode (or via Torch Relay in Roleplay):** Ask *"Use my `roll_dice` tool to roll 3d6"* or *"Search your plugin toolbox for dice and roll 3d6."*

### C. Prompt-Engineering Your Plugin for 4B Local Models (Gemma 4 E4B & Nemotron Bolt E4B)
* **Write an action-oriented `description`:** Include the exact trigger phrase users say (e.g., *"Convene the 5-agent Council debate on any topic"*).
* **Keep parameters flat and defaulted:** Use simple `str`, `int`, `bool` args with sensible defaults so a 4B model never trips over nested JSON dicts.
* **Return a tight `"summary"` field (`< 1,500` chars):** Always return `{"ok": True, "summary": "...concise text...", ...}`. `vault.call_tool()` hands `"summary"` straight back to the model.
* **Compress between multi-step LLM rounds:** If your plugin calls `vault.complete()` repeatedly (see [`custom_tools/council.py`](custom_tools/council.py)), condense each wave into short bullets so 4K/8K context never overflows.
* **Always set HTTP timeouts (`timeout=10`) & return clean errors:** Return `{"ok": False, "error": "..."}` rather than hanging indefinitely.

---

## 5. Three Full Reference Recipes Included in `custom_tools/`

1. **Read-Only Starter Utility (`safe_auto`):** [`custom_tools/_template_tool.py`](custom_tools/_template_tool.py) — minimal `@avs_tool`, `CONFIG_SCHEMA`, and `self_test()`.
2. **Flagship Pre-Cut Custom Tool — The Council (`Parliament`, `safe_auto`, 240s timeout):** [`custom_tools/council.py`](custom_tools/council.py) — 5 orthogonal advisors (**Pros, Cons, Expansionist, Outsider, Executor**), Stage 1 + Stage 2 rolling briefs, parallel Smart API mode, dual-resident casting, live step telemetry, and Stop handling.
3. **Pre-Cut Host Service + Secret Vault (`Courier`, `full_pc` + `secret`):** [`custom_tools/ftp_drop.py`](custom_tools/ftp_drop.py) — gated behind `full_pc`, password stored masked inside `api_keys_vault.json`, 0% CPU when off.

*(Tip: Every active plugin you drop into `custom_tools/` is automatically picked up and sandbox-verified whenever you ask AVS to **"test yourself"** or run **`/wings`** in Web Terminal!)*

---

## 6. Quick Plugin Troubleshooting

| Symptom | Cause & Instant Fix |
| :--- | :--- |
| Plugin doesn't show up in **🧩 Plugins** | Filename starts with `_` (ignored by design) or has a Python syntax error. Run `python -m avs.tool_sdk test custom_tools/<file>.py`. |
| `Tool requires Full PC trust tier` | Tool uses `trust_tier="full_pc"` while Studio is in `safe_auto`. Switch **Workbench Trust → Full PC** or lower the tool's tier if it's read-only. |
| `vault` is `None` in standalone test | Expected during offline `self_test()`! Guard with `cfg = v.plugin_config("...") if v else {...}` or pass a mock vault (see `council.py`). |
| Secret field didn't update on Save | Leaving the masked `•••` placeholder untouched intentionally preserves the existing secret. Clear the input to remove or type a new value to overwrite. |
| Multi-step tool timed out | Increase `@avs_tool(..., timeout=240)` and check `vault.stop_requested()` between iterations. |
