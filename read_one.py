"""Ask a vision model to read one gauge image, live, and score the answer.

Uses the same adapter, prompt, parser and scoring code as the full pipeline. If the image
is in data/labels/labels.csv (synthetic) or data/real/labels.csv (real photos), the true
value is looked up and the answer is scored exactly as run_pipeline.py / run_real.py do:
synthetic dials in units (scoring.is_correct), real photos as % of the gauge's span
(run_real.score).

Usage:
    python read_one.py data/real/images/real_1d4247c088.jpg --adapter ollama
    python read_one.py data/images/dial_0003_counterweight.png --adapter ollama
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import run_real  # noqa: E402
from analog_eval.evaluate import load_labels, parse_reading  # noqa: E402
from analog_eval.models import build_model  # noqa: E402
from analog_eval.scoring import is_correct  # noqa: E402

REAL_LABELS = ROOT / "data" / "real" / "labels.csv"
SYN_LABELS = ROOT / "data" / "labels" / "labels.csv"


def find_label(name: str, real_labels: Path = REAL_LABELS, syn_labels: Path = SYN_LABELS,
               real_variant: str = "baseline") -> dict[str, Any] | None:
    """The labelled row for a known image, tagged real=True/False, or None.

    Real rows come from run_real.load_real_labels, so only usable photos are found and the
    row carries the same per-photo prompt the real-photo run sends.
    """
    if real_labels.exists():
        for r in run_real.load_real_labels(real_labels, run_real.PROMPTS[real_variant]):
            if r["image"] == name:
                return {**r, "real": True}
    if syn_labels.exists():
        for r in load_labels(syn_labels):
            if r["image"] == name:
                return {**r, "real": False}
    return None


def score_reading(pred: float | None, label: dict[str, Any], tolerance: float,
                  tol_pct: float = 2.0) -> dict[str, Any]:
    """Score one reading with the pipeline's own functions.

    Returns {"correct": bool, "error": float | None, "unit": "%" or "units"}.
    """
    if label["real"]:
        p = {"image": label["image"], "predicted": pred, "true_value": label["true_value"]}
        run_real.score([p], [label], tol_pct)
        return {"correct": p["correct"], "error": p["error_pct"], "unit": "%"}
    err = None if pred is None else abs(pred - label["true_value"])
    return {"correct": is_correct(pred, label["true_value"], tolerance), "error": err, "unit": "units"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image", type=Path)
    ap.add_argument("--adapter", default="ollama", choices=["mock", "anthropic", "ollama", "gemini"])
    ap.add_argument("--model", help="override the adapter's model id")
    ap.add_argument("--prompt-variant", default="baseline", choices=sorted(run_real.PROMPTS))
    ap.add_argument("--tolerance-pct", type=float, default=2.0, help="real photos: tolerance as %% of span")
    ap.add_argument("--config", type=Path, default=ROOT / "config.json")
    ap.add_argument("--real-labels", type=Path, default=REAL_LABELS, help=argparse.SUPPRESS)
    ap.add_argument("--syn-labels", type=Path, default=SYN_LABELS, help=argparse.SUPPRESS)
    args = ap.parse_args(argv)

    cfg = json.loads(args.config.read_text(encoding="utf-8"))["evaluation"]
    cfg["adapter"] = args.adapter
    if args.model:
        cfg[args.adapter] = {**cfg.get(args.adapter, {}), "model": args.model}
    tolerance = float(cfg["tolerance"])
    label = find_label(args.image.name, args.real_labels, args.syn_labels, args.prompt_variant)
    # Real photos get the real-photo prompt (names the unit); everything else the synthetic one.
    prompt = label["prompt"] if label and label["real"] else cfg["prompts"][args.prompt_variant]
    model = build_model(cfg)

    print(f"Image:  {args.image.name}")
    print(f"Model:  {model.name}")
    print(f"Prompt: {prompt}")
    print("Asking the model...")
    start = time.perf_counter()
    reply = model.read_image(args.image, prompt)
    secs = time.perf_counter() - start
    pred = parse_reading(reply.text)
    print(f"\nModel says:  {(reply.text or '').strip()}   ({secs:.1f}s)")

    if label is None:
        print("No label for this image, so it is not scored.")
        return 0
    unit = f" {label['unit']}" if label.get("unit") else ""
    print(f"True value:  {label['true_value']:g}{unit}")
    s = score_reading(pred, label, tolerance, args.tolerance_pct)
    if pred is None:
        print("Result:      WRONG (no number in the reply)")
        return 0
    if label["real"]:
        print(f"Error:       {s['error']:.0f}% of the scale ({label['scale_min']:g} to "
              f"{label['scale_max']:g}{unit}); tolerance {args.tolerance_pct:g}%")
    else:
        print(f"Error:       {s['error']:g} units; tolerance {tolerance:g}")
    print(f"Result:      {'CORRECT' if s['correct'] else 'WRONG'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
