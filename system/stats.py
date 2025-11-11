"""psutil-based system stats helpers used by the prototype.
"""
from __future__ import annotations

import psutil
from typing import List, Dict, Any


def get_cpu_percent(interval: float = 0.1) -> float:
    """Return CPU percent (single number)."""
    return psutil.cpu_percent(interval=interval)


def get_memory_info() -> Dict[str, Any]:
    v = psutil.virtual_memory()
    return {
        "total": _bytes(v.total),
        "used": _bytes(v.used),
        "percent": v.percent,
    }


def get_processes(limit: int = 10, sort_by: str = "cpu") -> List[Dict[str, Any]]:
    """Return a list of processes with basic fields.

    sort_by: 'cpu' or 'memory'
    """
    procs = []
    for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
        try:
            info = p.info
            procs.append({
                "pid": info.get("pid"),
                "name": info.get("name") or "",
                "cpu": float(info.get("cpu_percent") or 0.0),
                "memory_percent": float(info.get("memory_percent") or 0.0),
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    key = "cpu" if sort_by == "cpu" else "memory_percent"
    procs.sort(key=lambda x: x.get(key, 0.0), reverse=True)
    return procs[:limit]


def _bytes(n: int) -> str:
    # Human readable
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if n < 1024.0:
            return f"{n:3.1f}{unit}"
        n /= 1024.0
    return f"{n:.1f}PB"
