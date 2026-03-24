"""Policy effects engine: selecting and applying policy decisions."""

from __future__ import annotations

import random
from game.state import GameState, DelayedEffect, NewsItem
from game.data.policies_data import ALL_POLICIES, PolicyDecision, POLICY_MAP
from game.economy import clamp


def get_available_policies(gs: GameState) -> list[PolicyDecision]:
    """Return policies available this turn (not on cooldown)."""
    available = []
    enacted_ids = set(gs.pm.policies_enacted[-24:]) if gs.mode == "pm" else set()
    for pol in ALL_POLICIES:
        if pol.id in gs.event_cooldowns and gs.event_cooldowns[pol.id] > 0:
            continue
        if gs.turn < pol.available_from_turn:
            continue
        available.append(pol)
    return available


def pick_random_policies(gs: GameState, count: int = 3) -> list[PolicyDecision]:
    available = get_available_policies(gs)
    if len(available) <= count:
        return available
    return random.sample(available, count)


def apply_policy(gs: GameState, policy_id: str, option_idx: int) -> None:
    pol = POLICY_MAP.get(policy_id)
    if not pol or option_idx < 0 or option_idx >= len(pol.options):
        return
    option = pol.options[option_idx]
    effects = dict(option.effects)

    special_keys = {"tax_type", "fuel_subsidy_level", "bumi_policy_intensity", "foreign_worker_policy"}
    for sk in special_keys:
        if sk in effects:
            val = effects.pop(sk)
            if sk == "tax_type":
                gs.policy.tax_type = val
            elif sk == "fuel_subsidy_level":
                gs.policy.fuel_subsidy_level = clamp(
                    gs.policy.fuel_subsidy_level + val if isinstance(val, int) and abs(val) <= 3 else val,
                    0, 3,
                )
            elif sk == "bumi_policy_intensity":
                gs.policy.bumi_policy_intensity = clamp(val, 0, 3)
            elif sk == "foreign_worker_policy":
                gs.policy.foreign_worker_policy = clamp(val, 0, 2)

    if "tax_rate" in effects:
        tr = effects.pop("tax_rate")
        if tr > 0:
            gs.policy.tax_rate = tr

    budget_keys = {"infra_spending", "education_spending", "healthcare_spending", "subsidy_spending"}
    for bk in budget_keys:
        if bk in effects:
            delta = effects.pop(bk)
            old = getattr(gs.policy, bk)
            setattr(gs.policy, bk, clamp(old + delta, 5.0, 40.0))

    if option.delay_months > 0:
        per_month = {k: v / max(1, option.delay_months) for k, v in effects.items()}
        gs.delayed_effects.append(DelayedEffect(
            description=f"Policy: {pol.name} - {option.label}",
            remaining_months=option.delay_months,
            effects=per_month,
        ))
    else:
        _apply_effects(gs, effects)

    gs.event_cooldowns[policy_id] = pol.cooldown
    if gs.mode == "pm":
        gs.pm.policies_enacted.append(policy_id)

    gs.news.append(NewsItem(
        month=gs.month, year=gs.year,
        headline=f"Policy: {pol.name} - {option.label}",
        category="policy",
    ))


def _apply_effects(gs: GameState, effects: dict) -> None:
    m = gs.macro
    s = gs.sentiment
    for key, val in effects.items():
        if key.startswith("sector:"):
            parts = key.split(":")
            sector_name = parts[1]
            attr = parts[2] if len(parts) > 2 else "health"
            if sector_name in gs.sectors:
                old = getattr(gs.sectors[sector_name], attr, 0)
                setattr(gs.sectors[sector_name], attr, clamp(old + val, 5.0, 95.0))
        elif key.startswith("sentiment_"):
            group = key.replace("sentiment_", "")
            if group == "overall":
                for attr in ("b40", "m40", "t20", "sme", "corporate", "youth", "rural", "investor"):
                    old = getattr(s, attr)
                    setattr(s, attr, clamp(old + val / 2, 5.0, 95.0))
                continue
            if hasattr(s, group):
                old = getattr(s, group)
                setattr(s, group, clamp(old + val, 5.0, 95.0))
        elif hasattr(m, key):
            old = getattr(m, key)
            setattr(m, key, old + val)
