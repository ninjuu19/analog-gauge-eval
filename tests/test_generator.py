"""Tests for the dial generator, condition variations and dataset writer."""

import csv
import math
import random
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402
from PIL import Image, ImageStat  # noqa: E402

from analog_eval.conditions import CONDITIONS, RENDER_CONDITIONS, apply_condition  # noqa: E402
from analog_eval.dataset import LABEL_FIELDS, generate_dataset  # noqa: E402
from analog_eval.dial import (  # noqa: E402
    FACE_COLOURS,
    NEEDLE_COLOURS,
    DialSpec,
    random_value,
    render_dial,
    value_to_angle,
)

# One scale unit is 270/100 = 2.7 degrees, so 1.5 degrees is a bit over half a unit.
ANGLE_TOLERANCE_DEG = 1.5


def needle_colour_for(rng_seed):
    """Replay the cosmetic draws render_dial makes, to know the needle colour."""
    rng = random.Random(rng_seed)
    rng.choice(FACE_COLOURS)
    return rng.choice(NEEDLE_COLOURS)


def measured_needle_angle(img: Image.Image, colour, ring=(0.15, 0.50)) -> float:
    """Needle direction read back from the pixels, in degrees clockwise from 12 o'clock.

    Uses only pixels of the needle colour in a ring between the hub and the scale
    labels, so ticks, numbers, the hub and the unit text are ignored."""
    arr = np.asarray(img.convert("RGB"), dtype=np.int16)
    h, w, _ = arr.shape
    face_radius = w * 0.46
    ys, xs = np.mgrid[0:h, 0:w]
    dx, dy = xs - w / 2, ys - h / 2
    dist = np.hypot(dx, dy)
    colour_match = np.all(np.abs(arr - np.array(colour)) < 30, axis=2)
    mask = colour_match & (dist > ring[0] * face_radius) & (dist < ring[1] * face_radius)
    if mask.sum() < 20:
        raise AssertionError("needle pixels not found")
    return math.degrees(math.atan2(dx[mask].sum(), -dy[mask].sum()))


def angle_diff(a: float, b: float) -> float:
    return abs((a - b + 180) % 360 - 180)


class DialTests(unittest.TestCase):
    def test_angle_endpoints_and_midpoint(self):
        spec = DialSpec()
        self.assertAlmostEqual(value_to_angle(0, spec), -135)
        self.assertAlmostEqual(value_to_angle(50, spec), 0)
        self.assertAlmostEqual(value_to_angle(100, spec), 135)

    def test_render_is_deterministic_for_same_seed(self):
        spec = DialSpec(image_size=128)
        a = render_dial(30, spec, random.Random("same"))
        b = render_dial(30, spec, random.Random("same"))
        self.assertEqual(a.size, (128, 128))
        self.assertEqual(a.tobytes(), b.tobytes())

    def test_value_outside_scale_is_rejected(self):
        with self.assertRaises(ValueError):
            render_dial(101, DialSpec(), random.Random(0))

    def test_random_value_is_on_the_grid(self):
        spec = DialSpec(value_step=1)
        values = {random_value(spec, random.Random(seed)) for seed in range(3000)}
        self.assertTrue(all(0 <= v <= 100 and v == int(v) for v in values))
        self.assertEqual(min(values), 0)    # both ends of the scale are reachable
        self.assertEqual(max(values), 100)

    def test_needle_points_at_the_true_value(self):
        """The rendered needle must point where value_to_angle says, for both needle colours."""
        spec = DialSpec(image_size=256)
        for seed in ("a", "b", "c", "d"):
            colour = needle_colour_for(seed)
            for value in (0, 13, 50, 77, 100):
                img = render_dial(value, spec, random.Random(seed))
                measured = measured_needle_angle(img, colour)
                expected = value_to_angle(value, spec)
                self.assertLess(
                    angle_diff(measured, expected), ANGLE_TOLERANCE_DEG,
                    f"seed={seed} value={value}: needle at {measured:.1f}, expected {expected:.1f}",
                )


    def test_counterweight_pointer_and_wedge(self):
        """Counterweight style: the thin pointer (outer ring) is at the true value and the
        broad wedge (inner ring) points the opposite way. Rendered at 512 px because the
        thin pointer is only about 2 px wide at 256 px."""
        spec = DialSpec(image_size=512)
        for seed in ("a", "b", "c", "d"):
            colour = needle_colour_for(seed)
            for value in (0, 13, 50, 77, 100):
                img = render_dial(value, spec, random.Random(seed), needle_style="counterweight")
                expected = value_to_angle(value, spec)
                pointer = measured_needle_angle(img, colour, ring=(0.40, 0.58))
                wedge = measured_needle_angle(img, colour, ring=(0.12, 0.30))
                self.assertLess(angle_diff(pointer, expected), ANGLE_TOLERANCE_DEG, f"{seed} {value}")
                self.assertLess(angle_diff(wedge, expected + 180), 5.0, f"{seed} {value}")

    def test_unknown_needle_style_raises(self):
        with self.assertRaises(ValueError):
            render_dial(10, DialSpec(image_size=64), random.Random(0), needle_style="arrow")


