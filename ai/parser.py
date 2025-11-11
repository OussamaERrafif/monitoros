"""Very small natural-language -> intent parser used by the prototype.

This is intentionally small and rule-based. Replace with an LLM-backed parser later.
"""
from __future__ import annotations

import re
from typing import Dict, Any


def parse_command(text: str) -> Dict[str, Any]:
    t = text.strip().lower()

    # Questions about specific processes
    if "what is" in t and "for" in t:
        # Extract process name (very basic)
        parts = t.split("what is")[1].split("for")[0].strip()
        return {
            "intent": "explain_process",
            "params": {
                "process_name": parts,
                "answer": f"I need OpenAI to answer questions about {parts}. Please check your .env configuration."
            }
        }

    # System stats / general questions about processes
    if any(phrase in t for phrase in ["what are", "show me processes", "list processes", "system stats", "overview"]):
        return {"intent": "get_system_stats", "params": {}}

    # top N memory/cpu
    m = re.match(r"top\s+(\d+)\s+(memory|mem|cpu)", t)
    if m:
        n = int(m.group(1))
        by = m.group(2)
        sort_by = "memory" if by.startswith("mem") else "cpu"
        return {"intent": "get_top_processes", "params": {"limit": n, "sort_by": sort_by}}

    # kill pid 1234
    m = re.match(r"kill\s+(?:pid\s+)?(\d+)", t)
    if m:
        pid = int(m.group(1))
        return {"intent": "kill_processes", "params": {"pids": [pid]}}

    # kill top N memory
    m = re.match(r"kill\s+top\s+(\d+)\s+(memory|mem|cpu)", t)
    if m:
        n = int(m.group(1))
        by = m.group(2)
        sort_by = "memory" if by.startswith("mem") else "cpu"
        return {"intent": "kill_processes", "params": {"top": n, "sort_by": sort_by}}

    if t in ("help", "h", "?"):
        return {"intent": "help"}

    # fallback: unknown
    return {"intent": "unknown", "raw": text}
