"""
avs/world_feeds.py — World Pulse Public OSINT Telemetry Aggregator (ArVOS v10.0.0 Ether).
100% Python Standard Library (backed by avs.security SSRF guard & avs.error_hub).

Scope & Goodwill Invariant:
  Aggregates strictly PUBLIC, open-broadcast global telemetry (earthquakes, orbital
  satellites, public ADS-B aircraft transponders, global news events, and open weather).
  Zero private tracking, zero personal data scraping, zero idle background polling
  (0% CPU when World Pulse is closed).

Supported Zero-Key Public Layers:
  - `quakes`     : USGS Earthquake Hazards Program (GeoJSON M2.5+ past 24h)
  - `satellites` : CelesTrak Public Orbital Elements (Space Stations & Science Sats)
  - `flights`    : adsb.fi Public Open ADS-B v2 (aircraft within radius of lat/lon)
  - `events`     : GDELT Project 2.0 Global News & Situational Events
  - `weather`    : Open-Meteo Public Weather API
"""
from __future__ import annotations

import json
import math
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple

from avs import error_hub, security

USER_AGENT = "AetherVaultStudio/10.0.0-Ether-WorldPulse"

WORLD_FEED_CREDITS: List[Dict[str, str]] = [
    {"id": "usgs", "name": "USGS Earthquake Hazards Program", "layer": "quakes", "url": "https://earthquake.usgs.gov/", "license": "Public Domain (US Government)"},
    {"id": "celestrak", "name": "CelesTrak (Dr. T.S. Kelso)", "layer": "satellites", "url": "https://celestrak.org/", "license": "Public Orbital Data"},
    {"id": "adsbfi", "name": "adsb.fi Open ADS-B Network", "layer": "flights", "url": "https://adsb.fi/", "license": "Open Data / ODbL"},
    {"id": "gdelt", "name": "The GDELT Project 2.0", "layer": "events", "url": "https://www.gdeltproject.org/", "license": "Open Global Event Data"},
    {"id": "open_meteo", "name": "Open-Meteo Weather API", "layer": "weather", "url": "https://open-meteo.com/", "license": "CC BY 4.0"},
    {"id": "osm_leaflet", "name": "OpenStreetMap & Leaflet", "layer": "basemap", "url": "https://www.openstreetmap.org/copyright", "license": "ODbL / BSD-2-Clause"},
]

LAYER_SPECS: Dict[str, Dict[str, Any]] = {
    "quakes": {
        "id": "quakes",
        "name": "Earthquakes (USGS 24h)",
        "icon": "🌋",
        "ttl_sec": 300,
        "requires_coords": False,
        "source": "USGS Earthquake Hazards Program",
    },
    "satellites": {
        "id": "satellites",
        "name": "Orbital Satellites (CelesTrak)",
        "icon": "🛰️",
        "ttl_sec": 1800,
        "requires_coords": False,
        "source": "CelesTrak",
    },
    "flights": {
        "id": "flights",
        "name": "Live Aircraft (adsb.fi)",
        "icon": "✈️",
        "ttl_sec": 25,
        "requires_coords": True,
        "source": "adsb.fi",
    },
    "events": {
        "id": "events",
        "name": "Global Events (GDELT 2.0)",
        "icon": "🌍",
        "ttl_sec": 600,
        "requires_coords": False,
        "source": "GDELT Project",
    },
    "weather": {
        "id": "weather",
        "name": "Regional Weather (Open-Meteo)",
        "icon": "🌦️",
        "ttl_sec": 600,
        "requires_coords": True,
        "source": "Open-Meteo",
    },
}


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * r * math.asin(min(1.0, math.sqrt(max(0.0, a))))


def _default_get_json(url: str, timeout: float = 12.0) -> Dict[str, Any]:
    ok_u, u_err = security.is_safe_public_url(url, allow_private_lan=False)
    if not ok_u:
        return {"ok": False, "error": u_err, "data": None}
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(2 * 1024 * 1024).decode("utf-8", errors="replace")
            return {"ok": True, "status": int(getattr(resp, "status", 200)), "data": json.loads(raw)}
    except urllib.error.HTTPError as he:
        return {"ok": False, "status": int(he.code), "error": f"HTTP {he.code}: {he.reason}", "data": None}
    except Exception as exc:
        return {"ok": False, "status": 0, "error": error_hub.scrub_secrets(str(exc)), "data": None}


