"""12-sector models with cross-linkages and global factor sensitivity."""

from __future__ import annotations

import random
from game.state import GameState, SectorID, SectorState
from game.economy import clamp


CROSS_LINKS: dict[str, list[tuple[str, float]]] = {
    SectorID.CONSTRUCTION: [(SectorID.PROPERTY, 0.15), (SectorID.LOGISTICS, 0.05)],
    SectorID.PROPERTY: [(SectorID.CONSTRUCTION, 0.10), (SectorID.ISLAMIC_FINANCE, 0.05)],
    SectorID.LOGISTICS: [(SectorID.ECOMMERCE, 0.10), (SectorID.MANUFACTURING, 0.05)],
    SectorID.TECH: [(SectorID.ECOMMERCE, 0.15), (SectorID.SEMICONDUCTORS, 0.05)],
    SectorID.ECOMMERCE: [(SectorID.LOGISTICS, 0.08)],
    SectorID.SEMICONDUCTORS: [(SectorID.MANUFACTURING, 0.10), (SectorID.TECH, 0.08)],
    SectorID.OIL_GAS: [(SectorID.MANUFACTURING, 0.05)],
    SectorID.PALM_OIL: [(SectorID.AGRICULTURE, 0.10)],
    SectorID.ISLAMIC_FINANCE: [(SectorID.PROPERTY, 0.05)],
    SectorID.TOURISM: [(SectorID.ECOMMERCE, 0.03), (SectorID.LOGISTICS, 0.03)],
    SectorID.AGRICULTURE: [(SectorID.PALM_OIL, 0.05)],
    SectorID.MANUFACTURING: [(SectorID.LOGISTICS, 0.08), (SectorID.CONSTRUCTION, 0.03)],
}


def _tick_oil_gas(gs: GameState, sec: SectorState) -> float:
    m = gs.macro
    brent_effect = (m.brent_price - 80.0) / 80.0 * 15.0
    global_eff = (m.global_demand - 50.0) / 50.0 * 5.0
    return brent_effect + global_eff


def _tick_palm_oil(gs: GameState, sec: SectorState) -> float:
    m = gs.macro
    cpo_effect = (m.cpo_price - 4000.0) / 4000.0 * 20.0
    labor = -max(0, gs.policy.foreign_worker_policy - 1) * 3.0
    climate = -2.0 if gs.month in (11, 12, 1) else 0.0
    return cpo_effect + labor + climate


def _tick_semiconductors(gs: GameState, sec: SectorState) -> float:
    m = gs.macro
    chip_demand = (m.global_chip_demand - 60.0) / 60.0 * 20.0
    fdi_eff = (m.fdi_inflow - 55.0) / 55.0 * 5.0
    talent = -(m.brain_drain_rate - 40.0) / 40.0 * 5.0
    return chip_demand + fdi_eff + talent


def _tick_tourism(gs: GameState, sec: SectorState) -> float:
    m = gs.macro
    fx_effect = (m.exchange_rate - 4.0) * 3.0
    global_eff = (m.global_demand - 50.0) / 50.0 * 8.0
    seasonal = 3.0 if gs.month in (6, 7, 11, 12) else 0.0
    return fx_effect + global_eff + seasonal


def _tick_construction(gs: GameState, sec: SectorState) -> float:
    infra = (gs.policy.infra_spending - 18.0) * 0.5
    prop_demand = (gs.sectors.get(SectorID.PROPERTY, SectorState()).health - 55.0) / 55.0 * 5.0
    labor = -max(0, gs.policy.foreign_worker_policy - 1) * 4.0
    return infra + prop_demand + labor


def _tick_property(gs: GameState, sec: SectorState) -> float:
    m = gs.macro
    rate_eff = -(m.opr - 3.0) * 4.0
    demand = m.gdp_growth * 0.2
    affordability = -(m.property_index - 100.0) / 100.0 * 5.0
    return rate_eff + demand + affordability


def _tick_islamic_finance(gs: GameState, sec: SectorState) -> float:
    m = gs.macro
    rate_eff = (m.opr - 3.0) * 2.0
    global_eff = (m.global_demand - 50.0) / 50.0 * 3.0
    corruption_eff = (m.corruption_index - 50.0) / 50.0 * 3.0
    return rate_eff + global_eff + corruption_eff


