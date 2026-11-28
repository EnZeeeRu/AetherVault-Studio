"""
avs/web_explorer.py — Leo-Style Online Search, AI Overview & Contained Mini-Browser Engine (v7.1 Lamppost).
Zero extra pip dependencies beyond existing stack (`requests`, optional `ddgs`, optional `bs4`).
Provides:
  - `search_web_structured(query, max_results=10, mode="web")`: clean list of {index, title, url, domain, snippet, source, date}
  - `fetch_clean_page_html(url)`: fetches & sanitizes any webpage into a safe, interactive contained mini-browser view
    (resolves relative links/images, strips scripts/trackers, intercepts clicks via postMessage so you can browse inside AVS
    even on sites that send X-Frame-Options: DENY!)
  - `build_extractive_overview(query, results)`: instant cited summary fallback when no local/cloud LLM is loaded.
"""
from __future__ import annotations

import html
import re
import urllib.parse
import xml.etree.ElementTree as ET
from typing import Any, Dict, List

import requests

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None

DDGS = None
DDGS_IS_MODERN = False
try:
    from ddgs import DDGS as _MODERN_DDGS
    DDGS = _MODERN_DDGS
    DDGS_IS_MODERN = True
except ImportError:
    try:
        from duckduckgo_search import DDGS as _LEGACY_DDGS
        DDGS = _LEGACY_DDGS
    except ImportError:
        DDGS = None

UA_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9,es;q=0.8",
}


def _extract_domain(url: str) -> str:
    try:
        host = urllib.parse.urlparse(url).netloc.lower()
        return host[4:] if host.startswith("www.") else host
    except Exception:
        return ""


def _clean_ddg_redirect(href: str) -> str:
    u = (href or "").strip()
    if not u:
        return ""
    if u.startswith("//"):
        u = "https:" + u
    if "duckduckgo.com/l/?" in u or "uddg=" in u:
        try:
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(u).query)
            if "uddg" in qs and qs["uddg"]:
                return qs["uddg"][0]
        except Exception:
            pass
    return u


def _normalize_results(raw_items: List[Dict[str, Any]], max_results: int = 10) -> List[Dict[str, Any]]:
    seen_urls = set()
    out: List[Dict[str, Any]] = []
    for it in raw_items:
        url = _clean_ddg_redirect(str(it.get("url") or it.get("href") or it.get("link") or ""))
        title = re.sub(r"\s+", " ", str(it.get("title") or "")).strip()
        snippet = re.sub(r"\s+", " ", str(it.get("snippet") or it.get("body") or "")).strip()
        if not url or not re.match(r"^https?://", url, flags=re.IGNORECASE):
            continue
        norm_u = url.rstrip("/").lower()
        if norm_u in seen_urls:
            continue
        seen_urls.add(norm_u)
        out.append({
            "index": len(out) + 1,
            "title": title[:160] or _extract_domain(url) or url[:80],
            "url": url,
            "domain": _extract_domain(url),
            "snippet": snippet[:340],
            "source": str(it.get("source") or _extract_domain(url))[:60],
            "date": str(it.get("date") or "")[:24],
        })
        if len(out) >= max_results:
            break
    return out


def _search_google_news_rss(query: str, max_results: int = 8) -> List[Dict[str, Any]]:
    url = f"https://news.google.com/rss/search?q={urllib.parse.quote(query)}&hl=en-US&gl=US&ceid=US:en"
    try:
        r = requests.get(url, headers={"User-Agent": "AetherVaultStudio/7.1"}, timeout=9)
        if r.status_code != 200 or not r.content:
            return []
        root = ET.fromstring(r.content)
        out = []
        for item in root.findall(".//item")[:max_results]:
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            pub = (item.findtext("pubDate") or "").strip()[:16]
            src_el = item.find("source")
            src_name = (src_el.text or "").strip() if src_el is not None and src_el.text else ""
            desc = re.sub(r"<[^>]+>", " ", (item.findtext("description") or "")).strip()
            if title and link:
                out.append({"title": title, "url": link, "snippet": desc[:260], "source": src_name, "date": pub})
        return out
    except Exception:
        return []


