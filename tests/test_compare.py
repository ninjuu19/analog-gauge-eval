"""compare.py: runs from both datasets end up in one table."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import compare  # noqa: E402


class CompareTests(unittest.TestCase):
    def test_runs_from_both_datasets_are_joined_by_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = Path(tmp)
            syn = res / "synthetic" / "ollama_m__baseline"
            syn.mkdir(parents=True)
            (syn / "report.csv").write_text(
                "scope,condition,n,correct,accuracy_pct,unparsed,mae\n"
                "overall,all,4,3,75.0,0,1.0\n"
                "condition,clean,2,2,100.0,0,0.5\n"
                "condition,counterweight,2,1,50.0,0,1.5\n",
                encoding="utf-8",
            )
            real = res / "real" / "ollama_m__pointer_hint"
            real.mkdir(parents=True)
            (real / "summary.json").write_text(json.dumps({
                "all": {"n": 10, "accuracy": 0.2, "within_5pct": 0.4},
                "tag: counterweight_needle": {"n": 6, "accuracy": 0.0, "within_5pct": 0.1},
            }), encoding="utf-8")

            mock = res / "synthetic" / "mock__baseline"
            mock.mkdir(parents=True)
            (mock / "report.csv").write_text(
                "scope,condition,n,correct,accuracy_pct,unparsed,mae\noverall,all,4,0,0.0,0,30\n",
                encoding="utf-8")

            md = compare.build(res)

        self.assertIn("| `ollama_m` / `baseline` | 75.0% | 50.0% | - | - | - |", md)
        self.assertIn("| `ollama_m` / `pointer_hint` | - | - | 20.0% | 40.0% | 10.0% |", md)
        self.assertIn("| `ollama_m` / `baseline` | 100.0% | 50.0% |", md)  # by-condition table
        self.assertNotIn("mock", md)  # the mock adapter is not a model

    def test_no_runs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIn("No runs found", compare.build(Path(tmp)))


if __name__ == "__main__":
    unittest.main()
