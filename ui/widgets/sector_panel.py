"""Sector health rendering helper."""

from __future__ import annotations

from game.state import GameState, SectorID


SECTOR_ICONS = {
    SectorID.OIL_GAS: "⛽",
    SectorID.PALM_OIL: "🌴",
    SectorID.SEMICONDUCTORS: "💾",
    SectorID.TOURISM: "✈️",
    SectorID.CONSTRUCTION: "🏗",
    SectorID.PROPERTY: "🏠",
    SectorID.ISLAMIC_FINANCE: "🏦",
    SectorID.LOGISTICS: "🚢",
    SectorID.ECOMMERCE: "🛒",
    SectorID.AGRICULTURE: "🌾",
    SectorID.MANUFACTURING: "🏭",
    SectorID.TECH: "💻",
}

SECTOR_SHORT = {
    SectorID.OIL_GAS: "O&G",
    SectorID.PALM_OIL: "Palm",
    SectorID.SEMICONDUCTORS: "E&E",
    SectorID.TOURISM: "Tour",
    SectorID.CONSTRUCTION: "Build",
    SectorID.PROPERTY: "Prop",
    SectorID.ISLAMIC_FINANCE: "IsFin",
    SectorID.LOGISTICS: "Logi",
    SectorID.ECOMMERCE: "eCom",
    SectorID.AGRICULTURE: "Agri",
    SectorID.MANUFACTURING: "Mfg",
    SectorID.TECH: "Tech",
}


def render_sectors(gs: GameState) -> str:
    if not gs or not gs.sectors:
        return "[dim]No data[/]"
    lines = ["[bold]Sectors[/]", ""]
    for sid in SectorID:
        sec = gs.sectors.get(sid)
        if not sec:
            continue
        icon = SECTOR_ICONS.get(sid, "?")
        short = SECTOR_SHORT.get(sid, sid.value[:4])
        health = sec.health
        growth = sec.growth

        if health >= 65:
            hcolor = "green"
        elif health >= 45:
            hcolor = "yellow"
        else:
            hcolor = "red"

        gstr = f"+{growth:.1f}" if growth >= 0 else f"{growth:.1f}"
        gcolor = "green" if growth >= 0 else "red"

        bar_len = int(health / 100 * 10)
        bar = "█" * bar_len + "░" * (10 - bar_len)

        lines.append(
            f"{icon} {short:>5s} [{hcolor}]{bar}[/] {health:4.0f} [{gcolor}]{gstr:>6s}%[/]"
        )
    return "\n".join(lines)
