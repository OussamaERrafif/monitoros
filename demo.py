"""Demo script to showcase MonitorOs features."""
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.layout import Layout
from rich.live import Live
from rich import print as rprint
import time

console = Console()


def demo_intro():
    """Show intro screen."""
    console.clear()
    
    intro = Panel(
        """[bold cyan]MonitorOs Feature Demo[/bold cyan]
        
This demo will showcase the key features of MonitorOs:

1. System Monitoring (CPU, Memory)
2. Network Tracking
3. Disk I/O Monitoring
4. Process Management
5. AI Integration
6. Alert System

[yellow]Press Enter to continue...[/yellow]
""",
        border_style="cyan",
        padding=(1, 2),
    )
    
    console.print(intro)
    input()


def demo_system_stats():
    """Demo system stats."""
    console.clear()
    console.rule("[bold cyan]System Monitoring[/bold cyan]")
    
    from system import stats
    
    cpu = stats.get_cpu_percent()
    mem = stats.get_memory_info()
    
    console.print(f"\n[green]✓[/green] CPU Usage: {cpu:.1f}%")
    console.print(f"[green]✓[/green] Memory: {mem['used']} / {mem['total']} ({mem['percent']:.1f}%)")
    
    # Show top processes
    procs = stats.get_processes(limit=5, sort_by="cpu")
    
    table = Table(title="\nTop 5 CPU Processes")
    table.add_column("PID", justify="right")
    table.add_column("Name")
    table.add_column("CPU%", justify="right")
    table.add_column("Mem%", justify="right")
    
    for p in procs:
        table.add_row(
            str(p['pid']),
            p['name'][:30],
            f"{p['cpu']:.1f}",
            f"{p['memory_percent']:.1f}"
        )
    
    console.print(table)
    console.print("\n[yellow]Press Enter to continue...[/yellow]")
    input()


def demo_network():
    """Demo network monitoring."""
    console.clear()
    console.rule("[bold cyan]Network Monitoring[/bold cyan]")
    
    from system.network import NetworkMonitor, get_network_summary
    
    monitor = NetworkMonitor()
    summary = get_network_summary()
    
    console.print(f"\n[green]Total Sent:[/green] {summary['bytes_sent']}")
    console.print(f"[green]Total Received:[/green] {summary['bytes_recv']}")
    console.print(f"[green]Packets Sent:[/green] {summary['packets_sent']:,}")
    console.print(f"[green]Packets Received:[/green] {summary['packets_recv']:,}")
    
    console.print("\n[cyan]Collecting bandwidth data for 3 seconds...[/cyan]")
    
    for i in range(3):
        bandwidth = monitor.get_bandwidth()
        console.print(f"\n[yellow]Sample {i+1}:[/yellow]")
        
        for interface, data in list(bandwidth.items())[:3]:
            rate_kb = data['total_rate'] / 1024
            console.print(f"  {interface}: {rate_kb:.2f} KB/s")
        
        time.sleep(1)
    
    console.print("\n[yellow]Press Enter to continue...[/yellow]")
    input()


def demo_disk():
    """Demo disk monitoring."""
    console.clear()
    console.rule("[bold cyan]Disk I/O Monitoring[/bold cyan]")
    
    from system.disk import DiskMonitor
    
    monitor = DiskMonitor()
    usage = monitor.get_disk_usage()
    
    table = Table(title="Disk Usage")
    table.add_column("Device")
    table.add_column("Mount Point")
    table.add_column("Total")
    table.add_column("Used")
    table.add_column("Free")
    table.add_column("Use%", justify="right")
    
    for disk in usage:
        style = "red" if disk['percent'] > 90 else "yellow" if disk['percent'] > 75 else "green"
        table.add_row(
            disk['device'],
            disk['mountpoint'],
            disk['total'],
            disk['used'],
            disk['free'],
            f"[{style}]{disk['percent']:.1f}%[/]"
        )
    
    console.print(f"\n{table}")
    
    console.print("\n[cyan]Collecting I/O stats for 2 seconds...[/cyan]")
    
    for i in range(2):
        io_stats = monitor.get_io_stats()
        console.print(f"\n[yellow]Sample {i+1}:[/yellow]")
        
        for disk, stats in list(io_stats.items())[:3]:
            rate_mb = stats['total_rate'] / (1024 * 1024)
            if rate_mb > 0.01:
                console.print(f"  {disk}: {rate_mb:.2f} MB/s")
        
        time.sleep(1)
    
    console.print("\n[yellow]Press Enter to continue...[/yellow]")
    input()


