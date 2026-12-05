"""Real-photo labels and percent-of-scale scoring (run_real.py)."""

from __future__ import annotations

import csv
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import run_real  # noqa: E402

FIELDS = ["image", "usable", "reason", "true_value", "scale_min", "scale_max", "unit",
          "gauge_type", "tags", "labelled_by", "verified"]


def write_labels(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in FIELDS})


class RealLabelTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "labels.csv"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_only_usable_rows_are_loaded_and_prompt_names_the_unit(self) -> None:
        write_labels(self.path, [
            {"image": "a.jpg", "usable": "yes", "true_value": "2", "scale_min": "0", "scale_max": "6",
             "unit": "bar", "gauge_type": "pressure"},
            {"image": "b.jpg", "usable": "no", "reason": "too small"},
            {"image": "c.jpg", "usable": "yes", "true_value": "50", "scale_min": "0", "scale_max": "100",
             "unit": "", "gauge_type": "pressure"},
        ])
        rows = run_real.load_real_labels(self.path)
        self.assertEqual([r["image"] for r in rows], ["a.jpg", "c.jpg"])
        self.assertIn("on the bar scale", rows[0]["prompt"])
        self.assertIn("on the scale", rows[1]["prompt"])
        self.assertNotIn("{unit}", rows[1]["prompt"])

    def test_inverted_scale_is_rejected(self) -> None:
        write_labels(self.path, [{"image": "a.jpg", "usable": "yes", "true_value": "1", "scale_min": "5",
                                  "scale_max": "0", "unit": "bar", "gauge_type": "pressure"}])
        with self.assertRaises(ValueError):
            run_real.load_real_labels(self.path)


class MissingPhotoTests(unittest.TestCase):
    def test_reports_photos_not_downloaded(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "a.jpg").write_bytes(b"x")
            labels = [{"image": "a.jpg"}, {"image": "b.jpg"}]
            self.assertEqual(run_real.missing_photos(labels, Path(tmp)), ["b.jpg"])


class PercentScoringTests(unittest.TestCase):
    def labels(self) -> list[dict]:
        return [
            {"image": "a.jpg", "scale_min": 0.0, "scale_max": 6.0, "unit": "bar", "gauge_type": "p", "tags": ""},
            {"image": "b.jpg", "scale_min": 10.0, "scale_max": 35.0, "unit": "inHg", "gauge_type": "p", "tags": ""},
            {"image": "c.jpg", "scale_min": 0.0, "scale_max": 300.0, "unit": "psi", "gauge_type": "p", "tags": ""},
        ]

    def test_error_is_percent_of_span_not_of_max(self) -> None:
        preds = [
            {"image": "a.jpg", "true_value": 1.0, "predicted": 1.12},   # 2% of a 6 bar span
            {"image": "b.jpg", "true_value": 30.0, "predicted": 31.0},  # 4% of a 25 inHg span (not 1/35)
            {"image": "c.jpg", "true_value": 0.0, "predicted": None},
        ]
        run_real.score(preds, self.labels(), tol_pct=2.0)
        self.assertAlmostEqual(preds[0]["error_pct"], 2.0)
        self.assertTrue(preds[0]["correct"])
        self.assertAlmostEqual(preds[1]["error_pct"], 4.0)
        self.assertFalse(preds[1]["correct"])
        self.assertIsNone(preds[2]["error_pct"])
        self.assertFalse(preds[2]["correct"])

    def test_group_stats(self) -> None:
        preds = [{"correct": True, "error_pct": 1.0, "predicted": 1},
                 {"correct": False, "error_pct": 4.0, "predicted": 2},
                 {"correct": False, "error_pct": None, "predicted": None}]
        s = run_real.group_stats(preds)
        self.assertEqual((s["n"], s["correct"], s["unparsed"]), (3, 1, 1))
        self.assertAlmostEqual(s["within_5pct"], 2 / 3)


if __name__ == "__main__":
    unittest.main()
