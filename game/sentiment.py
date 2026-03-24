"""Public sentiment calculation for 8 demographic groups."""

from __future__ import annotations

from game.state import GameState, SectorID
from game.economy import clamp


def _cost_of_living_pressure(gs: GameState) -> float:
    m = gs.macro
    return (m.inflation / 3.0 + (m.fuel_price - 2.05) * 5.0
            + max(0, m.cpi_index - 105) * 0.3)


def update_sentiment(gs: GameState) -> None:
    m = gs.macro
    p = gs.policy
    s = gs.sentiment
    col = _cost_of_living_pressure(gs)
    prop_unafford = max(0, m.property_index - 100) * 0.15

    # B40: most sensitive to cost of living and subsidies
    b40_target = (
        50.0
        - col * 2.5
        + p.fuel_subsidy_level * 4.0
        + (m.min_wage - 1500) / 100.0 * 1.5
        - m.unemployment * 2.0
        - m.poverty_rate * 1.0
        + p.bumi_policy_intensity * 1.5
    )
    s.b40 = clamp(s.b40 * 0.8 + b40_target * 0.2, 5.0, 95.0)

    # M40: squeezed middle, cares about inflation, property, wages
    m40_target = (
        50.0
        - m.inflation * 1.5
        - (p.tax_rate - 6.0) * 1.0
        - prop_unafford * 1.5
        + (m.avg_wage - 3200) / 500.0 * 1.0
        - m.household_debt_gdp / 100.0 * 5.0
    )
    s.m40 = clamp(s.m40 * 0.8 + m40_target * 0.2, 5.0, 95.0)

    # T20: business-minded, cares about environment and tax
    t20_target = (
        55.0
        - (p.tax_rate - 6.0) * 2.0
        + m.corruption_index / 100.0 * 10.0
        + (m.fdi_inflow - 55.0) / 55.0 * 5.0
        - p.bumi_policy_intensity * 2.0
    )
    s.t20 = clamp(s.t20 * 0.8 + t20_target * 0.2, 5.0, 95.0)

    # SMEs: care about regulation, labor, demand
    sme_target = (
        50.0
        - (p.tax_rate - 6.0) * 1.5
        + m.gdp_growth * 0.5
        - max(0, p.foreign_worker_policy - 1) * 5.0
        - (m.min_wage - 1500) / 200.0 * 1.0
        - col * 0.5
    )
    s.sme = clamp(s.sme * 0.8 + sme_target * 0.2, 5.0, 95.0)

    # Corporates: care about stability, FDI, corruption
    corp_target = (
        55.0
        + m.corruption_index / 100.0 * 10.0
        + m.gdp_growth * 0.8
        + (m.fdi_inflow - 55.0) / 55.0 * 5.0
        - m.gov_debt_gdp / 100.0 * 5.0
    )
    s.corporate = clamp(s.corporate * 0.8 + corp_target * 0.2, 5.0, 95.0)

    # Youth: care about jobs, housing, future
    tech_health = gs.sectors.get(SectorID.TECH, None)
    tech_h = tech_health.health if tech_health else 60.0
    youth_target = (
        42.0
        - m.unemployment * 2.5
        - prop_unafford * 2.0
        + (tech_h - 60.0) / 60.0 * 10.0
        - m.brain_drain_rate / 100.0 * 8.0
        + (m.avg_wage - 3200) / 500.0 * 1.5
    )
    s.youth = clamp(s.youth * 0.8 + youth_target * 0.2, 5.0, 95.0)

    # Rural: care about agriculture, subsidies, Bumi policy
    agri_health = gs.sectors.get(SectorID.AGRICULTURE, None)
    agri_h = agri_health.health if agri_health else 50.0
    rural_target = (
        48.0
        + (agri_h - 50.0) / 50.0 * 10.0
        + p.fuel_subsidy_level * 3.0
        + p.bumi_policy_intensity * 2.0
        - col * 1.0
    )
    s.rural = clamp(s.rural * 0.8 + rural_target * 0.2, 5.0, 95.0)

    # Investors: care about stability, rule of law, returns
    inv_target = (
        55.0
        + m.corruption_index / 100.0 * 12.0
        + m.gdp_growth * 0.5
        - m.gov_debt_gdp / 100.0 * 8.0
        + (m.fdi_inflow - 55.0) / 55.0 * 5.0
        - m.inflation * 0.5
        - (4.5 - m.exchange_rate) * 3.0
    )
    s.investor = clamp(s.investor * 0.8 + inv_target * 0.2, 5.0, 95.0)
