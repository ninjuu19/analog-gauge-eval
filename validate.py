"""Validation evidence: run the unit tests, then prove they catch deliberately broken code.

Mutation check: each mutant copies src/, tests/ and the scripts the tests import to a temporary folder, plants one
known bug in the copy, and runs the full test suite there. A mutant is "killed" when at
least one test fails. A surviving mutant means the tests would not notice that bug.
The real source files are never modified.

Outputs (in results/validation/):
    unit_tests.log        full unittest output for the real code
    mutation_report.md    table of mutants and whether the tests caught them
    mutation_report.json  the same, machine-readable

Usage:
    python validate.py
Exit code is 0 only if all tests pass and every mutant is killed.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "results" / "validation"


@dataclass(frozen=True)
class Mutant:
    name: str
    file: str  # relative to the project root
    old: str
    new: str
    bug: str  # what the planted bug would do to results


MUTANTS = [
    Mutant(
        "needle_offset", "src/analog_eval/dial.py",
        "needle_angle = value_to_angle(value, spec)",
        "needle_angle = value_to_angle(min(value + 3, spec.scale_max), spec)",
        "Needle drawn 3 units away from the labelled value (wrong ground truth).",
    ),
    Mutant(
        "scale_reversed", "src/analog_eval/dial.py",
        "return spec.start_angle + frac * spec.sweep_degrees",
        "return spec.start_angle - frac * spec.sweep_degrees",
        "Scale runs anticlockwise: every needle angle is mirrored.",
    ),
    Mutant(
        "value_off_scale", "src/analog_eval/dial.py",
        "rng.randint(0, steps)",
        "rng.randint(0, steps - 1)",
        "Top of the scale (100) can never be drawn as a true value.",
    ),
    Mutant(
        "label_off_by_one", "src/analog_eval/dataset.py",
        '"true_value": f"{value:g}"',
        '"true_value": f"{value + 1:g}"',
        "labels.csv records a value one unit away from the rendered needle.",
    ),
    Mutant(
        "contrast_noop", "src/analog_eval/conditions.py",
        "ImageEnhance.Contrast(img).enhance(factor)",
        "ImageEnhance.Contrast(img).enhance(1.0)",
        "low_contrast condition silently leaves the image unchanged.",
    ),
    Mutant(
        "tolerance_strict", "src/analog_eval/scoring.py",
        "<= tolerance + 1e-9",
        "< tolerance - 1e-9",
        "A reading exactly at the tolerance boundary is scored as wrong.",
    ),
    Mutant(
        "none_counts_correct", "src/analog_eval/scoring.py",
        "    if predicted is None:\n        return False",
        "    if predicted is None:\n        return True",
        "Unparsed or failed replies are scored as correct.",
    ),
    Mutant(
        "accuracy_wrong_denominator", "src/analog_eval/scoring.py",
        '"accuracy": _ratio(correct, n)',
        '"accuracy": _ratio(correct, n + 1)',
        "Reported accuracy is computed over the wrong number of images.",
    ),
    Mutant(
        "worst_failures_reversed", "src/analog_eval/scoring.py",
        'return (1, -p["abs_error"])',
        'return (1, p["abs_error"])',
        "Worst-failures list shows the smallest errors first.",
    ),
    Mutant(
        "negative_numbers_lost", "src/analog_eval/evaluate.py",
        '_NUMBER = re.compile(r"-?\\d+(?:\\.\\d+)?")',
        '_NUMBER = re.compile(r"\\d+(?:\\.\\d+)?")',
        "A reply of -3 is parsed as 3.",
    ),
    Mutant(
        "one_retry_too_few", "src/analog_eval/evaluate.py",
        "if attempts > max_retries:",
        "if attempts >= max_retries:",
        "The model is called one time fewer than max_retries allows.",
    ),
    Mutant(
        "refusal_ignored", "src/analog_eval/evaluate.py",
        'reply.stop_reason not in (None, "end_turn")',
        'reply.stop_reason not in (None, "end_turn", "refusal")',
        "A refused request is not flagged as an error.",
    ),
    Mutant(
        "perspective_noop", "src/analog_eval/conditions.py",
        "coeffs = _perspective_coeffs([tl, tr, br, bl], [(0, 0), (w, 0), (w, h), (0, h)])",
        "coeffs = _perspective_coeffs([(0, 0), (w, 0), (w, h), (0, h)], [(0, 0), (w, 0), (w, h), (0, h)])",
        "perspective condition silently leaves the image unchanged.",
    ),
    Mutant(
        "perspective_inverted", "src/analog_eval/conditions.py",
        "coeffs = _perspective_coeffs([tl, tr, br, bl], [(0, 0), (w, 0), (w, h), (0, h)])",
        "coeffs = _perspective_coeffs([(0, 0), (w, 0), (w, h), (0, h)], [tl, tr, br, bl])",
        "Tilt goes the wrong way: the far side is enlarged instead of shrunk.",
    ),
    Mutant(
        "ollama_truncation_ignored", "src/analog_eval/models.py",
        'stop_reason=None if done_reason in (None, "stop") else done_reason',
        'stop_reason=None if done_reason in (None, "stop", "length") else done_reason',
        "A cut-off Ollama reply is scored as if it were complete.",
    ),
    Mutant(
        "ollama_missing_model_retried", "src/analog_eval/models.py",
        "            if exc.code == 404:\n                raise SetupError(\n                    f\"Ollama model",
        "            if exc.code == 404 and False:\n                raise SetupError(\n                    f\"Ollama model",
        "A model that is not installed is retried per image instead of stopping the run.",
    ),
    Mutant(
        "counterweight_wedge_on_pointer_side", "src/analog_eval/dial.py",
        "back = needle_angle + 180",
        "back = needle_angle",
        "The counterweight wedge sits on the reading side, so the 'counterweight' images test nothing.",
    ),
    Mutant(
        "counterweight_not_rendered", "src/analog_eval/dataset.py",
        "if condition in RENDER_CONDITIONS:",
        "if False:",
        "The counterweight condition silently reuses the plain needle.",
    ),
    Mutant(
        "real_error_over_max", "run_real.py",
        'span = r["scale_max"] - r["scale_min"]',
        'span = r["scale_max"]',
        "Real-photo error divided by the scale maximum, not the span (wrong for gauges not starting at 0).",
    ),
    Mutant(
        "real_unusable_rows_scored", "run_real.py",
        'if r["usable"] == "yes"]',
        'if r["usable"] != "maybe"]',
        "Photos marked unusable are loaded and scored.",
    ),
    Mutant(
        "wilson_normal_approximation", "compare.py",
        "half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)",
        "half = z * math.sqrt(p * (1 - p) / n)",
        "Confidence interval uses the plain normal approximation (too narrow, zero-width at 0%).",
    ),
    Mutant(
        "gemini_daily_quota_retried", "src/analog_eval/models.py",
        'if exc.code == 429 and ("PerDay" in detail',
        'if exc.code == 999 and ("PerDay" in detail',
        "A daily-quota 429 is retried on every remaining image instead of stopping the run.",
    ),
    Mutant(
        "gemini_no_rate_spacing", "src/analog_eval/models.py",
        "wait = self._min_interval_s - (self._clock() - self._last_call)",
        "wait = 0.0",
        "Calls are not spaced out, so a free tier's per-minute limit is hit.",
    ),
    Mutant(
        "read_one_real_scored_in_units", "read_one.py",
        'return {**r, "real": True}',
        'return {**r, "real": False}',
        "The live demo scores a real photo in raw units instead of % of the gauge's span.",
    ),
    Mutant(
        "pipeline_tolerance_widened", "run_pipeline.py",
        'tolerance = float(ev["tolerance"])',
        'tolerance = float(ev["tolerance"]) * 5',
        "The full pipeline scores with a looser tolerance than the config states.",
    ),
    Mutant(
        "pipeline_cache_ignored", "run_pipeline.py",
        "fresh=args.fresh,",
        "fresh=True,",
        "Every run re-queries the model and appends duplicate raw replies.",
    ),
]


def run_tests(cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
        cwd=cwd, capture_output=True, text=True, timeout=600,
    )


def copy_project(dest: Path) -> None:
    ignore = shutil.ignore_patterns("__pycache__", "*.pyc")
    shutil.copytree(ROOT / "src", dest / "src", ignore=ignore)
    shutil.copytree(ROOT / "tests", dest / "tests", ignore=ignore)
    # imported or run by the tests (test_real, test_compare, test_read_one, test_end_to_end)
    for script in ("run_real.py", "compare.py", "read_one.py", "run_pipeline.py", "config.json"):
        shutil.copy2(ROOT / script, dest / script)


def run_mutant(m: Mutant) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        copy_project(work)
        target = work / m.file
        source = target.read_text(encoding="utf-8")
        count = source.count(m.old)
        if count != 1:
            # The source changed and this mutant no longer applies: fail loudly.
            return {**asdict(m), "status": "not_applied", "detail": f"pattern found {count} times"}
        target.write_text(source.replace(m.old, m.new), encoding="utf-8")
        result = run_tests(work)
    # Summary lines look like "FAIL: test_name (module.Class.test_name)".
    failed = list(dict.fromkeys(
        match.group(2)
        for match in (re.match(r"^(FAIL|ERROR): (\S+)", line) for line in result.stderr.splitlines())
        if match
    ))
    status = "killed" if result.returncode != 0 else "survived"
    return {**asdict(m), "status": status, "detail": ", ".join(failed[:4])}


def write_reports(unit_ok: bool, unit_summary: str, mutants: list[dict]) -> None:
    killed = sum(1 for m in mutants if m["status"] == "killed")
    lines = [
        "# Validation report",
        "",
        f"- Run at: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"- Python: {sys.version.split()[0]} on {sys.platform}",
        f"- Unit tests: **{'PASS' if unit_ok else 'FAIL'}** ({unit_summary}); full log in `unit_tests.log`",
        f"- Mutation score: **{killed} / {len(mutants)} mutants killed**",
        "",
        "Each mutant plants one deliberate bug in a copy of the code and reruns the tests.",
        "\"Killed\" means at least one test failed, so the tests would catch that bug.",
        "",
        "| Mutant | File | Planted bug | Result | Tests that caught it |",
        "|---|---|---|---|---|",
    ]
    for m in mutants:
        lines.append(
            f"| {m['name']} | `{m['file']}` | {m['bug']} | {m['status']} | {m['detail']} |"
        )
    lines.append("")
    (OUT_DIR / "mutation_report.md").write_text("\n".join(lines), encoding="utf-8")
    (OUT_DIR / "mutation_report.json").write_text(
        json.dumps({"unit_tests_passed": unit_ok, "mutants": mutants}, indent=2),
        encoding="utf-8",
    )


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Running unit tests on the real code...")
    result = run_tests(ROOT)
    (OUT_DIR / "unit_tests.log").write_text(result.stdout + result.stderr, encoding="utf-8")
    summary_lines = [l for l in result.stderr.splitlines() if l.startswith("Ran ")]
    unit_summary = summary_lines[-1] if summary_lines else "no summary"
    unit_ok = result.returncode == 0
    print(f"  {'PASS' if unit_ok else 'FAIL'}: {unit_summary}")
    if not unit_ok:
        print(result.stderr[-2000:])

    print(f"Running {len(MUTANTS)} mutants...")
    mutants = []
    for m in MUTANTS:
        start = time.perf_counter()
        r = run_mutant(m)
        mutants.append(r)
        print(f"  {m.name:<28} {r['status']:<12} ({time.perf_counter() - start:.1f}s)")

    write_reports(unit_ok, unit_summary, mutants)
    killed = sum(1 for m in mutants if m["status"] == "killed")
    print(f"Mutation score: {killed}/{len(mutants)}")
    print(f"Reports: {OUT_DIR}")
    return 0 if unit_ok and killed == len(mutants) else 1


if __name__ == "__main__":
    sys.exit(main())
