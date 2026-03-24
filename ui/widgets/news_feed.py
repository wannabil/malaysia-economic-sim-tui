"""News feed rendering helper."""

from __future__ import annotations

from game.state import GameState


CATEGORY_COLORS = {
    "global": "cyan",
    "domestic": "yellow",
    "political": "magenta",
    "climate": "red",
    "policy": "green",
    "personal": "white",
    "general": "dim",
}


def render_news(gs: GameState) -> str:
    if not gs or not gs.news:
        return "[dim]No news yet[/]"
    lines = ["[bold]News[/]"]
    recent = gs.news[-6:]
    for item in reversed(recent):
        cat = getattr(item, "category", "general")
        color = CATEGORY_COLORS.get(cat, "dim")
        lines.append(f"[{color}]■[/] {item.headline}")
    return "\n".join(lines)
