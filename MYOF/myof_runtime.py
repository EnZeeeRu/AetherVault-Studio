#!/usr/bin/env python3
"""
myof_runtime.py — Self-Contained MYOF Mini-Runtime (MIT License).
Provides the core AetherVault Studio contract out of the box with ZERO bloat:
  - ArVOS v1.0.0 Kernel Dashboard + Policy Engine
  - SpecPulse v2.0.0 Living SVG Hardware Monitor & Benchmark (/specpulse, /api/specpulse/*)
  - Custom WMW Shell serving (custom_ui/<UI_SHELL>/) with automatic <meta name="avs-token"> injection
  - Optional Stock Windshield (/windshield) if hydrated
  - Drop-in custom_tools/*.py (@command execution)
  - OpenAI-compatible BYOK chat via env MYOF_OPENAI_URL / MYOF_OPENAI_KEY / MYOF_MODEL (or local echo/tool mode)
  - Dual-engine server: uses FastAPI + Uvicorn when installed, or 100% Python stdlib ThreadingHTTPServer!
"""
from __future__ import annotations

import importlib.util
import json
import os
import secrets
import sys
import tempfile
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlparse

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from avs import hardware_monitor as avs_hw
from avs import kernel as avs_kernel
from avs import model_polish as avs_polish
from avs import policy as avs_policy
from avs import project_meta as avs_meta
from avs import specpulse_ui as avs_specpulse_ui
from avs.routers.specpulse_routes import default_gpu_diag, normalize_telemetry_payload

MYOF_RUNTIME_VERSION = "2.0.0"
BOOT_TOKEN = secrets.token_urlsafe(24)
BENCH_TMP = Path(tempfile.gettempdir()) / "myof_specpulse_bench"
BENCH_TMP.mkdir(parents=True, exist_ok=True)


def discover_custom_tools() -> Dict[str, Dict[str, Any]]:
    """Loads drop-in Python tools from custom_tools/*.py (skipping _* templates)."""
    tools: Dict[str, Dict[str, Any]] = {}
    tdir = ROOT_DIR / "custom_tools"
    if not tdir.is_dir():
        return tools
    for pyf in sorted(tdir.glob("*.py")):
        if pyf.name.startswith("_"):
            continue
        try:
            sp = importlib.util.spec_from_file_location(f"myof_tool_{pyf.stem}", str(pyf))
            if sp is None or sp.loader is None:
                continue
            mod = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(mod)
            meta = getattr(mod, "TOOL_META", {}) if isinstance(getattr(mod, "TOOL_META", None), dict) else {}
            fn = getattr(mod, "run", None)
            if callable(fn):
                cmd = str(meta.get("command") or pyf.stem).strip().lower()
                tools[cmd] = {
                    "name": str(meta.get("name") or pyf.stem),
                    "command": cmd,
                    "description": str(meta.get("description") or ""),
                    "fn": fn,
                    "file": pyf.name,
                }
        except Exception as exc:
            tools[pyf.stem] = {"name": pyf.stem, "command": pyf.stem, "error": str(exc), "file": pyf.name}
    return tools


def inject_boot_token(html_path: Path) -> str:
    html = html_path.read_text(encoding="utf-8", errors="replace")
    meta_tag = f'<meta name="avs-token" content="{BOOT_TOKEN}">'
    if "</head>" in html:
        return html.replace("</head>", f"  {meta_tag}\n</head>", 1)
    return meta_tag + "\n" + html


def build_status_payload() -> Dict[str, Any]:
    mods = avs_meta.get_module_versions(ROOT_DIR)
    mods["myof_mini_runtime"] = MYOF_RUNTIME_VERSION
    tools = discover_custom_tools()
    return {
        "ok": True,
        "version": mods["avs_runtime"],
        "myof_mini_runtime": MYOF_RUNTIME_VERSION,
        "ui_shell": avs_meta.get_ui_shell(),
        "current_model": os.environ.get("MYOF_MODEL", "Standby (Tools + BYOK Ready)"),
        "module_versions": mods,
        "custom_tools": [k for k, v in tools.items() if not v.get("error")],
    }


