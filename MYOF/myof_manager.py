#!/usr/bin/env python3
"""
myof_manager.py — Dedicated, Readable MYOF Starter Launcher & Optional Hydrator (MIT License).
100% Python Standard Library.

Modes:
  python myof_manager.py                     Launch MYOF Mini-Runtime (ArVOS + SpecPulse + Hello WMW)
  python myof_manager.py --specpulse-only    Launch SpecPulse 2.0 standalone hardware monitor
  python myof_manager.py --boot-check-only   Verify all modules & print 4-module boot banner
  python myof_manager.py --hydrate-avs       Optionally pull full AetherVault Studio / Windshield runtime while preserving fork files
"""
from __future__ import annotations

import argparse
import ast
import io
import os
import platform
import subprocess
import sys
import urllib.request
import webbrowser
import zipfile
from pathlib import Path
from typing import Dict

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from avs import project_meta as avs_meta

PROTECTED_FORK_PATHS = (
    "myof_manager.py",
    "myof_runtime.py",
    "Launch.bat",
    "Launch.sh",
    "avs/project_meta.py",
    "custom_ui/",
    "custom_tools/",
    "custom_themes/",
    "custom_modes/",
    "presets/",
)


def _is_protected(rel: str) -> bool:
    norm = rel.replace("\\", "/").lstrip("/")
    for p in PROTECTED_FORK_PATHS:
        if p.endswith("/") and norm.startswith(p):
            return True
        if norm == p:
            return True
    return False


def hydrate_full_avs_runtime(repo_slug: str = "", local_zip: str = "") -> Dict[str, int]:
    """Optionally overlays the full AetherVault Studio runtime + Windshield without overwriting fork files."""
    if local_zip:
        z_bytes = Path(local_zip).read_bytes()
    else:
        slug = (repo_slug or avs_meta.get_upstream_runtime_repo()).strip().strip("/")
        url = f"https://codeload.github.com/{slug}/zip/refs/heads/main"
        print(f"[MYOF HYDRATE] Downloading full AVS Runtime from {slug}...")
        req = urllib.request.Request(url, headers={"User-Agent": "MYOF-Manager/2.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            z_bytes = resp.read()

    staged: Dict[str, bytes] = {}
    with zipfile.ZipFile(io.BytesIO(z_bytes), "r") as zf:
        names = [n for n in zf.namelist() if not n.endswith("/")]
        roots = {n.split("/", 1)[0] for n in names if "/" in n}
        strip_top = (not any("/" not in n for n in names)) and len(roots) == 1
        for member in names:
            rel = member.split("/", 1)[1] if strip_top else member
            rel = rel.replace("\\", "/").lstrip("/")
            if not rel or ".." in rel or ":" in rel or rel.startswith(".") or "/." in rel:
                continue
            if _is_protected(rel) and (ROOT_DIR / rel).exists():
                continue
            staged[rel] = zf.read(member)

    for rel, raw in staged.items():
        if rel.endswith(".py"):
            ast.parse(raw.decode("utf-8"), filename=rel)

    written = 0
    for rel, raw in staged.items():
        dest = (ROOT_DIR / rel).resolve()
        if ROOT_DIR not in dest.parents and dest != ROOT_DIR:
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(dest.suffix + ".myof_tmp")
        tmp.write_bytes(raw)
        os.replace(tmp, dest)
        written += 1

    print(f"[MYOF HYDRATE OK] Overlaid {written} full AVS Runtime files while preserving fork files.")
    return {"written": written}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="MYOF Starter Manager (Mini-Runtime + SpecPulse + Optional Full AVS Hydrator)")
    ap.add_argument("--boot-check-only", action="store_true")
    ap.add_argument("--specpulse-only", action="store_true")
    ap.add_argument("--hydrate-avs", action="store_true")
    ap.add_argument("--from-zip", default="", help="Optional local AVS Runtime ZIP path for offline hydration")
    ap.add_argument("--host", default=os.environ.get("AVS_HOST", "127.0.0.1"))
    ap.add_argument("--port", type=int, default=int(os.environ.get("AVS_PORT", "8000")))
    ap.add_argument("--no-browser", action="store_true")
    ns = ap.parse_args(argv)

    banner = avs_meta.format_runtime_banner(ROOT_DIR)
    if ns.boot_check_only:
        has_full = (ROOT_DIR / "assistant_server.py").is_file()
        print(f"[MYOF BOOT CHECK OK] {banner} | FullAVS: {has_full} | Python {platform.python_version()}")
        return 0

    if ns.hydrate_avs:
        hydrate_full_avs_runtime(local_zip=ns.from_zip)
        return 0

    if ns.specpulse_only:
        from avs import specpulse_ui
        specpulse_ui.run_standalone_specpulse(host=ns.host, port=ns.port if ns.port != 8000 else 8090, open_browser=not ns.no_browser)
        return 0

    if not ns.no_browser:
        try:
            webbrowser.open(f"http://{ns.host}:{ns.port}/")
        except Exception:
            pass

    # If full assistant_server.py was hydrated, run it; otherwise boot the self-contained MYOF Mini-Runtime!
    target = ROOT_DIR / ("assistant_server.py" if (ROOT_DIR / "assistant_server.py").is_file() else "myof_runtime.py")
    cmd = [sys.executable, str(target)]
    if target.name == "myof_runtime.py":
        cmd += ["--host", ns.host, "--port", str(ns.port)]
    return subprocess.call(cmd, cwd=str(ROOT_DIR))


if __name__ == "__main__":
    raise SystemExit(main())
