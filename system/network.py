"""Network monitoring utilities using psutil."""
from __future__ import annotations

import psutil
import time
from typing import Dict, List, Any
from collections import defaultdict


class NetworkMonitor:
    """Monitor network statistics with bandwidth calculation."""
    
    def __init__(self):
        self.last_io = psutil.net_io_counters(pernic=True)
        self.last_time = time.time()
        self.history: Dict[str, List[float]] = defaultdict(list)
        self.max_history = 60  # Keep 60 data points
    
    def get_bandwidth(self) -> Dict[str, Any]:
        """Calculate current bandwidth usage per interface.
        
        Returns:
            Dict with interface stats including bytes_sent/recv and bandwidth
        """
        current_io = psutil.net_io_counters(pernic=True)
        current_time = time.time()
        time_delta = current_time - self.last_time
        
        if time_delta == 0:
            time_delta = 0.1
        
        stats = {}
        for interface, counters in current_io.items():
            if interface in self.last_io:
                last = self.last_io[interface]
                
                bytes_sent_per_sec = (counters.bytes_sent - last.bytes_sent) / time_delta
                bytes_recv_per_sec = (counters.bytes_recv - last.bytes_recv) / time_delta
                
                stats[interface] = {
                    'bytes_sent': counters.bytes_sent,
                    'bytes_recv': counters.bytes_recv,
                    'packets_sent': counters.packets_sent,
                    'packets_recv': counters.packets_recv,
                    'send_rate': bytes_sent_per_sec,
                    'recv_rate': bytes_recv_per_sec,
                    'total_rate': bytes_sent_per_sec + bytes_recv_per_sec,
                }
                
                # Store history
                self.history[interface].append(stats[interface]['total_rate'])
                if len(self.history[interface]) > self.max_history:
                    self.history[interface].pop(0)
        
        self.last_io = current_io
        self.last_time = current_time
        
        return stats
    
    def get_connections(self, kind: str = 'inet') -> List[Dict[str, Any]]:
        """Get active network connections.
        
        Args:
            kind: 'inet', 'inet4', 'inet6', 'tcp', 'tcp4', 'tcp6', 'udp', 'udp4', 'udp6'
        
        Returns:
            List of connection dictionaries
        """
        try:
            connections = psutil.net_connections(kind=kind)
            result = []
            
            for conn in connections[:50]:  # Limit to 50 connections
                try:
                    result.append({
                        'fd': conn.fd,
                        'family': str(conn.family),
                        'type': str(conn.type),
                        'local_addr': f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "",
                        'remote_addr': f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "",
                        'status': conn.status,
                        'pid': conn.pid,
                    })
                except Exception:
                    continue
            
            return result
        except (psutil.AccessDenied, PermissionError):
            return []
    
    def get_interface_stats(self) -> Dict[str, Any]:
        """Get network interface addresses and stats."""
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()
        
        result = {}
        for interface, addr_list in addrs.items():
            result[interface] = {
                'addresses': [
                    {
                        'family': str(addr.family),
                        'address': addr.address,
                        'netmask': addr.netmask,
                        'broadcast': addr.broadcast,
                    }
                    for addr in addr_list
                ],
                'is_up': stats[interface].isup if interface in stats else False,
                'speed': stats[interface].speed if interface in stats else 0,
            }
        
        return result


def get_network_summary() -> Dict[str, Any]:
    """Get a quick network summary."""
    io = psutil.net_io_counters()
    
    return {
        'bytes_sent': _bytes(io.bytes_sent),
        'bytes_recv': _bytes(io.bytes_recv),
        'packets_sent': io.packets_sent,
        'packets_recv': io.packets_recv,
        'errors_in': io.errin,
        'errors_out': io.errout,
        'drops_in': io.dropin,
        'drops_out': io.dropout,
    }


def _bytes(n: int) -> str:
    """Human readable bytes."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if n < 1024.0:
            return f"{n:3.1f}{unit}"
        n /= 1024.0
    return f"{n:.1f}PB"
