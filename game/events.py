"""Event system: rolling, applying effects, managing cooldowns."""

from __future__ import annotations

import random
from game.state import GameState, DelayedEffect, NewsItem
from game.data.events_data import ALL_EVENTS, GameEvent
from game.economy import clamp


def _check_condition(event: GameEvent, gs: GameState) -> bool:
    if not event.condition:
        return True
    cond = event.condition
    if "month in" in cond:
        months_str = cond.split("(")[1].rstrip(")")
        months = [int(x.strip()) for x in months_str.split(",")]
        return gs.month in months
    if "global_chip_demand" in cond:
        threshold = float(cond.split(">")[1].strip())
        return gs.macro.global_chip_demand > threshold
    if "corruption_index" in cond:
        threshold = float(cond.split("<")[1].strip())
        return gs.macro.corruption_index < threshold
    if "gov_debt_gdp" in cond:
        threshold = float(cond.split(">")[1].strip())
        return gs.macro.gov_debt_gdp > threshold
    if "brain_drain_rate" in cond:
        threshold = float(cond.split(">")[1].strip())
        return gs.macro.brain_drain_rate > threshold
    return True


def roll_events(gs: GameState) -> list[GameEvent]:
    """Roll for random events this month. Returns triggered events."""
    triggered = []
    for event in ALL_EVENTS:
        if event.id in gs.event_cooldowns and gs.event_cooldowns[event.id] > 0:
            continue
        if not _check_condition(event, gs):
            continue
        if random.random() < event.probability:
            triggered.append(event)
            gs.event_cooldowns[event.id] = event.cooldown

    for eid in list(gs.event_cooldowns):
        if gs.event_cooldowns[eid] > 0:
            gs.event_cooldowns[eid] -= 1

    return triggered


def apply_event_effects(gs: GameState, event: GameEvent, choice_idx: int | None = None) -> None:
    """Apply an event's effects to the game state."""
    effects = dict(event.effects)
    if choice_idx is not None and event.choices and 0 <= choice_idx < len(event.choices):
        for k, v in event.choices[choice_idx].effects.items():
            effects[k] = effects.get(k, 0) + v

    if event.duration > 1:
        per_month = {k: v / event.duration for k, v in effects.items()}
        gs.delayed_effects.append(DelayedEffect(
            description=event.name,
            remaining_months=event.duration,
            effects=per_month,
        ))
        _apply_effect_dict(gs, per_month)
    else:
        _apply_effect_dict(gs, effects)

    gs.active_events.append({
        "id": event.id, "name": event.name, "remaining": event.duration,
    })
    gs.news.append(NewsItem(
        month=gs.month, year=gs.year,
        headline=event.name, category=event.category,
    ))


def _apply_effect_dict(gs: GameState, effects: dict) -> None:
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
            elif hasattr(s, group):
                old = getattr(s, group)
                setattr(s, group, clamp(old + val, 5.0, 95.0))
        elif hasattr(m, key):
            old = getattr(m, key)
            setattr(m, key, old + val)


def process_delayed_effects(gs: GameState) -> None:
    remaining = []
    for de in gs.delayed_effects:
        if de.remaining_months > 0:
            _apply_effect_dict(gs, de.effects)
            de.remaining_months -= 1
            if de.remaining_months > 0:
                remaining.append(de)
    gs.delayed_effects = remaining

    still_active = []
    for ae in gs.active_events:
        ae["remaining"] -= 1
        if ae["remaining"] > 0:
            still_active.append(ae)
    gs.active_events = still_active
