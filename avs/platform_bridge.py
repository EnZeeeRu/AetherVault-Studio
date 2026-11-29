"""
avs/platform_bridge.py — Cross-platform OS bridge for AetherVault Studio.
Supports Windows, macOS, and Linux with safe fallbacks and zero hard crashes.
"""
import os
import sys
import ctypes
import shutil
import platform
import subprocess
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

IS_WINDOWS = (os.name == "nt")
IS_MAC = (sys.platform == "darwin")
IS_LINUX = sys.platform.startswith("linux")


def get_initial_pc_roots(base_dir: Path) -> List[str]:
    """Returns sensible default local directories to allow file scanning."""
    roots: List[str] = []
    home = Path.home()
    candidates = [
        Path(base_dir).resolve(),
        home / "Desktop",
        home / "Documents",
        home / "Downloads",
    ]
    if IS_WINDOWS:
        for drv in ("G:/My Drive", "H:/My Drive", "C:/Program Files (x86)/Steam/steamapps/common", "D:/SteamLibrary/steamapps/common"):
            candidates.append(Path(drv))
    for p in candidates:
        try:
            if p.exists():
                s = str(p.resolve())
                if s not in roots:
                    roots.append(s)
        except Exception:
            pass
    return roots or [str(Path(base_dir).resolve())]


def run_hidden_shell(command: str, timeout: float = 15.0) -> Dict[str, object]:
    """Executes a background shell command without flashing a terminal window on Windows."""
    cmd = (command or "").strip()
    if not cmd:
        return {"ok": False, "exit_code": -1, "output": "Empty command."}
    try:
        kwargs = {
            "stdout": subprocess.PIPE,
            "stderr": subprocess.STDOUT,
            "text": True,
            "encoding": "utf-8",
            "errors": "replace",
            "timeout": max(1.0, float(timeout)),
        }
        if IS_WINDOWS:
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            kwargs["startupinfo"] = si
            kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
            args = ["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", cmd]
        else:
            shell_bin = shutil.which("bash") or shutil.which("sh") or "/bin/sh"
            args = [shell_bin, "-c", cmd]
        proc = subprocess.run(args, **kwargs)
        return {
            "ok": proc.returncode == 0,
            "exit_code": int(proc.returncode),
            "output": (proc.stdout or "").strip(),
        }
    except subprocess.TimeoutExpired:
        return {"ok": False, "exit_code": -1, "output": f"Command timed out after {timeout}s."}
    except Exception as e:
        return {"ok": False, "exit_code": -1, "output": f"{type(e).__name__}: {e}"}


def send_media_key(action: str) -> bool:
    """Sends a cross-platform hardware/OS media key (play_pause, pause, resume, next, prev)."""
    act = (action or "").strip().lower()
    if IS_WINDOWS and hasattr(ctypes, "windll"):
        vk_map = {
            "play_pause": 0xB3,
            "pause": 0xB3,
            "resume": 0xB3,
            "play": 0xB3,
            "next": 0xB0,
            "prev": 0xB1,
            "previous": 0xB1,
            "stop": 0xB2,
        }
        vk = vk_map.get(act)
        if not vk:
            return False
        try:
            ctypes.windll.user32.keybd_event(vk, 0, 0, 0)
            ctypes.windll.user32.keybd_event(vk, 0, 0x0002, 0)
            return True
        except Exception:
            return False

    if IS_MAC:
        script_map = {
            "play_pause": 'tell application "Spotify" to playpause',
            "pause": 'tell application "Spotify" to pause',
            "resume": 'tell application "Spotify" to play',
            "next": 'tell application "Spotify" to next track',
            "prev": 'tell application "Spotify" to previous track',
            "previous": 'tell application "Spotify" to previous track',
        }
        sc = script_map.get(act)
        if sc and shutil.which("osascript"):
            try:
                r = subprocess.run(["osascript", "-e", sc], capture_output=True, timeout=4)
                return r.returncode == 0
            except Exception:
                return False
        return False

    if IS_LINUX and shutil.which("playerctl"):
        p_map = {
            "play_pause": "play-pause",
            "pause": "pause",
            "resume": "play",
            "next": "next",
            "prev": "previous",
            "previous": "previous",
        }
        arg = p_map.get(act)
        if arg:
            try:
                r = subprocess.run(["playerctl", arg], capture_output=True, timeout=4)
                return r.returncode == 0
            except Exception:
                return False
    return False


