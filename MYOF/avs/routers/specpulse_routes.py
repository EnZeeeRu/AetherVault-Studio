"""
avs/routers/specpulse_routes.py — Standalone Modular FastAPI Router for SpecPulse 2.0.
Decouples SpecPulse hardware telemetry, Vulkan/GPU diagnostics, live SVG dashboard, and
benchmarks from assistant_server.py so AVS, MYOF Mini-Runtimes, and standalone tools can
all mount SpecPulse cleanly with zero circular imports.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Callable, Dict, Optional

try:
    from fastapi.responses import HTMLResponse
except ImportError:  # pragma: no cover
    class HTMLResponse:  # type: ignore[no-redef]
        def __init__(self, content: str = "", status_code: int = 200, **_kw: Any) -> None:
            self.content = content
            self.body = content.encode("utf-8") if isinstance(content, str) else content
            self.status_code = status_code

from avs import hardware_monitor as avs_hw
from avs import specpulse_ui as avs_specpulse_ui
from avs.routers import make_router


def normalize_telemetry_payload(raw: Any) -> Any:
    """Normalizes hardware_monitor telemetry keys so SpecPulse 2.0 & Windshield HUD share one schema."""
    if not isinstance(raw, dict):
        return raw
    out = dict(raw)
    cpu_d = raw.get("cpu") if isinstance(raw.get("cpu"), dict) else {}
    ram_d = raw.get("ram") if isinstance(raw.get("ram"), dict) else {}
    gpu_d = raw.get("gpu") if isinstance(raw.get("gpu"), dict) else {}
    dsk_d = raw.get("disk") if isinstance(raw.get("disk"), dict) else {}
    if "cpu_percent" not in out:
        out["cpu_percent"] = float(cpu_d.get("percent") or cpu_d.get("total_percent") or 0.0)
    if "per_core_cpu" not in out:
        out["per_core_cpu"] = list(raw.get("cpu_per_core") or cpu_d.get("per_core") or cpu_d.get("cores") or [])
    if "ram_percent" not in out:
        out["ram_percent"] = float(ram_d.get("percent") or 0.0)
    if "ram_used_gb" not in out:
        out["ram_used_gb"] = float(ram_d.get("used_gb") or 0.0)
    if "ram_free_gb" not in out:
        out["ram_free_gb"] = float(ram_d.get("free_gb") or ram_d.get("available_gb") or 0.0)
    if "gpu_util_percent" not in out:
        out["gpu_util_percent"] = float(raw.get("gpu_percent") or gpu_d.get("util_percent") or gpu_d.get("percent") or gpu_d.get("load") or 0.0)
    if "gpu_vram_used_mb" not in out:
        out["gpu_vram_used_mb"] = float(raw.get("vram_used_mb") or gpu_d.get("vram_used_mb") or gpu_d.get("dedicated_mb") or 0.0)
    if "disk_read_mb_s" not in out:
        out["disk_read_mb_s"] = float(raw.get("disk_read_mbs") or dsk_d.get("read_mb_s") or dsk_d.get("read_mbs") or 0.0)
    if "disk_write_mb_s" not in out:
        out["disk_write_mb_s"] = float(raw.get("disk_write_mbs") or dsk_d.get("write_mb_s") or dsk_d.get("write_mbs") or 0.0)
    return out


def default_gpu_diag() -> Dict[str, Any]:
    """Lightweight fallback GPU diagnostic summary when llama.cpp / full AVS host isn't mounted."""
    specs = avs_hw.get_cached_static_specs() or {}
    gpus = specs.get("gpus") if isinstance(specs, dict) else []
    first_gpu = gpus[0] if isinstance(gpus, list) and gpus else {}
    return {
        "ok": True,
        "backend": "specpulse_standalone",
        "gpu_name": str(first_gpu.get("name") or "Integrated / Unknown GPU"),
        "vram_mb": int(first_gpu.get("vram_mb") or 0),
        "vulkan_ready": False,
        "cuda_ready": False,
        "system_info": f"SpecPulse v{avs_specpulse_ui.SPECPULSE_VERSION} standalone hardware probe",
    }


def build_router(ctx: Dict[str, Any]) -> Any:
    router = make_router(tags=["specpulse"])
    gpu_diag_fn: Optional[Callable[[], Dict[str, Any]]] = ctx.get("build_gpu_vulkan_diagnostics")
    temp_dir: Optional[Path] = ctx.get("temp_session_dir")

    @router.get("/api/specpulse/gpu_diag")
    def api_specpulse_gpu_diag() -> Dict[str, Any]:
        if callable(gpu_diag_fn):
            return gpu_diag_fn()
        return default_gpu_diag()

    @router.get("/specpulse", response_class=HTMLResponse)
    def serve_specpulse_dashboard() -> Any:
        """Serves SpecPulse 2.0: Living SVG Hardware Architecture, Spinning Fans, Data Buses & Vulkan VRAM Diagnostics."""
        return HTMLResponse(content=avs_specpulse_ui.SPECPULSE_V2_HTML)

    @router.get("/api/specpulse/specs")
    def api_specpulse_specs() -> Dict[str, Any]:
        return avs_hw.get_cached_static_specs()

    @router.get("/api/specpulse/telemetry")
    def api_specpulse_telemetry() -> Any:
        return normalize_telemetry_payload(avs_hw.get_live_telemetry_payload() or {})

    @router.post("/api/specpulse/benchmark/start")
    def api_specpulse_bench_start() -> Dict[str, Any]:
        return avs_hw.start_benchmark(temp_dir=temp_dir)

    @router.get("/api/specpulse/benchmark/status")
    def api_specpulse_bench_status() -> Dict[str, Any]:
        return avs_hw.get_benchmark_status()

    return router
