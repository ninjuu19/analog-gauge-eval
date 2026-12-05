"""Write the results table and worst-failure list as Markdown and CSV."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

PREDICTION_FIELDS = [
    "image", "base_id", "condition", "true_value", "predicted",
    "abs_error", "correct", "raw_text", "error", "attempts",
]


def _pct(value: float | None) -> str:
    return "n/a" if value is None else f"{value * 100:.1f}%"


def _num(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.2f}"


def _fmt(value: Any) -> str:
    return "" if value is None else (f"{value:g}" if isinstance(value, float) else str(value))


def _write_predictions(preds: list[dict[str, Any]], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=PREDICTION_FIELDS, extrasaction="ignore")
        writer.writeheader()
        for p in preds:
            writer.writerow({k: _fmt(p.get(k)) for k in PREDICTION_FIELDS})


def _write_summary_csv(summary: dict[str, Any], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["scope", "condition", "n", "correct", "accuracy_pct", "unparsed", "mae"])
        rows = [("overall", "all", summary["overall"])]
        rows += [("condition", c, s) for c, s in summary["per_condition"].items()]
        for scope, name, s in rows:
            writer.writerow([
                scope, name, s["n"], s["correct"],
                "" if s["accuracy"] is None else f"{s['accuracy'] * 100:.1f}",
                s["unparsed"], "" if s["mae"] is None else f"{s['mae']:.3f}",
            ])


def _markdown(summary: dict[str, Any], failures: list[dict[str, Any]], meta: dict[str, Any]) -> str:
    overall = summary["overall"]
    lines = [
        "# Analog meter reading: evaluation report",
        "",
        f"- Model: `{meta['model']}` (adapter: `{meta['adapter']}`)",
        f"- Prompt variant: `{meta.get('prompt_variant', 'baseline')}`",
        f"- Tolerance: ±{summary['tolerance']:g} units",
        f"- Dataset: {meta['dataset_images']} images, seed {meta['seed']}",
        f"- Run at: {meta['run_at']}",
        "",
        "## Overall",
        "",
        f"- Accuracy: **{_pct(overall['accuracy'])}** ({overall['correct']} / {overall['n']})",
        f"- Mean absolute error: {_num(overall['mae'])}",
        f"- Unparsed or failed replies: {overall['unparsed']}",
        "",
        "## Accuracy by condition",
        "",
        "| Condition | Correct | Accuracy | MAE | Unparsed |",
        "|---|---|---|---|---|",
    ]
    for cond, s in summary["per_condition"].items():
        lines.append(
            f"| {cond} | {s['correct']} / {s['n']} | {_pct(s['accuracy'])} | "
            f"{_num(s['mae'])} | {s['unparsed']} |"
        )

    lines += ["", "## Worst failures", ""]
    if not failures:
        lines.append("No failures.")
    else:
        lines += [
            "| Image | Condition | True | Predicted | Abs error | Raw reply |",
            "|---|---|---|---|---|---|",
        ]
        for p in failures:
            raw = (p["raw_text"] or p["error"] or "").replace("|", "\\|").replace("\n", " ")
            lines.append(
                f"| {p['image']} | {p['condition']} | {_fmt(p['true_value'])} | "
                f"{_fmt(p['predicted']) or 'none'} | {_num(p['abs_error'])} | {raw[:80]} |"
            )
    lines.append("")
    return "\n".join(lines)


def write_report(
    summary: dict[str, Any],
    failures: list[dict[str, Any]],
    preds: list[dict[str, Any]],
    results_dir: Path,
    meta: dict[str, Any],
) -> None:
    results_dir.mkdir(parents=True, exist_ok=True)
    _write_predictions(preds, results_dir / "predictions.csv")
    _write_summary_csv(summary, results_dir / "report.csv")
    (results_dir / "report.md").write_text(_markdown(summary, failures, meta), encoding="utf-8")
