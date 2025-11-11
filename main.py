"""Prototype CLI for MonitorOs.

This script prints a quick system snapshot and provides a simple REPL.
It intentionally uses a rule-based parser (see ai/parser.py). Replace with an LLM integration later.
"""
from __future__ import annotations

import signal
from typing import Any

from rich.console import Console
from rich.table import Table
from rich.spinner import Spinner
from rich.live import Live

from system import stats, commands
from ai import get_parser

console = Console()

# Initialize AI parser
try:
    ai_parser = get_parser()
    backend = ai_parser.__class__.__name__
    console.print(f"[green]✓[/green] AI parser loaded: [cyan]{backend}[/cyan]")
except Exception as e:
    console.print(f"[yellow]⚠[/yellow] Failed to load AI parser: {e}")
    console.print("[yellow]Falling back to pattern-based parser[/yellow]")
    from ai.parser import parse_command
    
    class FallbackParser:
        def parse(self, text: str):
            return parse_command(text)
    
    ai_parser = FallbackParser()


def render_summary() -> None:
    cpu = stats.get_cpu_percent()
    mem = stats.get_memory_info()
    procs = stats.get_processes(limit=10, sort_by="cpu")

    console.rule("System Summary")
    console.print(f"CPU: {cpu:.1f}%   RAM: {mem['used']} / {mem['total']} ({mem['percent']:.1f}%)")

    tbl = Table(title="Top processes")
    tbl.add_column("PID", justify="right")
    tbl.add_column("Name")
    tbl.add_column("CPU%", justify="right")
    tbl.add_column("Mem%", justify="right")

    for p in procs:
        tbl.add_row(str(p['pid']), p['name'][:30], f"{p['cpu']:.1f}", f"{p['memory_percent']:.1f}")

    console.print(tbl)


def handle_intent(intent: dict[str, Any]) -> None:
    name = intent.get("intent")
    params = intent.get("params", {})

    if name == "get_top_processes":
        limit = params.get("limit", 5)
        sort_by = params.get("sort_by", "memory")
        procs = stats.get_processes(limit=limit, sort_by=sort_by)
        tbl = Table(title=f"Top {limit} by {sort_by}")
        tbl.add_column("PID", justify="right")
        tbl.add_column("Name")
        tbl.add_column("CPU%", justify="right")
        tbl.add_column("Mem%", justify="right")
        for p in procs:
            tbl.add_row(str(p['pid']), p['name'][:30], f"{p['cpu']:.1f}", f"{p['memory_percent']:.1f}")
        console.print(tbl)

    elif name == "kill_processes":
        # The parser may return top/N with sort_by or explicit pids
        pids = params.get("pids") or []
        top = params.get("top")
        sort_by = params.get("sort_by", "memory")
        if top:
            procs = stats.get_processes(limit=top, sort_by=sort_by)
            pids = [p['pid'] for p in procs]

        if not pids:
            console.print("No PIDs provided to kill.")
            return

        console.print(f"About to kill: {pids}")
        confirm = input("Confirm? (yes/no): ")
        if confirm.lower() in ("y", "yes"):
            for pid in pids:
                try:
                    commands.kill_process(pid, signal.SIGTERM)
                    console.print(f"Killed {pid}")
                except Exception as e:
                    console.print(f"Failed to kill {pid}: {e}")
        else:
            console.print("Cancelled")

    elif name == "get_system_stats":
        # Show full system summary
        render_summary()

    elif name == "explain_process":
        # Handle conversational explanations about processes
        process_name = params.get("process_name", "")
        answer = params.get("answer", "")
        
        if answer:
            console.print(f"\n[bold cyan]💡 About {process_name}:[/bold cyan]")
            console.print(f"{answer}\n")
        else:
            console.print(f"[yellow]I don't have specific information about {process_name}[/yellow]")

    elif name == "help":
        console.print("[bold cyan]MonitorOs AI Assistant[/bold cyan]")
        console.print("\nYou can ask me questions in natural language, like:")
        console.print("  • 'What are these processes?'")
        console.print("  • 'Show me the top 5 memory hogs'")
        console.print("  • 'Which processes are using the most CPU?'")
        console.print("  • 'Kill pid 1234'")
        console.print("  • 'Terminate the top 2 memory-hungry processes'")
        console.print("\nJust type your question and I'll help you!")

    elif name == "error":
        error_msg = intent.get("error", "Unknown error")
        console.print(f"[red]Error:[/red] {error_msg}")
        console.print("[yellow]Tip:[/yellow] Try rephrasing your question or type 'help' for examples")

    elif name == "unknown":
        console.print(f"[yellow]I'm not sure what you mean by:[/yellow] '{intent.get('raw', '')}'")
        console.print("[yellow]Tip:[/yellow] Type 'help' to see examples of what I can do")

    else:
        console.print(f"[yellow]Unknown intent:[/yellow] {intent}")


def repl() -> None:
    console.print("\n[bold cyan]💬 AI Assistant Ready[/bold cyan]")
    console.print("Ask me anything about your system processes in natural language!")
    console.print("Type 'help' for examples, or Ctrl-C to exit.\n")
    while True:
        try:
            cmd = input("AI> ")
        except (KeyboardInterrupt, EOFError):
            console.print("\nExiting")
            break

        if not cmd.strip():
            render_summary()
            continue

        # Show loading animation while AI is thinking
        with console.status("[bold cyan]🤔 Thinking...", spinner="dots") as status:
            intent = ai_parser.parse(cmd)
        
        handle_intent(intent)


if __name__ == "__main__":
    render_summary()
    repl()
