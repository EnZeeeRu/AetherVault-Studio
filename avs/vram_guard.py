"""
avs/vram_guard.py — 3-Tier Memory Router & Hardware Failsafe Guard (v8.0.0 Aries).
Routes:
  Tier 1 (GPU VRAM)   : One active GGUF model with stepped partial-offload ladder & optional KV-in-RAM (`offload_kqv=False`).
  Tier 2 (System RAM) : Non-LLM studio services + optional gentle OS Standby File Cache warmer (0 MB VRAM, auto-dropped by OS if needed).
  Tier 3 (SSD)        : Cold `.gguf` library at 0% RAM, 0% VRAM, 0% idle heat.

Hard Failsafes:
  - Never over-packs Dual-Resident VRAM beyond detected GPU capacity minus Windows desktop margin (1.8 GB).
  - Steps down GPU layers gracefully (`-1 -> 28 -> 20 -> 12 -> 0`) instead of crashing or jumping straight to 100% CPU.
  - Background OS-cache preloader enforces a strict 70% RAM ceiling and >= 6 GB free RAM floor, throttled in 4 MB chunks,
    and aborts immediately whenever generation or model loading starts.
"""
from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

DESKTOP_VRAM_RESERVE_GB = 1.8   # Windows DWM + browser safety cushion
MIN_FREE_RAM_FOR_WARM_GB = 6.0  # Never warm-cache if less than 6 GB system RAM is free
MAX_RAM_PCT_FOR_WARM = 70.0     # Abort warm-cache immediately if system RAM > 70%


def estimate_model_vram_gb(model_size_gb: float, n_ctx: int = 4096, offload_kqv: bool = True) -> float:
    """Conservative VRAM estimate: weights + compute buffers (~0.65 GB) + KV cache (when on GPU)."""
    ctx_k = max(1.0, float(n_ctx or 4096) / 1024.0)
    kv_gb = (0.16 * ctx_k) if offload_kqv else 0.0
    compute_overhead_gb = 0.65
    return round(float(model_size_gb) + compute_overhead_gb + kv_gb, 2)


