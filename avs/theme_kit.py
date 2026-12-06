"""
avs/theme_kit.py — Modular Theme Kit & Custom CSS Sanitizer (AetherVault Studio v9.1.0 Compass).
Zero third-party dependencies (100% Python stdlib).
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REQUIRED_COLOR_KEYS = ("bg", "sidebar", "panel", "accent", "accent_soft", "text", "border")
DEFAULT_COLORS: Dict[str, str] = {
    "bg": "#0d0e12",
    "sidebar": "#14151c",
    "panel": "#1b1d27",
    "accent": "#7c3aed",
    "accent_soft": "#a78bfa",
    "text": "#e5e7eb",
    "border": "#2b2e3d",
}

_DANGEROUS_CSS_PATTERNS = (
    (re.compile(r"@import\b[^;]*;?", re.I), "Removed blocked @import rule"),
    (re.compile(r"expression\s*\([^)]*\)", re.I), "Removed legacy CSS expression()"),
    (re.compile(r"javascript\s*:", re.I), "Removed javascript: URI"),
    (re.compile(r"vbscript\s*:", re.I), "Removed vbscript: URI"),
    (re.compile(r"behavior\s*:[^;{}]*;?", re.I), "Removed IE behavior: directive"),
    (re.compile(r"-moz-binding\s*:[^;{}]*;?", re.I), "Removed -moz-binding directive"),
    (re.compile(r"url\s*\(\s*['\"]?\s*(?:https?:|//|file:|ftp:)[^)]*\)", re.I), "Removed external url() fetch"),
    (re.compile(r"</?script\b[^>]*>", re.I), "Removed embedded script tag"),
)


def sanitize_theme_id(raw_id: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9_-]", "_", str(raw_id or "").strip()).strip("_-").lower()
    if not clean or clean.startswith("_"):
        return ""
    return clean[:48]


def _clean_color(val: Any, fallback: str) -> str:
    s = str(val or "").strip()
    if re.fullmatch(r"#[0-9a-fA-F]{3,8}", s) or re.fullmatch(r"rgba?\([0-9.,\s%]+\)", s):
        return s
    return fallback


def _scope_selector_list(selector_str: str, prefix: str) -> str:
    parts = [p.strip() for p in selector_str.split(",") if p.strip()]
    out: List[str] = []
    for p in parts:
        if prefix in p:
            out.append(p)
        elif p == "body" or p.startswith("body.") or p.startswith("body[") or p.startswith("body:"):
            out.append(prefix + p[4:])
        elif p == ":root" or p == "html":
            out.append(prefix)
        else:
            out.append(f"{prefix} {p}")
    return ", ".join(out) if out else prefix


def sanitize_custom_theme_css(raw_css: str, theme_id: str = "custom") -> Tuple[str, List[str]]:
    warnings: List[str] = []
    tid = sanitize_theme_id(theme_id) or "custom"
    css = str(raw_css or "")
    for pat, msg in _DANGEROUS_CSS_PATTERNS:
        if pat.search(css):
            css = pat.sub("", css)
            warnings.append(msg)

    css = css.strip()
    if not css:
        return "", warnings

    prefix = f'body[data-theme-fx="{tid}"]'
    out_lines: List[str] = []
    buf = ""
    depth = 0
    in_at_block = False
    for ch in css:
        if ch == "{":
            header = buf.strip()
            buf = ""
            if depth == 0:
                if header.startswith("@"):
                    in_at_block = True
                    out_lines.append(header + " {")
                else:
                    out_lines.append(_scope_selector_list(header, prefix) + " {")
            elif in_at_block and depth == 1 and not header.lower().startswith(("@", "from", "to")) and not re.match(r"^\d+%$", header):
                out_lines.append("  " + _scope_selector_list(header, prefix) + " {")
            else:
                out_lines.append(header + " {")
            depth += 1
        elif ch == "}":
            body = buf.strip()
            buf = ""
            if body:
                out_lines.append("  " + body)
            depth = max(0, depth - 1)
            if in_at_block and depth == 0:
                in_at_block = False
            out_lines.append("}")
        else:
            buf += ch
    if buf.strip():
        out_lines.append(buf.strip())
    return "\n".join(out_lines), warnings


def normalize_theme_dict(raw: Dict[str, Any], fallback_id: str, source: str = "stock", css_text: str = "") -> Dict[str, Any]:
    tid = sanitize_theme_id(str(raw.get("id") or fallback_id)) or sanitize_theme_id(fallback_id) or "custom_theme"
    raw_colors = raw.get("colors") if isinstance(raw.get("colors"), dict) else {}
    colors = {k: _clean_color(raw_colors.get(k), DEFAULT_COLORS[k]) for k in REQUIRED_COLOR_KEYS}
    clean_css = ""
    css_warnings: List[str] = []
    if css_text:
        if source == "stock":
            clean_css = str(css_text)
        else:
            clean_css, css_warnings = sanitize_custom_theme_css(css_text, tid)
    return {
        "id": tid,
        "name": str(raw.get("name") or tid.replace("_", " ").title())[:64],
        "icon": str(raw.get("icon") or "🎨")[:8],
        "category": str(raw.get("category") or ("custom" if source == "custom" else "classic"))[:24],
        "featured": bool(raw.get("featured", True)),
        "has_fx": bool(raw.get("has_fx", bool(clean_css))),
        "order": int(raw.get("order") or (900 if source == "custom" else 100)),
        "tagline": str(raw.get("tagline") or "")[:140],
        "author": str(raw.get("author") or "Local Creator")[:64],
        "version": str(raw.get("version") or "1.0.0")[:24],
        "license": str(raw.get("license") or "MIT")[:32],
        "preview_gradient": str(raw.get("preview_gradient") or f"linear-gradient(135deg,{colors['bg']},{colors['accent']})")[:180],
        "preview_text_color": _clean_color(raw.get("preview_text_color"), colors["text"]),
        "preview_border": str(raw.get("preview_border") or f"1px solid {colors['border']}")[:80],
        "colors": colors,
        "css": clean_css,
        "css_warnings": css_warnings,
        "source": source,
    }


class ThemeManager:
    def __init__(self, code_dir: Path, base_dir: Path):
        self.code_dir = Path(code_dir).resolve()
        self.base_dir = Path(base_dir).resolve()
        self.stock_dir = self.code_dir / "avs" / "themes"
        self.custom_dir = self.base_dir / "custom_themes"
        self.themes: Dict[str, Dict[str, Any]] = {}
        self.errors: Dict[str, str] = {}
        self._last_fp: Any = None
        self.reload()

    def _compute_dir_fingerprint(self) -> Any:
        snap: List[Tuple[str, float, int]] = []
        for root_d in (self.stock_dir, self.custom_dir):
            if not root_d.exists():
                continue
            for p in sorted(root_d.rglob("*")):
                if p.is_file() and p.suffix.lower() in (".json", ".css"):
                    try:
                        st = p.stat()
                        snap.append((p.relative_to(root_d).as_posix(), st.st_mtime, st.st_size))
                    except Exception:
                        pass
        return tuple(snap)

    def sync_if_changed(self) -> bool:
        fp = self._compute_dir_fingerprint()
        if fp != self._last_fp:
            self.reload()
            return True
        return False

    def _load_theme_json_file(self, jf: Path, source: str) -> None:
        try:
            raw = json.loads(jf.read_text(encoding="utf-8"))
            if not isinstance(raw, dict):
                raise ValueError("Theme JSON must be an object.")
            css_text = ""
            css_rel = str(raw.get("css_file") or "").strip()
            if css_rel:
                css_p = (jf.parent / Path(css_rel).name).resolve()
                if css_p.parent == jf.parent.resolve() and css_p.is_file():
                    css_text = css_p.read_text(encoding="utf-8", errors="replace")
            elif isinstance(raw.get("custom_css"), str):
                css_text = raw["custom_css"]
            fallback_id = jf.parent.name if jf.name.lower() == "theme.json" else jf.stem
            norm = normalize_theme_dict(raw, fallback_id=fallback_id, source=source, css_text=css_text)
            self.themes[norm["id"]] = norm
        except Exception as exc:
            self.errors[jf.name] = str(exc)

    def reload(self) -> Dict[str, Dict[str, Any]]:
        self.themes = {}
        self.errors = {}
        if self.stock_dir.exists():
            for jf in sorted(self.stock_dir.glob("*.json")):
                if jf.name.startswith("_"):
                    continue
                self._load_theme_json_file(jf, "stock")
        if self.custom_dir.exists():
            for item in sorted(self.custom_dir.iterdir()):
                if item.name.startswith("_"):
                    continue
                if item.is_file() and item.suffix.lower() == ".json":
                    self._load_theme_json_file(item, "custom")
                elif item.is_dir():
                    tj = item / "theme.json"
                    if tj.is_file():
                        self._load_theme_json_file(tj, "custom")
        self._last_fp = self._compute_dir_fingerprint()
        return self.themes

    def list_public(self) -> List[Dict[str, Any]]:
        return sorted(self.themes.values(), key=lambda t: (int(t.get("order", 100)), str(t.get("name", "")).lower()))

    def get_theme(self, theme_id: str) -> Optional[Dict[str, Any]]:
        key = str(theme_id or "").strip().lower()
        if key in self.themes:
            return self.themes[key]
        for t in self.themes.values():
            if t["name"].lower() == key or t["id"].lower() == key:
                return t
        return None

    def get_colors_map(self) -> Dict[str, Dict[str, str]]:
        return {tid: dict(t["colors"]) for tid, t in self.themes.items()}

    def export_custom_theme(
        self,
        name: str,
        colors: Dict[str, Any],
        tagline: str = "Custom theme exported from AetherVault Studio",
        author: str = "Local Creator",
        icon: str = "🎨",
        custom_css: str = "",
        theme_id: str = "",
        preview_gradient: str = "",
    ) -> Dict[str, Any]:
        tid = sanitize_theme_id(theme_id or name)
        if not tid:
            return {"ok": False, "error": "Invalid theme ID or name."}
        self.custom_dir.mkdir(parents=True, exist_ok=True)
        dest_dir = (self.custom_dir / tid).resolve()
        if self.custom_dir.resolve() not in dest_dir.parents:
            return {"ok": False, "error": "Invalid theme destination path."}
        dest_dir.mkdir(parents=True, exist_ok=True)

        norm_colors = {k: _clean_color((colors or {}).get(k), DEFAULT_COLORS[k]) for k in REQUIRED_COLOR_KEYS}
        clean_css, warns = sanitize_custom_theme_css(custom_css, tid)
        meta: Dict[str, Any] = {
            "id": tid,
            "name": str(name or tid)[:64],
            "icon": str(icon or "🎨")[:8],
            "category": "custom",
            "featured": True,
            "tagline": str(tagline or "")[:140],
            "author": str(author or "Local Creator")[:64],
            "version": "1.0.0",
            "license": "CC BY 4.0",
            "preview_gradient": str(preview_gradient or f"linear-gradient(135deg,{norm_colors['bg']},{norm_colors['accent']})")[:180],
            "preview_text_color": norm_colors["text"],
            "colors": norm_colors,
        }
        if clean_css:
            meta["css_file"] = "theme.css"
            (dest_dir / "theme.css").write_text(clean_css + "\n", encoding="utf-8", newline="\n")
        (dest_dir / "theme.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        self.reload()
        return {"ok": True, "id": tid, "theme": self.themes.get(tid), "warnings": warns, "path": str(dest_dir)}

    def delete_custom_theme(self, theme_id: str) -> Dict[str, Any]:
        tid = sanitize_theme_id(theme_id)
        if not tid:
            return {"ok": False, "error": "Invalid theme ID."}
        existing = self.themes.get(tid)
        if existing and existing.get("source") == "stock":
            return {"ok": False, "error": "Cannot delete a built-in stock theme."}
        removed = False
        sub = (self.custom_dir / tid).resolve()
        if self.custom_dir.resolve() in sub.parents and sub.exists():
            shutil.rmtree(sub)
            removed = True
        jf = (self.custom_dir / f"{tid}.json").resolve()
        if self.custom_dir.resolve() in jf.parents and jf.is_file():
            jf.unlink()
            removed = True
        self.reload()
        if not removed:
            return {"ok": False, "error": f"Custom theme '{tid}' not found."}
        return {"ok": True, "deleted": tid}


def verify_theme_target(target_path: Path) -> Dict[str, Any]:
    p = Path(target_path).resolve()
    if not p.exists():
        return {"ok": False, "error": f"Theme target not found: {p}"}
    jf = (p / "theme.json") if p.is_dir() else p
    if not jf.is_file():
        return {"ok": False, "error": f"Missing theme.json in {p.name}"}
    try:
        raw = json.loads(jf.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            return {"ok": False, "error": "theme.json must be a JSON object."}
        css_text = ""
        css_rel = str(raw.get("css_file") or "").strip()
        if css_rel:
            cp = (jf.parent / Path(css_rel).name).resolve()
            if cp.is_file():
                css_text = cp.read_text(encoding="utf-8", errors="replace")
        norm = normalize_theme_dict(raw, fallback_id=p.stem, source="custom", css_text=css_text)
        return {"ok": True, "id": norm["id"], "name": norm["name"], "warnings": norm.get("css_warnings") or []}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
