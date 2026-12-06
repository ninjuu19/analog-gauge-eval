"""read_one.py: label lookup and scoring must match the full pipeline's."""

from __future__ import annotations

import contextlib
import csv
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import read_one  # noqa: E402
import run_real  # noqa: E402
from analog_eval.scoring import is_correct  # noqa: E402

REAL_FIELDS = ["image", "usable", "reason", "true_value", "scale_min", "scale_max", "unit",
               "gauge_type", "tags", "labelled_by", "verified"]
SYN_FIELDS = ["image", "base_id", "condition", "condition_params", "true_value"]


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


class ReadOneTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        d = Path(self.tmp.name)
        self.real = d / "real.csv"
        self.syn = d / "syn.csv"
        write_csv(self.real, REAL_FIELDS, [
            # span 20..120 = 100, so 1 unit = 1% of the span
            {"image": "r_ok.jpg", "usable": "yes", "true_value": "51", "scale_min": "20", "scale_max": "120",
             "unit": "bar", "gauge_type": "pressure"},
            {"image": "r_far.jpg", "usable": "yes", "true_value": "55", "scale_min": "20", "scale_max": "120",
             "unit": "bar", "gauge_type": "pressure"},
            {"image": "r_bad.jpg", "usable": "no", "reason": "blurry"},
        ])
        write_csv(self.syn, SYN_FIELDS, [
            {"image": "s_ok.png", "base_id": "0", "condition": "clean", "true_value": "52"},
            {"image": "s_far.png", "base_id": "0", "condition": "glare", "true_value": "53"},
        ])

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def find(self, name: str):
        return read_one.find_label(name, self.real, self.syn)

    def test_lookup_finds_real_and_synthetic_and_skips_unusable(self) -> None:
        self.assertTrue(self.find("r_ok.jpg")["real"])
        self.assertFalse(self.find("s_ok.png")["real"])
        self.assertIsNone(self.find("r_bad.jpg"))
        self.assertIsNone(self.find("unknown.png"))

    def test_real_photo_gets_the_real_photo_prompt(self) -> None:
        self.assertIn("on the bar scale", self.find("r_ok.jpg")["prompt"])

    def test_real_photo_scored_as_percent_of_span_like_run_real(self) -> None:
        label = self.find("r_far.jpg")
        for pred in (55.0, 53.0, 57.0, 52.9, 40.0, None):
            got = read_one.score_reading(pred, label, tolerance=2, tol_pct=2.0)
            p = {"image": "r_far.jpg", "predicted": pred, "true_value": 55.0}
            run_real.score([p], run_real.load_real_labels(self.real), 2.0)
            self.assertEqual(got["correct"], p["correct"], pred)
            self.assertEqual(got["error"], p["error_pct"], pred)
            self.assertEqual(got["unit"], "%")

    def test_span_not_max_is_the_denominator(self) -> None:
        # 4 units off on a 20..120 gauge is 4% of the span (wrong), but only 3.3% of the max.
        got = read_one.score_reading(59.0, self.find("r_far.jpg"), tolerance=2, tol_pct=3.5)
        self.assertAlmostEqual(got["error"], 4.0)
        self.assertFalse(got["correct"])

    def test_synthetic_scored_in_units_like_the_pipeline(self) -> None:
        label = self.find("s_far.png")
        for pred in (53.0, 55.0, 51.0, 55.5, None):
            got = read_one.score_reading(pred, label, tolerance=2)
            self.assertEqual(got["correct"], is_correct(pred, 53.0, 2), pred)
            self.assertEqual(got["unit"], "units")

    def run_main(self, image: str) -> str:
        cfg = Path(self.tmp.name) / "config.json"
        cfg.write_text(json.dumps(json.loads((ROOT / "config.json").read_text(encoding="utf-8"))),
                       encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = read_one.main([image, "--adapter", "mock", "--config", str(cfg),
                                  "--real-labels", str(self.real), "--syn-labels", str(self.syn)])
        self.assertEqual(code, 0)
        return out.getvalue()

    def test_cli_with_mock_model_end_to_end(self) -> None:
        # The mock model always answers 50.
        self.assertIn("Result:      CORRECT", self.run_main("r_ok.jpg"))    # 1% of span
        self.assertIn("Result:      WRONG", self.run_main("r_far.jpg"))     # 5% of span
        self.assertIn("Result:      CORRECT", self.run_main("s_ok.png"))    # 2 units, at the boundary
        self.assertIn("Result:      WRONG", self.run_main("s_far.png"))     # 3 units
        self.assertIn("not scored", self.run_main("unknown.png"))


if __name__ == "__main__":
    unittest.main()