def search_web_structured(query: str, max_results: int = 8, mode: str = "web", offline_mode: bool = False) -> Dict[str, Any]:
    """Multi-tier structured web search returning clean result cards with clickable URLs."""
    q = (query or "").strip()
    if not q:
        return {"ok": False, "query": q, "results": [], "error": "Enter a search query first."}
    if offline_mode:
        return {"ok": False, "query": q, "results": [], "error": "Offline Mode is ON — disable Offline Mode to search the web."}

    collected: List[Dict[str, Any]] = []
    engine_used = "none"

    if mode == "news":
        news_hits = _search_google_news_rss(q, max_results=max_results)
        if news_hits:
            collected.extend(news_hits)
            engine_used = "Google News RSS"

    # Tier 1: DDGS
    if len(collected) < max_results and DDGS is not None:
        try:
            if DDGS_IS_MODERN:
                hits = list(DDGS(timeout=9).text(q, max_results=max_results) or [])
            else:
                with DDGS() as d:
                    hits = list(d.text(q, max_results=max_results) or [])
            if hits:
                collected.extend(hits)
                engine_used = "DDGS Metasearch" if engine_used == "none" else f"{engine_used} + DDGS"
        except Exception:
            pass

    # Tier 2: DuckDuckGo Lite / HTML scraper
    if len(collected) < 3 and BeautifulSoup is not None:
        for ep_url, is_lite in (("https://lite.duckduckgo.com/lite/", True), ("https://html.duckduckgo.com/html/", False)):
            try:
                r = requests.post(
                    ep_url,
                    data={"q": q},
                    headers={**UA_HEADERS, "Referer": ep_url, "Content-Type": "application/x-www-form-urlencoded"},
                    timeout=9,
                )
                if r.status_code == 200 and r.text:
                    soup = BeautifulSoup(r.text, "html.parser")
                    if is_lite:
                        links = soup.select("a.result-link")
                        snips = soup.select("td.result-snippet")
                        for i, lk in enumerate(links[:max_results]):
                            sn = snips[i].get_text(" ", strip=True) if i < len(snips) else ""
                            collected.append({"title": lk.get_text(" ", strip=True), "url": lk.get("href") or "", "snippet": sn})
                    else:
                        for card in soup.select(".result__body")[:max_results]:
                            a = card.select_one("a.result__a")
                            sn = card.select_one(".result__snippet")
                            if a:
                                collected.append({
                                    "title": a.get_text(" ", strip=True),
                                    "url": a.get("href") or "",
                                    "snippet": sn.get_text(" ", strip=True) if sn else "",
                                })
                    if collected:
                        engine_used = "DuckDuckGo Web"
                        break
            except Exception:
                continue

    # Tier 3: Wikipedia OpenSearch fallback
    if len(collected) < 3:
        try:
            wk = requests.get(
                "https://en.wikipedia.org/w/api.php",
                params={"action": "query", "list": "search", "srsearch": q, "srlimit": 5, "utf8": 1, "format": "json"},
                headers={"User-Agent": "AetherVaultStudio/7.1"},
                timeout=8,
            )
            if wk.status_code == 200:
                for h in ((wk.json().get("query") or {}).get("search") or []):
                    t = str(h.get("title") or "").strip()
                    if t:
                        collected.append({
                            "title": f"{t} — Wikipedia",
                            "url": f"https://en.wikipedia.org/wiki/{urllib.parse.quote(t.replace(' ', '_'))}",
                            "snippet": re.sub(r"<[^>]+>", "", h.get("snippet") or "").strip(),
                            "source": "Wikipedia",
                        })
                if collected and engine_used == "none":
                    engine_used = "Wikipedia"
        except Exception:
            pass

    results = _normalize_results(collected, max_results=max_results)
    return {
        "ok": True,
        "query": q,
        "mode": mode,
        "engine": engine_used,
        "results": results,
        "count": len(results),
    }


def build_extractive_overview(query: str, results: List[Dict[str, Any]]) -> str:
    """Instant grounded overview with [1]..[N] citations when no LLM is loaded."""
    if not results:
        return f"No live web results were returned for '{query}'."
    lines = [f"**Quick Web Summary for \"{query}\":**", ""]
    for r in results[:5]:
        sn = (r.get("snippet") or r.get("title") or "").strip()
        lines.append(f"- **{r.get('title', 'Result')}** [{r['index']}]: {sn[:220]}")
    lines.append("\n*Tip: Load a local GGUF model or Smart API key for full AI-synthesized overviews.*")
    return "\n".join(lines)


