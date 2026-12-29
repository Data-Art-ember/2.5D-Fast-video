"""Single subject, flat screen from frame one. Use RGB after decoding."""

import numpy as np
from PIL import Image

COLORS = {"green": (0, 255, 0), "blue": (0, 0, 255)}


def start(image, size, screen):
    if "A" not in image.getbands():
        raise ValueError("Supply an isolated RGBA cutout for V10")
    box = image.getchannel("A").getbbox()
    if (
        not box
        or box == (0, 0, *image.size)
        and image.getchannel("A").getextrema()[0] == 255
    ):
        raise ValueError("Check cutout transparency")
    actor = image.crop(box).convert("RGBA")
    w, h = size
    scale = min(0.64 * h / actor.height, 0.76 * w / actor.width)
    actor = actor.resize(
        tuple(max(1, round(x * scale)) for x in actor.size), Image.Resampling.LANCZOS
    )
    bg = Image.new("RGB", size, COLORS[screen])
    bg.paste(actor, ((w - actor.width) // 2, (h - actor.height) // 2), actor)
    return bg


def key(rgb, screen, low=18, high=112):
    """Initial mask only. Calibrate against screen and costume samples."""
    if not 0 <= low < high <= 255:
        raise ValueError("Bad screen thresholds")
    r, g, b = rgb.astype("f").transpose(2, 0, 1)
    selected, other = {"green": (g, b), "blue": (b, g)}[screen]
    delta = selected - np.maximum(r, other)
    return (255 * np.clip((high - delta) / (high - low), 0, 1)).round().astype("uint8")
