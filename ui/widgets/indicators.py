"""Stat indicator helpers."""

from __future__ import annotations


SPARK_CHARS = "▁▂▃▄▅▆▇█"


def sparkline(values: list[float], width: int = 12) -> str:
    if not values:
        return ""
    recent = values[-width:]
    lo, hi = min(recent), max(recent)
    rng = hi - lo if hi != lo else 1.0
    return "".join(SPARK_CHARS[min(len(SPARK_CHARS)-1, int((v - lo) / rng * (len(SPARK_CHARS)-1)))] for v in recent)


def color_for_value(val: float, good_low: bool = True, thresholds: tuple = (3, 6)) -> str:
    lo, hi = thresholds
    if good_low:
        if val <= lo:
            return "green"
        elif val <= hi:
            return "yellow"
        return "red"
    else:
        if val >= hi:
            return "green"
        elif val >= lo:
            return "yellow"
        return "red"
