"""Tycoon mode: business management, investment, hiring, expansion."""

from __future__ import annotations

import random
from game.state import GameState, Business, SectorID
from game.economy import clamp


REGION_MULTIPLIERS = {
    "Klang Valley": 1.0,
    "Penang": 0.95,
    "Johor": 0.90,
    "Sabah": 0.75,
    "Sarawak": 0.75,
}

STARTUP_COSTS = {
    SectorID.OIL_GAS: 500_000,
    SectorID.PALM_OIL: 200_000,
    SectorID.SEMICONDUCTORS: 800_000,
    SectorID.TOURISM: 100_000,
    SectorID.CONSTRUCTION: 300_000,
    SectorID.PROPERTY: 400_000,
    SectorID.ISLAMIC_FINANCE: 600_000,
    SectorID.LOGISTICS: 250_000,
    SectorID.ECOMMERCE: 80_000,
    SectorID.AGRICULTURE: 150_000,
    SectorID.MANUFACTURING: 400_000,
    SectorID.TECH: 150_000,
}


def start_business(gs: GameState, sector: str, region: str, name: str) -> bool:
    t = gs.tycoon
    cost = STARTUP_COSTS.get(sector, 200_000)
    if t.capital < cost:
        return False

    t.capital -= cost
    biz = Business(
        name=name,
        sector=sector,
        region=region,
        investment=cost,
        employees=5,
        revenue=0,
        costs=0,
        market_share=0.5,
    )
    t.businesses.append(biz)
    return True


def invest_in_business(gs: GameState, biz_idx: int, amount: float) -> bool:
    t = gs.tycoon
    if biz_idx < 0 or biz_idx >= len(t.businesses):
        return False
    if t.capital < amount:
        return False
    t.capital -= amount
    t.businesses[biz_idx].investment += amount
    return True


def hire_workers(gs: GameState, biz_idx: int, count: int) -> bool:
    t = gs.tycoon
    if biz_idx < 0 or biz_idx >= len(t.businesses):
        return False
    t.businesses[biz_idx].employees += count
    return True


def take_loan(gs: GameState, amount: float) -> None:
    t = gs.tycoon
    t.loans += amount
    t.capital += amount
    t.loan_interest = t.loans * (gs.macro.opr + 2.0) / 100.0 / 12.0


def tick_tycoon(gs: GameState) -> None:
    """Monthly update for all tycoon businesses."""
    t = gs.tycoon
    m = gs.macro

    for biz in t.businesses:
        sec = gs.sectors.get(biz.sector)
        if not sec:
            continue

        region_mult = REGION_MULTIPLIERS.get(biz.region, 0.8)
        sector_health_mult = sec.health / 60.0
        scale = biz.investment / 200_000
        employee_prod = min(biz.employees / 10.0, 3.0)

        monthly_rev = (
            scale * sector_health_mult * region_mult * employee_prod
            * 15_000 * (1 + random.gauss(0, 0.1))
        )
        biz.revenue = max(0, monthly_rev)

        wage_cost = biz.employees * m.avg_wage * 0.8
        rent_cost = biz.investment * 0.003 * region_mult
        tax_cost = biz.revenue * (gs.policy.tax_rate / 100.0)
        biz.costs = wage_cost + rent_cost + tax_cost
        biz.market_share = clamp(biz.market_share + (biz.profit / 100_000) * 0.01, 0.1, 15.0)

        t.capital += biz.profit

    if t.loans > 0:
        t.loan_interest = t.loans * (m.opr + 2.0) / 100.0 / 12.0
        t.capital -= t.loan_interest

    total_investment = sum(b.investment for b in t.businesses)
    t.net_worth = t.capital + total_investment - t.loans


def get_tycoon_summary(gs: GameState) -> dict:
    t = gs.tycoon
    return {
        "capital": round(t.capital, 0),
        "net_worth": round(t.net_worth, 0),
        "businesses": len(t.businesses),
        "total_revenue": round(sum(b.revenue for b in t.businesses), 0),
        "total_profit": round(sum(b.profit for b in t.businesses), 0),
        "loans": round(t.loans, 0),
        "loan_interest": round(t.loan_interest, 0),
    }
