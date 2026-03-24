"""Core economic simulation formulas.

All functions operate on GameState and mutate it in place.
Monthly granularity -- percentage values are monthly rates unless noted.
"""

from __future__ import annotations

import random
from game.state import GameState, SectorID


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def _weighted_sector_growth(gs: GameState) -> float:
    """Sector contribution to annualized GDP growth (sector.growth is already annualized)."""
    total = 0.0
    for sid, sec in gs.sectors.items():
        total += sec.growth * sec.gdp_share / 100.0
    return total


def _fiscal_impulse(gs: GameState) -> float:
    budget_balance = gs.macro.gov_spending - gs.macro.gov_revenue
    return (budget_balance / gs.macro.gdp) * 0.3


def _trade_contribution(gs: GameState) -> float:
    return gs.macro.trade_balance / gs.macro.gdp * 0.5


def update_gdp(gs: GameState) -> None:
    m = gs.macro
    base = 4.0
    sector_g = _weighted_sector_growth(gs)
    fiscal = _fiscal_impulse(gs)
    fdi_eff = (m.fdi_inflow - 55.0) / 55.0 * 0.5
    trade_eff = _trade_contribution(gs)
    inflation_drag = max(0.0, m.inflation - 3.0) * -0.3
    corruption_drag = (100.0 - m.corruption_index) / 100.0 * -0.5
    global_eff = (m.global_demand - 50.0) / 50.0 * 1.0

    annualized_growth = (
        base + sector_g * 0.3 + fiscal + fdi_eff + trade_eff
        + inflation_drag + corruption_drag + global_eff
        + random.gauss(0, 0.3)
    )
    annualized_growth = clamp(annualized_growth, -8.0, 12.0)
    m.gdp_growth = m.gdp_growth * 0.85 + annualized_growth * 0.15
    monthly_rate = m.gdp_growth / 12.0
    m.gdp *= (1.0 + monthly_rate / 100.0)


def update_inflation(gs: GameState) -> None:
    m = gs.macro
    p = gs.policy
    base = 2.5
    demand_pull = max(0, m.gdp_growth - 3.0) * 0.2
    fuel_effect = max(0, m.fuel_price - 2.05) * 1.5
    import_inf = max(0, m.exchange_rate - 4.45) * 1.0
    subsidy_damp = p.fuel_subsidy_level * -0.4
    opr_effect = (m.opr - 3.0) * -0.3

    target_inf = base + demand_pull + fuel_effect + import_inf + subsidy_damp + opr_effect + random.gauss(0, 0.2)
    target_inf = clamp(target_inf, -1.0, 20.0)
    m.inflation = m.inflation * 0.85 + target_inf * 0.15
    m.inflation = clamp(m.inflation, -2.0, 25.0)
    m.cpi_index *= (1.0 + m.inflation / 1200.0)


def update_unemployment(gs: GameState) -> None:
    m = gs.macro
    natural_rate = 3.5
    growth_pull = -(m.gdp_growth - 3.0) * 0.15
    sector_stress = sum(1 for s in gs.sectors.values() if s.health < 40) * 0.2
    min_wage_effect = max(0, (m.min_wage - 1500) / 1000) * 0.15

    target = natural_rate + growth_pull + sector_stress + min_wage_effect + random.gauss(0, 0.1)
    target = clamp(target, 2.0, 15.0)
    m.unemployment = m.unemployment * 0.9 + target * 0.1


def update_exchange_rate(gs: GameState) -> None:
    m = gs.macro
    trade_eff = -m.trade_balance / 100.0 * 0.02
    rate_diff = -(m.opr - m.us_fed_rate) * 0.015
    confidence = -(gs.sentiment.investor - 50.0) / 100.0 * 0.02
    corruption_eff = (100.0 - m.corruption_index) / 100.0 * 0.01
    noise = random.gauss(0, 0.01)

    pressure = trade_eff + rate_diff + confidence + corruption_eff + noise
    m.exchange_rate = clamp(m.exchange_rate + pressure, 3.0, 7.0)


def update_government_finances(gs: GameState) -> None:
    m = gs.macro
    p = gs.policy
    gst_bonus = 1.08 if p.tax_type == "GST" else 1.0
    tax_rate_mult = (p.tax_rate / 6.0) * 0.2 + 0.8
    revenue_growth_rate = m.gdp_growth / 1200.0
    m.gov_revenue *= (1.0 + revenue_growth_rate)
    target_revenue = 303.0 * gst_bonus * tax_rate_mult * (m.gdp / 1750.0)
    m.gov_revenue = m.gov_revenue * 0.9 + target_revenue * 0.1

    subsidy_cost = p.fuel_subsidy_level * 3.0 * (m.brent_price / 80.0)
    budget_pct = (p.infra_spending + p.education_spending + p.healthcare_spending + p.subsidy_spending)
    spending_mult = budget_pct / 66.0
    target_spending = m.gov_revenue * spending_mult + subsidy_cost
    m.gov_spending = m.gov_spending * 0.85 + target_spending * 0.15

    monthly_deficit = (m.gov_spending - m.gov_revenue) / 12.0
    m.gov_debt_gdp += monthly_deficit / m.gdp * 100.0
    m.gov_debt_gdp = clamp(m.gov_debt_gdp, 20.0, 120.0)


