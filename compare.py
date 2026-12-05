"""Put every evaluation run side by side: results/comparison.md.

Usage:
    python compare.py

Reads results/synthetic/<model>__<variant>/report.csv (from run_pipeline.py) and
results/real/<model>__<variant>/summary.json (from run_real.py). A run that exists for only
one of the two datasets shows "-" for the other.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"


def _pct(x: float | None) -> str:
    return "-" if x is None else f"{x * 100:.1f}%"


def _is_mock(run_name: str) -> bool:
    """The mock adapter always answers 50; it checks the pipeline, it is not a model."""
    return run_name.startswith("mock__")


def load_synthetic(results: Path) -> dict[str, dict]:
    """run name -> {"overall": acc, condition: acc, ...} (accuracy as a fraction)."""
    runs: dict[str, dict] = {}
    for report in sorted((results / "synthetic").glob("*/report.csv")):
        if _is_mock(report.parent.name):
            continue
        with report.open(newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        runs[report.parent.name] = {
            ("overall" if r["scope"] == "overall" else r["condition"]):
                (float(r["accuracy_pct"]) / 100 if r["accuracy_pct"] else None)
            for r in rows
        }
    return runs


def load_real(results: Path) -> dict[str, dict]:
    runs: dict[str, dict] = {}
    for summary in sorted((results / "real").glob("*/summary.json")):
        if _is_mock(summary.parent.name):
            continue
        runs[summary.parent.name] = json.loads(summary.read_text(encoding="utf-8"))
    return runs


def build(results: Path = RESULTS) -> str:
    syn, real = load_synthetic(results), load_real(results)
    names = sorted(set(syn) | set(real))
    if not names:
        return "# Comparison\n\nNo runs found yet. Run run_pipeline.py and/or run_real.py first.\n"

    conditions: list[str] = []
    for run in syn.values():
        for k in run:
            if k != "overall" and k not in conditions:
                conditions.append(k)

    def run_label(name: str) -> str:
        model, _, variant = name.rpartition("__")
        return f"`{model}` / `{variant}`"

    lines = [
        "# Comparison of evaluation runs",
        "",
        "Each row is one model with one prompt variant. Synthetic accuracy is within ±2 units on a",
        "0–100 dial; real-photo accuracy is within ±2% (and ±5%) of each gauge's full scale.",
        "",
        "## Headline",
        "",
        "| Run | Synthetic (all) | Synthetic: counterweight | Real ±2% | Real ±5% | Real: counterweight needles ±5% |",
        "|---|---|---|---|---|---|",
    ]
    for name in names:
        s, r = syn.get(name, {}), real.get(name, {})
        cw = r.get("tag: counterweight_needle", {})
        lines.append(
            f"| {run_label(name)} | {_pct(s.get('overall'))} | {_pct(s.get('counterweight'))} | "
            f"{_pct(r.get('all', {}).get('accuracy'))} | {_pct(r.get('all', {}).get('within_5pct'))} | "
            f"{_pct(cw.get('within_5pct'))} |"
        )

    if syn:
        lines += ["", "## Synthetic accuracy by condition", "",
                  "| Run | " + " | ".join(conditions) + " |",
                  "|---|" + "---|" * len(conditions)]
        for name in names:
            if name in syn:
                lines.append(f"| {run_label(name)} | " +
                             " | ".join(_pct(syn[name].get(c)) for c in conditions) + " |")

    if real:
        groups: list[str] = []
        for run in real.values():
            for k in run:
                if k != "all" and k not in groups:
                    groups.append(k)
        lines += ["", "## Real photos by group (within ±5% of scale)", "",
                  "| Run | " + " | ".join(groups) + " |",
                  "|---|" + "---|" * len(groups)]
        for name in names:
            if name in real:
                lines.append(f"| {run_label(name)} | " +
                             " | ".join(_pct(real[name].get(g, {}).get("within_5pct")) for g in groups) + " |")
    return "\n".join(lines) + "\n"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    out = RESULTS / "comparison.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(build(), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
