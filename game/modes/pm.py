"""PM mode: policy selection, budget allocation, and scoring."""

from __future__ import annotations

from game.state import GameState
from game.policies import pick_random_policies, apply_policy, get_available_policies
from game.data.policies_data import PolicyDecision


def get_pm_turn_policies(gs: GameState) -> list[PolicyDecision]:
    """Get 3 random policies for the PM to choose from this turn."""
    return pick_random_policies(gs, count=3)


def enact_policy(gs: GameState, policy_id: str, option_idx: int) -> None:
    apply_policy(gs, policy_id, option_idx)


def adjust_budget(gs: GameState, infra: float, education: float,
                  healthcare: float, subsidy: float) -> None:
    """Set budget allocation (must roughly sum to ~66% with defense_other auto-adjusting)."""
    total = infra + education + healthcare + subsidy
    remainder = max(10.0, 100.0 - total)
    gs.policy.infra_spending = infra
    gs.policy.education_spending = education
    gs.policy.healthcare_spending = healthcare
    gs.policy.subsidy_spending = subsidy
    gs.policy.defense_other = remainder


def get_pm_score(gs: GameState) -> dict:
    pm = gs.pm
    h = gs.history
    months = pm.months_served or 1
    gdp_avg = sum(pm.gdp_growth_history) / len(pm.gdp_growth_history) if pm.gdp_growth_history else 0

    return {
        "months_served": pm.months_served,
        "months_remaining": max(0, pm.term_months - pm.months_served),
        "avg_gdp_growth": round(gdp_avg, 1),
        "current_unemployment": round(gs.macro.unemployment, 1),
        "current_debt_gdp": round(gs.macro.gov_debt_gdp, 1),
        "current_approval": round(gs.sentiment.overall, 0),
        "poverty_rate": round(gs.macro.poverty_rate, 1),
        "corruption_index": round(gs.macro.corruption_index, 0),
        "policies_enacted": len(pm.policies_enacted),
    }
