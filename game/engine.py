"""Turn orchestration, delayed effects, event rolling, win/lose checking."""

from __future__ import annotations

from game.state import GameState, NewsItem
from game.economy import tick_economy, clamp
from game.sectors import tick_sectors
from game.sentiment import update_sentiment
from game.events import roll_events, process_delayed_effects, apply_event_effects
from game.data.events_data import GameEvent


def advance_turn(gs: GameState) -> list[GameEvent]:
    """Advance one month. Returns list of triggered events (for UI to display)."""
    gs.turn += 1
    gs.month += 1
    if gs.month > 12:
        gs.month = 1
        gs.year += 1

    triggered = roll_events(gs)

    tick_sectors(gs)
    tick_economy(gs)
    process_delayed_effects(gs)
    update_sentiment(gs)

    if gs.mode == "pm":
        gs.pm.months_served += 1
        gs.pm.gdp_growth_history.append(gs.macro.gdp_growth)

    gs.record_history()
    check_win_lose(gs)
    return triggered


def apply_event_choice(gs: GameState, event: GameEvent, choice_idx: int | None) -> None:
    apply_event_effects(gs, event, choice_idx)


def check_win_lose(gs: GameState) -> None:
    m = gs.macro
    s = gs.sentiment

    if gs.mode == "pm":
        _check_pm_win_lose(gs)
    elif gs.mode == "tycoon":
        _check_tycoon_win_lose(gs)
    elif gs.mode == "citizen":
        _check_citizen_win_lose(gs)


def _check_pm_win_lose(gs: GameState) -> None:
    m = gs.macro
    s = gs.sentiment
    pm = gs.pm

    if s.overall < 15:
        gs.game_over = True
        gs.game_over_reason = "Vote of no confidence! Your approval dropped below 15%."
        return

    if m.gov_debt_gdp > 85:
        gs.game_over = True
        gs.game_over_reason = "Debt crisis! Government debt exceeded 85% of GDP."
        return

    if m.inflation > 15:
        gs.game_over = True
        gs.game_over_reason = "Hyperinflation! Prices are spiraling out of control at {:.1f}%.".format(m.inflation)
        return

    hist = pm.gdp_growth_history
    if len(hist) >= 12:
        quarterly_chunks = [hist[i:i+3] for i in range(len(hist)-12, len(hist), 3)]
        negative_quarters = sum(1 for chunk in quarterly_chunks if sum(chunk)/len(chunk) < 0)
        if negative_quarters >= 4:
            gs.game_over = True
            gs.game_over_reason = "Technical recession! Four consecutive quarters of negative growth."
            return

    if pm.months_served >= pm.term_months:
        avg_growth = sum(hist) / len(hist) if hist else 0
        if (avg_growth > 3 and m.unemployment < 5 and
                m.gov_debt_gdp < 70 and s.overall > 35):
            gs.game_over = True
            gs.victory = True
            if m.poverty_rate < 5 and m.corruption_index > 60:
                gs.game_over_reason = "LEGENDARY VICTORY! You transformed Malaysia. Growth, low poverty, and clean governance."
            else:
                gs.game_over_reason = "Victory! You completed your term with a strong economy."
        else:
            gs.game_over = True
            gs.game_over_reason = "Term ended. Your legacy is mixed -- the economy limps on."


def _check_tycoon_win_lose(gs: GameState) -> None:
    t = gs.tycoon
    total_value = t.capital + sum(b.investment for b in t.businesses) - t.loans
    t.net_worth = total_value

    if t.net_worth < 0:
        t.months_negative += 1
    else:
        t.months_negative = 0

    if t.months_negative >= 3:
        gs.game_over = True
        gs.game_over_reason = "Bankruptcy! Your empire has collapsed."
        return

    sectors_with_profit = set()
    for b in t.businesses:
        if b.profit > 0:
            sectors_with_profit.add(b.sector)

    if t.net_worth >= 100_000_000:
        gs.game_over = True
        gs.victory = True
        gs.game_over_reason = "Tycoon Victory! Net worth exceeded RM100 million. You are a Malaysian mogul!"
    elif len(sectors_with_profit) >= 4:
        gs.game_over = True
        gs.victory = True
        gs.game_over_reason = "Diversification Victory! Profitable businesses across {} sectors.".format(len(sectors_with_profit))


def _check_citizen_win_lose(gs: GameState) -> None:
    c = gs.citizen
    net_monthly = c.income + c.side_hustle_income - c.monthly_expenses
    passive = c.investments * 0.005 + c.epf_balance * 0.004

    if net_monthly < 0 and c.savings <= 0:
        c.months_broke += 1
    else:
        c.months_broke = 0

    if c.months_broke >= 3:
        gs.game_over = True
        gs.game_over_reason = "Financial ruin! Unable to cover basic expenses for 3 months."
        return

    if passive > c.monthly_expenses:
        gs.game_over = True
        gs.victory = True
        gs.game_over_reason = "Financial Freedom! Your passive income exceeds your expenses."
        return

    if c.bracket == "B40" and c.income >= 4850:
        gs.game_over = True
        gs.victory = True
        gs.game_over_reason = "You climbed from B40 to M40! The Malaysian dream."
    elif c.bracket == "M40" and c.income >= 10960:
        gs.game_over = True
        gs.victory = True
        gs.game_over_reason = "You broke into the T20! From middle class to upper class."


def generate_year_summary(gs: GameState) -> dict:
    h = gs.history
    n = min(12, len(h.get("gdp_growth", [])))
    if n == 0:
        return {}

    def avg_last(key: str) -> float:
        vals = h.get(key, [])
        return sum(vals[-n:]) / n if vals else 0

    return {
        "year": gs.year - 1,
        "gdp_growth_avg": round(avg_last("gdp_growth"), 1),
        "inflation_avg": round(avg_last("inflation"), 1),
        "unemployment_avg": round(avg_last("unemployment"), 1),
        "exchange_rate": round(h.get("exchange_rate", [0])[-1], 2),
        "debt_gdp": round(h.get("gov_debt_gdp", [0])[-1], 1),
        "approval": round(avg_last("approval"), 0),
        "events_count": sum(1 for n in gs.news if hasattr(n, 'year') and n.year == gs.year - 1),
    }