def demo_alerts():
    """Demo alert system."""
    console.clear()
    console.rule("[bold cyan]Alert System[/bold cyan]")
    
    from system.alerts import AlertManager
    
    manager = AlertManager()
    
    console.print("\n[cyan]Default Thresholds:[/cyan]")
    for metric, threshold in manager.thresholds.items():
        console.print(f"  {metric}: Warning={threshold.warning}%, Critical={threshold.critical}%")
    
    console.print("\n[cyan]Checking current system state...[/cyan]\n")
    
    alerts = manager.check_all()
    
    if alerts:
        console.print(f"[red]⚠ Found {len(alerts)} active alerts:[/red]\n")
        for alert in alerts:
            severity_color = "red" if alert.severity == "critical" else "yellow"
            console.print(f"[{severity_color}]{alert.severity.upper()}:[/] {alert.message}")
    else:
        console.print("[green]✓ No alerts - system is healthy![/green]")
    
    # Show summary
    summary = manager.get_summary()
    console.print(f"\n[cyan]Alert Summary:[/cyan]")
    console.print(f"  Total: {summary['total']}")
    console.print(f"  Critical: {summary['critical']}")
    console.print(f"  Warning: {summary['warning']}")
    
    console.print("\n[yellow]Press Enter to continue...[/yellow]")
    input()


def demo_ai():
    """Demo AI integration."""
    console.clear()
    console.rule("[bold cyan]AI Integration[/bold cyan]")
    
    console.print("\n[cyan]Testing AI parser...[/cyan]\n")
    
    try:
        from ai import get_parser
        
        parser = get_parser()
        console.print(f"[green]✓[/green] Parser loaded: {parser.__class__.__name__}")
        
        # Test queries
        test_queries = [
            "what is chrome.exe for?",
            "show me top 5 memory hogs",
            "which processes are using CPU?",
        ]
        
        for query in test_queries:
            console.print(f"\n[yellow]Query:[/yellow] {query}")
            
            with console.status("[cyan]Thinking...", spinner="dots"):
                intent = parser.parse(query)
            
            console.print(f"[green]Intent:[/green] {intent['intent']}")
            if 'params' in intent:
                console.print(f"[green]Params:[/green] {intent['params']}")
        
        console.print("\n[green]✓ AI integration working![/green]")
        
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")
    
    console.print("\n[yellow]Press Enter to continue...[/yellow]")
    input()


def demo_conclusion():
    """Show conclusion."""
    console.clear()
    
    conclusion = Panel(
        """[bold green]Demo Complete![/bold green]

MonitorOs is ready to use with all features:

✓ Real-time system monitoring
✓ Network & disk I/O tracking
✓ AI-powered natural language interface
✓ Alert system with configurable thresholds
✓ Dual-mode interface (TUI & CLI)

[bold cyan]Next Steps:[/bold cyan]

1. Launch the main menu:
   [yellow]python launcher.py[/yellow]

2. Try TUI mode for live monitoring
3. Try CLI mode for AI chat
4. Read QUICKSTART.md for tips

[bold]Enjoy your AI-powered system monitor![/bold] 🚀
""",
        border_style="green",
        padding=(1, 2),
    )
    
    console.print(conclusion)


def main():
    """Run the demo."""
    try:
        demo_intro()
        demo_system_stats()
        demo_network()
        demo_disk()
        demo_alerts()
        demo_ai()
        demo_conclusion()
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Demo cancelled.[/yellow]")
    except Exception as e:
        console.print(f"\n\n[red]Error during demo: {e}[/red]")


if __name__ == "__main__":
    main()
