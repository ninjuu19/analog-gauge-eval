"""Tests for reading parsing, retries, scoring, prediction caching and the report."""

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from analog_eval.evaluate import call_with_retries, parse_reading, predict_all  # noqa: E402
from analog_eval.models import (  # noqa: E402
    CredentialsError,
    MockModel,
    ModelError,
    ModelReply,
    RetryableError,
)
from analog_eval.report import write_report  # noqa: E402
from analog_eval.scoring import annotate, is_correct, summarize, worst_failures  # noqa: E402


def pred(true, predicted, condition="clean", image="x.png"):
    return {
        "image": image, "base_id": 0, "condition": condition,
        "true_value": float(true), "predicted": predicted,
        "raw_text": "" if predicted is None else str(predicted), "error": "", "attempts": 1,
    }


class ParseTests(unittest.TestCase):
    def test_extracts_first_number(self):
        self.assertEqual(parse_reading("19"), 19.0)
        self.assertEqual(parse_reading("about 42.5 units"), 42.5)
        self.assertEqual(parse_reading("-3"), -3.0)

    def test_no_number_gives_none(self):
        self.assertIsNone(parse_reading(""))
        self.assertIsNone(parse_reading(None))
        self.assertIsNone(parse_reading("no reading visible"))


class FlakyModel:
    name = "flaky"

    def __init__(self, failures, error=RetryableError):
        self.failures = failures
        self.error = error
        self.calls = 0

    def read_image(self, image_path, prompt):
        self.calls += 1
        if self.calls <= self.failures:
            raise self.error("HTTP 429")
        return ModelReply(text="5", raw={})


class RetryTests(unittest.TestCase):
    def test_succeeds_after_transient_failures(self):
        model = FlakyModel(failures=2)
        reply, attempts, error = call_with_retries(
            model, Path("a.png"), "p", max_retries=3, backoff_s=0, sleep=lambda s: None
        )
        self.assertEqual(reply.text, "5")
        self.assertEqual(attempts, 3)
        self.assertIsNone(error)

    def test_gives_up_after_max_retries(self):
        model = FlakyModel(failures=10)
        reply, attempts, error = call_with_retries(
            model, Path("a.png"), "p", max_retries=2, backoff_s=0, sleep=lambda s: None
        )
        self.assertIsNone(reply)
        self.assertEqual(attempts, 3)
        self.assertEqual(error, "HTTP 429")

    def test_permanent_error_is_not_retried(self):
        model = FlakyModel(failures=10, error=ModelError)
        reply, attempts, error = call_with_retries(
            model, Path("a.png"), "p", max_retries=3, backoff_s=0, sleep=lambda s: None
        )
        self.assertIsNone(reply)
        self.assertEqual(attempts, 1)


class ScoringTests(unittest.TestCase):
    def test_tolerance_boundary(self):
        self.assertTrue(is_correct(12, 10, 2))
        self.assertTrue(is_correct(8, 10, 2))
        self.assertFalse(is_correct(12.5, 10, 2))
        self.assertFalse(is_correct(None, 10, 2))

    def test_summary_overall_and_per_condition(self):
        preds = [
            pred(10, 11, "clean"),   # correct
            pred(10, 15, "clean"),   # wrong
            pred(20, 19, "blur"),    # correct
            pred(30, None, "blur"),  # unparsed
        ]
        annotate(preds, 2)
        s = summarize(preds, 2)
        self.assertEqual(s["overall"]["n"], 4)
        self.assertEqual(s["overall"]["correct"], 2)
        self.assertAlmostEqual(s["overall"]["accuracy"], 0.5)
        self.assertEqual(s["overall"]["unparsed"], 1)
        self.assertAlmostEqual(s["per_condition"]["clean"]["accuracy"], 0.5)
        self.assertAlmostEqual(s["per_condition"]["blur"]["accuracy"], 0.5)
        self.assertAlmostEqual(s["overall"]["mae"], (1 + 5 + 1) / 3)

    def test_worst_failures_unparsed_first_then_largest_error(self):
        preds = [
            pred(10, 14, image="small.png"),
            pred(10, 40, image="big.png"),
            pred(10, None, image="none.png"),
            pred(10, 10, image="ok.png"),
        ]
        annotate(preds, 2)
        names = [p["image"] for p in worst_failures(preds, 10)]
        self.assertEqual(names, ["none.png", "big.png", "small.png"])


class PredictAllTests(unittest.TestCase):
    def test_caches_successful_replies_between_runs(self):
        labels = [
            {"image": "a.png", "base_id": 0, "condition": "clean", "true_value": 10.0},
            {"image": "b.png", "base_id": 1, "condition": "clean", "true_value": 20.0},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "raw" / "mock.jsonl"
            kwargs = dict(
                model=MockModel(answer=10), labels=labels, images_dir=Path(tmp),
                raw_path=raw, prompt="p", max_retries=0, backoff_s=0,
                log=lambda m: None, sleep=lambda s: None,
            )
            first = predict_all(fresh=True, **kwargs)
            lines_after_first = raw.read_text(encoding="utf-8").count("\n")
            second = predict_all(fresh=False, **kwargs)
            self.assertEqual(lines_after_first, 2)
            self.assertEqual(raw.read_text(encoding="utf-8").count("\n"), 2)
            self.assertEqual([p["predicted"] for p in first], [10.0, 10.0])
            self.assertEqual([p["predicted"] for p in second], [10.0, 10.0])


class StopReasonModel:
    name = "refuser"

    def read_image(self, image_path, prompt):
        return ModelReply(text="", raw={"stop_reason": "refusal"}, stop_reason="refusal")


class NoCredentialsModel:
    name = "nocreds"

    def read_image(self, image_path, prompt):
        raise CredentialsError("no key")


class StopReasonAndCredentialsTests(unittest.TestCase):
    labels = [{"image": "a.png", "base_id": 0, "condition": "clean", "true_value": 10.0}]

    def _run(self, model, tmp):
        return predict_all(
            model=model, labels=self.labels, images_dir=Path(tmp),
            raw_path=Path(tmp) / "raw.jsonl", prompt="p", max_retries=2, backoff_s=0,
            fresh=True, log=lambda m: None, sleep=lambda s: None,
        )

    def test_refusal_is_recorded_as_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            preds = self._run(StopReasonModel(), tmp)
            self.assertEqual(preds[0]["error"], "stop_reason=refusal")
            self.assertIsNone(preds[0]["predicted"])

    def test_missing_credentials_stops_the_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(CredentialsError):
                self._run(NoCredentialsModel(), tmp)


class ReportTests(unittest.TestCase):
    def test_writes_markdown_and_csv(self):
        preds = [pred(10, 11, "clean"), pred(10, 30, "blur", image="bad.png")]
        annotate(preds, 2)
        summary = summarize(preds, 2)
        failures = worst_failures(preds, 5)
        meta = {"model": "mock", "adapter": "mock", "dataset_images": 2, "seed": 42, "run_at": "now"}
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            write_report(summary, failures, preds, out, meta)
            md = (out / "report.md").read_text(encoding="utf-8")
            self.assertIn("## Overall", md)
            self.assertIn("bad.png", md)
            self.assertTrue((out / "report.csv").exists())
            self.assertTrue((out / "predictions.csv").exists())


if __name__ == "__main__":
    unittest.main()
