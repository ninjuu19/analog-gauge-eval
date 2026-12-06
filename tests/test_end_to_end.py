"""End to end: run_pipeline.py with the mock model on a tiny dataset, in a temp folder.

Checks that generation, querying, caching, scoring and reporting fit together and that the
reported accuracy is what the labels say it must be (the mock model always gives one answer).
"""

from __future__ import annotations

import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PipelineEndToEndTests(unittest.TestCase):
    # With seed 42 the first dials read 19, 21 and 4. Answering 23 is right only for 21 at
    # +/-2, so a widened tolerance (19 would also count) changes the score.
    ANSWER = 23

    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        d = Path(cls.tmp.name)
        cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
        cfg["dial"].update({"image_size": 192, "supersample": 1})
        cfg["dataset"].update({
            "num_base_dials": 3, "preview_bases": 2,
            "images_dir": str(d / "images"), "labels_path": str(d / "labels" / "labels.csv"),
            "preview_path": str(d / "previews" / "sheet.png"),
        })
        cfg["evaluation"].update({"adapter": "mock", "mock": {"answer": cls.ANSWER}, "results_dir": str(d / "results"),
                                  "max_retries": 0, "retry_backoff_s": 0})
        cls.cfg = cfg
        cls.cfg_path = d / "config.json"
        cls.cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
        cls.out = d / "results" / "synthetic" / "mock__baseline"
        cls.first = cls.run_pipeline()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    @classmethod
    def run_pipeline(cls, *extra: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(ROOT / "run_pipeline.py"), "--config", str(cls.cfg_path), *extra],
            capture_output=True, text=True, timeout=300,
        )

    def labels(self) -> list[dict]:
        with open(self.cfg["dataset"]["labels_path"], newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    def test_run_succeeds_and_writes_every_output(self) -> None:
        self.assertEqual(self.first.returncode, 0, self.first.stderr)
        n = 3 * len(self.cfg["conditions"])
        self.assertEqual(len(self.labels()), n)
        self.assertEqual(len(list(Path(self.cfg["dataset"]["images_dir"]).glob("*.png"))), n)
        self.assertTrue(Path(self.cfg["dataset"]["preview_path"]).is_file())
        for name in ("report.md", "report.csv", "predictions.csv", "raw.jsonl"):
            self.assertTrue((self.out / name).is_file(), name)
        with (self.out / "predictions.csv").open(newline="", encoding="utf-8") as f:
            self.assertEqual(len(list(csv.DictReader(f))), n)

    def test_reported_accuracy_matches_the_labels(self) -> None:
        tol = float(self.cfg["evaluation"]["tolerance"])
        rows = self.labels()
        correct = sum(abs(self.ANSWER - float(r["true_value"])) <= tol for r in rows)
        self.assertTrue(0 < correct < len(rows), "pick an answer that is right for some images only")
        expected = f"{correct / len(rows) * 100:.1f}% ({correct}/{len(rows)})"
        self.assertIn(expected, self.first.stdout)

    def test_second_run_reuses_cached_replies(self) -> None:
        # Same model name, different answer: if the cache is used, the score cannot change.
        cfg = json.loads(json.dumps(self.cfg))
        cfg["evaluation"]["mock"] = {"answer": 50}  # scores 0/24, unlike 23
        cfg2 = self.cfg_path.with_name("config_other_answer.json")
        cfg2.write_text(json.dumps(cfg), encoding="utf-8")
        again = subprocess.run(
            [sys.executable, str(ROOT / "run_pipeline.py"), "--config", str(cfg2), "--skip-generate"],
            capture_output=True, text=True, timeout=300,
        )
        self.assertEqual(again.returncode, 0, again.stderr)
        first_line = next(l for l in self.first.stdout.splitlines() if l.startswith("Overall accuracy"))
        self.assertIn(first_line, again.stdout)

    def test_unknown_condition_is_refused(self) -> None:
        bad = self.run_pipeline("--skip-generate", "--conditions", "clean,fog")
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn("fog", bad.stderr)


if __name__ == "__main__":
    unittest.main()