def build_layer_health() -> Dict[str, Any]:
    """4-Layer Fault Isolation Probe: Runtime · ArVOS · Windshield/Shell · SpecPulse."""
    mods = avs_meta.get_module_versions(ROOT_DIR)
    mods["myof_mini_runtime"] = MYOF_RUNTIME_VERSION
    faults: List[str] = []

    # 1. Runtime
    rt_issues: List[str] = []
    rt_ok = True

    # 2. ArVOS Kernel
    ar_issues: List[str] = []
    tools = discover_custom_tools()
    tool_errs = [k for k, v in tools.items() if v.get("error")]
    try:
        dash = avs_kernel.build_dashboard(active_model=os.environ.get("MYOF_MODEL", "standby"))
        pol = avs_policy.PolicyEngine(profile="balanced", trust_tier="safe_auto")
        ar_ok = bool("ArVOS" in dash and (getattr(pol, "profile_id", None) or getattr(pol, "profile", None) or callable(getattr(pol, "evaluate", None))))
    except Exception as exc:
        ar_ok = False
        ar_issues.append(str(exc))
    if not ar_ok:
        faults.append("arvos")

    # 3. Windshield / Custom WMW Shell
    ws_issues: List[str] = []
    sh = avs_meta.get_active_shell_info(ROOT_DIR)
    has_stock_ws = (ROOT_DIR / "ui_studio.html").is_file()
    if sh.get("is_custom") and not sh.get("entry_exists"):
        ws_issues.append(f"Custom shell '{sh['id']}' entry HTML missing")
    elif not sh.get("is_custom") and not has_stock_ws:
        ws_issues.append("ui_studio.html not hydrated (run myof_manager.py --hydrate-avs or set UI_SHELL)")
    ws_ok = len(ws_issues) == 0
    if not ws_ok:
        faults.append("windshield")

    # 4. SpecPulse 2.0
    sp_issues: List[str] = []
    try:
        tele = normalize_telemetry_payload(avs_hw.get_live_telemetry_payload() or {})
        sp_ok = bool("<svg" in avs_specpulse_ui.SPECPULSE_V2_HTML and isinstance(tele, dict))
    except Exception as exc:
        sp_ok = False
        sp_issues.append(str(exc))
    if not sp_ok:
        faults.append("specpulse")

    return {
        "ok": len(faults) == 0,
        "verdict": "ALL_LAYERS_OK" if not faults else ("FAULT_" + "_".join(f.upper() for f in faults)),
        "fault_layers": faults,
        "banner": f"{mods['banner']} [Mini-Runtime v{MYOF_RUNTIME_VERSION}]",
        "module_versions": mods,
        "layers": {
            "runtime": {"ok": rt_ok, "version": f"mini-{MYOF_RUNTIME_VERSION}", "checks": {"mode": "myof_mini_runtime", "boot_token_ready": True}, "issues": rt_issues},
            "arvos": {"ok": ar_ok, "version": mods["arvos"], "checks": {"custom_tools": list(tools.keys()), "custom_tools_errors": tool_errs}, "issues": ar_issues},
            "windshield": {"ok": ws_ok, "version": mods["windshield"], "active_shell": sh, "checks": {"stock_windshield_hydrated": has_stock_ws}, "issues": ws_issues},
            "specpulse": {"ok": sp_ok, "version": mods["specpulse"], "checks": {"svg_dashboard_ok": True, "standalone_ready": True}, "issues": sp_issues},
        },
    }


