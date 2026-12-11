"""Modular FastAPI routes for World Pulse Public OSINT Telemetry (/api/world/*)."""
from __future__ import annotations

from typing import Any, Dict, Optional

try:
    from fastapi import Body
except ImportError:  # pragma: no cover
    def Body(default=None, **_kw):  # type: ignore[misc]
        return default

from avs import error_hub as avs_error_hub
from avs.routers import make_router


def build_router(ctx: Dict[str, Any]) -> Any:
    router = make_router(tags=["world_pulse"])

    @router.get("/api/world/layers")
    def api_world_layers():
        wf = ctx["world_feeds"]
        return {
            "ok": True,
            "offline": bool(ctx["state"].get("offline_mode", False)),
            "layers": wf.list_layers(),
            "credits": wf.list_credits(),
        }

    @router.get("/api/world/credits")
    def api_world_credits():
        return {"ok": True, "credits": ctx["world_feeds"].list_credits()}

    @router.get("/api/world/feed/{layer}")
    def api_world_feed_layer(
        layer: str,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
        radius_km: float = 250.0,
        query: str = "",
        limit: int = 40,
        force_refresh: bool = False,
    ):
        try:
            return ctx["world_feeds"].fetch_layer(
                layer,
                lat=lat,
                lon=lon,
                radius_km=radius_km,
                query=query,
                limit=limit,
                force_refresh=bool(force_refresh),
            )
        except Exception as exc:
            return {"ok": False, "layer": layer, "items": [], "error": avs_error_hub.scrub_secrets(str(exc))}

    @router.post("/api/world/briefing")
    def api_world_briefing(payload: Optional[dict] = Body(default=None)):
        p = payload or {}
        try:
            lat = float(p["lat"]) if p.get("lat") is not None else None
            lon = float(p["lon"]) if p.get("lon") is not None else None
            return ctx["world_feeds"].build_regional_briefing(
                lat=lat,
                lon=lon,
                radius_km=float(p.get("radius_km") or 250.0),
                layers=p.get("layers") if isinstance(p.get("layers"), list) else None,
                query=str(p.get("query") or ""),
            )
        except Exception as exc:
            return {"ok": False, "error": avs_error_hub.scrub_secrets(str(exc))}

    return router