def open_path_or_uri(target: str) -> Tuple[bool, str]:
    """Opens a local folder, file, or URI using the host OS default handler."""
    raw = (target or "").strip()
    if not raw:
        return False, "Empty path or URI."
    try:
        if IS_WINDOWS and hasattr(os, "startfile"):
            os.startfile(raw)
            return True, f"Opened '{raw}'."
        if IS_MAC:
            subprocess.Popen(["open", raw], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True, f"Opened '{raw}'."
        opener = shutil.which("xdg-open")
        if opener:
            subprocess.Popen([opener, raw], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True, f"Opened '{raw}'."
        return False, f"No OS file opener found on {platform.system()}."
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"
CHROME_FOR_TESTING_API = "https://googlechromelabs.github.io/chrome-for-testing/last-known-good-versions-with-downloads.json"


def reveal_in_file_explorer(target: str) -> Tuple[bool, str]:
    """Cross-platform 'Reveal / Show in File Explorer / Finder / File Manager' (Windows, macOS, Linux/Unix)."""
    raw = (target or "").strip()
    if not raw:
        return False, "Empty path."
    p = Path(raw).expanduser()
    if not p.exists():
        return False, f"Path does not exist: '{raw}'."
    try:
        res = p.resolve()
        if IS_WINDOWS:
            if res.is_file():
                subprocess.Popen(["explorer", f"/select,{str(res)}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                subprocess.Popen(["explorer", str(res)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True, f"Revealed '{res.name}' in Windows Explorer."
        if IS_MAC:
            args = ["open", "-R", str(res)] if res.is_file() else ["open", str(res)]
            subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True, f"Revealed '{res.name}' in Finder."
        parent = res.parent if res.is_file() else res
        for fm in ("xdg-open", "nautilus", "dolphin", "thunar", "nemo", "pcmanfm"):
            bin_p = shutil.which(fm)
            if bin_p:
                if fm in ("nautilus", "dolphin") and res.is_file():
                    subprocess.Popen([bin_p, "--select", str(res)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    subprocess.Popen([bin_p, str(parent)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return True, f"Opened '{parent}' in {fm}."
        return False, f"No file manager found on {platform.system()}."
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"


def get_cft_platform_key() -> str:
    """Maps host OS + CPU architecture to official Google Chrome for Testing platform key."""
    mach = (platform.machine() or "").lower()
    is_arm = any(k in mach for k in ("arm64", "aarch64"))
    is_64 = (sys.maxsize > 2**32) or any(k in mach for k in ("64", "amd64", "x86_64", "arm64", "aarch64"))
    if IS_WINDOWS:
        return "win64" if is_64 else "win32"
    if IS_MAC:
        return "mac-arm64" if is_arm else "mac-x64"
    return "linux-arm64" if is_arm else "linux64"


def find_portable_chromium(base_dir: Path) -> Tuple[Optional[str], str]:
    """Locates an installed portable Google Chrome for Testing binary inside `stock_vault/chromium/`."""
    import json as _json
    cdir = Path(base_dir) / "stock_vault" / "chromium"
    meta_p = cdir / "current.json"
    if meta_p.exists():
        try:
            meta = _json.loads(meta_p.read_text(encoding="utf-8"))
            exe = Path(meta.get("executable") or "")
            if exe.exists() and exe.is_file():
                return str(exe), f"Portable Chromium {meta.get('version', '')}".strip()
        except Exception:
            pass
    if cdir.exists():
        if IS_WINDOWS:
            hits = list(cdir.rglob("chrome.exe"))
        elif IS_MAC:
            hits = list(cdir.rglob("Google Chrome for Testing")) + list(cdir.rglob("Chromium"))
        else:
            hits = [p for p in cdir.rglob("chrome") if p.is_file()]
        for h in hits:
            if h.is_file():
                return str(h.resolve()), "Portable Chromium"
    return None, ""


def download_portable_chromium(
    base_dir: Path,
    log_fn: Optional[Callable[[str], None]] = None,
    progress_cb: Optional[Callable[[int, float], None]] = None,
) -> Dict[str, Any]:
    """
    Downloads the latest official Stable Google Chrome for Testing portable zip directly from
    Google's official JSON API (`googlechromelabs.github.io/chrome-for-testing/...`) into `stock_vault/chromium/`.
    Allows Firefox/Safari users to run AetherVault in a standalone desktop app window with ZERO OS browser installation!
    """
    import json as _json
    import urllib.request as _ureq
    import zipfile as _zf
    import stat as _stat

    log = log_fn or (lambda _m: None)
    plat_key = get_cft_platform_key()
    api_url = os.environ.get("AVS_CFT_API_URL", CHROME_FOR_TESTING_API).strip()
    cdir = Path(base_dir).resolve() / "stock_vault" / "chromium"
    cdir.mkdir(parents=True, exist_ok=True)

    try:
        log(f"[CHROMIUM] Checking latest official Google Chrome for Testing ({plat_key})...")
        req = _ureq.Request(api_url, headers={"User-Agent": "AetherVaultStudio/7.8"})
        with _ureq.urlopen(req, timeout=20) as resp:
            payload = _json.loads(resp.read().decode("utf-8"))
        stable = ((payload.get("channels") or {}).get("Stable")) or {}
        ver = str(stable.get("version") or "latest").strip()
        downloads = ((stable.get("downloads") or {}).get("chrome")) or []
        dl_url = ""
        for item in downloads:
            if item.get("platform") == plat_key and item.get("url"):
                dl_url = str(item["url"])
                break
        if not dl_url and plat_key == "linux-arm64":
            for item in downloads:
                if item.get("platform") == "linux64" and item.get("url"):
                    dl_url = str(item["url"])
                    break
        if not dl_url:
            return {"ok": False, "error": f"No official Chrome for Testing build found for platform '{plat_key}'."}

        cur_exe, _ = find_portable_chromium(base_dir)
        meta_p = cdir / "current.json"
        if cur_exe and meta_p.exists():
            try:
                old_m = _json.loads(meta_p.read_text(encoding="utf-8"))
                if old_m.get("version") == ver and Path(cur_exe).exists():
                    log(f"[CHROMIUM] Portable Chromium v{ver} is already up to date!")
                    return {"ok": True, "version": ver, "executable": cur_exe, "platform": plat_key, "already_installed": True}
            except Exception:
                pass

        zip_tmp = cdir / f"cft_{plat_key}_{ver}.zip"
        log(f"[CHROMIUM] Downloading Portable Chromium v{ver} ({plat_key}) from Google CDN...")
        dreq = _ureq.Request(dl_url, headers={"User-Agent": "AetherVaultStudio/7.8"})
        with _ureq.urlopen(dreq, timeout=180) as r, open(zip_tmp, "wb") as out_f:
            total = int(r.headers.get("Content-Length") or 0)
            done = 0
            last_pct = -1
            while True:
                chunk = r.read(262144)
                if not chunk:
                    break
                out_f.write(chunk)
                done += len(chunk)
                if total > 0:
                    pct = int((done / total) * 100)
                    if progress_cb:
                        progress_cb(pct, done / (1024 * 1024))
                    if pct >= last_pct + 15:
                        last_pct = pct
                        log(f"[CHROMIUM] Downloading... {pct}% ({done / (1024*1024):.1f} / {total / (1024*1024):.1f} MB)")

        ver_dir = cdir / ver
        if ver_dir.exists():
            shutil.rmtree(ver_dir, ignore_errors=True)
        ver_dir.mkdir(parents=True, exist_ok=True)
        log(f"[CHROMIUM] Extracting v{ver} into stock_vault/chromium/{ver} ...")
        with _zf.ZipFile(zip_tmp, "r") as zf:
            for member in zf.infolist():
                out_m = (ver_dir / member.filename).resolve()
                if ver_dir.resolve() not in out_m.parents and out_m != ver_dir.resolve():
                    continue
                zf.extract(member, ver_dir)
                if not IS_WINDOWS and (member.external_attr >> 16):
                    try:
                        os.chmod(out_m, (member.external_attr >> 16) & 0o777)
                    except Exception:
                        pass
        try:
            zip_tmp.unlink()
        except Exception:
            pass

        exe_found = None
        if IS_WINDOWS:
            cands = list(ver_dir.rglob("chrome.exe"))
        elif IS_MAC:
            cands = list(ver_dir.rglob("Google Chrome for Testing"))
        else:
            cands = [p for p in ver_dir.rglob("chrome") if p.is_file()]
        if cands:
            exe_found = cands[0].resolve()
            if not IS_WINDOWS:
                try:
                    exe_found.chmod(exe_found.stat().st_mode | _stat.S_IXUSR | _stat.S_IXGRP | _stat.S_IXOTH)
                except Exception:
                    pass
        if not exe_found or not exe_found.exists():
            return {"ok": False, "error": "Extracted Chrome for Testing archive, but could not locate executable."}

        meta_p.write_text(_json.dumps({
            "version": ver,
            "platform": plat_key,
            "executable": str(exe_found),
            "source": dl_url,
        }, indent=2), encoding="utf-8")

        for sibling in cdir.iterdir():
            if sibling.is_dir() and sibling.name != ver:
                shutil.rmtree(sibling, ignore_errors=True)

        log(f"[CHROMIUM OK] Portable Chromium v{ver} ready at {exe_found}")
        return {"ok": True, "version": ver, "executable": str(exe_found), "platform": plat_key}
    except Exception as e:
        return {"ok": False, "error": f"Portable Chromium download failed: {type(e).__name__}: {e}"}


def detect_chromium_browser(base_dir: Optional[Path] = None) -> Tuple[Optional[str], str]:
    """
    Finds the best standalone Chromium runtime:
      1. Portable official Google Chrome for Testing inside `stock_vault/chromium/` (zero OS browser needed!)
      2. Already-installed system Chromium browser (Brave, Chrome, Edge, Chromium, Vivaldi) if present
    """
    if base_dir is not None:
        p_exe, p_lbl = find_portable_chromium(base_dir)
        if p_exe:
            return p_exe, p_lbl

    candidates: List[Tuple[str, str]] = []
    if IS_WINDOWS:
        pf = os.environ.get("PROGRAMFILES", r"C:\Program Files")
        pf86 = os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")
        lad = os.environ.get("LOCALAPPDATA", "")
        candidates = [
            (os.path.join(pf, "BraveSoftware", "Brave-Browser", "Application", "brave.exe"), "Brave"),
            (os.path.join(pf86, "BraveSoftware", "Brave-Browser", "Application", "brave.exe"), "Brave"),
            (os.path.join(lad, "BraveSoftware", "Brave-Browser", "Application", "brave.exe"), "Brave"),
            (os.path.join(pf, "Google", "Chrome", "Application", "chrome.exe"), "Google Chrome"),
            (os.path.join(pf86, "Google", "Chrome", "Application", "chrome.exe"), "Google Chrome"),
            (os.path.join(lad, "Google", "Chrome", "Application", "chrome.exe"), "Google Chrome"),
            (os.path.join(pf86, "Microsoft", "Edge", "Application", "msedge.exe"), "Microsoft Edge"),
            (os.path.join(pf, "Microsoft", "Edge", "Application", "msedge.exe"), "Microsoft Edge"),
            (os.path.join(lad, "Vivaldi", "Application", "vivaldi.exe"), "Vivaldi"),
            (os.path.join(lad, "Chromium", "Application", "chrome.exe"), "Chromium"),
        ]
        for exe_name, label in (("brave", "Brave"), ("chrome", "Google Chrome"), ("msedge", "Microsoft Edge"), ("chromium", "Chromium")):
            found = shutil.which(exe_name)
            if found:
                candidates.append((found, label))
    elif IS_MAC:
        candidates = [
            ("/Applications/Brave Browser.app/Contents/MacOS/Brave Browser", "Brave"),
            ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "Google Chrome"),
            ("/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge", "Microsoft Edge"),
            ("/Applications/Chromium.app/Contents/MacOS/Chromium", "Chromium"),
            ("/Applications/Vivaldi.app/Contents/MacOS/Vivaldi", "Vivaldi"),
        ]
    else:
        for exe_name, label in (
            ("brave-browser", "Brave"), ("brave", "Brave"),
            ("google-chrome", "Google Chrome"), ("google-chrome-stable", "Google Chrome"),
            ("chromium", "Chromium"), ("chromium-browser", "Chromium"),
            ("microsoft-edge", "Microsoft Edge"), ("microsoft-edge-stable", "Microsoft Edge"),
            ("vivaldi", "Vivaldi"),
        ):
            found = shutil.which(exe_name)
            if found:
                candidates.append((found, label))

    for path_s, label in candidates:
        try:
            if path_s and Path(path_s).exists():
                return str(path_s), label
        except Exception:
            continue
    return None, ""


def _seed_quiet_chromium_profile(profile_dir: Path):
    """Pre-seeds First Run sentinel & quiet preferences so Brave/Chrome skip onboarding popups."""
    try:
        profile_dir.mkdir(parents=True, exist_ok=True)
        fr = profile_dir / "First Run"
        if not fr.exists():
            fr.write_text("", encoding="utf-8")
        def_dir = profile_dir / "Default"
        def_dir.mkdir(parents=True, exist_ok=True)
        prefs_p = def_dir / "Preferences"
        if not prefs_p.exists():
            import json as _json
            prefs_p.write_text(_json.dumps({
                "browser": {"has_seen_welcome_page": True, "check_default_browser": False},
                "brave": {"welcome_page_shown": True, "p3a": {"enabled": False}, "today": {"opted_in": False}},
                "distribution": {"skip_first_run_ui": True, "suppress_first_run_bubble": True},
            }), encoding="utf-8")
    except Exception:
        pass


def apply_studio_window_transparency(opacity_pct: int = 100, backdrop: str = "none", title_match: str = "AetherVault Studio") -> Tuple[bool, str]:
    """
    Applies true OS-level window translucency (SetLayeredWindowAttributes, 65%-100%) and optional
    Windows 11 DWM Titlebar Backdrop (Mica=2 / Acrylic=3) to the standalone AetherVault Studio desktop window.
    Safe, non-destructive no-op on macOS/Linux.
    """
    pct = max(65, min(100, int(opacity_pct or 100)))
    bd = (backdrop or "none").strip().lower()
    if not IS_WINDOWS or not hasattr(ctypes, "windll"):
        return True, f"Saved window opacity ({pct}%) — native OS window alpha is applied on Windows 10/11 desktop."

    try:
        user32 = ctypes.windll.user32
        dwmapi = getattr(ctypes.windll, "dwmapi", None)
        GWL_EXSTYLE = -20
        WS_EX_LAYERED = 0x00080000
        LWA_ALPHA = 0x00000002
        DWMWA_USE_IMMERSIVE_DARK_MODE = 20
        DWMWA_SYSTEMBACKDROP_TYPE = 38
        bd_map = {"none": 1, "mica": 2, "acrylic": 3, "tabbed": 4}
        bd_val = bd_map.get(bd, 1)
        alpha_byte = int(round((pct / 100.0) * 255))

        matched_hwnds: List[int] = []
        WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

        def _enum_cb(hwnd, _lparam):
            if not user32.IsWindowVisible(hwnd):
                return True
            length = user32.GetWindowTextLengthW(hwnd)
            if length > 0:
                buf = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buf, length + 1)
                if title_match.lower() in buf.value.lower():
                    matched_hwnds.append(int(hwnd))
            return True

        user32.EnumWindows(WNDENUMPROC(_enum_cb), 0)
        if not matched_hwnds:
            return False, "No open AetherVault Studio desktop window found yet (will auto-apply on launch)."

        for hwnd in matched_hwnds:
            ex_style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            if pct < 100:
                user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style | WS_EX_LAYERED)
                user32.SetLayeredWindowAttributes(hwnd, 0, alpha_byte, LWA_ALPHA)
            else:
                if ex_style & WS_EX_LAYERED:
                    user32.SetLayeredWindowAttributes(hwnd, 0, 255, LWA_ALPHA)
                    user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style & (~WS_EX_LAYERED))
            if dwmapi is not None:
                try:
                    dark_v = ctypes.c_int(1)
                    dwmapi.DwmSetWindowAttribute(hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, ctypes.byref(dark_v), ctypes.sizeof(dark_v))
                    b_v = ctypes.c_int(bd_val)
                    dwmapi.DwmSetWindowAttribute(hwnd, DWMWA_SYSTEMBACKDROP_TYPE, ctypes.byref(b_v), ctypes.sizeof(b_v))
                except Exception:
                    pass
        return True, f"Applied {pct}% window opacity & '{bd}' DWM backdrop to {len(matched_hwnds)} AetherVault window(s)!"
    except Exception as e:
        return False, f"Window transparency error: {type(e).__name__}: {e}"


def launch_chromium_app_window(
    url: str,
    profile_dir: Path,
    prefer_app_mode: bool = True,
    base_dir: Optional[Path] = None,
    prefer_portable_only: bool = False,
    client_engine: str = "portable_chromium",
) -> Tuple[bool, str]:
    import webbrowser
    target_url = (url or "").strip()
    if not target_url:
        return False, "Missing URL."
    eng = (client_engine or "portable_chromium").strip().lower()
    if not prefer_app_mode or eng == "default_browser":
        try:
            webbrowser.open(target_url)
            return True, "Opened in default system browser."
        except Exception as e:
            return False, f"Could not launch browser: {e}"

    exe, label = (None, "")
    if eng == "portable_chromium" or prefer_portable_only:
        if base_dir is not None:
            exe, label = find_portable_chromium(base_dir)
        if not exe and not prefer_portable_only:
            exe, label = detect_chromium_browser(base_dir)
    else:
        exe, label = detect_chromium_browser(base_dir)

    if exe:
        try:
            p_dir = Path(profile_dir).resolve()
            _seed_quiet_chromium_profile(p_dir)
            args = [
                exe,
                f"--app={target_url}",
                f"--user-data-dir={str(p_dir)}",
                "--window-size=1360,860",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-default-apps",
                "--disable-sync",
                "--disable-component-update",
                "--disable-session-crashed-bubble",
                "--disable-features=BraveNews,BraveRewards,BraveWallet,BraveVPN,BraveAIChat",
            ]
            kwargs: Dict[str, Any] = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
            if IS_WINDOWS:
                kwargs["creationflags"] = getattr(subprocess, "DETACHED_PROCESS", 0x00000008) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
            else:
                kwargs["start_new_session"] = True
            subprocess.Popen(args, **kwargs)
            return True, f"Launched standalone App Window via {label}."
        except Exception:
            pass
    try:
        webbrowser.open(target_url)
        return True, "Opened in default system browser."
    except Exception as e:
        return False, f"Could not launch browser: {e}"


def is_pid_running(pid: int) -> bool:
    if not pid or pid <= 0:
        return False
    try:
        if IS_WINDOWS:
            out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True, timeout=4)
            return str(pid) in (out.stdout or "")
        os.kill(pid, 0)
        return True
    except Exception:
        return False


def list_computer_drives_and_places() -> List[Dict[str, str]]:
    """Cross-platform Computer-Wide Explorer root discovery (Windows drives, macOS /Volumes, Linux/Unix /mnt & /media)."""
    places: List[Dict[str, str]] = []
    seen_paths = set()
    home = Path.home()

    def _add(rid: str, label: str, icon: str, path_obj: Path):
        try:
            if not path_obj.exists() or not path_obj.is_dir():
                return
            res_s = str(path_obj.resolve())
            key = res_s.lower() if IS_WINDOWS else res_s
            if key in seen_paths:
                return
            seen_paths.add(key)
            places.append({"id": rid, "label": label[:42], "icon": icon, "path": res_s})
        except Exception:
            pass

    _add("pc_home", "Home", "🏠", home)
    for rid, lbl, ico, folder in (
        ("pc_desktop", "Desktop", "🖥️", "Desktop"),
        ("pc_downloads", "Downloads", "⬇️", "Downloads"),
        ("pc_pictures", "Pictures", "🖼️", "Pictures"),
        ("pc_videos", "Videos", "🎬", "Movies" if IS_MAC else "Videos"),
        ("pc_music", "Music", "🎵", "Music"),
        ("pc_documents", "Documents", "📁", "Documents"),
    ):
        _add(rid, lbl, ico, home / folder)

    if IS_WINDOWS:
        import string
        for letter in string.ascii_uppercase:
            drv = Path(f"{letter}:\\")
            if drv.exists():
                _add(f"pc_drive_{letter.lower()}", f"Drive ({letter}:)", "💿", drv)
    elif IS_MAC:
        vols = Path("/Volumes")
        if vols.exists():
            for v in sorted(vols.iterdir()):
                if v.is_dir():
                    _add(f"pc_vol_{v.name.lower().replace(' ', '_')[:24]}", v.name, "💿", v)
        _add("pc_root", "Macintosh HD (/)", "💿", Path("/"))
    else:
        for mount_base in (Path("/mnt"), Path("/media"), Path("/run/media")):
            if mount_base.exists() and mount_base.is_dir():
                try:
                    for sub in sorted(mount_base.iterdir())[:12]:
                        if sub.is_dir():
                            _add(f"pc_mnt_{sub.name.lower().replace(' ', '_')[:24]}", f"{mount_base.name}/{sub.name}", "💿", sub)
                except Exception:
                    pass
        _add("pc_root", "Filesystem (/)", "💿", Path("/"))

    return places
