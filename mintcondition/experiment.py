"""Scoring helpers for the human grading experiments."""

from __future__ import annotations


def rating_change_direction(initial: float, updated: float, machine: float) -> str:
    """Classify a re-grade relative to the machine score.

    Returns one of: unchanged, toward, away, neither.
    """
    if initial == updated:
        return "unchanged"
    old_diff = abs(initial - machine)
    new_diff = abs(updated - machine)
    if new_diff < old_diff:
        return "toward"
    if new_diff > old_diff:
        return "away"
    return "neither"
