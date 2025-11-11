"""Main launcher for MonitorOs - choose between CLI and TUI modes."""
from __future__ import annotations

import sys
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()


def show_menu():
    """Show mode selection menu."""
    console.clear()
    
    title = Text("MonitorOs", style="bold cyan", justify="center")
    subtitle = Text("AI-Powered System Monitor", style="italic", justify="center")
    
    menu = Panel(
        f"""{title}
{subtitle}

[bold]Choose your mode:[/bold]

[cyan]1.[/cyan] [bold]TUI Mode[/bold] - Live dashboard with real-time updates
   → Multi-panel view with CPU, Memory, Network, Disk, Processes
   → AI command input at the bottom
   → Keyboard shortcuts for quick actions
   
[cyan]2.[/cyan] [bold]CLI Mode[/bold] - Simple command-line interface
   → Quick system snapshot
   → AI assistant for natural language queries
   → Safe process management

[cyan]3.[/cyan] Exit

""",
        title="🖥️  Welcome",
        border_style="cyan",
        padding=(1, 2),
    )
    
    console.print(menu)


def main():
    """Main entry point."""
    while True:
        show_menu()
        
        try:
            choice = console.input("[bold cyan]Enter your choice (1-3):[/bold cyan] ").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[yellow]Goodbye![/yellow]")
            sys.exit(0)
        
        if choice == "1":
            # TUI Mode
            console.print("\n[green]Starting TUI mode...[/green]\n")
            try:
                from ui.dashboard import run_dashboard
                run_dashboard()
            except Exception as e:
                console.print(f"[red]Error starting TUI: {e}[/red]")
                console.print("\n[yellow]Press Enter to return to menu...[/yellow]")
                input()
            
        elif choice == "2":
            # CLI Mode
            console.print("\n[green]Starting CLI mode...[/green]\n")
            try:
                import main
                main.render_summary()
                main.repl()
            except Exception as e:
                console.print(f"[red]Error starting CLI: {e}[/red]")
                console.print("\n[yellow]Press Enter to return to menu...[/yellow]")
                input()
        
        elif choice == "3":
            console.print("\n[yellow]Goodbye![/yellow]")
            sys.exit(0)
        
        else:
            console.print("[red]Invalid choice. Please enter 1, 2, or 3.[/red]")
            console.input("\n[yellow]Press Enter to continue...[/yellow]")


if __name__ == "__main__":
    main()
