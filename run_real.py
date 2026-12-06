"""Evaluate a vision model on real gauge photos (data/real), scored as % of full scale.

Usage:
    python fetch_real_photos.py                   # once: download the photos
    python run_real.py --adapter ollama           # query the model, score, report
    python run_real.py --adapter ollama --fresh   # ignore cached replies
    python run_real.py --adapter ollama --prompt-variant pointer_hint

Each run writes to results/real/<model>__<variant>/.

Real gauges have different ranges (0-10 bar, 0-220 km/h ...), so an error is measured
as a percentage of the gauge's span (scale_max - scale_min). The default tolerance of 2%
matches the +/-2 units used on the synthetic 0-100 dials.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from analog_eval.evaluate import predict_all, safe_name  # noqa: E402
from analog_eval.models import SetupError, build_model  # noqa: E402

REAL_DIR = ROOT / "data" / "real"
OUT_DIR = ROOT / "results" / "real"
# Same variant names as evaluation.prompts in config.json, worded for real photos that
# can carry several scales. {unit} is filled from labels.csv.
PROMPTS = {
    "baseline": (
        "This photo shows an analog gauge. Read where the needle points on the {unit} scale "
        "and reply with only that number. No units, no words."
    ),
    "pointer_hint": (
        "This photo shows an analog gauge. The needle's pointer is its long, thin end; ignore any "
        "short, wide counterweight on the opposite side of the hub. Read where the pointer tip "
        "falls on the {unit} scale, using the small tick marks for precision, and reply with only "
        "that number. No units, no words."
    ),
}
PROMPT = PROMPTS["baseline"]
PRED_FIELDS = [
    "image", "gauge_type", "unit", "scale_min", "scale_max", "true_value", "predicted",
    "error_pct", "correct", "tags", "raw_text", "error",
]


def load_real_labels(path: Path, template: str = PROMPT) -> list[dict[str, Any]]:
    """Usable rows of labels.csv, with numbers parsed and the per-photo prompt set."""
    with path.open(newline="", encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["usable"] == "yes"]
    for r in rows:
        for k in ("true_value", "scale_min", "scale_max"):
            r[k] = float(r[k])
        if r["scale_max"] <= r["scale_min"]:
            raise ValueError(f"{r['image']}: scale_max must be above scale_min")
        r["condition"] = r["gauge_type"]
        # Name the unit when the dial prints one; several dials carry two scales (bar and psi).
        r["prompt"] = template.format(unit=r["unit"]) if r["unit"] else template.replace(" {unit}", "")
    return rows


def missing_photos(labels: list[dict[str, Any]], images_dir: Path) -> list[str]:
    """Labelled photos that have not been downloaded yet."""
    return [r["image"] for r in labels if not (images_dir / r["image"]).is_file()]


def score(preds: list[dict[str, Any]], labels: list[dict[str, Any]], tol_pct: float) -> None:
    """Add error_pct (of full scale) and correct to each prediction, in place."""
    by_name = {r["image"]: r for r in labels}
    for p in preds:
        r = by_name[p["image"]]
        span = r["scale_max"] - r["scale_min"]
        p.update({k: r[k] for k in ("gauge_type", "unit", "scale_min", "scale_max", "tags")})
        p["error_pct"] = None if p["predicted"] is None else abs(p["predicted"] - p["true_value"]) / span * 100
        p["correct"] = p["error_pct"] is not None and p["error_pct"] <= tol_pct + 1e-9


def group_stats(preds: list[dict[str, Any]]) -> dict[str, Any]:
    errs = sorted(p["error_pct"] for p in preds if p["error_pct"] is not None)
    n = len(preds)
    return {
        "n": n,
        "correct": sum(p["correct"] for p in preds),
        "accuracy": sum(p["correct"] for p in preds) / n if n else None,
        "within_5pct": sum(1 for e in errs if e <= 5) / n if n else None,
        "median_error_pct": errs[len(errs) // 2] if errs else None,
        "unparsed": sum(1 for p in preds if p["predicted"] is None),
    }


def _pct(x: float | None) -> str:
    return "n/a" if x is None else f"{x * 100:.1f}%"


def write_report(preds: list[dict[str, Any]], meta: dict[str, Any], tol_pct: float, out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "predictions.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=PRED_FIELDS, extrasaction="ignore")
        w.writeheader()
        for p in preds:
            w.writerow({k: ("" if p.get(k) is None else (f"{p[k]:.2f}" if k == "error_pct" else p[k])) for k in PRED_FIELDS})

    groups: dict[str, list] = {"all": preds}
    for p in preds:
        groups.setdefault(f"type: {p['gauge_type']}", []).append(p)
    for p in preds:
        for tag in filter(None, p["tags"].split(";")):
            groups.setdefault(f"tag: {tag}", []).append(p)

    lines = [
        "# Real gauge photos: evaluation report",
        "",
        f"- Model: `{meta['model']}`",
        f"- Prompt variant: `{meta['prompt_variant']}`",
        f"- Photos: {len(preds)} usable real photos from Wikimedia Commons (see `data/real/manifest.csv`)",
        f"- Tolerance: ±{tol_pct:g}% of full scale",
        f"- Run at: {meta['run_at']}",
        "",
        "| Group | n | Correct (±{0:g}%) | Within ±5% | Median error (% of scale) | Unparsed |".format(tol_pct),
        "|---|---|---|---|---|---|",
    ]
    for name, g in groups.items():
        s = group_stats(g)
        med = "n/a" if s["median_error_pct"] is None else f"{s['median_error_pct']:.1f}"
        lines.append(f"| {name} | {s['n']} | {_pct(s['accuracy'])} | {_pct(s['within_5pct'])} | {med} | {s['unparsed']} |")

    worst = sorted((p for p in preds if not p["correct"]),
                   key=lambda p: -1e9 if p["error_pct"] is None else -p["error_pct"])[:20]
    lines += ["", "## Worst failures", "", "| Image | Type | Scale | True | Predicted | Error (% of scale) | Tags |", "|---|---|---|---|---|---|---|"]
    for p in worst:
        err = "unparsed" if p["error_pct"] is None else f"{p['error_pct']:.1f}"
        pred = "none" if p["predicted"] is None else f"{p['predicted']:g}"
        lines.append(f"| {p['image']} | {p['gauge_type']} | {p['scale_min']:g}–{p['scale_max']:g} {p['unit']} | "
                     f"{p['true_value']:g} | {pred} | {err} | {p['tags']} |")
    (out_dir / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out_dir / "summary.json").write_text(json.dumps({k: group_stats(g) for k, g in groups.items()}, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path, default=ROOT / "config.json")
    parser.add_argument("--adapter", choices=["mock", "anthropic", "ollama", "gemini"])
    parser.add_argument("--model")
    parser.add_argument("--tolerance-pct", type=float, default=2.0)
    parser.add_argument("--fresh", action="store_true")
    parser.add_argument("--prompt-variant", default="baseline", choices=sorted(PROMPTS))
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    ev = dict(cfg["evaluation"])
    if args.adapter:
        ev["adapter"] = args.adapter
    if args.model:
        ev[ev["adapter"]] = {**ev.get(ev["adapter"], {}), "model": args.model}

    labels = load_real_labels(REAL_DIR / "labels.csv", PROMPTS[args.prompt_variant])
    missing = missing_photos(labels, REAL_DIR / "images")
    if missing:
        sys.exit(f"Stopped: {len(missing)} of {len(labels)} labelled photos are not in data/real/images "
                 f"(first: {missing[0]}). Run `python fetch_real_photos.py` first.")
    try:
        model = build_model(ev)
        out_dir = OUT_DIR / f"{safe_name(model.name)}__{args.prompt_variant}"
        preds = predict_all(
            model, labels, REAL_DIR / "images", out_dir / "raw.jsonl",
            PROMPTS[args.prompt_variant], max_retries=int(ev["max_retries"]), backoff_s=float(ev["retry_backoff_s"]), fresh=args.fresh,
        )
    except SetupError as exc:
        sys.exit(f"Stopped: {exc}")

    score(preds, labels, args.tolerance_pct)
    meta = {"model": model.name, "prompt_variant": args.prompt_variant,
            "run_at": datetime.now().astimezone().isoformat(timespec="seconds")}
    write_report(preds, meta, args.tolerance_pct, out_dir)
    s = group_stats(preds)
    print(f"Real photos: {_pct(s['accuracy'])} within ±{args.tolerance_pct:g}% of scale ({s['correct']}/{s['n']}), "
          f"{_pct(s['within_5pct'])} within ±5%")
    print(f"Report: {out_dir / 'report.md'}")


if __name__ == "__main__":
    main()