class ConditionTests(unittest.TestCase):
    def setUp(self):
        self.base = render_dial(40, DialSpec(image_size=128), random.Random(1))

    def test_every_condition_keeps_size_and_mode(self):
        for cond in CONDITIONS:
            img, _ = apply_condition(self.base, cond, random.Random(2))
            self.assertEqual(img.size, self.base.size, cond)
            self.assertEqual(img.mode, "RGB", cond)

    def test_every_other_condition_changes_the_image(self):
        for cond in CONDITIONS:
            if cond == "clean" or cond in RENDER_CONDITIONS:
                continue  # render conditions change the drawing; checked in the dataset test
            img, params = apply_condition(self.base, cond, random.Random(5))
            self.assertNotEqual(img.tobytes(), self.base.tobytes(), cond)
            self.assertTrue(params, cond)

    def test_perspective_shrinks_the_far_side(self):
        """On a solid black frame, the far edge keeps `squeeze` of its length and the
        near edge stays full length (the rest is white fill)."""
        size = 200
        black = Image.new("RGB", (size, size), (0, 0, 0))

        def dark_length(arr, side, at_far):
            edge = {"left": arr[:, 1], "right": arr[:, -2], "top": arr[1, :], "bottom": arr[-2, :]}
            opposite = {"left": "right", "right": "left", "top": "bottom", "bottom": "top"}
            return int(edge[side if at_far else opposite[side]].sum())

        seen = set()
        for seed in range(40):
            img, params = apply_condition(black, "perspective", random.Random(seed))
            fields = dict(p.split("=") for p in params.split(";"))
            side, squeeze = fields["far_side"], float(fields["squeeze"])
            arr = np.asarray(img.convert("L")) < 128
            far, near = dark_length(arr, side, True), dark_length(arr, side, False)
            self.assertGreaterEqual(near, size - 3, params)
            self.assertAlmostEqual(far / size, squeeze, delta=0.03, msg=params)
            seen.add(side)
        self.assertEqual(seen, {"left", "right", "top", "bottom"})

    def test_clean_is_unchanged(self):
        img, params = apply_condition(self.base, "clean", random.Random(0))
        self.assertEqual(img.tobytes(), self.base.tobytes())
        self.assertEqual(params, "")

    def test_low_contrast_reduces_spread(self):
        img, _ = apply_condition(self.base, "low_contrast", random.Random(3))
        before = ImageStat.Stat(self.base.convert("L")).stddev[0]
        after = ImageStat.Stat(img.convert("L")).stddev[0]
        self.assertLess(after, before)

    def test_unknown_condition_raises(self):
        with self.assertRaises(ValueError):
            apply_condition(self.base, "snow", random.Random(0))


class DatasetTests(unittest.TestCase):
    def test_writes_images_labels_and_preview(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = {
                "seed": 1,
                "dial": {"image_size": 128},
                "dataset": {
                    "num_base_dials": 2,
                    "images_dir": "img",
                    "labels_path": "labels/labels.csv",
                    "preview_path": "prev/sheet.png",
                },
                "conditions": ["clean", "blur"],
            }
            rows = generate_dataset(cfg, root)
            self.assertEqual(len(rows), 4)
            with (root / "labels" / "labels.csv").open(newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                self.assertEqual(reader.fieldnames, LABEL_FIELDS)
                self.assertEqual(len(list(reader)), 4)
            self.assertTrue((root / "prev" / "sheet.png").exists())
            for r in rows:
                self.assertTrue((root / "img" / r["image"]).exists())

    def test_counterweight_variant_is_the_same_dial_with_another_needle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = {
                "seed": 3,
                "dial": {"image_size": 256},
                "dataset": {"num_base_dials": 3, "images_dir": "img",
                            "labels_path": "labels.csv", "preview_path": "sheet.png"},
                "conditions": ["clean", "counterweight"],
            }
            rows = generate_dataset(cfg, root)
            by = {(r["base_id"], r["condition"]): r for r in rows}
            for base_id in range(3):
                clean, cw = by[(base_id, "clean")], by[(base_id, "counterweight")]
                self.assertEqual(clean["true_value"], cw["true_value"])
                self.assertEqual(cw["condition_params"], "needle=counterweight")
                a = np.asarray(Image.open(root / "img" / clean["image"]), dtype=np.int16)
                b = np.asarray(Image.open(root / "img" / cw["image"]), dtype=np.int16)
                changed = (np.abs(a - b).sum(axis=2) > 60).mean()
                # Only the needle differs: a small but non-zero share of pixels.
                self.assertGreater(changed, 0.002)
                self.assertLess(changed, 0.08)

    def test_label_matches_needle_in_clean_image(self):
        """labels.csv must hold the value the needle actually shows."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            seed = 7
            cfg = {
                "seed": seed,
                "dial": {"image_size": 256},
                "dataset": {
                    "num_base_dials": 6,
                    "images_dir": "img",
                    "labels_path": "labels.csv",
                    "preview_path": "sheet.png",
                },
                "conditions": ["clean"],
            }
            spec = DialSpec(image_size=256)
            for r in generate_dataset(cfg, root):
                colour = needle_colour_for(f"{seed}-{r['base_id']}-dial")
                with Image.open(root / "img" / r["image"]) as img:
                    measured = measured_needle_angle(img, colour)
                expected = value_to_angle(float(r["true_value"]), spec)
                self.assertLess(
                    angle_diff(measured, expected), ANGLE_TOLERANCE_DEG,
                    f"{r['image']}: label {r['true_value']} but needle at {measured:.1f} deg",
                )


if __name__ == "__main__":
    unittest.main()