def build_stepped_offload_plan(
    model_size_gb: float,
    total_vram_gb: float,
    used_vram_mb: float = 0.0,
    n_ctx: int = 4096,
    user_gpu_layers: str = "auto",
    kv_cache_in_ram: bool = False,
) -> Dict[str, Any]:
    """
    Computes a safe, ordered list of `(n_gpu_layers, offload_kqv, label)` attempts so tight GPUs
    (like 8 GB cards loading a 6.5-7.5 GB GGUF) maximize VRAM without triggering harsh OOM cliffs.
    """
    raw_mode = str(user_gpu_layers or "auto").strip().lower()
    offload_kqv = not bool(kv_cache_in_ram)

    # Explicit manual override (e.g. "0", "20", "28", "-1")
    if raw_mode not in ("auto", ""):
        try:
            manual_ngl = int(raw_mode)
            if manual_ngl == 0:
                return {
                    "attempts": [(0, False, "Manual CPU Only (0 layers)")],
                    "usable_vram_gb": 0.0,
                    "est_need_gb": round(model_size_gb, 2),
                    "tight_vram": False,
                    "note": "Manual CPU-only mode selected.",
                }
            attempts = [(manual_ngl, offload_kqv, f"Manual GPU ({manual_ngl} layers)")]
            if offload_kqv:
                attempts.append((manual_ngl, False, f"Manual GPU ({manual_ngl} layers, KV->RAM)"))
            attempts.append((0, False, "CPU Safe Fallback (0 layers)"))
            return {
                "attempts": attempts,
                "usable_vram_gb": round(max(0.0, total_vram_gb - DESKTOP_VRAM_RESERVE_GB), 2),
                "est_need_gb": estimate_model_vram_gb(model_size_gb, n_ctx, offload_kqv),
                "tight_vram": False,
                "note": f"Manual layer override ({manual_ngl}) with KV-in-RAM & CPU safety net.",
            }
        except Exception:
            pass

    used_gb = max(0.0, float(used_vram_mb or 0.0) / 1024.0)
    # Use the safer of (total - desktop reserve) vs (total - currently used - 0.6 GB cushion)
    usable_vram_gb = 0.0
    if total_vram_gb > 0:
        usable_vram_gb = max(0.5, min(total_vram_gb - DESKTOP_VRAM_RESERVE_GB, total_vram_gb - used_gb - 0.6))

    need_full_gb = estimate_model_vram_gb(model_size_gb, n_ctx, offload_kqv=True)
    need_nkvo_gb = estimate_model_vram_gb(model_size_gb, n_ctx, offload_kqv=False)

    attempts: List[Tuple[int, bool, str]] = []
    tight = False
    note = "Model fits comfortably in dedicated VRAM."

    if total_vram_gb <= 0:
        # Unknown VRAM size (Linux/non-WMI): try full GPU first, then step down safely
        attempts = [
            (-1, offload_kqv, "Vulkan GPU (All layers)"),
            (-1, False, "Vulkan GPU (All layers, KV->RAM)"),
            (24, False, "Hybrid GPU (24 layers + RAM)"),
            (16, False, "Hybrid GPU (16 layers + RAM)"),
            (0, False, "CPU Safe Fallback (0 layers)"),
        ]
        note = "GPU VRAM capacity unreported; armed full stepped fallback ladder."
    elif need_full_gb <= usable_vram_gb and offload_kqv:
        attempts = [
            (-1, True, "Vulkan GPU (All layers)"),
            (-1, False, "Vulkan GPU (All layers, KV->RAM)"),
            (24, False, "Hybrid GPU (24 layers + RAM)"),
            (16, False, "Hybrid GPU (16 layers + RAM)"),
            (0, False, "CPU Safe Fallback (0 layers)"),
        ]
    elif need_nkvo_gb <= usable_vram_gb:
        tight = True
        note = f"Tight fit ({model_size_gb:.1f} GB model on {total_vram_gb:.1f} GB VRAM): routing KV cache to RAM keeps weights in VRAM."
        attempts = [
            (-1, False, "Vulkan GPU (All weights in VRAM, KV->RAM)"),
            (26, False, "Hybrid GPU (26 layers in VRAM, KV->RAM)"),
            (20, False, "Hybrid GPU (20 layers in VRAM, KV->RAM)"),
            (12, False, "Hybrid GPU (12 layers in VRAM, KV->RAM)"),
            (0, False, "CPU Safe Fallback (0 layers)"),
        ]
    else:
        # Model weights alone exceed usable VRAM (e.g. 7 GB GGUF on 8 GB card): start directly with calculated partial offload!
        tight = True
        ratio = max(0.25, min(0.88, (usable_vram_gb - 0.65) / max(0.5, float(model_size_gb))))
        est_layers = max(8, min(30, int(round(32 * ratio))))
        step_mid = max(6, int(round(est_layers * 0.72)))
        step_low = max(4, int(round(est_layers * 0.45)))
        note = (
            f"Model ({model_size_gb:.1f} GB) exceeds ~{usable_vram_gb:.1f} GB usable VRAM on {total_vram_gb:.1f} GB GPU — "
            f"auto-starting with safe partial offload ({est_layers} layers in VRAM, KV->RAM) instead of OOM."
        )
        attempts = [
            (est_layers, False, f"Hybrid GPU ({est_layers} layers in VRAM, KV->RAM)"),
            (step_mid, False, f"Hybrid GPU ({step_mid} layers in VRAM, KV->RAM)"),
            (step_low, False, f"Hybrid GPU ({step_low} layers in VRAM, KV->RAM)"),
            (0, False, "CPU Safe Fallback (0 layers)"),
        ]

    # Deduplicate while preserving order
    dedup: List[Tuple[int, bool, str]] = []
    seen = set()
    for ngl, kqv, lbl in attempts:
        if (ngl, kqv) not in seen:
            seen.add((ngl, kqv))
            dedup.append((ngl, kqv, lbl))

    return {
        "attempts": dedup,
        "usable_vram_gb": round(usable_vram_gb, 2),
        "est_need_gb": need_full_gb if offload_kqv else need_nkvo_gb,
        "tight_vram": tight,
        "note": note,
    }


def can_safely_dual_preload_vram(
    model_paths: List[Path],
    total_vram_gb: float,
    used_vram_mb: float,
    avail_ram_gb: float,
    gpu_offload: bool = True,
    n_ctx: int = 4096,
) -> Tuple[bool, str]:
    """
    Hard failsafe preventing Dual-Resident mode from cramming two models into an 8 GB VRAM card.
    Returns `(allowed, reason)`.
    """
    existing = [p for p in (model_paths or []) if p and p.exists() and p.is_file()]
    if len(existing) < 2:
        return True, "Single model only."
    total_files_gb = sum(p.stat().st_size for p in existing) / (1024 ** 3)
    if gpu_offload and total_vram_gb > 0:
        # Need both models + 2x compute/KV overhead + Windows desktop reserve
        need_vram_gb = total_files_gb + 1.8 + (0.25 * max(1.0, n_ctx / 4096.0))
        usable_vram = max(0.0, total_vram_gb - max(DESKTOP_VRAM_RESERVE_GB, (used_vram_mb / 1024.0) + 0.5))
        if need_vram_gb > usable_vram:
            return (
                False,
                f"Blocked Dual-VRAM overload ({total_files_gb:.1f} GB combined > ~{usable_vram:.1f} GB usable on {total_vram_gb:.1f} GB GPU). "
                f"Using Safe Single-Slot VRAM + RAM-Warm Standby instead!",
            )
    if avail_ram_gb < (total_files_gb * 1.15 + 3.0):
        return (
            False,
            f"Blocked Dual-RAM overload (need ~{total_files_gb * 1.15 + 3.0:.1f} GB free RAM, have {avail_ram_gb:.1f} GB). Staying Single-Slot.",
        )
    return True, f"Dual-Resident safe ({total_files_gb:.1f} GB fits in headroom)."


