"""Alert system for monitoring thresholds."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List, Any
from datetime import datetime
import psutil


@dataclass
class Alert:
    """Represents a system alert."""
    id: str
    severity: str  # 'info', 'warning', 'critical'
    message: str
    timestamp: datetime
    metric: str
    value: float
    threshold: float


@dataclass
class Threshold:
    """Represents a monitoring threshold."""
    metric: str  # 'cpu', 'memory', 'disk', 'network'
    warning: float  # Warning threshold
    critical: float  # Critical threshold
    callback: Callable[[Alert], None] | None = None


class AlertManager:
    """Manage system alerts and thresholds."""
    
    DEFAULT_THRESHOLDS = {
        'cpu': Threshold('cpu', warning=70.0, critical=90.0),
        'memory': Threshold('memory', warning=80.0, critical=95.0),
        'disk': Threshold('disk', warning=85.0, critical=95.0),
    }
    
    def __init__(self):
        self.thresholds: Dict[str, Threshold] = self.DEFAULT_THRESHOLDS.copy()
        self.alerts: List[Alert] = []
        self.max_alerts = 100  # Keep last 100 alerts
        self._alert_count = 0
    
    def set_threshold(self, metric: str, warning: float, critical: float,
                     callback: Callable[[Alert], None] | None = None):
        """Set a threshold for a metric."""
        self.thresholds[metric] = Threshold(metric, warning, critical, callback)
    
    def check_cpu(self) -> Alert | None:
        """Check CPU usage against thresholds."""
        cpu_percent = psutil.cpu_percent(interval=0.1)
        threshold = self.thresholds.get('cpu')
        
        if not threshold:
            return None
        
        if cpu_percent >= threshold.critical:
            return self._create_alert('cpu', 'critical', cpu_percent, threshold.critical,
                                     f"CPU usage at {cpu_percent:.1f}%!")
        elif cpu_percent >= threshold.warning:
            return self._create_alert('cpu', 'warning', cpu_percent, threshold.warning,
                                     f"CPU usage high: {cpu_percent:.1f}%")
        
        return None
    
    def check_memory(self) -> Alert | None:
        """Check memory usage against thresholds."""
        mem = psutil.virtual_memory()
        threshold = self.thresholds.get('memory')
        
        if not threshold:
            return None
        
        if mem.percent >= threshold.critical:
            return self._create_alert('memory', 'critical', mem.percent, threshold.critical,
                                     f"Memory usage critical: {mem.percent:.1f}%!")
        elif mem.percent >= threshold.warning:
            return self._create_alert('memory', 'warning', mem.percent, threshold.warning,
                                     f"Memory usage high: {mem.percent:.1f}%")
        
        return None
    
    def check_disk(self) -> List[Alert]:
        """Check disk usage against thresholds."""
        alerts = []
        threshold = self.thresholds.get('disk')
        
        if not threshold:
            return alerts
        
        for partition in psutil.disk_partitions(all=False):
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                
                if usage.percent >= threshold.critical:
                    alerts.append(self._create_alert(
                        'disk', 'critical', usage.percent, threshold.critical,
                        f"Disk {partition.mountpoint} critical: {usage.percent:.1f}%!"
                    ))
                elif usage.percent >= threshold.warning:
                    alerts.append(self._create_alert(
                        'disk', 'warning', usage.percent, threshold.warning,
                        f"Disk {partition.mountpoint} high: {usage.percent:.1f}%"
                    ))
            except (PermissionError, OSError):
                continue
        
        return alerts
    
    def check_all(self) -> List[Alert]:
        """Check all thresholds and return any alerts."""
        alerts = []
        
        cpu_alert = self.check_cpu()
        if cpu_alert:
            alerts.append(cpu_alert)
        
        mem_alert = self.check_memory()
        if mem_alert:
            alerts.append(mem_alert)
        
        disk_alerts = self.check_disk()
        alerts.extend(disk_alerts)
        
        # Store and trigger callbacks
        for alert in alerts:
            self._store_alert(alert)
            threshold = self.thresholds.get(alert.metric)
            if threshold and threshold.callback:
                threshold.callback(alert)
        
        return alerts
    
    def get_recent_alerts(self, count: int = 10) -> List[Alert]:
        """Get most recent alerts."""
        return self.alerts[-count:]
    
    def get_alerts_by_severity(self, severity: str) -> List[Alert]:
        """Get alerts filtered by severity."""
        return [a for a in self.alerts if a.severity == severity]
    
    def clear_alerts(self):
        """Clear all stored alerts."""
        self.alerts.clear()
        self._alert_count = 0
    
    def _create_alert(self, metric: str, severity: str, value: float,
                     threshold: float, message: str) -> Alert:
        """Create a new alert."""
        self._alert_count += 1
        return Alert(
            id=f"{metric}_{self._alert_count}",
            severity=severity,
            message=message,
            timestamp=datetime.now(),
            metric=metric,
            value=value,
            threshold=threshold,
        )
    
    def _store_alert(self, alert: Alert):
        """Store an alert in history."""
        self.alerts.append(alert)
        if len(self.alerts) > self.max_alerts:
            self.alerts.pop(0)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get alert summary statistics."""
        return {
            'total': len(self.alerts),
            'critical': len([a for a in self.alerts if a.severity == 'critical']),
            'warning': len([a for a in self.alerts if a.severity == 'warning']),
            'info': len([a for a in self.alerts if a.severity == 'info']),
            'recent': self.get_recent_alerts(5),
        }
