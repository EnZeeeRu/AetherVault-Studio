"""Modular FastAPI routes for Hardened MCP 2026-07-28 Client Bridge (/api/mcp/*)."""
from __future__ import annotations

from typing import Any, Dict, Optional

try:
    from fastapi import Body
except ImportError:  # pragma: no cover
    def Body(default=None, **_kw):  # type: ignore[misc]
        return default

from avs import error_hub as avs_error_hub
from avs import mcp_bridge as avs_mcp_bridge
from avs.routers import make_router


def build_router(ctx: Dict[str, Any]) -> Any:
    router = make_router(tags=["mcp"])

    @router.get("/api/mcp/status")
    def api_mcp_bridge_status():
        return ctx["mcp_bridge"].list_status()

    @router.get("/api/mcp/audit")
    def api_mcp_bridge_audit(limit: int = 30):
        return {"ok": True, "frames": avs_mcp_bridge.get_recent_mcp_audit_frames(limit=limit)}

    @router.post("/api/mcp/servers/http")
    def api_mcp_register_http(payload: dict):
        p = payload or {}
        try:
            return ctx["mcp_bridge"].register_http_server(
                str(p.get("server_id") or ""),
                str(p.get("endpoint_url") or ""),
                oauth_resource=str(p.get("oauth_resource") or ""),
                access_token=str(p.get("access_token") or ""),
                explicit_audience=str(p.get("explicit_audience") or ""),
                allow_private_lan=bool(p.get("allow_private_lan", False)),
            )
        except Exception as exc:
            return {"ok": False, "error": avs_error_hub.scrub_secrets(str(exc))}

    @router.post("/api/mcp/servers/stdio/inspect")
    def api_mcp_inspect_stdio(payload: dict):
        p = payload or {}
        gate = avs_mcp_bridge.inspect_stdio_launch_gate(
            str(p.get("command") or ""),
            list(p.get("args") or []),
            env_overrides=dict(p.get("env_overrides") or {}),
            base_dir=ctx["base_dir"],
            strongbox=ctx["strongbox"],
            extra_forbidden_secrets=ctx["iter_active_vault_secrets"](),
        )
        return {k: v for k, v in gate.items() if not k.startswith("_")}

    @router.post("/api/mcp/servers/stdio")
    def api_mcp_register_stdio(payload: dict):
        p = payload or {}
        try:
            return ctx["mcp_bridge"].register_stdio_server(
                str(p.get("server_id") or ""),
                str(p.get("command") or ""),
                list(p.get("args") or []),
                env_overrides=dict(p.get("env_overrides") or {}),
                approved_launch=bool(p.get("approved_launch", False)),
            )
        except Exception as exc:
            return {"ok": False, "error": avs_error_hub.scrub_secrets(str(exc))}

    @router.post("/api/mcp/servers/{server_id}/discover")
    def api_mcp_discover_tools(server_id: str, payload: Optional[dict] = Body(default=None)):
        p = payload or {}
        try:
            return ctx["mcp_bridge"].discover_tools(
                server_id,
                access_token=str(p.get("access_token") or ""),
                explicit_audience=str(p.get("explicit_audience") or ""),
                auto_approve_clean=bool(p.get("auto_approve_clean", False)),
            )
        except Exception as exc:
            return {"ok": False, "error": avs_error_hub.scrub_secrets(str(exc))}

    @router.post("/api/mcp/tools/approve")
    def api_mcp_approve_tool(payload: dict):
        p = payload or {}
        try:
            return ctx["mcp_bridge"].approve_tool_pin(str(p.get("server_id") or ""), p.get("tool_def") or {})
        except Exception as exc:
            return {"ok": False, "error": avs_error_hub.scrub_secrets(str(exc))}

    @router.post("/api/mcp/tools/call")
    def api_mcp_call_tool(payload: dict):
        p = payload or {}
        try:
            return ctx["mcp_bridge"].call_tool(
                str(p.get("namespaced_tool") or ""),
                p.get("arguments") if isinstance(p.get("arguments"), dict) else {},
                access_token=str(p.get("access_token") or ""),
                explicit_audience=str(p.get("explicit_audience") or ""),
                verify_live_pin=bool(p.get("verify_live_pin", True)),
            )
        except Exception as exc:
            return {"ok": False, "error": avs_error_hub.scrub_secrets(str(exc))}

    @router.post("/api/mcp/oauth/pkce")
    def api_mcp_oauth_pkce(payload: Optional[dict] = Body(default=None)):
        p = payload or {}
        pkce = avs_mcp_bridge.generate_pkce_pair()
        if p.get("authorization_endpoint") and p.get("client_id") and p.get("redirect_uri") and p.get("resource_uri"):
            try:
                auth = avs_mcp_bridge.build_oauth21_authorize_url(
                    str(p["authorization_endpoint"]),
                    client_id=str(p["client_id"]),
                    redirect_uri=str(p["redirect_uri"]),
                    resource_uri=str(p["resource_uri"]),
                    pkce_challenge=pkce["code_challenge"],
                    scope=str(p.get("scope") or "mcp:tools"),
                )
                return {"ok": True, **pkce, **auth}
            except Exception as exc:
                return {"ok": False, "error": str(exc)}
        return {"ok": True, **pkce}

    @router.post("/api/mcp/oauth/cimd")
    def api_mcp_oauth_cimd(payload: dict):
        p = payload or {}
        try:
            doc = avs_mcp_bridge.build_cimd_document(
                str(p.get("client_id_url") or ""),
                list(p.get("redirect_uris") or [f"http://127.0.0.1:{ctx['get_server_port']()}/api/mcp/oauth/callback"]),
                client_name=str(p.get("client_name") or "AetherVault Studio MCP Client"),
                scope=str(p.get("scope") or "mcp:tools"),
            )
            return {"ok": True, "cimd": doc}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    return router
