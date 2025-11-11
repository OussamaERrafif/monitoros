"""Safe system actions.
"""
from __future__ import annotations

import os
import signal
import psutil
from typing import Optional


def kill_process(pid: int, sig: Optional[int] = None) -> None:
    """Attempt to terminate/kill a process in a cross-platform way.

    If sig is None or sig is SIGTERM, use psutil terminate(), otherwise send specified signal.
    """
    if sig is None or sig == signal.SIGTERM:
        proc = psutil.Process(pid)
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except psutil.TimeoutExpired:
            proc.kill()
    else:
        # On Windows os.kill supports only CTRL_C_EVENT/CTRL_BREAK_EVENT for console
        # Use psutil to send signal where possible
        try:
            proc = psutil.Process(pid)
            proc.send_signal(sig)
        except Exception:
            # fallback to os.kill (best-effort)
            os.kill(pid, sig)
