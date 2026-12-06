"""Run the full pipeline in one command: generate dials, query the model, score, report.

Usage:
    python run_pipeline.py                          # config.json, adapter from config
    python run_pipeline.py --adapter anthropic      # needs ANTHROPIC_API_KEY set
    python run_pipeline.py --skip-generate --fresh  # reuse images, ignore cached replies
    python run_pipeline.py --adapter ollama --prompt-variant pointer_hint

Each run (model x prompt variant) writes to its own folder, results/synthetic/<model>__<variant>/,
so runs can be compared with `python compare.py`.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from analog_eval.dataset import generate_dataset  # noqa: E402
from analog_eval.evaluate import load_labels, predict_all, safe_name  # noqa: E402
from analog_eval.models import SetupError, build_model  # noqa: E402
from analog_eval.report import write_report  # noqa: E402
from analog_eval.scoring import annotate, summarize, worst_failures  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path, default=ROOT / "config.json")
    parser.add_argument("--adapter", choices=["mock", "anthropic", "ollama", "gemini"], help="override the config adapter")
    parser.add_argument("--model", help="override the model id of the chosen adapter")
    parser.add_argument("--skip-generate", action="store_true", help="reuse existing images and labels")
    parser.add_argument("--fresh", action="store_true", help="ignore cached replies and call the model again")
    parser.add_argument("--conditions", help="comma-separated subset of conditions to query, e.g. clean,counterweight (default: all)")
    parser.add_argument("--prompt-variant", help="name of a prompt in evaluation.prompts (default: evaluation.prompt_variant)")
    args = parser.parse_args()

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    ev = dict(cfg["evaluation"])
    if args.adapter:
        ev["adapter"] = args.adapter
    if args.model:
        ev[ev["adapter"]] = {**ev.get(ev["adapter"], {}), "model": args.model}
    ds = cfg["dataset"]
    variant = args.prompt_variant or ev.get("prompt_variant", "baseline")
    if variant not in ev["prompts"]:
        sys.exit(f"Unknown prompt variant {variant!r}; choose from {sorted(ev['prompts'])}")

    if not args.skip_generate:
        generate_dataset(cfg, ROOT)
        print(f"Generated dataset in {ds['images_dir']}")

    labels = load_labels(ROOT / ds["labels_path"])
    if args.conditions:
        wanted = {c.strip() for c in args.conditions.split(",") if c.strip()}
        unknown = wanted - set(cfg["conditions"])
        if unknown:
            sys.exit(f"Unknown condition(s) {sorted(unknown)}; choose from {cfg['conditions']}")
        labels = [r for r in labels if r["condition"] in wanted]
    try:
        model = build_model(ev)
    except SetupError as exc:
        sys.exit(f"Stopped: {exc}")
    results_dir = ROOT / ev["results_dir"] / "synthetic" / f"{safe_name(model.name)}__{variant}"
    raw_path = results_dir / "raw.jsonl"

    try:
        preds = predict_all(
            model,
            labels,
            ROOT / ds["images_dir"],
            raw_path,
            ev["prompts"][variant],
            max_retries=int(ev["max_retries"]),
            backoff_s=float(ev["retry_backoff_s"]),
            fresh=args.fresh,
        )
    except SetupError as exc:
        sys.exit(f"Stopped: {exc}")

    tolerance = float(ev["tolerance"])
    annotate(preds, tolerance)
    summary = summarize(preds, tolerance)
    failures = worst_failures(preds, int(ev["worst_k"]))
    meta = {
        "model": model.name,
        "adapter": ev["adapter"],
        "prompt_variant": variant,
        "dataset_images": len(labels),
        "conditions": args.conditions or "all",
        "seed": cfg["seed"],
        "run_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    write_report(summary, failures, preds, results_dir, meta)

    overall = summary["overall"]
    acc = "n/a" if overall["accuracy"] is None else f"{overall['accuracy'] * 100:.1f}%"
    print(f"Overall accuracy (+/-{tolerance:g}): {acc} ({overall['correct']}/{overall['n']})")
    print(f"Report: {results_dir / 'report.md'}")
    print(f"CSV:    {results_dir / 'report.csv'} and {results_dir / 'predictions.csv'}")
    print(f"Raw replies: {raw_path}")


if __name__ == "__main__":
    main()