class WorldFeedsManager:
    """
    On-demand, TTL-cached public OSINT telemetry aggregator.
    Runs ZERO background threads; fetches only when requested and caches per-layer
    to stay polite to public APIs and fast on low-spec hardware.
    """

    def __init__(
        self,
        *,
        http_get_json: Optional[Callable[[str, float], Dict[str, Any]]] = None,
        offline_mode_provider: Optional[Callable[[], bool]] = None,
    ) -> None:
        self._get_json = http_get_json or _default_get_json
        self._offline_provider = offline_mode_provider or (lambda: False)
        self._lock = threading.RLock()
        self._cache: Dict[str, Tuple[float, Dict[str, Any]]] = {}

    def list_layers(self) -> List[Dict[str, Any]]:
        return [dict(v) for v in LAYER_SPECS.values()]

    def list_credits(self) -> List[Dict[str, str]]:
        return [dict(c) for c in WORLD_FEED_CREDITS]

    def _is_offline(self) -> bool:
        try:
            return bool(self._offline_provider())
        except Exception:
            return False

    def _cache_get(self, key: str, ttl: float, *, allow_stale: bool = False) -> Optional[Dict[str, Any]]:
        now = time.time()
        with self._lock:
            entry = self._cache.get(key)
            if not entry:
                return None
            ts, payload = entry
            if allow_stale or (now - ts) <= ttl:
                out = dict(payload)
                out["cached"] = True
                out["cache_age_sec"] = round(max(0.0, now - ts), 1)
                return out
        return None

    def _cache_set(self, key: str, payload: Dict[str, Any]) -> None:
        with self._lock:
            if len(self._cache) > 64:
                oldest = sorted(self._cache.items(), key=lambda kv: kv[1][0])[:16]
                for k, _ in oldest:
                    self._cache.pop(k, None)
            self._cache[key] = (time.time(), dict(payload))

    def fetch_layer(
        self,
        layer: str,
        *,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
        radius_km: float = 250.0,
        query: str = "",
        limit: int = 40,
        force_refresh: bool = False,
    ) -> Dict[str, Any]:
        lid = str(layer or "").strip().lower()
        if lid not in LAYER_SPECS:
            return {"ok": False, "error": f"Unknown World Pulse layer '{layer}'. Valid: {', '.join(LAYER_SPECS.keys())}"}
        spec = LAYER_SPECS[lid]
        lim = max(1, min(150, int(limit or 40)))
        rad = max(10.0, min(500.0, float(radius_km or 250.0)))
        lat_r = round(float(lat), 2) if lat is not None else None
        lon_r = round(float(lon), 2) if lon is not None else None
        ckey = f"{lid}:{lat_r}:{lon_r}:{int(rad)}:{str(query or '').strip().lower()[:32]}"

        if not force_refresh:
            hit = self._cache_get(ckey, float(spec["ttl_sec"]))
            if hit is not None:
                return hit

        if self._is_offline():
            stale = self._cache_get(ckey, float(spec["ttl_sec"]), allow_stale=True)
            if stale is not None:
                stale["offline_fallback"] = True
                return stale
            return {"ok": False, "layer": lid, "offline": True, "items": [], "error": "Offline Mode is active — live World Pulse feeds are paused."}

        if lid == "quakes":
            res = self._fetch_quakes(lat=lat, lon=lon, radius_km=rad, limit=lim)
        elif lid == "satellites":
            res = self._fetch_satellites(limit=lim)
        elif lid == "flights":
            res = self._fetch_flights(lat=lat, lon=lon, radius_km=rad, limit=lim)
        elif lid == "events":
            res = self._fetch_events(query=query, limit=lim)
        elif lid == "weather":
            res = self._fetch_weather(lat=lat, lon=lon)
        else:
            res = {"ok": False, "layer": lid, "items": [], "error": "Unhandled layer."}

        if res.get("ok"):
            self._cache_set(ckey, res)
        return res

    def _fetch_quakes(self, *, lat: Optional[float], lon: Optional[float], radius_km: float, limit: int) -> Dict[str, Any]:
        url = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/2.5_day.geojson"
        r = self._get_json(url, 12.0)
        if not r.get("ok") or not isinstance(r.get("data"), dict):
            return {"ok": False, "layer": "quakes", "source": "USGS", "items": [], "error": r.get("error") or "USGS feed unavailable."}
        feats = r["data"].get("features") or []
        items: List[Dict[str, Any]] = []
        for f in feats:
            props = f.get("properties") or {}
            coords = ((f.get("geometry") or {}).get("coordinates") or [None, None, None])
            if coords[0] is None or coords[1] is None:
                continue
            qlon, qlat = float(coords[0]), float(coords[1])
            depth = float(coords[2]) if len(coords) > 2 and coords[2] is not None else 0.0
            dist = round(haversine_km(lat, lon, qlat, qlon), 1) if (lat is not None and lon is not None) else None
            if dist is not None and dist > max(radius_km, 2500.0):
                continue
            items.append({
                "id": str(f.get("id") or ""),
                "type": "quake",
                "title": str(props.get("title") or props.get("place") or "Earthquake"),
                "mag": float(props.get("mag") or 0.0),
                "lat": qlat,
                "lon": qlon,
                "depth_km": round(depth, 1),
                "time_ms": int(props.get("time") or 0),
                "url": str(props.get("url") or ""),
                "distance_km": dist,
            })
        items.sort(key=lambda x: (-x["mag"], x["distance_km"] if x["distance_km"] is not None else 99999))
        return {"ok": True, "layer": "quakes", "source": "USGS Earthquake Hazards Program", "count": len(items[:limit]), "items": items[:limit]}

    def _fetch_satellites(self, *, limit: int) -> Dict[str, Any]:
        url = "https://celestrak.org/NORAD/elements/gp.php?GROUP=stations&FORMAT=json"
        r = self._get_json(url, 12.0)
        if not r.get("ok") or not isinstance(r.get("data"), list):
            return {"ok": False, "layer": "satellites", "source": "CelesTrak", "items": [], "error": r.get("error") or "CelesTrak feed unavailable."}
        items: List[Dict[str, Any]] = []
        now_s = time.time()
        for sat in r["data"][:limit]:
            name = str(sat.get("OBJECT_NAME") or "SAT").strip()
            norad = str(sat.get("NORAD_CAT_ID") or "")
            incl = float(sat.get("INCLINATION") or 51.6)
            raan = float(sat.get("RA_OF_ASC_NODE") or 0.0)
            mm = float(sat.get("MEAN_MOTION") or 15.5)
            # Lightweight deterministic sub-satellite ground track estimate (zero external SGP4 deps)
            phase = ((now_s / 86400.0) * mm * 360.0 + float(sat.get("MEAN_ANOMALY") or 0.0)) % 360.0
            est_lat = round(incl * math.sin(math.radians(phase)), 3)
            est_lon = round(((raan + phase - (now_s / 240.0)) % 360.0) - 180.0, 3)
            items.append({
                "id": norad or name,
                "type": "satellite",
                "title": name,
                "norad_id": norad,
                "lat": max(-89.0, min(89.0, est_lat)),
                "lon": max(-180.0, min(180.0, est_lon)),
                "inclination_deg": round(incl, 2),
                "orbits_per_day": round(mm, 2),
                "epoch": str(sat.get("EPOCH") or ""),
            })
        return {"ok": True, "layer": "satellites", "source": "CelesTrak", "count": len(items), "items": items}

    def _fetch_flights(self, *, lat: Optional[float], lon: Optional[float], radius_km: float, limit: int) -> Dict[str, Any]:
        if lat is None or lon is None:
            return {"ok": False, "layer": "flights", "source": "adsb.fi", "items": [], "error": "Flights layer requires lat & lon coordinates."}
        nm = max(5, min(250, int(round(radius_km / 1.852))))
        url = f"https://opendata.adsb.fi/api/v2/lat/{lat:.4f}/lon/{lon:.4f}/dist/{nm}"
        r = self._get_json(url, 12.0)
        if not r.get("ok") or not isinstance(r.get("data"), dict):
            return {"ok": False, "layer": "flights", "source": "adsb.fi", "items": [], "error": r.get("error") or "adsb.fi feed unavailable."}
        ac_list = r["data"].get("aircraft") or r["data"].get("ac") or []
        items: List[Dict[str, Any]] = []
        for ac in ac_list:
            alat, alon = ac.get("lat"), ac.get("lon")
            if alat is None or alon is None:
                continue
            callsign = str(ac.get("flight") or ac.get("r") or ac.get("hex") or "AIRCRAFT").strip()
            items.append({
                "id": str(ac.get("hex") or callsign),
                "type": "flight",
                "title": callsign,
                "registration": str(ac.get("r") or ""),
                "aircraft_type": str(ac.get("t") or ""),
                "lat": float(alat),
                "lon": float(alon),
                "alt_ft": ac.get("alt_baro") if ac.get("alt_baro") is not None else ac.get("alt_geom"),
                "speed_kt": ac.get("gs"),
                "heading_deg": ac.get("track"),
                "distance_km": round(haversine_km(lat, lon, float(alat), float(alon)), 1),
            })
        items.sort(key=lambda x: x["distance_km"])
        return {"ok": True, "layer": "flights", "source": "adsb.fi", "count": len(items[:limit]), "items": items[:limit]}

    def _fetch_events(self, *, query: str, limit: int) -> Dict[str, Any]:
        q = urllib.parse.quote(str(query or "world OR breaking OR weather OR technology").strip()[:120])
        url = f"https://api.gdeltproject.org/api/v2/doc/doc?query={q}&mode=ArtList&maxrecords={min(limit, 30)}&format=json"
        r = self._get_json(url, 12.0)
        if not r.get("ok") or not isinstance(r.get("data"), dict):
            return {"ok": False, "layer": "events", "source": "GDELT Project", "items": [], "error": r.get("error") or "GDELT feed unavailable."}
        arts = r["data"].get("articles") or []
        items: List[Dict[str, Any]] = []
        for idx, a in enumerate(arts[:limit]):
            items.append({
                "id": f"gdelt_{idx}",
                "type": "event",
                "title": str(a.get("title") or "Global Event").strip()[:180],
                "domain": str(a.get("domain") or ""),
                "country": str(a.get("sourcecountry") or ""),
                "language": str(a.get("language") or ""),
                "seendate": str(a.get("seendate") or ""),
                "url": str(a.get("url") or ""),
            })
        return {"ok": True, "layer": "events", "source": "GDELT Project 2.0", "count": len(items), "items": items}

    def _fetch_weather(self, *, lat: Optional[float], lon: Optional[float]) -> Dict[str, Any]:
        if lat is None or lon is None:
            return {"ok": False, "layer": "weather", "source": "Open-Meteo", "items": [], "error": "Weather layer requires lat & lon coordinates."}
        url = (
            f"https://api.open-meteo.com/v1/forecast?latitude={lat:.4f}&longitude={lon:.4f}"
            "&current=temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code&timezone=auto"
        )
        r = self._get_json(url, 10.0)
        if not r.get("ok") or not isinstance(r.get("data"), dict):
            return {"ok": False, "layer": "weather", "source": "Open-Meteo", "items": [], "error": r.get("error") or "Open-Meteo unavailable."}
        cur = r["data"].get("current") or {}
        item = {
            "id": f"wx_{lat:.2f}_{lon:.2f}",
            "type": "weather",
            "title": f"{cur.get('temperature_2m', '?')}°C · Wind {cur.get('wind_speed_10m', '?')} km/h",
            "lat": float(lat),
            "lon": float(lon),
            "temp_c": cur.get("temperature_2m"),
            "humidity_pct": cur.get("relative_humidity_2m"),
            "wind_kmh": cur.get("wind_speed_10m"),
            "weather_code": cur.get("weather_code"),
        }
        return {"ok": True, "layer": "weather", "source": "Open-Meteo", "count": 1, "items": [item]}

    def build_regional_briefing(
        self,
        *,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
        radius_km: float = 250.0,
        layers: Optional[Iterable[str]] = None,
        query: str = "",
    ) -> Dict[str, Any]:
        """Compact token-clamped multi-layer OSINT situational summary for ArVOS agents (`toolbox.search.world`)."""
        want = [str(x).strip().lower() for x in (layers or ("quakes", "flights", "satellites", "weather", "events")) if str(x).strip().lower() in LAYER_SPECS]
        results: Dict[str, Any] = {}
        summary_lines: List[str] = [
            f"=== WORLD PULSE BRIEFING (lat={lat}, lon={lon}, radius={int(radius_km)}km) ==="
        ]
        for lid in want:
            if LAYER_SPECS[lid]["requires_coords"] and (lat is None or lon is None):
                continue
            r = self.fetch_layer(lid, lat=lat, lon=lon, radius_km=radius_km, query=query, limit=8)
            results[lid] = r
            if r.get("ok"):
                top_titles = ", ".join(str(it.get("title") or "")[:48] for it in (r.get("items") or [])[:3])
                summary_lines.append(f"- {LAYER_SPECS[lid]['icon']} {lid}: {r.get('count', 0)} item(s)" + (f" [{top_titles}]" if top_titles else ""))
            else:
                summary_lines.append(f"- {LAYER_SPECS[lid]['icon']} {lid}: unavailable ({r.get('error', 'error')})")
        return {
            "ok": any(v.get("ok") for v in results.values()) if results else False,
            "lat": lat,
            "lon": lon,
            "radius_km": radius_km,
            "layers": results,
            "summary": "\n".join(summary_lines),
            "credits": self.list_credits(),
        }


