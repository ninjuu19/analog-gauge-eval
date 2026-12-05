"""Run a vision model over every labelled image, with retries and raw response logging."""

from __future__ import annotations

import csv
import json
import re
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from .models import ModelError, ModelReply, RetryableError, VisionModel

_NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


def load_labels(path: Path) -> list[dict[str, Any]]:
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        row["base_id"] = int(row["base_id"])
        row["true_value"] = float(row["true_value"])
    return rows


def parse_reading(text: str | None) -> float | None:
    """The first number in the reply, or None if there is none."""
    if not text:
        return None
    match = _NUMBER.search(text)
    return float(match.group()) if match else None


def call_with_retries(
    model: VisionModel,
    image_path: Path,
    prompt: str,
    max_retries: int,
    backoff_s: float,
    sleep: Callable[[float], None] = time.sleep,
) -> tuple[ModelReply | None, int, str | None]:
    """Returns (reply or None, number of attempts, error message or None)."""
    attempts = 0
    last_error: str | None = None
    while True:
        attempts += 1
        try:
            return model.read_image(image_path, prompt), attempts, None
        except RetryableError as exc:
            last_error = str(exc)
        except ModelError as exc:
            return None, attempts, str(exc)
        if attempts > max_retries:
            return None, attempts, last_error
        sleep(backoff_s * (2 ** (attempts - 1)))


def safe_name(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", name)


def _load_cache(raw_path: Path) -> dict[str, dict[str, Any]]:
    """Successful replies from an earlier run, keyed by image name. Failed ones are retried."""
    cache: dict[str, dict[str, Any]] = {}
    if raw_path.exists():
        with raw_path.open(encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    entry = json.loads(line)
                    if entry.get("error") is None:
                        cache[entry["image"]] = entry
    return cache


def predict_all(
    model: VisionModel,
    labels: list[dict[str, Any]],
    images_dir: Path,
    raw_path: Path,
    prompt: str,
    max_retries: int,
    backoff_s: float,
    fresh: bool,
    log: Callable[[str], None] = print,
    sleep: Callable[[float], None] = time.sleep,
) -> list[dict[str, Any]]:
    """Ask the model about every labelled image. Every raw reply is appended to `raw_path`.

    A row may carry its own "prompt" (real photos name the unit to read); otherwise
    `prompt` is used.
    """
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    cache = {} if fresh else _load_cache(raw_path)
    predictions: list[dict[str, Any]] = []

    with raw_path.open("w" if fresh else "a", encoding="utf-8") as raw_f:
        for i, row in enumerate(labels, 1):
            name = row["image"]
            if name in cache:
                entry = cache[name]
                status = "cached"
            else:
                reply, attempts, error = call_with_retries(
                    model, images_dir / name, row.get("prompt") or prompt, max_retries, backoff_s, sleep
                )
                if reply is not None and reply.stop_reason not in (None, "end_turn"):
                    # e.g. "refusal" or "max_tokens": keep the reply text but flag it,
                    # so it shows in the report and is retried on the next run.
                    error = f"stop_reason={reply.stop_reason}"
                entry = {
                    "image": name,
                    "model": model.name,
                    "attempts": attempts,
                    "error": error,
                    "raw_text": reply.text if reply else None,
                    "raw_response": reply.raw if reply else None,
                }
                raw_f.write(json.dumps(entry, ensure_ascii=False) + "\n")
                raw_f.flush()
                status = "error" if error else "ok"

            predicted = parse_reading(entry.get("raw_text"))
            predictions.append(
                {
                    "image": name,
                    "base_id": row.get("base_id", ""),
                    "condition": row["condition"],
                    "true_value": row["true_value"],
                    "predicted": predicted,
                    "raw_text": entry.get("raw_text") or "",
                    "error": entry.get("error") or "",
                    "attempts": entry.get("attempts", 0),
                }
            )
            pred_str = "none" if predicted is None else f"{predicted:g}"
            log(f"[{i}/{len(labels)}] {name} true={row['true_value']:g} pred={pred_str} ({status})")

    return predictions