def _tick_logistics(gs: GameState, sec: SectorState) -> float:
    m = gs.macro
    trade_eff = m.trade_balance / 20.0 * 2.0
    infra = (gs.policy.infra_spending - 18.0) * 0.3
    global_eff = (m.global_demand - 50.0) / 50.0 * 5.0
    return trade_eff + infra + global_eff


def _tick_ecommerce(gs: GameState, sec: SectorState) -> float:
    m = gs.macro
    consumer = m.gdp_growth * 0.3
    logistics_health = (gs.sectors.get(SectorID.LOGISTICS, SectorState()).health - 60.0) / 60.0 * 5.0
    tech_eff = (gs.sectors.get(SectorID.TECH, SectorState()).health - 60.0) / 60.0 * 3.0
    return consumer + logistics_health + tech_eff + 1.0


def _tick_agriculture(gs: GameState, sec: SectorState) -> float:
    labor = -max(0, gs.policy.foreign_worker_policy - 1) * 3.0
    subsidy_eff = gs.policy.fuel_subsidy_level * 1.0
    climate = -4.0 if gs.month in (11, 12, 1) and random.random() < 0.3 else 0.0
    return labor + subsidy_eff + climate


def _tick_manufacturing(gs: GameState, sec: SectorState) -> float:
    m = gs.macro
    fx_competitiveness = (m.exchange_rate - 4.0) * 2.0
    fdi_eff = (m.fdi_inflow - 55.0) / 55.0 * 5.0
    labor_cost = -(m.avg_wage - 3200.0) / 3200.0 * 3.0
    global_eff = (m.global_demand - 50.0) / 50.0 * 8.0
    return fx_competitiveness + fdi_eff + labor_cost + global_eff


def _tick_tech(gs: GameState, sec: SectorState) -> float:
    m = gs.macro
    fdi_eff = (m.fdi_inflow - 55.0) / 55.0 * 8.0
    talent = -(m.brain_drain_rate - 40.0) / 40.0 * 8.0
    edu = (gs.policy.education_spending - 16.0) * 0.5
    chip_demand = (m.global_chip_demand - 60.0) / 60.0 * 5.0
    return fdi_eff + talent + edu + chip_demand + 2.0


SECTOR_TICKERS = {
    SectorID.OIL_GAS: _tick_oil_gas,
    SectorID.PALM_OIL: _tick_palm_oil,
    SectorID.SEMICONDUCTORS: _tick_semiconductors,
    SectorID.TOURISM: _tick_tourism,
    SectorID.CONSTRUCTION: _tick_construction,
    SectorID.PROPERTY: _tick_property,
    SectorID.ISLAMIC_FINANCE: _tick_islamic_finance,
    SectorID.LOGISTICS: _tick_logistics,
    SectorID.ECOMMERCE: _tick_ecommerce,
    SectorID.AGRICULTURE: _tick_agriculture,
    SectorID.MANUFACTURING: _tick_manufacturing,
    SectorID.TECH: _tick_tech,
}


def tick_sectors(gs: GameState) -> None:
    deltas: dict[str, float] = {}
    for sid, sec in gs.sectors.items():
        ticker = SECTOR_TICKERS.get(sid)
        if ticker:
            delta = ticker(gs, sec) + random.gauss(0, 1.0)
            deltas[sid] = delta

    for sid, sec in gs.sectors.items():
        base_delta = deltas.get(sid, 0.0)
        cross_boost = 0.0
        for linked_sid, weight in CROSS_LINKS.get(sid, []):
            linked = gs.sectors.get(linked_sid)
            if linked:
                cross_boost += (linked.health - 55.0) / 55.0 * weight * 10.0
        total_delta = base_delta + cross_boost

        mean_revert = (60.0 - sec.health) * 0.03
        sec.health = clamp(sec.health + total_delta * 0.1 + mean_revert, 10.0, 95.0)
        sec.growth = sec.growth * 0.7 + total_delta * 0.3
        sec.growth = clamp(sec.growth, -30.0, 40.0)
        sec.revenue *= (1.0 + sec.growth / 1200.0)
        sec.revenue = clamp(sec.revenue, 5.0, 500.0)