def run_self_test() -> str:
    calls: List[str] = []

    def _mock_get(url: str, timeout: float = 12.0) -> Dict[str, Any]:
        ok_u, u_err = security.is_safe_public_url(url)
        if not ok_u:
            return {"ok": False, "error": u_err, "data": None}
        calls.append(url)
        if "earthquake.usgs.gov" in url:
            return {"ok": True, "status": 200, "data": {"features": [{"id": "q1", "properties": {"title": "M 4.6 - Salta, Argentina", "mag": 4.6, "time": 1796500000000, "url": "https://earthquake.usgs.gov/q1"}, "geometry": {"coordinates": [-65.4, -24.8, 12.0]}}]}}
        if "celestrak.org" in url:
            return {"ok": True, "status": 200, "data": [{"OBJECT_NAME": "ISS (ZARYA)", "NORAD_CAT_ID": 25544, "INCLINATION": 51.64, "RA_OF_ASC_NODE": 120.0, "MEAN_MOTION": 15.5, "MEAN_ANOMALY": 45.0, "EPOCH": "2026-12-05T12:00:00"}]}
        if "adsb.fi" in url:
            return {"ok": True, "status": 200, "data": {"aircraft": [{"hex": "e01234", "flight": "ARG1752 ", "r": "LV-FVM", "t": "B738", "lat": -27.38, "lon": -55.97, "alt_baro": 34000, "gs": 455, "track": 190}]}}
        if "gdeltproject.org" in url:
            return {"ok": True, "status": 200, "data": {"articles": [{"title": "South America renewable grid hits record", "domain": "example.org", "sourcecountry": "Argentina", "language": "English", "url": "https://example.org/news"}]}}
        if "open-meteo.com" in url:
            return {"ok": True, "status": 200, "data": {"current": {"temperature_2m": 28.4, "relative_humidity_2m": 62, "wind_speed_10m": 11.2, "weather_code": 1}}}
        return {"ok": False, "error": "Unexpected URL", "data": None}

    offline_flag = {"on": False}
    mgr = WorldFeedsManager(http_get_json=_mock_get, offline_mode_provider=lambda: offline_flag["on"])

    # 1. Full regional briefing (Posadas, Misiones coordinates)
    br = mgr.build_regional_briefing(lat=-27.3671, lon=-55.8961, radius_km=250)
    assert br["ok"] and "WORLD PULSE BRIEFING" in br["summary"]
    assert br["layers"]["quakes"]["count"] == 1
    assert br["layers"]["satellites"]["items"][0]["title"] == "ISS (ZARYA)"
    assert br["layers"]["flights"]["items"][0]["title"] == "ARG1752"
    assert br["layers"]["weather"]["items"][0]["temp_c"] == 28.4
    assert len(calls) == 5

    # 2. TTL Cache hit prevents duplicate outbound calls
    q2 = mgr.fetch_layer("quakes", lat=-27.3671, lon=-55.8961, radius_km=250)
    assert q2["ok"] and q2.get("cached") is True and len(calls) == 5

    # 3. Graceful offline degradation serves cached snapshot or clean offline error
    offline_flag["on"] = True
    q_off = mgr.fetch_layer("quakes", lat=-27.3671, lon=-55.8961, radius_km=250, force_refresh=True)
    assert q_off["ok"] and q_off.get("offline_fallback") is True
    q_miss = mgr.fetch_layer("flights", lat=10.0, lon=10.0, radius_km=100)
    assert (not q_miss["ok"]) and q_miss.get("offline") is True

    # 4. SSRF guard blocks localhost/metadata URLs inside _default_get_json
    ssrf_blk = _default_get_json("http://169.254.169.254/latest/meta-data/")
    assert not ssrf_blk["ok"] and "SSRF Guard" in ssrf_blk.get("error", "")

    return "WORLD_FEEDS_SELFTEST_OK"