class WarmStandbyPreloader:
    """
    Gentle background SSD -> Windows/Linux OS Standby Page Cache warmer.
    - Reads the inactive standby `.gguf` sequentially in 4 MB chunks and discards each buffer immediately.
    - Keeps 0 MB allocated in Python heap and 0 MB in GPU VRAM (OS automatically evicts Standby Cache if any app/game needs RAM).
    - Throttled with tiny sleeps so SSD/CPU stay cool, and immediately aborts if RAM > 70%, free RAM < 6 GB, or AI is busy.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._cancel_evt = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._state: Dict[str, Any] = {
            "active": False,
            "warm_model": "",
            "warmed_gb": 0.0,
            "last_warm_ts": 0.0,
            "status": "Idle (0 MB VRAM · 0 MB pinned RAM)",
            "skipped_reason": "",
        }

    def status(self) -> Dict[str, Any]:
        with self._lock:
            return dict(self._state)

    def cancel(self) -> None:
        self._cancel_evt.set()

    def trigger_warm(
        self,
        model_path: Path,
        is_busy_fn: Optional[Callable[[], bool]] = None,
        ram_info_fn: Optional[Callable[[], Dict[str, Any]]] = None,
    ) -> bool:
        if not model_path or not model_path.exists() or not model_path.is_file():
            return False
        self._cancel_evt.set()
        with self._lock:
            if self._state.get("warm_model") == model_path.name and (time.time() - float(self._state.get("last_warm_ts") or 0)) < 180:
                return True
        self._cancel_evt = threading.Event()
        ev = self._cancel_evt
        th = threading.Thread(
            target=self._run_warm,
            args=(model_path, ev, is_busy_fn, ram_info_fn),
            daemon=True,
        )
        with self._lock:
            self._thread = th
        th.start()
        return True

    def _run_warm(
        self,
        model_path: Path,
        cancel_evt: threading.Event,
        is_busy_fn: Optional[Callable[[], bool]],
        ram_info_fn: Optional[Callable[[], Dict[str, Any]]],
    ) -> None:
        size_bytes = model_path.stat().st_size
        size_gb = round(size_bytes / (1024 ** 3), 2)

        def _ram_safe() -> Tuple[bool, str]:
            if callable(ram_info_fn):
                ri = ram_info_fn() or {}
                free_gb = float(ri.get("free_gb") or 0.0)
                pct = float(ri.get("percent") or 0.0)
                if free_gb > 0 and free_gb < max(MIN_FREE_RAM_FOR_WARM_GB, size_gb + 2.5):
                    return False, f"Paused (RAM safety floor: {free_gb:.1f} GB free < {max(MIN_FREE_RAM_FOR_WARM_GB, size_gb + 2.5):.1f} GB needed)"
                if pct >= MAX_RAM_PCT_FOR_WARM:
                    return False, f"Paused (RAM ceiling {pct:.0f}% >= {MAX_RAM_PCT_FOR_WARM:.0f}%)"
            return True, ""

        ok_r, r_msg = _ram_safe()
        if not ok_r:
            with self._lock:
                self._state.update({"active": False, "status": r_msg, "skipped_reason": r_msg})
            return

        with self._lock:
            self._state.update({
                "active": True,
                "status": f"Warming {model_path.name} ({size_gb} GB) into OS Standby RAM Cache...",
                "skipped_reason": "",
            })

        chunk_size = 4 * 1024 * 1024  # 4 MB sequential read
        read_total = 0
        t0 = time.time()
        try:
            with model_path.open("rb") as f:
                while not cancel_evt.is_set():
                    if callable(is_busy_fn) and is_busy_fn():
                        with self._lock:
                            self._state.update({"active": False, "status": "Paused while GPU/AI active", "skipped_reason": "busy"})
                        return
                    buf = f.read(chunk_size)
                    if not buf:
                        break
                    read_total += len(buf)
                    # Gentle thermal throttle (~160 MB/s cap + periodic RAM ceiling re-check every 64 MB)
                    if (read_total % (64 * 1024 * 1024)) < chunk_size:
                        ok_r, r_msg = _ram_safe()
                        if not ok_r:
                            with self._lock:
                                self._state.update({"active": False, "status": r_msg, "skipped_reason": r_msg})
                            return
                    time.sleep(0.025)
            if not cancel_evt.is_set():
                elapsed = round(time.time() - t0, 1)
                with self._lock:
                    self._state.update({
                        "active": False,
                        "warm_model": model_path.name,
                        "warmed_gb": size_gb,
                        "last_warm_ts": time.time(),
                        "status": f"Standby Warm in OS Cache: {model_path.name} ({size_gb} GB · 0 MB VRAM · {elapsed}s)",
                        "skipped_reason": "",
                    })
        except Exception as exc:
            with self._lock:
                self._state.update({"active": False, "status": f"Standby warm skipped ({type(exc).__name__})", "skipped_reason": str(exc)})
