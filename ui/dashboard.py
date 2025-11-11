"""Live TUI Dashboard for MonitorOs using Textual.

This provides a real-time system monitoring interface with:
- CPU, Memory, Network, Disk panels
- Live process table
- AI command input
- Alert notifications
"""
from __future__ import annotations

import signal
from datetime import datetime
from typing import Any

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.widgets import Header, Footer, Static, DataTable, Input, Label, ProgressBar
from textual.reactive import reactive
from textual import work
from textual.worker import Worker

from rich.table import Table
from rich.text import Text
from rich.panel import Panel

from system import stats, commands
from system.network import NetworkMonitor, get_network_summary
from system.disk import DiskMonitor, get_disk_summary
from ai import get_parser


class SystemStats(Static):
    """Widget showing system overview stats."""
    
    cpu_percent: reactive[float] = reactive(0.0)
    mem_percent: reactive[float] = reactive(0.0)
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.update_timer = None
    
    def on_mount(self) -> None:
        """Start periodic updates when mounted."""
        self.update_stats()
        self.set_interval(1.0, self.update_stats)
    
    def update_stats(self) -> None:
        """Update system stats."""
        self.cpu_percent = stats.get_cpu_percent()
        mem_info = stats.get_memory_info()
        self.mem_percent = mem_info['percent']
        
        # Indicators
        cpu_indicator = "🔥" if self.cpu_percent > 80 else "✓"
        mem_indicator = "⚠" if self.mem_percent > 85 else "✓"
        
        # Render
        content = f"""[bold cyan]System Overview[/bold cyan]
CPU:  {self.cpu_percent:.1f}% {cpu_indicator}
Memory: {self.mem_percent:.1f}% ({mem_info['used']} / {mem_info['total']}) {mem_indicator}
Uptime: {self._get_uptime()}"""
        
        self.update(content)
    
    def _get_uptime(self) -> str:
        """Get system uptime."""
        import psutil
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        uptime = datetime.now() - boot_time
        hours, remainder = divmod(int(uptime.total_seconds()), 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


class NetworkStats(Static):
    """Widget showing network stats."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.monitor = NetworkMonitor()
    
    def on_mount(self) -> None:
        """Start periodic updates."""
        self.update_stats()
        self.set_interval(1.0, self.update_stats)
    
    def update_stats(self) -> None:
        """Update network stats."""
        bandwidth = self.monitor.get_bandwidth()
        summary = get_network_summary()
        
        content = f"""[bold cyan]Network[/bold cyan]
Sent: {summary['bytes_sent']}
Recv: {summary['bytes_recv']}
"""
        
        # Show top 3 active interfaces
        sorted_ifs = sorted(
            bandwidth.items(),
            key=lambda x: x[1]['total_rate'],
            reverse=True
        )[:3]
        
        for interface, data in sorted_ifs:
            rate_mb = data['total_rate'] / (1024 * 1024)
            if rate_mb > 0.01:  # Only show if > 10KB/s
                content += f"\n{interface}: {rate_mb:.2f} MB/s"
        
        self.update(content)


class DiskStats(Static):
    """Widget showing disk I/O stats."""
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.monitor = DiskMonitor()
    
    def on_mount(self) -> None:
        """Start periodic updates."""
        self.update_stats()
        self.set_interval(1.0, self.update_stats)
    
    def update_stats(self) -> None:
        """Update disk stats."""
        io_stats = self.monitor.get_io_stats()
        usage = self.monitor.get_disk_usage()
        
        content = "[bold cyan]Disk I/O[/bold cyan]\n"
        
        # Show top 3 active disks
        sorted_disks = sorted(
            io_stats.items(),
            key=lambda x: x[1]['total_rate'],
            reverse=True
        )[:3]
        
        for disk, data in sorted_disks:
            rate_mb = data['total_rate'] / (1024 * 1024)
            if rate_mb > 0.01:
                content += f"{disk}: {rate_mb:.2f} MB/s\n"
        
        # Show disk usage for C: drive (or first partition)
        if usage:
            first = usage[0]
            content += f"\n{first['mountpoint']}: {first['percent']:.1f}% used"
        
        self.update(content)


class ProcessTable(Static):
    """Widget showing top processes."""
    
    sort_by: reactive[str] = reactive("cpu")
    filter_text: reactive[str] = reactive("")
    
    def on_mount(self) -> None:
        """Start periodic updates."""
        self.update_processes()
        self.set_interval(2.0, self.update_processes)
    
    def update_processes(self) -> None:
        """Update process list."""
        procs = stats.get_processes(limit=15, sort_by=self.sort_by)
        
        # Filter if filter_text is set
        if self.filter_text:
            procs = [
                p for p in procs
                if self.filter_text.lower() in p['name'].lower()
            ]
        
        # Build rich table
        table = Table(title=f"Top Processes (by {self.sort_by})", expand=True)
        table.add_column("PID", justify="right", style="cyan")
        table.add_column("Name", style="green")
        table.add_column("CPU%", justify="right")
        table.add_column("Mem%", justify="right")
        
        for p in procs:
            cpu_style = "red" if p['cpu'] > 50 else "yellow" if p['cpu'] > 20 else "white"
            mem_style = "red" if p['memory_percent'] > 10 else "white"
            
            table.add_row(
                str(p['pid']),
                p['name'][:30],
                f"[{cpu_style}]{p['cpu']:.1f}[/{cpu_style}]",
                f"[{mem_style}]{p['memory_percent']:.1f}[/{mem_style}]",
            )
        
        self.update(table)


class AIInput(Static):
    """AI command input widget with history."""
    
    def __init__(self, dashboard, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.dashboard = dashboard
        self.history = []
        self.history_index = -1
    
    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Label("[bold cyan]💬 AI Assistant[/bold cyan]")
        yield Input(placeholder="Ask me anything about your system...", id="ai_input")
        yield Label("", id="ai_response")
    
    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle AI command submission."""
        command = event.value.strip()
        if not command:
            return
        
        # Add to history
        self.history.append(command)
        self.history_index = len(self.history)
        
        # Clear input
        event.input.value = ""
        
        # Show thinking message
        response_label = self.query_one("#ai_response", Label)
        response_label.update("[yellow]🤔 Thinking...[/yellow]")
        
        # Process command in background
        self.process_command(command)
    
    @work(exclusive=True)
    async def process_command(self, command: str) -> None:
        """Process AI command in background."""
        try:
            parser = get_parser()
            intent = parser.parse(command)
            
            # Handle intent
            response = self.dashboard.handle_intent(intent)
            
            # Update response on main thread
            response_label = self.query_one("#ai_response", Label)
            response_label.update(response)
        except Exception as e:
            response_label = self.query_one("#ai_response", Label)
            response_label.update(f"[red]Error: {e}[/red]")
    
    def _update_response(self, response: str) -> None:
        """Update response label."""
        response_label = self.query_one("#ai_response", Label)
        response_label.update(response)


class MonitorDashboard(App):
    """Main dashboard application."""
    
    CSS = """
    Screen {
        layout: grid;
        grid-size: 3 3;
        grid-gutter: 1;
    }
    
    #system_stats {
        column-span: 1;
        row-span: 1;
        border: solid green;
    }
    
    #network_stats {
        column-span: 1;
        row-span: 1;
        border: solid cyan;
    }
    
    #disk_stats {
        column-span: 1;
        row-span: 1;
        border: solid yellow;
    }
    
    #process_table {
        column-span: 3;
        row-span: 1;
        border: solid blue;
    }
    
    #ai_input_widget {
        column-span: 3;
        row-span: 1;
        border: solid magenta;
    }
    
    Input {
        width: 100%;
    }
    
    Label {
        width: 100%;
    }
    """
    
    BINDINGS = [
        ("q", "quit", "Quit"),
        ("r", "refresh", "Refresh"),
        ("c", "sort_cpu", "Sort by CPU"),
        ("m", "sort_memory", "Sort by Memory"),
    ]
    
    def __init__(self):
        super().__init__()
        self.process_table_widget = None
    
    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Header(show_clock=True)
        yield SystemStats(id="system_stats")
        yield NetworkStats(id="network_stats")
        yield DiskStats(id="disk_stats")
        
        self.process_table_widget = ProcessTable(id="process_table")
        yield self.process_table_widget
        
        yield AIInput(self, id="ai_input_widget")
        yield Footer()
    
    def action_sort_cpu(self) -> None:
        """Sort processes by CPU."""
        if self.process_table_widget:
            self.process_table_widget.sort_by = "cpu"
    
    def action_sort_memory(self) -> None:
        """Sort processes by memory."""
        if self.process_table_widget:
            self.process_table_widget.sort_by = "memory"
    
    def action_refresh(self) -> None:
        """Force refresh all widgets."""
        for widget in self.query(Static):
            if hasattr(widget, 'update_stats'):
                widget.update_stats()
    
    def handle_intent(self, intent: dict[str, Any]) -> str:
        """Handle AI intents and return response message."""
        name = intent.get("intent")
        params = intent.get("params", {})
        
        if name == "get_top_processes":
            limit = params.get("limit", 5)
            sort_by = params.get("sort_by", "memory")
            if self.process_table_widget:
                self.process_table_widget.sort_by = sort_by
            return f"[green]✓[/green] Showing top {limit} processes by {sort_by}"
        
        elif name == "explain_process":
            process_name = params.get("process_name", "")
            answer = params.get("answer", "")
            return f"[bold cyan]{process_name}:[/bold cyan] {answer}"
        
        elif name == "get_system_stats":
            return "[green]✓[/green] Showing system overview"
        
        elif name == "kill_processes":
            # For safety, don't allow kills from TUI without confirmation
            return "[yellow]⚠[/yellow] Process killing disabled in TUI mode. Use CLI mode for destructive operations."
        
        elif name == "help":
            return """[bold]Available commands:[/bold]
• Ask about processes (e.g., "what is chrome.exe?")
• Request top processes (e.g., "show top 5 CPU processes")
• General questions about your system
Press 'c' to sort by CPU, 'm' for memory, 'q' to quit"""
        
        else:
            return f"[yellow]Unknown command[/yellow]"


def run_dashboard():
    """Run the Textual dashboard."""
    app = MonitorDashboard()
    app.run()


if __name__ == "__main__":
    run_dashboard()
