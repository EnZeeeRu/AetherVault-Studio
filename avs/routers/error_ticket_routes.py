"""Modular FastAPI routes for Unified Error Audit Log & Support Ticket Bundles (enzeeeru@proton.me)."""
from __future__ import annotations

from typing import Any, Dict, Optional

from fastapi import Body

from avs import error_hub as avs_error_hub
from avs.routers import make_router


def build_router(ctx: Dict[str, Any]) -> Any:
    router = make_router(tags=["errors"])

    @router.get("/api/errors/recent")
    def api_get_recent_errors(limit: int = 30):
        lim = max(1, min(200, int(limit or 30)))
        log_p = ctx["error_log_path"]
        state = ctx["state"]
        log_tail = []
        if log_p.exists():
            try:
                raw_lines = log_p.read_text(encoding="utf-8", errors="replace").splitlines()[-lim:]
                log_tail = [avs_error_hub.scrub_secrets(ln) for ln in raw_lines]
            except Exception:
                log_tail = []
        return {
            "ok": True,
            "support_email": avs_error_hub.SUPPORT_TICKET_EMAIL,
            "correlation_id": avs_error_hub.get_correlation_id(create_if_missing=True),
            "codes_registered": len(ctx["predetermined_errors"]),
            "last_issue": avs_error_hub.scrub_payload((state.get("last_debug") or {}).get("last_issue")),
            "error_history": avs_error_hub.scrub_payload(list(state.get("error_history") or [])[:lim]),
            "log_tail": log_tail,
        }

    @router.get("/api/errors/ticket/{ticket_id}")
    def api_get_error_ticket(ticket_id: str):
        """Returns a 100% secret-scrubbed support ticket bundle for `ticket_id` ready to send to enzeeeru@proton.me."""
        return avs_error_hub.build_support_ticket_bundle(
            ctx["error_log_path"],
            ticket_id=ticket_id,
            error_history=list(ctx["state"].get("error_history") or []),
            app_version=ctx["app_version"],
            app_codename=ctx["app_codename"],
        )

    @router.post("/api/errors/ticket_bundle")
    def api_build_error_ticket_bundle(payload: Optional[dict] = Body(default=None)):
        """Builds a scrubbed Support Ticket Report with optional user notes for opt-in delivery to enzeeeru@proton.me."""
        p = payload or {}
        return avs_error_hub.build_support_ticket_bundle(
            ctx["error_log_path"],
            ticket_id=str(p.get("ticket_id") or ""),
            error_history=list(ctx["state"].get("error_history") or []),
            app_version=ctx["app_version"],
            app_codename=ctx["app_codename"],
            user_note=str(p.get("user_note") or ""),
            max_log_lines=int(p.get("max_log_lines") or 50),
        )

    @router.post("/self_heal/clear_errors")
    def api_clear_error_audit_log():
        state = ctx["state"]
        state["error_history"] = []
        state.setdefault("last_debug", {})["last_issue"] = None
        log_p = ctx["error_log_path"]
        if log_p.exists():
            ctx["atomic_write_text"](log_p, "")
        return {"ok": True}

    return router