def fetch_clean_page_html(url: str, offline_mode: bool = False) -> Dict[str, Any]:
    """
    Fetches any webpage and builds a safe, dark-themed, interactive contained mini-browser HTML document:
    - Works even on websites that send X-Frame-Options: DENY / CSP frame-ancestors
    - Strips <script>, ads, popups & tracking iframes
    - Resolves relative href/src URLs against final URL
    - Intercepts link clicks via postMessage so clicking links navigates inside AetherVault's mini-browser!
    """
    if offline_mode:
        return {"ok": False, "error": "Offline Mode is ON."}
    u = (url or "").strip()
    if not u:
        return {"ok": False, "error": "URL is required."}
    if not re.match(r"^https?://", u, flags=re.IGNORECASE):
        u = "https://" + u

    try:
        r = requests.get(u, headers=UA_HEADERS, timeout=14, allow_redirects=True)
        final_url = str(r.url or u)
        ctype = (r.headers.get("Content-Type") or "").lower()
        if "pdf" in ctype:
            return {
                "ok": True, "url": u, "final_url": final_url, "title": final_url.rsplit("/", 1)[-1] or "PDF Document",
                "domain": _extract_domain(final_url), "is_pdf": True,
                "clean_html": f"<div style='padding:24px;color:#e5e7eb;font-family:system-ui;'><h3>📕 PDF Document</h3><p>{html.escape(final_url)}</p><p>Click <b>↗️ Open in Default Browser</b> above to view this PDF.</p></div>",
                "plain_text": f"[PDF URL: {final_url}]",
            }
        raw_html = r.text or ""
        title = _extract_domain(final_url) or final_url
        plain_text = ""
        body_inner = ""

        if BeautifulSoup is not None:
            soup = BeautifulSoup(raw_html, "html.parser")
            if soup.title and soup.title.string:
                title = re.sub(r"\s+", " ", soup.title.string).strip()[:140]
            for bad in soup(["script", "style", "noscript", "iframe", "object", "embed", "svg", "canvas", "form", "nav", "footer", "aside"]):
                bad.decompose()
            # Resolve relative URLs on links & images
            for a in soup.find_all("a", href=True):
                abs_h = urllib.parse.urljoin(final_url, a["href"])
                if abs_h.startswith(("http://", "https://")):
                    a["href"] = abs_h
                    a["data-avs-href"] = abs_h
                else:
                    a["href"] = "#"
            for img in soup.find_all("img"):
                src = img.get("src") or img.get("data-src") or ""
                if src:
                    img["src"] = urllib.parse.urljoin(final_url, src)
                    img["loading"] = "lazy"
                    for attr in ("srcset", "sizes", "width", "height"):
                        img.attrs.pop(attr, None)
            # Pick main/article container if substantial, else body
            main_el = soup.find("article") or soup.find("main") or soup.body or soup
            if main_el and len(main_el.get_text(" ", strip=True)) < 180 and soup.body:
                main_el = soup.body
            plain_text = re.sub(r"\s+", " ", main_el.get_text(" ", strip=True)).strip()
            body_inner = str(main_el)[:180000]
        else:
            plain_text = re.sub(r"<[^>]+>", " ", raw_html)
            plain_text = re.sub(r"\s+", " ", plain_text).strip()
            body_inner = f"<p>{html.escape(plain_text[:25000])}</p>"

        contained_doc = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><base href="{html.escape(final_url)}">
<style>
  :root {{ color-scheme: dark; }}
  body {{ margin:0; padding:18px 22px; font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif; background:#0b0e17; color:#e5e7eb; line-height:1.62; font-size:15px; word-wrap:break-word; }}
  a {{ color:#38bdf8; text-decoration:underline; cursor:pointer; }}
  a:hover {{ color:#a78bfa; }}
  img {{ max-width:100%; height:auto; border-radius:8px; margin:10px 0; }}
  h1,h2,h3,h4 {{ color:#fff; line-height:1.3; margin-top:1.1em; }}
  pre,code {{ background:#111626; color:#a7f3d0; padding:2px 6px; border-radius:6px; overflow-x:auto; }}
  pre {{ padding:12px; border:1px solid #26304a; }}
  blockquote {{ border-left:3px solid #7c3aed; margin:12px 0; padding:6px 14px; background:rgba(124,58,237,0.1); border-radius:0 8px 8px 0; }}
  table {{ border-collapse:collapse; width:100%; margin:12px 0; font-size:13.5px; }}
  th,td {{ border:1px solid #2b3248; padding:6px 9px; text-align:left; }}
  th {{ background:#141a2e; }}
</style>
</head><body>
<div style="font-size:12px;color:#94a3b8;margin-bottom:10px;padding-bottom:8px;border-bottom:1px solid #232a3e;">
  🌐 <b>{html.escape(_extract_domain(final_url))}</b> • {html.escape(title)}
</div>
{body_inner}
<script>
document.addEventListener('click', function(e) {{
  var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
  if (!a) return;
  var href = a.getAttribute('data-avs-href') || a.href || '';
  if (href && /^https?:\\/\\//i.test(href)) {{
    e.preventDefault();
    window.parent.postMessage({{ type: 'avs_mini_nav', url: href }}, '*');
  }}
}});
</script>
</body></html>"""

        return {
            "ok": True,
            "url": u,
            "final_url": final_url,
            "title": title,
            "domain": _extract_domain(final_url),
            "clean_html": contained_doc,
            "plain_text": plain_text[:20000],
            "word_count": len(plain_text.split()),
        }
    except Exception as e:
        return {"ok": False, "url": u, "error": f"Could not load page: {type(e).__name__}: {e}"}
