"""Ask a vision model to read one gauge image, live, and score the answer.

Uses the same adapter, prompt and parser as the full pipeline. If the image is in
data/labels/labels.csv (synthetic) or data/real/labels.csv (real photos), the true value
is looked up and the answer is scored the same way the pipeline scores it.

Usage:
    python read_one.py data/real/images/real_1d4247c088.jpg --adapter ollama
    python read_one.py data/images/dial_0003_counterweight.png --adapter ollama
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from analog_eval.evaluate import parse_reading  # noqa: E402
from analog_eval.models import build_model  # noqa: E402


def find_label(name: str) -> dict | None:
    """Return true value and scale for a known image, or None."""
    real = ROOT / "data" / "real" / "labels.csv"
    if real.exists():
        with real.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["image"] == name and r["usable"] == "yes":
                    return {"true": float(r["true_value"]), "min": float(r["scale_min"]),
                            "max": float(r["scale_max"]), "unit": r["unit"], "real": True}
    syn = ROOT / "data" / "labels" / "labels.csv"
    if syn.exists():
        with syn.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                if r["image"] == name:
                    return {"true": float(r["true_value"]), "min": 0.0, "max": 100.0, "unit": "", "real": False}
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image", type=Path)
    ap.add_argument("--adapter", default="ollama", choices=["mock", "anthropic", "ollama", "gemini"])
    ap.add_argument("--model", help="override the adapter's model id")
    ap.add_argument("--prompt-variant", default="baseline")
    ap.add_argument("--config", type=Path, default=ROOT / "config.json")
    args = ap.parse_args()

    cfg = json.loads(args.config.read_text(encoding="utf-8"))["evaluation"]
    cfg["adapter"] = args.adapter
    if args.model:
        cfg.setdefault(args.adapter, {})["model"] = args.model
    prompt = cfg["prompts"][args.prompt_variant]
    model = build_model(cfg)

    print(f"Image:  {args.image.name}")
    print(f"Model:  {model.name}")
    print(f"Prompt: {prompt}")
    print("Asking the model...")
    start = time.perf_counter()
    reply = model.read_image(args.image, prompt)
    secs = time.perf_counter() - start
    pred = parse_reading(reply.text)
    print(f"\nModel says:  {reply.text.strip()}   ({secs:.1f}s)")

    label = find_label(args.image.name)
    if label is None:
        print("No label for this image, so it is not scored.")
        return 0
    unit = f" {label['unit']}" if label["unit"] else ""
    print(f"True value:  {label['true']:g}{unit}")
    if pred is None:
        print("Result:      WRONG (no number in the reply)")
        return 0
    if label["real"]:
        err = abs(pred - label["true"]) / (label["max"] - label["min"]) * 100
        ok = err <= 2.0
        print(f"Error:       {err:.0f}% of the scale ({label['min']:g} to {label['max']:g}{unit}); tolerance 2%")
    else:
        err = abs(pred - label["true"])
        ok = err <= float(cfg.get("tolerance", 2))
        print(f"Error:       {err:g} units; tolerance {cfg.get('tolerance', 2)}")
    print(f"Result:      {'CORRECT' if ok else 'WRONG'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