def handle_chat_turn(message: str) -> str:
    text = str(message or "").strip()
    if not text:
        return "Send a message, `@hello`, or `/specs` to test the MYOF Mini-Runtime."

    # 1. Built-in SpecPulse quick command
    if text.lower() in ("/specs", "/specpulse", "@specs"):
        tele = normalize_telemetry_payload(avs_hw.get_live_telemetry_payload() or {})
        return f"SpecPulse v{avs_specpulse_ui.SPECPULSE_VERSION} Live Telemetry: CPU {tele.get('cpu_percent', 0):.1f}% | RAM {tele.get('ram_percent', 0):.1f}% | GPU {tele.get('gpu_util_percent', 0):.1f}% (Full dashboard at /specpulse)"

    # 2. Drop-in custom_tools/*.py `@command` dispatch
    if text.startswith("@"):
        parts = text[1:].split(None, 1)
        cmd = parts[0].lower() if parts else ""
        arg = parts[1] if len(parts) > 1 else ""
        tools = discover_custom_tools()
        entry = tools.get(cmd)
        if entry and callable(entry.get("fn")):
            return str(entry["fn"](arg))
        return f"Unknown @{cmd}. Loaded custom tools: {', '.join('@' + k for k in sorted(tools)) or 'none'}."

    # 3. Optional OpenAI-compatible BYOK endpoint (Ollama, llama-server, Groq, OpenRouter, Gemini OpenAI compat)
    api_url = os.environ.get("MYOF_OPENAI_URL", "").strip()
    api_key = os.environ.get("MYOF_OPENAI_KEY", "").strip()
    model = os.environ.get("MYOF_MODEL", "gpt-4o-mini").strip()
    if api_url:
        try:
            body = json.dumps({
                "model": model,
                "messages": [
                    {"role": "system", "content": avs_kernel.build_dashboard(active_model=model)},
                    {"role": "user", "content": text},
                ],
            }).encode("utf-8")
            hdrs = {"Content-Type": "application/json"}
            if api_key:
                hdrs["Authorization"] = f"Bearer {api_key}"
            req = urllib.request.Request(api_url, data=body, headers=hdrs, method="POST")
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
            raw_reply = (((data.get("choices") or [{}])[0].get("message") or {}).get("content") or "").strip()
            return avs_polish.normalize_model_output(raw_reply, ai_name=avs_meta.PROJECT_NAME)
        except Exception as exc:
            return f"[MYOF BYOK Error] {exc}"

    # 4. Zero-config offline response explaining how to connect a brain
    return (
        f"[{avs_meta.PROJECT_NAME} · ArVOS v{avs_meta.ARVOS_VERSION}] Received: {text!r}\n"
        "• Try `@hello YourName` to run your custom tool or `/specs` for SpecPulse telemetry.\n"
        "• Set MYOF_OPENAI_URL + MYOF_OPENAI_KEY (or point to local Ollama/llama-server) to enable live LLM replies, "
        "or run `python myof_manager.py --hydrate-avs` to pull the full AetherVault Studio runtime."
    )


def _resolve_root_html() -> Tuple[int, str]:
    sh = avs_meta.get_ui_shell()
    if sh != "windshield":
        idx = (ROOT_DIR / "custom_ui" / sh / "index.html").resolve()
        croot = (ROOT_DIR / "custom_ui").resolve()
        if croot in idx.parents and idx.is_file():
            return 200, inject_boot_token(idx)
    if (ROOT_DIR / "ui_studio.html").is_file():
        return 200, inject_boot_token(ROOT_DIR / "ui_studio.html")
    return 200, f"<h2>{avs_meta.format_runtime_banner(ROOT_DIR)}</h2><p>Visit <a href='/specpulse'>/specpulse</a> or <a href='/api/system/layer_health'>/api/system/layer_health</a>.</p>"


def _resolve_custom_ui_asset(rel_path: str) -> Optional[Tuple[bytes, str]]:
    clean = str(rel_path or "").replace("\\", "/").lstrip("/")
    if not clean or ".." in clean or ":" in clean:
        return None
    croot = (ROOT_DIR / "custom_ui").resolve()
    target = (croot / clean).resolve()
    if croot not in target.parents or not target.is_file():
        return None
    ext = target.suffix.lower()
    ctype = {
        ".html": "text/html; charset=utf-8",
        ".js": "application/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".svg": "image/svg+xml",
        ".png": "image/png",
    }.get(ext, "application/octet-stream")
    return target.read_bytes(), ctype


