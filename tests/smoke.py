#!/usr/bin/env python3
"""
tests/smoke.py — Automated integrity & unit smoke suite for AetherVault Studio.
Runs with 100% Python standard library (zero external server needed).
"""
import ast
import hashlib
import json
import re
import py_compile
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def main() -> int:
    print("=== AetherVault Studio Automated Smoke Suite ===")

    # 1. Compile & AST-parse every Python file in root and avs/
    py_files = [ROOT / "manager.py", ROOT / "assistant_server.py"] + sorted((ROOT / "avs").glob("*.py"))
    for pf in py_files:
        assert pf.exists(), f"Missing required Python file: {pf}"
        py_compile.compile(str(pf), doraise=True)
        ast.parse(pf.read_text(encoding="utf-8"))
    import builtins as _bi
    _bi_names = set(dir(_bi)) | {"__file__", "__name__", "__doc__", "__package__", "__spec__", "__builtins__"}
    for pf in py_files:
        _tree = ast.parse(pf.read_text(encoding="utf-8"), filename=str(pf))
        _mdefs = set(_bi_names)
        for _n in _tree.body:
            if isinstance(_n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                _mdefs.add(_n.name)
            elif isinstance(_n, ast.Import):
                for _al in _n.names: _mdefs.add(_al.asname or _al.name.split(".")[0])
            elif isinstance(_n, ast.ImportFrom):
                for _al in _n.names:
                    if _al.name != "*": _mdefs.add(_al.asname or _al.name)
            else:
                for _s in ast.walk(_n):
                    if isinstance(_s, ast.Name) and isinstance(_s.ctx, ast.Store): _mdefs.add(_s.id)
                    elif isinstance(_s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): _mdefs.add(_s.name)
                    elif isinstance(_s, ast.Import):
                        for _al in _s.names: _mdefs.add(_al.asname or _al.name.split(".")[0])
                    elif isinstance(_s, ast.ImportFrom):
                        for _al in _s.names:
                            if _al.name != "*": _mdefs.add(_al.asname or _al.name)
                    elif isinstance(_s, ast.ExceptHandler) and _s.name: _mdefs.add(_s.name)
        def _chk_fn(_fn, _enc):
            _loc = set(_enc)
            for _a in list(_fn.args.posonlyargs) + list(_fn.args.args) + list(_fn.args.kwonlyargs): _loc.add(_a.arg)
            if _fn.args.vararg: _loc.add(_fn.args.vararg.arg)
            if _fn.args.kwarg: _loc.add(_fn.args.kwarg.arg)
            def _stores(_stmts):
                for _st in _stmts:
                    if isinstance(_st, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)): _loc.add(_st.name); continue
                    if isinstance(_st, ast.Import):
                        for _al in _st.names: _loc.add(_al.asname or _al.name.split(".")[0])
                    elif isinstance(_st, ast.ImportFrom):
                        for _al in _st.names:
                            if _al.name != "*": _loc.add(_al.asname or _al.name)
                    elif isinstance(_st, ast.ExceptHandler):
                        if _st.name: _loc.add(_st.name)
                        _stores(_st.body)
                    elif isinstance(_st, ast.If): _stores(_st.body); _stores(_st.orelse)
                    elif isinstance(_st, (ast.For, ast.AsyncFor)):
                        for _x in ast.walk(_st.target):
                            if isinstance(_x, ast.Name): _loc.add(_x.id)
                        _stores(_st.body); _stores(_st.orelse)
                    elif isinstance(_st, (ast.With, ast.AsyncWith)):
                        for _it in _st.items:
                            if _it.optional_vars:
                                for _x in ast.walk(_it.optional_vars):
                                    if isinstance(_x, ast.Name): _loc.add(_x.id)
                        _stores(_st.body)
                    elif isinstance(_st, ast.Try):
                        _stores(_st.body)
                        for _h in _st.handlers:
                            if _h.name: _loc.add(_h.name)
                            _stores(_h.body)
                        _stores(_st.orelse); _stores(_st.finalbody)
                    elif isinstance(_st, ast.While): _stores(_st.body); _stores(_st.orelse)
                    else:
                        for _x in ast.walk(_st):
                            if isinstance(_x, ast.Name) and isinstance(_x.ctx, ast.Store): _loc.add(_x.id)
                            elif isinstance(_x, ast.NamedExpr) and isinstance(_x.target, ast.Name): _loc.add(_x.target.id)
            _stores(_fn.body)
            def _walk(_nd, _sc):
                if isinstance(_nd, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    for _d in _nd.decorator_list: _walk(_d, _sc)
                    for _d in list(_nd.args.defaults) + [_x for _x in _nd.args.kw_defaults if _x is not None]: _walk(_d, _sc)
                    _chk_fn(_nd, _sc); return
                if isinstance(_nd, ast.ClassDef):
                    for _b in _nd.bases: _walk(_b, _sc)
                    for _it in _nd.body:
                        if isinstance(_it, (ast.FunctionDef, ast.AsyncFunctionDef)): _chk_fn(_it, _sc)
                    return
                if isinstance(_nd, ast.Lambda):
                    _ls = set(_sc)
                    for _a in list(_nd.args.posonlyargs) + list(_nd.args.args) + list(_nd.args.kwonlyargs): _ls.add(_a.arg)
                    if _nd.args.vararg: _ls.add(_nd.args.vararg.arg)
                    if _nd.args.kwarg: _ls.add(_nd.args.kwarg.arg)
                    _walk(_nd.body, _ls); return
                if isinstance(_nd, (ast.ListComp, ast.SetComp, ast.GeneratorExp, ast.DictComp)):
                    _cs = set(_sc)
                    for _g in _nd.generators:
                        _walk(_g.iter, _cs)
                        for _x in ast.walk(_g.target):
                            if isinstance(_x, ast.Name): _cs.add(_x.id)
                        for _c in _g.ifs: _walk(_c, _cs)
                    if isinstance(_nd, ast.DictComp): _walk(_nd.key, _cs); _walk(_nd.value, _cs)
                    else: _walk(_nd.elt, _cs)
                    return
                if isinstance(_nd, ast.Name) and isinstance(_nd.ctx, ast.Load):
                    assert _nd.id in _sc, f"Undefined name '{_nd.id}' at {pf.name}:{_nd.lineno} in {_fn.name}()"
                    return
                for _ch in ast.iter_child_nodes(_nd): _walk(_ch, _sc)
            for _st in _fn.body: _walk(_st, _loc)
        for _n in _tree.body:
            if isinstance(_n, (ast.FunctionDef, ast.AsyncFunctionDef)): _chk_fn(_n, _mdefs)
            elif isinstance(_n, ast.ClassDef):
                for _it in _n.body:
                    if isinstance(_it, (ast.FunctionDef, ast.AsyncFunctionDef)): _chk_fn(_it, _mdefs)
    # Permanent FastAPI Route Signature Guard (prevents Request=None & untyped dict=None 422 traps!)
    _srv_tree = ast.parse((ROOT / "assistant_server.py").read_text(encoding="utf-8"), filename="assistant_server.py")
    for _nd in _srv_tree.body:
        if isinstance(_nd, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for _dec in _nd.decorator_list:
                if isinstance(_dec, ast.Call) and isinstance(_dec.func, ast.Attribute) and isinstance(_dec.func.value, ast.Name) and _dec.func.value.id == "app" and _dec.func.attr in ("get", "post", "put", "delete", "patch"):
                    _args = _nd.args.args
                    _defs = _nd.args.defaults
                    _off = len(_args) - len(_defs)
                    for _i, _a in enumerate(_args):
                        _ann = ast.unparse(_a.annotation) if _a.annotation else ""
                        if _i >= _off:
                            _dv = ast.unparse(_defs[_i - _off])
                            assert not ("Request" in _ann), f"FastAPI route {_nd.name}() has Request with default (= {_dv})!"
                            assert not (_ann == "dict" and _dv == "None"), f"FastAPI route {_nd.name}() has untyped 'dict = None' (use Optional[dict] = Body(default=None))!"
    # Permanent Zero shell=True Security Guard across all runtime Python files
    for _pf in py_files:
        if _pf.name == "smoke.py":
            continue
        assert "shell=True" not in _pf.read_text(encoding="utf-8"), f"Unsafe shell=True found in {_pf.name}!"
    _srv_src_chk = (ROOT / "assistant_server.py").read_text(encoding="utf-8")
    assert 'url = f"/custom_assets/' not in _srv_src_chk, "Broken plural /custom_assets/ URL detected in assistant_server.py!"
    print(f"[PASS 1/7] Syntax, AST, Undefined-Name, Zero-shell=True & FastAPI Route Signature checks passed for {len(py_files)} Python files.")

    # 2. Verify zero deprecated files or stale references
    for dep in ("Manager.ps1", "Windows_Defender_Patch.bat"):
        assert not (ROOT / dep).exists(), f"Deprecated file still present: {dep}"
        for chk_f in (ROOT / "assistant_server.py", ROOT / "ui_studio.html", ROOT / "manager.py", ROOT / "manifest.json"):
            txt = chk_f.read_text(encoding="utf-8", errors="replace")
            assert dep not in txt, f"Deprecated reference '{dep}' found in {chk_f.name}"
    print("[PASS 2/7] Zero deprecated files or stale references found.")

    # 3. Import & unit-test every modular avs/ component
    import xml.etree.ElementTree as ET
    from avs import (
        bridges,
        cloud_files,
        cloud_sync,
        coder,
        api_gateway,
        context_crusher,
        desktop_client,
        contracts,
        dlna_server,
        fs_ops,
        introspect,
        updater,
        web_explorer,
        hardware_monitor,
        language_tools,
        manual_assets,
        memory_graph,
        model_polish,
        platform_bridge,
        referee,
        security,
        tool_registry,
        toolbox,
        turn_pipeline,
        workbench,
        tool_sdk,
        rack_ops,
        webdav,
        vibe_state,
        specpulse_ui,
        vram_guard,
    )

    assert contracts.clamp_text("abcdef", 64) == "abcdef"
    assert "Truncated" in contracts.clamp_text("x" * 120, 64)
    assert len(platform_bridge.get_initial_pc_roots(ROOT)) >= 1
    assert isinstance(toolbox.toolbox.help_text(), str) and len(toolbox.toolbox.help_text()) > 10
    assert isinstance(toolbox.toolbox.openai_schemas(), list)

    # Memory graph & mind-map
    dedup = memory_graph.deduplicate_memory_rows([
        {"id": 1, "category": "user_location", "fact": "Posadas, Misiones", "hits": 1},
        {"id": 2, "category": "user_location", "fact": "Old City", "hits": 1},
        {"id": 3, "category": "lore_note", "fact": "Bluesky modular architecture", "hits": 2},
    ])
    assert len(dedup["kept"]) == 2 and len(dedup["inactive_ids"]) == 1
    mm = memory_graph.KeywordMindMap()
    assert mm.rebuild_from_items([(r["fact"], r["hits"]) for r in dedup["kept"]]) > 0

    # Tool registry & trust gate
    reg = tool_registry.ToolRegistry()
    reg.register(contracts.ToolSpec(name="demo_safe", trust_tier="safe_auto", aliases=("ds",)), lambda x="ok": x)
    reg.register(contracts.ToolSpec(name="demo_full", trust_tier="full_pc"), lambda: "full_ok")
    assert reg.invoke("ds", {"x": "hi"}).summary == "hi"
    assert not reg.invoke("demo_full", {}, trust_level="safe_auto").ok
    assert reg.invoke("demo_full", {}, trust_level="full_pc").ok

    # Bridges, turn pipeline, referee & model-agnostic polisher
    rec = bridges.build_bluesky_post_record("Smoke test post!", "2026-11-23T15:00:00Z")
    assert rec["$type"] == "app.bsky.feed.post"
    assert turn_pipeline.bounded_rounds(12) == contracts.MAX_ROUNDS
    assert "*waves*" in model_polish.normalize_model_output("*waves* Hello!", is_assistant_mode=False)
    assert "*waves*" not in model_polish.normalize_model_output("*waves* Hello!", is_assistant_mode=True)
    assert model_polish.classify_model_family("gemma-4-E4B-it") == "compact_general"
    assert model_polish.classify_model_family("dolphin-3.0-8b") == "expressive_chat"
    assert referee.is_abrupt_reply("This is a longer sentence that cuts off abruptly with")
    assert "specs" in hardware_monitor.get_full_hardware_report()

    # Language tools, offline lore-safe spellcheck & locale packs
    assert language_tools.detect_language("¿Qué clima hace hoy en Posadas?") == "es"
    assert language_tools.detect_language("What is the weather like today?") == "en"
    sc_res = language_tools.spellcheck_text("teh AetherVault lore with Zyrkathia", lang="en", custom_words=["zyrkathia"])
    assert sc_res["ok"] and "the AetherVault lore with Zyrkathia" == sc_res["corrected"]
    en_loc = language_tools.load_locale_pack(ROOT / "locales", "en")
    es_loc = language_tools.load_locale_pack(ROOT / "locales", "es")
    assert en_loc.get("meta", {}).get("code") == "en" and es_loc.get("meta", {}).get("code") == "es"
    assert en_loc.get("ui", {}).get("btn_send") and es_loc.get("ui", {}).get("btn_send")

    # Visual manual assets (10 EN + 10 ES + valid XML SVGs) & logo SVG
    assert len(manual_assets.get_manual_sections("en")) == 12
    assert len(manual_assets.get_manual_sections("es")) == 12
    for sec in manual_assets.get_manual_sections("en"):
        if sec.get("svg"):
            ET.fromstring(sec["svg"])
    ET.fromstring((ROOT / "aethervault_logo.svg").read_text(encoding="utf-8"))
    ET.fromstring((ROOT / "release_emblem.svg").read_text(encoding="utf-8"))
    assert cloud_sync.parse_gdrive_or_doc_url("https://docs.google.com/document/d/1AbCdEfGhIjKlMnOpQr/edit") == ("gdoc", "1AbCdEfGhIjKlMnOpQr")
    assert cloud_sync.parse_gdrive_or_doc_url("https://drive.google.com/file/d/1XyZ9876543210AbCd/view") == ("gdrive", "1XyZ9876543210AbCd")
    assert (ROOT / "AetherVault_Studio_Manual.pdf").read_bytes().startswith(b"%PDF-")
    assert cloud_files.parse_byte_range("bytes=0-99", 1000) == (0, 99)
    assert cloud_files.parse_byte_range("bytes=500-", 1000) == (500, 999)
    assert cloud_files.classify_ext(".mp4") == "video" and cloud_files.classify_ext(".webp") == "image"
    dlna_test = dlna_server.DLNAMediaServer(lambda: "127.0.0.1", lambda: 8000, lambda: [])
    assert "<deviceType>urn:schemas-upnp-org:device:MediaServer:1</deviceType>" in dlna_test.build_device_xml()
    assert "BrowseResponse" in dlna_test.handle_soap_action("Browse", "<ObjectID>0</ObjectID>", "http://127.0.0.1:8000")
    assert "INSPECT: json" in introspect.inspect_target("json")
    assert "avs" in fs_ops.tree(str(ROOT), depth=1)
    assert security.is_valid_host_header("127.0.0.1:8000") and security.is_valid_host_header("localhost:8000")
    assert not security.is_valid_host_header("evil-rebind.com:8000")
    assert not security.is_safe_public_url("http://127.0.0.1:8000/status")[0]
    assert not security.is_safe_public_url("http://192.168.1.1/admin")[0]
    assert security.check_request_security("127.0.0.1", "POST", "/workbench/subprocess", "127.0.0.1:8000", origin_header="https://evil.com")[0] is False
    assert security.check_request_security("127.0.0.1", "POST", "/workbench/subprocess", "127.0.0.1:8000", origin_header="http://127.0.0.1:8000", avs_token_header=security.BOOT_SESSION_TOKEN)[0] is True
    assert coder.sanitize_project_name("../bad proj!!") == "bad_proj"
    assert api_gateway.run_protocol_self_test()["ok"]
    _sq, _cm = context_crusher.compress_tool_output("INFO ok\n" * 120 + "ERROR boom line\n" + "INFO ok\n" * 120, source="smoke", threshold_chars=600, target_chars=500)
    assert _cm and _cm["saved_pct"] > 50 and "ERROR boom line" in _sq
    assert context_crusher.retrieve_raw(_cm["ref_id"], query="boom")["matches"] >= 1
    assert model_polish.classify_model_family("Nemotron-3.5-Bolt-E4B-Q4_K_M.gguf") == "nemotron_bolt"
    _bolt_h = model_polish.provider_profile_hints("Nemotron-3.5-Bolt-E4B-Q4_K_M.gguf", "roleplay")
    assert _bolt_h["temperature"] == 1.0 and _bolt_h["top_p"] == 0.95
    assert "google" in web_explorer.SUPPORTED_ENGINES and "yahoo" in web_explorer.SUPPORTED_ENGINES and "bing" in web_explorer.SUPPORTED_ENGINES
    assert updater.is_remote_version_newer("7.1", "7.2") and not updater.is_remote_version_newer("7.1", "7.1")
    assert updater.is_managed_ota_path("avs/updater.py") and updater.is_managed_ota_path("DEVELOPER_GUIDE.md") and updater.is_managed_ota_path("deploy/Dockerfile") and updater.is_managed_ota_path("custom_tools/council.py") and not updater.is_managed_ota_path("memory_core.db") and not updater.is_managed_ota_path("custom_tools/my_plugin.py")
    assert "Quick Web Summary" in web_explorer.build_extractive_overview("test", [{"index": 1, "title": "Demo", "snippet": "Snippet"}])
    for ui_asset in ("studio.css", "media.js", "composer.js", "cloud.js", "telegram.js", "search.js", "plugins.js"):
        assert (ROOT / "avs" / "ui" / ui_asset).exists(), f"Missing modular UI asset: avs/ui/{ui_asset}"
    # v8.0.0 Aries module functional checks (tool_sdk, rack_ops, webdav, vibe_state, specpulse_ui, vram_guard)
    assert updater.is_remote_version_newer("7.15.3", "8.0.0") and not updater.is_remote_version_newer("8.0.0", "8.0.0-beta.1")
    assert updater.matches_sha256_tolerant(b"@echo off\nexit /b\n", hashlib.sha256(b"@echo off\r\nexit /b\r\n").hexdigest(), "Launch.bat")
    assert updater.matches_sha256_tolerant(b"@echo off\r\nexit /b\r\n", hashlib.sha256(b"@echo off\nexit /b\n").hexdigest(), "Launch.bat")
    assert len(tool_sdk.normalize_config_schema([{"key": "rounds", "type": "slider", "min": 1, "max": 3, "default": 1}])) == 1
    _c_chk = tool_sdk.verify_plugin_file(ROOT / "custom_tools" / "council.py", timeout_sec=15.0)
    assert _c_chk.get("ok") and _c_chk.get("codename") == "Parliament" and _c_chk.get("tag") == "council"
    _rt_smk = tool_sdk.PluginRuntimeManager(ROOT, custom_tools_dir=ROOT / "custom_tools"); _rt_smk.reload()
    assert (_rt_smk.resolve_command("parliament") or {}).get("tool") == "consult_council" and (_rt_smk.resolve_command("courier") or {}).get("tool") == "ftp_drop_control"
    assert rack_ops.is_headless(["--headless"]) is True
    assert rack_ops.check_remote_bearer_auth("/status", {"authorization": "Bearer k1"}, expected_key="k1")[0] is True
    assert rack_ops.check_remote_bearer_auth("/status", {}, expected_key="k1")[1] == 401
    assert hasattr(webdav, "handle_webdav_request")
    _vs_off = vibe_state.build_vibe_prompt_cue(vibe_state.default_state(), enabled=False, workspace_mode="roleplay")
    assert _vs_off == ""
    _sp_svg_m = re.search(r"(<svg[\s\S]*?</svg>)", specpulse_ui.SPECPULSE_V2_HTML)
    assert _sp_svg_m and ET.fromstring(_sp_svg_m.group(1)) is not None
    _vg_plan = vram_guard.build_stepped_offload_plan(model_size_gb=7.0, total_vram_gb=8.0, used_vram_mb=900, n_ctx=4096)
    assert _vg_plan["tight_vram"] is True and 0 < _vg_plan["attempts"][0][0] < 32 and _vg_plan["attempts"][-1][0] == 0
    print("[PASS 3/7] All 23 modular avs/ components (incl. Aries SDK, Rack, WebDAV, Vibe, SpecPulse 2.0 & VRAM Guard), UI assets, SVGs & PDF verified.")

    # 4. Verify isolated subprocess Workbench execution + Safe Auto gate
    wb_ok = workbench.run_workbench_subprocess("print(6 * 7)", ROOT / ".temp_cache", port=8000, token="smoke", timeout_sec=10, trust_level="safe_auto")
    assert wb_ok["ok"] and "42" in str(wb_ok["output"]), f"Workbench failed: {wb_ok}"
    wb_blk = workbench.run_workbench_subprocess("import os; os.system('echo nope')", ROOT / ".temp_cache", port=8000, token="smoke", timeout_sec=10, trust_level="safe_auto")
    assert not wb_blk["ok"], f"Expected Safe Auto gate to block os.system: {wb_blk}"
    print("[PASS 4/7] Isolated subprocess Workbench & Safe Auto gate passed.")

    # 5. Verify Bootstrapper (manager.py) dynamic version & repo defaults
    import manager
    rt_ver = manager.detect_runtime_version()
    assert rt_ver and rt_ver != "unhydrated", f"Unexpected runtime version: {rt_ver}"
    assert manager.get_configured_github_repo(), "GitHub repo default should be non-empty"
    assert {"Launch.bat", "Launch.sh", "manager.py"} == manager.FROZEN_BOOTSTRAP_FILES
    # Verify CRLF-tolerant Git blob SHA-1 matcher & Python syntax gate
    lf_sample = b"print('ok')\n"
    crlf_sample = b"print('ok')\r\n"
    lf_blob_sha = manager._git_blob_sha1(lf_sample)
    assert manager._matches_git_blob_sha(crlf_sample, lf_blob_sha, "avs/test.py")
    assert manager._verify_python_bytes(b"x = 1 + 2\n", "ok.py")[0]
    assert not manager._verify_python_bytes(b"def broken(:\n", "bad.py")[0]
    assert (ROOT / ".gitattributes").exists(), "Missing .gitattributes"
    # Permanent Windows CMD.exe & Unix Shell Launcher Linter (prevents flash-and-dip parse crashes!)
    bat_raw = (ROOT / "Launch.bat").read_bytes()
    assert b"\r\n" in bat_raw, "Launch.bat must use CRLF line endings for Windows cmd.exe!"
    bat_lines = bat_raw.decode("utf-8").splitlines()
    paren_depth = 0
    for b_idx, b_ln in enumerate(bat_lines, 1):
        s_ln = b_ln.strip()
        if not s_ln or s_ln.upper().startswith("REM ") or s_ln.startswith("::"):
            continue
        if paren_depth > 0 and ")" in s_ln and s_ln != ")":
            assert False, f"Launch.bat L{b_idx}: unescaped ')' inside parenthesized block breaks cmd.exe: {s_ln}"
        if s_ln.endswith("("):
            paren_depth += 1
        elif s_ln == ")":
            paren_depth = max(0, paren_depth - 1)
    assert paren_depth == 0, "Launch.bat has unbalanced parenthesized blocks!"
    sh_raw = (ROOT / "Launch.sh").read_bytes()
    assert b"\r\n" not in sh_raw, "Launch.sh must use LF-only line endings for macOS/Linux!"
    print(f"[PASS 5/7] Bootstrapper (manager.py) + Commit-Pinned Tree Sync & Syntax Gate verified (runtime v{rt_ver}).")

    # 6. Verify ui_studio.html integrity
    ui_txt = (ROOT / "ui_studio.html").read_text(encoding="utf-8")
    assert "<!DOCTYPE html>" in ui_txt and "</html>" in ui_txt
    for dom_id in (
        "cfg-bsky-handle", "cfg-bsky-pass", "cfg-bsky-enabled", "cfg-tg-token", "cfg-sp-id",
        "quick-lang-select", "spellcheck-btn", "spellcheck-bar", "cfg-ui-lang", "cfg-speech-locale",
        "cfg-translate-bridge", "cfg-spellcheck-enabled", "cfg-argos-from", "cfg-argos-to", "manual-toc-bar",
        "tab-commands", "commands-search-input", "commands-sheet-container", "about-release-emblem", "cfg-cs-provider", "cs-quick-url-input",
        "leo-composer", "composer-media-tray", "leo-skills-popover", "leo-attach-popover",
        "view-cloud", "view-telegram", "avs-lightbox", "global-drop-overlay",
        "cfg-tg-typing-mode", "tg-sticker-pack-input", "av-orig-btn", "wall-orig-btn",
        "view-search", "web-search-input", "mini-browser-frame", "studio-config-search", "leo-stream-pill", "stream-toggle-pill",
        "update-avail-pill", "ota-check-box", "ota-include-bootstrap", "cfg-auto-check-updates",
        "tab-advanced", "telemetry-popover", "top-speed-pill", "sidebar-speed-preset",
        "gr-delirium_guard", "gr-lore_referee", "gr-uncertainty_web_rescue", "gr-kv_prefix_lock",
        "cfg-local-ctx-size", "cfg-search-engine", "web-search-diag-banner",
        "adv-client-runtime", "steam-client-footer", "mb-media-tray-btn", "mini-browser-media-tray",
        "cfg-launch-mode", "cfg-bg-daemon", "cfg-bootstrap-auto-upd", "cfg-auto-dl-chromium",
        "diag-health-card", "diag-health-results", "appearance-special-themes", "cfg-win-opacity", "cfg-win-backdrop", "cfg-client-engine", "smartapi-gateway-card", "gateway-conformance-out", "gr-context_crusher", "gr-frontend_design_craft", "cloud-sort-select", "cloud-up-btn", "tg-mirror-status-pill", "lb-prev-btn", "lb-next-btn", "avs-asset-crop-modal", "crop-pop-canvas", "crop-pop-zoom", "crop-pop-x", "crop-pop-y", "crop-pop-opacity", "pin-assistant-model", "pin-roleplay-model", "cfg-dual-preload", "dual-pool-pill", "export-progress-box", "export-prog-bar", "zip-import-progress-box", "folder-import-progress-box", "tab-plugins", "avs-plugin-config-modal", "aries-thermal-card", "cfg-vram-first-nommap", "cfg-kv-in-ram", "cfg-ram-warm-standby", "cfg-gpu-layers-mode", "topbar-connect-pill", "localhost-url-link", "aries-vibe-card", "rack-ops-card", "cloud-dlna-drop-only-toggle", "cloud-webdav-toggle"
    ):
        assert f'id="{dom_id}"' in ui_txt, f"Missing UI DOM element: {dom_id}"
    # Permanent Strict JavaScript Tokenizer & Syntax Gate (catches unclosed try/catch, braces, strings & templates!)
    def _validate_js_strict(label: str, src: str):
        i, n, line = 0, len(src), 1
        stack, tokens, errs = [], [], []
        while i < n:
            ch = src[i]
            if ch == "\n":
                line += 1; i += 1; continue
            if ch == "/" and i + 1 < n and src[i + 1] == "/":
                while i < n and src[i] != "\n": i += 1
                continue
            if ch == "/" and i + 1 < n and src[i + 1] == "*":
                i += 2
                while i + 1 < n and not (src[i] == "*" and src[i + 1] == "/"):
                    if src[i] == "\n": line += 1
                    i += 1
                i += 2; continue
            if ch in ("'", '"'):
                q, sl = ch, line; i += 1
                while i < n and src[i] != q:
                    if src[i] == "\\": i += 2; continue
                    if src[i] == "\n": errs.append(f"{label} L{sl}: Unterminated string"); break
                    i += 1
                i += 1; tokens.append(("STR", "", sl)); continue
            if ch == "`":
                sl = line; i += 1; td = 0
                while i < n:
                    if src[i] == "\\": i += 2; continue
                    if src[i] == "\n": line += 1; i += 1; continue
                    if src[i] == "`" and td == 0: i += 1; break
                    if src[i] == "$" and i + 1 < n and src[i + 1] == "{": td += 1; i += 2; continue
                    if src[i] == "}" and td > 0: td -= 1; i += 1; continue
                    if src[i] == "{" and td > 0: td += 1; i += 1; continue
                    i += 1
                else:
                    errs.append(f"{label} L{sl}: Unterminated template literal")
                tokens.append(("TPL", "", sl)); continue
            if ch == "/":
                prev = tokens[-1] if tokens else ("OP", "", 0)
                if prev[0] in ("OP", "OPEN", "SEMI") or (prev[0] == "ID" and prev[1] in ("return", "case", "throw", "typeof", "in", "of", "new", "void", "delete", "yield", "await")):
                    sl = line; i += 1; ic = False
                    while i < n:
                        if src[i] == "\\": i += 2; continue
                        if src[i] == "[": ic = True
                        elif src[i] == "]": ic = False
                        elif src[i] == "/" and not ic:
                            i += 1
                            while i < n and src[i].isalpha(): i += 1
                            break
                        elif src[i] == "\n": errs.append(f"{label} L{sl}: Unterminated regex"); break
                        i += 1
                    tokens.append(("REGEX", "", sl)); continue
            if ch in "([{":
                stack.append((ch, line)); tokens.append(("OPEN", ch, line)); i += 1; continue
            if ch in ")]}":
                mm = {")": "(", "]": "[", "}": "{"}
                if not stack or stack[-1][0] != mm[ch]:
                    errs.append(f"{label} L{line}: Unexpected '{ch}'")
                else:
                    stack.pop()
                tokens.append(("CLOSE", ch, line)); i += 1; continue
            if ch.isalpha() or ch in ("_", "$"):
                st = i
                while i < n and (src[i].isalnum() or src[i] in ("_", "$")): i += 1
                tokens.append(("ID", src[st:i], line)); continue
            if ch == ";":
                tokens.append(("SEMI", ";", line)); i += 1; continue
            if ch.isspace():
                i += 1; continue
            if ch.isdigit():
                while i < n and (src[i].isalnum() or src[i] == "."): i += 1
                tokens.append(("NUM", "", line)); continue
            tokens.append(("OP", ch, line)); i += 1
        for uc, ul in stack:
            errs.append(f"{label} L{ul}: Unclosed '{uc}'")
        for ti, (tk, tv, tl) in enumerate(tokens):
            if tk == "ID" and tv == "try" and ti + 1 < len(tokens) and tokens[ti + 1][1] == "{":
                d, j = 0, ti + 1
                while j < len(tokens):
                    if tokens[j][1] == "{": d += 1
                    elif tokens[j][1] == "}":
                        d -= 1
                        if d == 0: break
                    j += 1
                nxt = tokens[j + 1] if (j + 1) < len(tokens) else ("EOF", "", tl)
                if not (nxt[0] == "ID" and nxt[1] in ("catch", "finally")):
                    errs.append(f"{label} L{tl}: 'try' missing catch/finally")
        assert not errs, f"JS syntax errors in {label}: " + "; ".join(errs[:6])

    for _jf in sorted((ROOT / "avs" / "ui").glob("*.js")):
        _validate_js_strict(_jf.name, _jf.read_text(encoding="utf-8"))
    for _si, _sc in enumerate(re.findall(r"<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)</script>", ui_txt), 1):
        _validate_js_strict(f"ui_studio.html#<script#{_si}>", _sc)
    print("[PASS 6/7] ui_studio.html DOM, all avs/ui/*.js & inline JS Strict Syntax Gate verified.")

    # 7. Verify manifest.json SHA-256 checksums for every file present on disk
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    files_map = manifest.get("files") or {}
    assert files_map, "manifest.json has no files listed"
    checked = 0
    for rel_path, expected_sha in files_map.items():
        fp = ROOT / rel_path
        assert fp.exists(), f"File listed in manifest.json missing on disk: {rel_path}"
        actual_sha = hashlib.sha256(fp.read_bytes()).hexdigest()
        assert actual_sha == expected_sha, f"SHA-256 mismatch for {rel_path}"
        checked += 1
    print(f"[PASS 7/7] manifest.json (v{manifest.get('version')}) verified ({checked} SHA-256 checksums matched).")

    print("=== ALL 7 SMOKE CHECKS PASSED! ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
