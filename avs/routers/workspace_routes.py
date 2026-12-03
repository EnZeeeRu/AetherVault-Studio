"""Modular FastAPI routes for Isolated Per-Workspace RAG & Bundled Model Presets."""
from __future__ import annotations

from typing import Any, Dict

from avs.routers import make_router


def build_router(ctx: Dict[str, Any]) -> Any:
    router = make_router(tags=["workspaces", "presets"])

    @router.get("/api/workspaces")
    def api_list_workspaces():
        cfg = ctx["get_cfg"]()
        return {
            "ok": True,
            "active_workspace": str(cfg.get("active_workspace") or "default"),
            "workspaces": ctx["workspace_rag"].list_workspaces(),
        }

    @router.post("/api/workspaces/create")
    def api_create_workspace(payload: dict):
        p = payload or {}
        try:
            return ctx["workspace_rag"].create_workspace(
                str(p.get("workspace_id") or ""),
                name=str(p.get("name") or ""),
                description=str(p.get("description") or ""),
            )
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @router.delete("/api/workspaces/{workspace_id}")
    def api_delete_workspace(workspace_id: str):
        try:
            res = ctx["workspace_rag"].delete_workspace(workspace_id)
            cfg = ctx["get_cfg"]()
            if res.get("ok") and cfg.get("active_workspace") == workspace_id:
                cfg["active_workspace"] = "default"
                ctx["save_cfg"](cfg)
            return res
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @router.post("/api/workspaces/{workspace_id}/ingest")
    def api_ingest_workspace_doc(workspace_id: str, payload: dict):
        p = payload or {}
        try:
            return ctx["workspace_rag"].ingest_document(
                workspace_id,
                str(p.get("doc_name") or "note.txt"),
                str(p.get("content") or ""),
                chunk_size=int(p.get("chunk_size") or 900),
                overlap=int(p.get("overlap") or 140),
                metadata=p.get("metadata") if isinstance(p.get("metadata"), dict) else None,
            )
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @router.post("/api/workspaces/{workspace_id}/query")
    def api_query_workspace_rag(workspace_id: str, payload: dict):
        p = payload or {}
        try:
            return ctx["workspace_rag"].query_workspace(
                workspace_id,
                str(p.get("query") or ""),
                top_k=int(p.get("top_k") or 5),
            )
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @router.get("/api/presets")
    def api_list_model_presets():
        cfg = ctx["get_cfg"]()
        return {
            "ok": True,
            "active_preset": str(cfg.get("active_preset") or ""),
            "presets": ctx["workspace_rag"].list_presets(),
        }

    @router.post("/api/presets/save")
    def api_save_model_preset(payload: dict):
        try:
            return ctx["workspace_rag"].save_preset(payload or {})
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @router.get("/api/presets/{preset_id}/export")
    def api_export_model_preset(preset_id: str):
        try:
            return ctx["workspace_rag"].export_preset_json(preset_id)
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @router.post("/api/presets/import")
    def api_import_model_preset(payload: dict):
        p = payload or {}
        raw = p.get("json_text") if isinstance(p.get("json_text"), str) else p
        try:
            return ctx["workspace_rag"].import_preset_json(raw)
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @router.post("/api/presets/{preset_id}/apply")
    def api_apply_model_preset(preset_id: str):
        try:
            cfg = ctx["get_cfg"]()
            res = ctx["workspace_rag"].apply_preset_to_config(preset_id, cfg)
            if res.get("ok"):
                ctx["save_cfg"](cfg)
            return res
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    @router.delete("/api/presets/{preset_id}")
    def api_delete_model_preset(preset_id: str):
        try:
            return ctx["workspace_rag"].delete_preset(preset_id)
        except Exception as exc:
            return {"ok": False, "error": str(exc)}

    return router
