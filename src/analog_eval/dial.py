"""Render round analog meter dials whose needle sits at a known value."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

FACE_COLOURS = [(246, 242, 228), (236, 240, 232), (240, 236, 224)]
NEEDLE_COLOURS = [(200, 30, 30), (25, 25, 25)]
UNITS = ["psi", "bar", "kPa", "%"]
NEEDLE_STYLES = ("plain", "counterweight")


@dataclass(frozen=True)
class DialSpec:
    image_size: int = 512
    scale_min: float = 0.0
    scale_max: float = 100.0
    value_step: float = 1.0
    sweep_degrees: float = 270.0
    start_angle: float = -135.0  # degrees clockwise from 12 o'clock
    major_step: float = 10.0
    minor_step: float = 2.0
    supersample: int = 2


def value_to_angle(value: float, spec: DialSpec) -> float:
    """Map a scale value to a needle angle (degrees clockwise from 12 o'clock)."""
    frac = (value - spec.scale_min) / (spec.scale_max - spec.scale_min)
    return spec.start_angle + frac * spec.sweep_degrees


def _polar(cx: float, cy: float, radius: float, angle_deg: float) -> tuple[float, float]:
    a = math.radians(angle_deg)
    return cx + radius * math.sin(a), cy - radius * math.cos(a)


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for name in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def random_value(spec: DialSpec, rng: random.Random) -> float:
    """Draw a true value on the scale grid, e.g. 0, 1, ..., 100 for the defaults."""
    steps = round((spec.scale_max - spec.scale_min) / spec.value_step)
    return spec.scale_min + rng.randint(0, steps) * spec.value_step


def render_dial(
    value: float, spec: DialSpec, rng: random.Random, needle_style: str = "plain"
) -> Image.Image:
    """Render one dial with the needle at `value`. Cosmetic choices come from `rng`.

    needle_style "plain" is a straight needle with a short tail. "counterweight" is the
    design of most real Bourdon gauges: a long thin pointer plus a short, broad wedge on
    the opposite side that balances it. The wedge is not the reading.
    """
    if not spec.scale_min <= value <= spec.scale_max:
        raise ValueError(f"value {value} outside scale [{spec.scale_min}, {spec.scale_max}]")
    if needle_style not in NEEDLE_STYLES:
        raise ValueError(f"unknown needle_style {needle_style!r}; use one of {NEEDLE_STYLES}")

    face = rng.choice(FACE_COLOURS)
    needle_colour = rng.choice(NEEDLE_COLOURS)
    unit = rng.choice(UNITS)

    # Draw at supersampled resolution, then downscale for smooth edges.
    s = spec.image_size * spec.supersample
    c = s / 2
    r = s * 0.46
    img = Image.new("RGB", (s, s), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    bezel = s * 0.02
    draw.ellipse([c - r - bezel, c - r - bezel, c + r + bezel, c + r + bezel], fill=(60, 60, 60))
    draw.ellipse([c - r, c - r, c + r, c + r], fill=face)

    label_font = load_font(int(s * 0.05))
    unit_font = load_font(int(s * 0.035))

    n_minor = round((spec.scale_max - spec.scale_min) / spec.minor_step)
    for i in range(n_minor + 1):
        v = spec.scale_min + i * spec.minor_step
        angle = value_to_angle(v, spec)
        k = (v - spec.scale_min) / spec.major_step
        is_major = abs(k - round(k)) < 1e-9
        if is_major:
            p_in, p_out = _polar(c, c, r * 0.86, angle), _polar(c, c, r * 0.98, angle)
            draw.line([p_in, p_out], fill=(30, 30, 30), width=max(1, int(s * 0.008)))
            lx, ly = _polar(c, c, r * 0.70, angle)
            draw.text((lx, ly), f"{v:g}", font=label_font, fill=(30, 30, 30), anchor="mm")
        else:
            p_in, p_out = _polar(c, c, r * 0.92, angle), _polar(c, c, r * 0.98, angle)
            draw.line([p_in, p_out], fill=(60, 60, 60), width=max(1, int(s * 0.004)))

    needle_angle = value_to_angle(value, spec)
    tip = _polar(c, c, r * 0.80, needle_angle)
    if needle_style == "plain":
        tail = _polar(c, c, -r * 0.12, needle_angle)
        draw.line([tail, tip], fill=needle_colour, width=max(2, int(s * 0.012)))
    else:
        draw.line([(c, c), tip], fill=needle_colour, width=max(2, int(s * 0.008)))
        back = needle_angle + 180
        # Broad wedge pointing away from the reading, out to 0.32 r.
        wedge = [_polar(c, c, s * 0.02, back - 90), _polar(c, c, r * 0.32, back - 13),
                 _polar(c, c, r * 0.34, back), _polar(c, c, r * 0.32, back + 13),
                 _polar(c, c, s * 0.02, back + 90)]
        draw.polygon(wedge, fill=needle_colour)
    hub = s * 0.035
    draw.ellipse([c - hub, c - hub, c + hub, c + hub], fill=needle_colour)

    draw.text((c, c + r * 0.40), unit, font=unit_font, fill=(80, 80, 80), anchor="mm")

    return img.resize((spec.image_size, spec.image_size), Image.LANCZOS)