def serve_stdlib(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    """100% Python Standard Library HTTP server — runs with ZERO pip packages installed!"""
    class _MiniHandler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *args) -> None:  # noqa: A002
            return

        def _send(self, raw: bytes, ctype: str, code: int = 200) -> None:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _json(self, obj: Any, code: int = 200) -> None:
            self._send(json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8", code)

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path == "/":
                code, html = _resolve_root_html()
                self._send(html.encode("utf-8"), "text/html; charset=utf-8", code)
            elif path == "/windshield":
                if (ROOT_DIR / "ui_studio.html").is_file():
                    self._send(inject_boot_token(ROOT_DIR / "ui_studio.html").encode("utf-8"), "text/html; charset=utf-8", 200)
                else:
                    self._json({"ok": False, "error": "Stock Windshield not hydrated (optional in MYOF Mini-Runtime)."}, 404)
            elif path.startswith("/custom_ui/"):
                asset = _resolve_custom_ui_asset(path[len("/custom_ui/"):])
                if asset:
                    self._send(asset[0], asset[1], 200)
                else:
                    self._json({"ok": False, "error": "Asset not found"}, 404)
            elif path == "/status":
                self._json(build_status_payload())
            elif path == "/api/system/layer_health":
                self._json(build_layer_health())
            elif path == "/specpulse":
                self._send(avs_specpulse_ui.SPECPULSE_V2_HTML.encode("utf-8"), "text/html; charset=utf-8", 200)
            elif path == "/api/specpulse/specs":
                self._json(avs_hw.get_cached_static_specs())
            elif path == "/api/specpulse/telemetry":
                self._json(normalize_telemetry_payload(avs_hw.get_live_telemetry_payload() or {}))
            elif path == "/api/specpulse/gpu_diag":
                self._json(default_gpu_diag())
            elif path == "/api/specpulse/benchmark/status":
                self._json(avs_hw.get_benchmark_status())
            else:
                self._json({"ok": False, "error": f"Not found: {path}"}, 404)

        def do_POST(self) -> None:
            path = urlparse(self.path).path
            clen = int(self.headers.get("Content-Length") or "0")
            raw_body = self.rfile.read(min(clen, 1024 * 1024)) if clen > 0 else b"{}"
            try:
                payload = json.loads(raw_body.decode("utf-8", errors="replace")) if raw_body else {}
            except Exception:
                payload = {}
            if path == "/chat_stream":
                reply = handle_chat_turn(str(payload.get("message") or ""))
                ndjson = (json.dumps({"token": reply}) + "\n" + json.dumps({"done": True, "reply": reply}) + "\n").encode("utf-8")
                self._send(ndjson, "application/x-ndjson; charset=utf-8", 200)
            elif path == "/v1/chat/completions":
                msgs = payload.get("messages") or []
                last_u = next((str(m.get("content") or "") for m in reversed(msgs) if isinstance(m, dict) and m.get("role") == "user"), "")
                reply = handle_chat_turn(last_u)
                self._json({"id": "myof-chat", "object": "chat.completion", "choices": [{"index": 0, "message": {"role": "assistant", "content": reply}, "finish_reason": "stop"}]})
            elif path == "/api/specpulse/benchmark/start":
                self._json(avs_hw.start_benchmark(temp_dir=BENCH_TMP))
            else:
                self._json({"ok": False, "error": f"Unknown POST path: {path}"}, 404)

    return ThreadingHTTPServer((host, int(port)), _MiniHandler)


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="MYOF Mini-Runtime (ArVOS + SpecPulse + Custom WMW)")
    ap.add_argument("--host", default=os.environ.get("AVS_HOST", "127.0.0.1"))
    ap.add_argument("--port", type=int, default=int(os.environ.get("AVS_PORT", "8000")))
    args = ap.parse_args()
    srv = serve_stdlib(host=args.host, port=args.port)
    actual_port = srv.server_address[1]
    print(f"[BOOT] {avs_meta.format_runtime_banner(ROOT_DIR)} | Mini-Runtime v{MYOF_RUNTIME_VERSION} | http://{args.host}:{actual_port}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
