"""
custom_tools/_template_tool.py — Starter Template for AetherVault Studio v8.0.0 Aries Plugins.
Files starting with `_` are ignored by auto-loader. Copy and rename this file (e.g. `my_tool.py`)
to make AVS auto-detect and hot-load it immediately!
"""
from __future__ import annotations

from typing import Any, Dict
from avs.tool_sdk import avs_tool, get_vault

PLUGIN_META = {
    "title": "Starter Greeter Plugin",
    "codename": "Feather",
    "tag": "feather",
    "version": "1.0.0",
    "author": "Your Name",
    "icon": "🛠️",
    "category": "utility",
    "description": "Minimal copy-paste plugin showing @avs_tool, Tier 1 CONFIG_SCHEMA, and self_test().",
}

CONFIG_SCHEMA = [
    {"key": "greeting_prefix", "type": "text", "label": "Greeting Prefix", "default": "Hey there"},
    {"key": "uppercase", "type": "toggle", "label": "SHOUT MODE", "default": False},
]


@avs_tool(
    name="greet_user",
    description="Return a friendly customized greeting using this plugin's saved configuration.",
    trust_tier="safe_auto",
    aliases=("hello_plugin",),
    category="utility",
    timeout=15,
    tag="feather",
)
def greet_user(name: str = "Creator", vault: Any = None) -> Dict[str, Any]:
    v = vault or get_vault()
    cfg = v.plugin_config("my_tool") if (v and hasattr(v, "plugin_config")) else {"greeting_prefix": "Hey there", "uppercase": False}
    msg = f"{cfg.get('greeting_prefix', 'Hey there')}, {name}!"
    if cfg.get("uppercase"):
        msg = msg.upper()
    return {"ok": True, "summary": msg, "greeting": msg}


def self_test() -> str:
    out = greet_user("Owl")
    assert out.get("ok") and "Owl" in out.get("summary", "")
    return "TEMPLATE_SELF_TEST_OK"