def update_trade(gs: GameState) -> None:
    m = gs.macro
    export_competitiveness = (m.exchange_rate - 4.0) * 3.0
    global_eff = (m.global_demand - 50.0) / 50.0 * 5.0
    sector_exports = sum(
        s.health / 100.0 * s.export_share for s in gs.sectors.values()
    ) * 0.3
    import_demand = m.gdp_growth / 12.0 * 2.0

    m.trade_balance = (
        m.trade_balance * 0.7
        + (export_competitiveness + global_eff + sector_exports - import_demand) * 0.3
    )
    m.trade_balance = clamp(m.trade_balance, -50.0, 80.0)
    m.current_account = m.trade_balance + m.fdi_inflow / 12.0 - 3.0


def update_fdi(gs: GameState) -> None:
    m = gs.macro
    attractiveness = (
        gs.sentiment.investor / 100.0 * 20.0
        + m.corruption_index / 100.0 * 10.0
        + (100.0 - m.brain_drain_rate) / 100.0 * 5.0
        - gs.policy.bumi_policy_intensity * 2.0
        + (m.exchange_rate - 4.0) * 2.0
    )
    m.fdi_inflow = clamp(m.fdi_inflow * 0.9 + attractiveness * 0.1 + 30, 10.0, 150.0)


def update_wages(gs: GameState) -> None:
    m = gs.macro
    growth_effect = m.gdp_growth / 12.0 * 0.3
    inflation_catch = m.inflation / 12.0 * 0.2
    unemployment_effect = -(m.unemployment - 3.5) * 0.1
    delta = growth_effect + inflation_catch + unemployment_effect
    m.avg_wage = clamp(m.avg_wage * (1.0 + delta / 100.0), m.min_wage, 15000.0)


def update_property(gs: GameState) -> None:
    m = gs.macro
    rate_effect = -(m.opr - 3.0) * 2.0
    demand = m.gdp_growth * 0.3
    spec = max(0, m.property_index - 110) * -0.2
    delta = rate_effect + demand + spec + random.gauss(0, 0.3)
    m.property_index = clamp(m.property_index + delta * 0.1, 60.0, 200.0)


def update_poverty_and_debt(gs: GameState) -> None:
    m = gs.macro
    wage_effect = (m.avg_wage - 2500) / 2500.0 * -1.0
    inflation_effect = m.inflation * 0.15
    unemployment_effect = m.unemployment * 0.2
    subsidy_help = gs.policy.fuel_subsidy_level * -0.3

    m.poverty_rate = clamp(
        m.poverty_rate * 0.95 + (wage_effect + inflation_effect + unemployment_effect + subsidy_help + 6.0) * 0.05,
        1.0, 30.0,
    )
    debt_pressure = m.inflation / 12.0 * 0.1 + max(0, m.opr - 3.0) * 0.05
    wage_help = m.gdp_growth / 12.0 * -0.02
    m.household_debt_gdp = clamp(
        m.household_debt_gdp + debt_pressure + wage_help, 50.0, 120.0,
    )


def update_brain_drain(gs: GameState) -> None:
    m = gs.macro
    wage_gap = (m.avg_wage / m.exchange_rate) / 1500.0
    corruption_push = (100 - m.corruption_index) / 100.0 * 15.0
    opportunity_pull = (100 - gs.sectors[SectorID.TECH].health) / 100.0 * 10.0
    youth_discontent = (100 - gs.sentiment.youth) / 100.0 * 10.0

    target = corruption_push + opportunity_pull + youth_discontent - wage_gap * 5.0 + 20.0
    m.brain_drain_rate = clamp(m.brain_drain_rate * 0.9 + target * 0.1, 5.0, 90.0)


def update_fuel_price(gs: GameState) -> None:
    m = gs.macro
    p = gs.policy
    market_price = m.brent_price / 80.0 * 2.80
    if p.fuel_subsidy_level == 3:
        m.fuel_price = 2.05
    elif p.fuel_subsidy_level == 2:
        m.fuel_price = 2.05 + (market_price - 2.05) * 0.3
    elif p.fuel_subsidy_level == 1:
        m.fuel_price = 2.05 + (market_price - 2.05) * 0.6
    else:
        m.fuel_price = market_price
    m.fuel_price = clamp(m.fuel_price, 1.50, 6.00)


def update_global_factors(gs: GameState) -> None:
    """Drift global exogenous variables with mean-reversion + noise."""
    m = gs.macro
    m.brent_price = clamp(
        m.brent_price + (80.0 - m.brent_price) * 0.02 + random.gauss(0, 2.0),
        30.0, 150.0,
    )
    m.cpo_price = clamp(
        m.cpo_price + (4000.0 - m.cpo_price) * 0.02 + random.gauss(0, 100.0),
        2000.0, 8000.0,
    )
    m.us_fed_rate = clamp(
        m.us_fed_rate + (4.0 - m.us_fed_rate) * 0.01 + random.gauss(0, 0.05),
        0.25, 8.0,
    )
    m.global_demand = clamp(
        m.global_demand + (50.0 - m.global_demand) * 0.05 + random.gauss(0, 2.0),
        20.0, 80.0,
    )
    m.global_chip_demand = clamp(
        m.global_chip_demand + (60.0 - m.global_chip_demand) * 0.03 + random.gauss(0, 3.0),
        20.0, 95.0,
    )


def tick_economy(gs: GameState) -> None:
    """Run one full monthly economic update cycle."""
    update_global_factors(gs)
    update_fuel_price(gs)
    update_gdp(gs)
    update_inflation(gs)
    update_unemployment(gs)
    update_exchange_rate(gs)
    update_government_finances(gs)
    update_trade(gs)
    update_fdi(gs)
    update_wages(gs)
    update_property(gs)
    update_poverty_and_debt(gs)
    update_brain_drain(gs)
