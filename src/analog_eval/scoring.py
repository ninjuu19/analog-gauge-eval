"""Compare predictions with true values under a tolerance."""

from __future__ import annotations

from typing import Any

Prediction = dict[str, Any]


def is_correct(predicted: float | None, true_value: float, tolerance: float) -> bool:
    if predicted is None:
        return False
    return abs(predicted - true_value) <= tolerance + 1e-9


def annotate(preds: list[Prediction], tolerance: float) -> None:
    """Add `correct` and `abs_error` fields to each prediction, in place."""
    for p in preds:
        p["correct"] = is_correct(p["predicted"], p["true_value"], tolerance)
        p["abs_error"] = (
            None if p["predicted"] is None else abs(p["predicted"] - p["true_value"])
        )


def _ratio(num: int, den: int) -> float | None:
    return num / den if den else None


def _group_stats(preds: list[Prediction]) -> dict[str, Any]:
    n = len(preds)
    correct = sum(1 for p in preds if p["correct"])
    errors = [p["abs_error"] for p in preds if p["abs_error"] is not None]
    return {
        "n": n,
        "correct": correct,
        "accuracy": _ratio(correct, n),
        "unparsed": sum(1 for p in preds if p["predicted"] is None),
        "mae": sum(errors) / len(errors) if errors else None,
    }


def summarize(preds: list[Prediction], tolerance: float) -> dict[str, Any]:
    conditions: list[str] = []
    for p in preds:
        if p["condition"] not in conditions:
            conditions.append(p["condition"])
    return {
        "tolerance": tolerance,
        "overall": _group_stats(preds),
        "per_condition": {
            cond: _group_stats([p for p in preds if p["condition"] == cond])
            for cond in conditions
        },
    }


def worst_failures(preds: list[Prediction], k: int) -> list[Prediction]:
    """Incorrect predictions, worst first: unparsed replies, then the largest errors."""
    failures = [p for p in preds if not p["correct"]]

    def severity(p: Prediction) -> tuple[int, float]:
        if p["abs_error"] is None:
            return (0, 0.0)
        return (1, -p["abs_error"])

    failures.sort(key=severity)
    return failures[:k]
