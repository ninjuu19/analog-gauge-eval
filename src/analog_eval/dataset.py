"""Build the synthetic dataset: base dials, condition variants, labels.csv and a preview sheet."""

from __future__ import annotations

import csv
import random
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

from .conditions import CONDITIONS, RENDER_CONDITIONS, apply_condition
from .dial import DialSpec, load_font, random_value, render_dial

LABEL_FIELDS = ["image", "base_id", "condition", "condition_params", "true_value"]


def generate_dataset(cfg: dict[str, Any], project_root: Path) -> list[dict[str, Any]]:
    seed = int(cfg["seed"])
    spec = DialSpec(**cfg["dial"])
    ds = cfg["dataset"]
    conditions = list(cfg.get("conditions", CONDITIONS))
    for cond in conditions:
        if cond not in CONDITIONS:
            raise ValueError(f"Unknown condition in config: {cond!r}")

    images_dir = project_root / ds["images_dir"]
    labels_path = project_root / ds["labels_path"]
    images_dir.mkdir(parents=True, exist_ok=True)
    labels_path.parent.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, Any]] = []
    for base_id in range(int(ds["num_base_dials"])):
        # Each base dial and each variant gets its own seeded RNG, so adding or
        # removing a condition does not change the others.
        value = random_value(spec, random.Random(f"{seed}-{base_id}-value"))
        base = render_dial(value, spec, random.Random(f"{seed}-{base_id}-dial"))

        for condition in conditions:
            cond_rng = random.Random(f"{seed}-{base_id}-{condition}")
            source = base
            if condition in RENDER_CONDITIONS:
                # Same dial seed, so face, colours and unit match the clean image.
                source = render_dial(value, spec, random.Random(f"{seed}-{base_id}-dial"),
                                     needle_style=RENDER_CONDITIONS[condition])
            img, params = apply_condition(source, condition, cond_rng)
            name = f"dial_{base_id:04d}_{condition}.png"
            img.save(images_dir / name)
            rows.append(
                {
                    "image": name,
                    "base_id": base_id,
                    "condition": condition,
                    "condition_params": params,
                    "true_value": f"{value:g}",
                }
            )

    with labels_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=LABEL_FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    # The preview shows only the first few base dials so it stays a readable size.
    preview_rows = [r for r in rows if r["base_id"] < int(ds.get("preview_bases", 6))]
    write_contact_sheet(preview_rows, images_dir, project_root / ds["preview_path"], conditions)
    return rows


def write_contact_sheet(
    rows: list[dict[str, Any]],
    images_dir: Path,
    out_path: Path,
    conditions: list[str],
    thumb: int = 256,
) -> None:
    """One row per base dial, one column per condition, for a quick visual check."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    bases = sorted({r["base_id"] for r in rows})
    by_key = {(r["base_id"], r["condition"]): r for r in rows}
    caption_h = 40
    sheet = Image.new(
        "RGB", (len(conditions) * thumb, len(bases) * (thumb + caption_h)), (190, 190, 190)
    )
    draw = ImageDraw.Draw(sheet)
    font = load_font(16)
    for row_i, base_id in enumerate(bases):
        for col, cond in enumerate(conditions):
            r = by_key[(base_id, cond)]
            img = Image.open(images_dir / r["image"]).convert("RGB").resize((thumb, thumb))
            x, y = col * thumb, row_i * (thumb + caption_h)
            sheet.paste(img, (x, y))
            draw.text(
                (x + 6, y + thumb + 10),
                f"{cond} | true={r['true_value']}",
                font=font,
                fill=(20, 20, 20),
            )
    sheet.save(out_path)
