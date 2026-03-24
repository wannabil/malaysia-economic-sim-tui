"""Simple ASCII bar charts for TUI display."""

from __future__ import annotations


def horizontal_bar(value: float, max_val: float, width: int = 20,
                   color: str = "green") -> str:
    filled = int(value / max_val * width) if max_val > 0 else 0
    filled = max(0, min(width, filled))
    bar = "█" * filled + "░" * (width - filled)
    return f"[{color}]{bar}[/]"


def sentiment_bar(label: str, value: float, width: int = 15) -> str:
    if value >= 60:
        color = "green"
    elif value >= 40:
        color = "yellow"
    else:
        color = "red"
    bar = horizontal_bar(value, 100, width, color)
    return f"{label:>12s} {bar} {value:.0f}"


def mini_table(rows: list[tuple[str, str]], col_width: int = 20) -> str:
    lines = []
    for label, value in rows:
        lines.append(f"  {label:<{col_width}} {value}")
    return "\n".join(lines)
