"""Generate synthetic dial images, condition variants and labels.csv.

Usage:
    python generate_dataset.py                  # uses config.json
    python generate_dataset.py --config my.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from analog_eval.dataset import generate_dataset  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--config", type=Path, default=ROOT / "config.json")
    args = parser.parse_args()

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    rows = generate_dataset(cfg, ROOT)
    print(f"Wrote {len(rows)} images to {cfg['dataset']['images_dir']}")
    print(f"Labels: {cfg['dataset']['labels_path']}")
    print(f"Preview: {cfg['dataset']['preview_path']}")


if __name__ == "__main__":
    main()
