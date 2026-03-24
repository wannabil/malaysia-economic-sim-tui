"""Citizen mode: career, budgeting, savings, investment, upskilling."""

from __future__ import annotations

import random
from game.state import GameState, SectorID
from game.economy import clamp
from game.data.initial_state import CAREER_OPTIONS


def setup_citizen(gs: GameState, career: str, region: str) -> None:
    info = CAREER_OPTIONS.get(career, {"sector": SectorID.MANUFACTURING, "income": 3200, "bracket": "M40"})
    c = gs.citizen
    c.career = career
    c.sector = info["sector"]
    c.region = region
    c.bracket = info["bracket"]
    c.income = info["income"]
    c.savings = 5000 if info["bracket"] == "B40" else 15000
    c.epf_balance = c.income * 12 if info["bracket"] == "B40" else c.income * 18
    c.monthly_expenses = c.income * 0.75
    _recalc_expenses(gs)


def _recalc_expenses(gs: GameState) -> None:
    c = gs.citizen
    m = gs.macro
    cost_mult = m.cpi_index / 100.0
    region_mult = {"Klang Valley": 1.2, "Penang": 1.1, "Johor": 1.0, "Sabah": 0.85, "Sarawak": 0.85}.get(c.region, 1.0)

    c.rent = 500 * region_mult * cost_mult if c.bracket == "B40" else 900 * region_mult * cost_mult
    c.food = 450 * cost_mult if c.bracket == "B40" else 650 * cost_mult
    c.transport = (m.fuel_price / 2.05) * 250 * region_mult
    c.utilities = 180 * cost_mult
    c.discretionary = c.income * 0.10
    c.monthly_expenses = c.rent + c.food + c.transport + c.utilities + c.discretionary


def work_overtime(gs: GameState) -> None:
    c = gs.citizen
    overtime_pay = c.income * 0.15
    c.income += overtime_pay
    c.skill_level = clamp(c.skill_level - 1, 0, 100)


def upskill(gs: GameState) -> None:
    c = gs.citizen
    cost = 500
    if c.savings >= cost:
        c.savings -= cost
        c.skill_level = clamp(c.skill_level + 3, 0, 100)


def start_side_hustle(gs: GameState) -> None:
    c = gs.citizen
    cost = 1000
    if c.savings >= cost:
        c.savings -= cost
        c.side_hustle_income = 300 + random.gauss(0, 100)
        c.side_hustle_income = max(0, c.side_hustle_income)


def invest_savings(gs: GameState, amount: float, vehicle: str = "asb") -> bool:
    c = gs.citizen
    if c.savings < amount:
        return False
    c.savings -= amount
    c.investments += amount
    return True


def withdraw_epf(gs: GameState, amount: float) -> bool:
    c = gs.citizen
    if c.epf_balance < amount:
        return False
    c.epf_balance -= amount
    c.savings += amount
    return True


def tick_citizen(gs: GameState) -> None:
    """Monthly update for citizen finances."""
    c = gs.citizen
    m = gs.macro

    _recalc_expenses(gs)

    sec = gs.sectors.get(c.sector)
    sector_health = sec.health if sec else 60.0

    if random.random() < (m.unemployment / 100.0) * 0.5 and sector_health < 40:
        c.income *= 0.7
        gs.news.append(type("N", (), {"month": gs.month, "year": gs.year,
                                       "headline": "You got retrenched! Income reduced.",
                                       "category": "personal"})())

    wage_growth = (m.gdp_growth / 12.0 * 0.3 + (sector_health - 55) / 55 * 0.2) / 100.0
    skill_bonus = c.skill_level / 100.0 * 0.003
    c.income = clamp(c.income * (1 + wage_growth + skill_bonus), m.min_wage * 0.8, 30000)

    epf_contribution = c.income * 0.11
    employer_epf = c.income * 0.12
    c.epf_balance += epf_contribution + employer_epf
    c.epf_balance *= (1 + m.epf_rate / 100.0 / 12.0)

    net = c.income - c.monthly_expenses - epf_contribution
    c.savings += net

    if c.investments > 0:
        monthly_return = 0.005 + random.gauss(0, 0.002)
        c.investments *= (1 + monthly_return)

    if c.side_hustle_income > 0:
        c.savings += c.side_hustle_income
        c.side_hustle_income *= (1 + random.gauss(0, 0.05))
        c.side_hustle_income = max(0, c.side_hustle_income)

    if c.income >= 10960:
        c.bracket = "T20"
    elif c.income >= 4850:
        c.bracket = "M40"
    else:
        c.bracket = "B40"


def get_citizen_summary(gs: GameState) -> dict:
    c = gs.citizen
    passive = c.investments * 0.005 + c.epf_balance * 0.004
    return {
        "career": c.career,
        "bracket": c.bracket,
        "income": round(c.income, 0),
        "expenses": round(c.monthly_expenses, 0),
        "net_monthly": round(c.income - c.monthly_expenses, 0),
        "savings": round(c.savings, 0),
        "epf": round(c.epf_balance, 0),
        "investments": round(c.investments, 0),
        "passive_income": round(passive, 0),
        "skill_level": round(c.skill_level, 0),
        "side_hustle": round(c.side_hustle_income, 0),
    }
