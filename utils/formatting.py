"""Formatting utilities for displaying system data."""

from typing import List
from datetime import timedelta


def format_bytes(bytes_value: float) -> str:
    """
    Convert bytes to human-readable format.
    
    Args:
        bytes_value: Size in bytes
        
    Returns:
        Formatted string (e.g., "1.5 GB")
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.1f} {unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:.1f} PB"


def format_percentage(value: float, decimals: int = 1) -> str:
    """
    Format percentage value.
    
    Args:
        value: Percentage value (0-100)
        decimals: Number of decimal places
        
    Returns:
        Formatted string with % symbol
    """
    return f"{value:.{decimals}f}%"


def format_uptime(seconds: float) -> str:
    """
    Format uptime in human-readable format.
    
    Args:
        seconds: Uptime in seconds
        
    Returns:
        Formatted string (e.g., "2d 3h 45m")
    """
    delta = timedelta(seconds=int(seconds))
    days = delta.days
    hours, remainder = divmod(delta.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    
    parts = []
    if days > 0:
        parts.append(f"{days}d")
    if hours > 0:
        parts.append(f"{hours}h")
    if minutes > 0:
        parts.append(f"{minutes}m")
    if not parts:  # Less than a minute
        parts.append(f"{seconds}s")
    
    return " ".join(parts)


def create_sparkline(data: List[float], width: int = 20) -> str:
    """
    Create a Unicode sparkline chart.
    
    Args:
        data: List of numeric values
        width: Width of the sparkline
        
    Returns:
        Unicode sparkline string
    """
    if not data:
        return "▁" * width
    
    # Unicode block characters for sparklines
    blocks = "▁▂▃▄▅▆▇█"
    
    # Normalize data to 0-7 range (8 levels)
    min_val = min(data)
    max_val = max(data)
    
    if max_val == min_val:
        return blocks[0] * width
    
    # Take last 'width' values
    recent_data = data[-width:] if len(data) >= width else data
    
    # Normalize and create sparkline
    normalized = [
        int((val - min_val) / (max_val - min_val) * (len(blocks) - 1))
        for val in recent_data
    ]
    
    sparkline = "".join(blocks[val] for val in normalized)
    
    # Pad if needed
    if len(sparkline) < width:
        sparkline = (blocks[0] * (width - len(sparkline))) + sparkline
    
    return sparkline


def create_bar(percentage: float, width: int = 20, filled_char: str = "█", empty_char: str = "░") -> str:
    """
    Create a progress bar.
    
    Args:
        percentage: Percentage value (0-100)
        width: Width of the bar
        filled_char: Character for filled portion
        empty_char: Character for empty portion
        
    Returns:
        Progress bar string
    """
    filled = int((percentage / 100) * width)
    empty = width - filled
    return f"{filled_char * filled}{empty_char * empty}"


def truncate_string(text: str, max_length: int = 20, suffix: str = "...") -> str:
    """
    Truncate a string to a maximum length.
    
    Args:
        text: String to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        Truncated string
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def get_color_for_percentage(percentage: float) -> str:
    """
    Get color based on percentage value.
    
    Args:
        percentage: Percentage value (0-100)
        
    Returns:
        Color name for rich/textual
    """
    if percentage < 50:
        return "green"
    elif percentage < 75:
        return "yellow"
    elif percentage < 90:
        return "orange1"
    else:
        return "red"
