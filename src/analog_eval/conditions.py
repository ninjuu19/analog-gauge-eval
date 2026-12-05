"""Image condition variations applied to a clean rendered dial.

Each function takes (image, rng) and returns (image, params), where params is a
short human-readable string recorded in labels.csv for later analysis.
"""

from __future__ import annotations

import random
from collections.abc import Callable

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

CONDITIONS = (
    "clean", "glare", "blur", "rotation", "perspective", "low_light", "low_contrast",
    "counterweight",
)

# Conditions that change how the dial is drawn rather than the photo of it. The dataset
# renders these from scratch with the given needle style (same face, same value); the
# image transform is then a no-op.
RENDER_CONDITIONS = {"counterweight": "counterweight"}

WHITE = (255, 255, 255)


def _clean(img: Image.Image, rng: random.Random) -> tuple[Image.Image, str]:
    return img.copy(), ""


def _glare(img: Image.Image, rng: random.Random) -> tuple[Image.Image, str]:
    """Soft bright spot of light laid over the dial."""
    w, h = img.size
    cx = w * rng.uniform(0.25, 0.75)
    cy = h * rng.uniform(0.20, 0.60)
    radius = w * rng.uniform(0.12, 0.22)
    strength = rng.uniform(0.55, 0.90)

    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).ellipse(
        [cx - radius, cy - radius, cx + radius, cy + radius], fill=int(255 * strength)
    )
    mask = mask.filter(ImageFilter.GaussianBlur(radius * 0.6))
    out = Image.composite(Image.new("RGB", (w, h), WHITE), img, mask)
    return out, f"cx={cx:.0f};cy={cy:.0f};radius={radius:.0f};strength={strength:.2f}"


def _blur(img: Image.Image, rng: random.Random) -> tuple[Image.Image, str]:
    sigma = rng.uniform(2.0, 3.0)
    return img.filter(ImageFilter.GaussianBlur(radius=sigma)), f"sigma={sigma:.2f}"


def _rotation(img: Image.Image, rng: random.Random) -> tuple[Image.Image, str]:
    """In-plane rotation of the whole photo (camera tilt). The dial face stays round,
    so the true reading is unchanged; the needle is simply at a different image angle."""
    angle = rng.uniform(8.0, 18.0) * rng.choice([-1, 1])
    out = img.rotate(angle, resample=Image.BICUBIC, fillcolor=WHITE)
    return out, f"angle_deg={angle:.1f}"


def _perspective_coeffs(
    out_quad: list[tuple[float, float]], in_quad: list[tuple[float, float]]
) -> list[float]:
    """Coefficients for Image.transform(PERSPECTIVE), which maps each output pixel back
    to an input pixel: solves the 8 unknowns from 4 point correspondences."""
    a, b = [], []
    for (x, y), (u, v) in zip(out_quad, in_quad):
        a.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        b.append(u)
        a.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        b.append(v)
    return np.linalg.solve(np.array(a, dtype=float), np.array(b, dtype=float)).tolist()


def _perspective(img: Image.Image, rng: random.Random) -> tuple[Image.Image, str]:
    """Camera looking at the gauge from one side: the far edge of the image shrinks.
    The needle still points at the same scale mark, so the true reading is unchanged;
    the dial just appears as an ellipse with foreshortened angles."""
    w, h = img.size
    side = rng.choice(["left", "right", "top", "bottom"])
    squeeze = rng.uniform(0.70, 0.85)  # length of the far edge relative to the near edge
    dx, dy = w * (1 - squeeze) / 2, h * (1 - squeeze) / 2
    tl, tr, br, bl = (0, 0), (w, 0), (w, h), (0, h)
    if side == "right":
        tr, br = (w, dy), (w, h - dy)
    elif side == "left":
        tl, bl = (0, dy), (0, h - dy)
    elif side == "top":
        tl, tr = (dx, 0), (w - dx, 0)
    else:
        bl, br = (dx, h), (w - dx, h)
    coeffs = _perspective_coeffs([tl, tr, br, bl], [(0, 0), (w, 0), (w, h), (0, h)])
    out = img.transform((w, h), Image.PERSPECTIVE, coeffs, Image.BICUBIC, fillcolor=WHITE)
    return out, f"far_side={side};squeeze={squeeze:.2f}"


def _low_light(img: Image.Image, rng: random.Random) -> tuple[Image.Image, str]:
    factor = rng.uniform(0.25, 0.40)
    dark = ImageEnhance.Brightness(img).enhance(factor)
    noise_rng = np.random.default_rng(rng.randrange(2**32))
    arr = np.asarray(dark, dtype=np.float32)
    arr = arr + noise_rng.normal(0.0, 4.0, arr.shape)
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    return out, f"brightness={factor:.2f}"


def _low_contrast(img: Image.Image, rng: random.Random) -> tuple[Image.Image, str]:
    factor = rng.uniform(0.40, 0.55)
    return ImageEnhance.Contrast(img).enhance(factor), f"contrast={factor:.2f}"


_TRANSFORMS: dict[str, Callable[[Image.Image, random.Random], tuple[Image.Image, str]]] = {
    "clean": _clean,
    "glare": _glare,
    "blur": _blur,
    "rotation": _rotation,
    "perspective": _perspective,
    "low_light": _low_light,
    "low_contrast": _low_contrast,
    "counterweight": lambda img, rng: (img.copy(), "needle=counterweight"),
}


def apply_condition(
    img: Image.Image, condition: str, rng: random.Random
) -> tuple[Image.Image, str]:
    fn = _TRANSFORMS.get(condition)
    if fn is None:
        raise ValueError(f"Unknown condition {condition!r}; known: {sorted(_TRANSFORMS)}")
    return fn(img, rng)
