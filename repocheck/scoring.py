"""Score aggregation for repocheck check results."""

from __future__ import annotations

from typing import Iterable

from .checks import CheckResult

GRADE_THRESHOLDS = ((90, "A"), (80, "B"), (70, "C"), (60, "D"))


def total_weight(results: Iterable[CheckResult]) -> int:
    return sum(result.weight for result in results)


def earned_weight(results: Iterable[CheckResult]) -> int:
    return sum(result.weight for result in results if result.passed)


def percentage(earned: int, total: int) -> int:
    if total <= 0:
        return 0
    return round(100 * earned / total)


def grade_for(percent: int) -> str:
    for threshold, letter in GRADE_THRESHOLDS:
        if percent >= threshold:
            return letter
    return "F"


def summarize(results: Iterable[CheckResult]) -> dict:
    """Turn check results into a JSON-serialisable report."""
    items = list(results)
    total = total_weight(items)
    earned = earned_weight(items)
    percent = percentage(earned, total)
    return {
        "score": earned,
        "max_score": total,
        "percentage": percent,
        "grade": grade_for(percent),
        "passed": sum(1 for item in items if item.passed),
        "failed": sum(1 for item in items if not item.passed),
        "checks": [
            {
                "id": item.id,
                "title": item.title,
                "weight": item.weight,
                "passed": item.passed,
                "detail": item.detail,
            }
            for item in items
        ],
    }
