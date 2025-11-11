"""Disk I/O monitoring utilities using psutil."""
from __future__ import annotations

import psutil
import time
from typing import Dict, List, Any
from collections import defaultdict


class DiskMonitor:
    """Monitor disk I/O statistics."""
    
    def __init__(self):
        self.last_io = psutil.disk_io_counters(perdisk=True)
        self.last_time = time.time()
        self.history: Dict[str, List[float]] = defaultdict(list)
        self.max_history = 60
    
    def get_io_stats(self) -> Dict[str, Any]:
        """Get disk I/O statistics per disk.
        
        Returns:
            Dict with disk stats including read/write rates
        """
        current_io = psutil.disk_io_counters(perdisk=True)
        current_time = time.time()
        time_delta = current_time - self.last_time
        
        if time_delta == 0:
            time_delta = 0.1
        
        stats = {}
        for disk, counters in current_io.items():
            if disk in self.last_io:
                last = self.last_io[disk]
                
                read_rate = (counters.read_bytes - last.read_bytes) / time_delta
                write_rate = (counters.write_bytes - last.write_bytes) / time_delta
                
                stats[disk] = {
                    'read_bytes': counters.read_bytes,
                    'write_bytes': counters.write_bytes,
                    'read_count': counters.read_count,
                    'write_count': counters.write_count,
                    'read_rate': read_rate,
                    'write_rate': write_rate,
                    'total_rate': read_rate + write_rate,
                }
                
                # Store history
                self.history[disk].append(stats[disk]['total_rate'])
                if len(self.history[disk]) > self.max_history:
                    self.history[disk].pop(0)
        
        self.last_io = current_io
        self.last_time = current_time
        
        return stats
    
    def get_disk_usage(self) -> List[Dict[str, Any]]:
        """Get disk usage for all partitions."""
        partitions = psutil.disk_partitions(all=False)
        result = []
        
        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                result.append({
                    'device': partition.device,
                    'mountpoint': partition.mountpoint,
                    'fstype': partition.fstype,
                    'total': _bytes(usage.total),
                    'used': _bytes(usage.used),
                    'free': _bytes(usage.free),
                    'percent': usage.percent,
                })
            except (PermissionError, OSError):
                continue
        
        return result


def get_disk_summary() -> Dict[str, Any]:
    """Get overall disk I/O summary."""
    io = psutil.disk_io_counters()
    
    if io:
        return {
            'read_bytes': _bytes(io.read_bytes),
            'write_bytes': _bytes(io.write_bytes),
            'read_count': io.read_count,
            'write_count': io.write_count,
        }
    return {}


def _bytes(n: int) -> str:
    """Human readable bytes."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if n < 1024.0:
            return f"{n:3.1f}{unit}"
        n /= 1024.0
    return f"{n:.1f}PB"
