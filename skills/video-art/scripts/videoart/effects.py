"""Render one counterfactual frame without changing the project or a worker's normal state."""

from contextlib import contextmanager
from contextvars import ContextVar

EFFECTS = ("wind", "reeds", "clouds", "steam", "matsynth", "synth6k")
PHYSIKA = {"cloth": "cloth", "incense": "incense", "flame": "lamp", "liquid": "water"}
LOCAL = {"cloth": "cloth.panel", "incense": "smoke", "flame": "fire", "liquid": "Water"}
ALL_EFFECTS = (*EFFECTS, *PHYSIKA)
_off = ContextVar("videoart_disabled", default=None)


def gain(effect):
    """Read at draw time, never while constructing a cached texture."""
    if effect not in ALL_EFFECTS:
        raise ValueError("Unknown effect: " + str(effect))
    return float(_off.get() != effect)


@contextmanager
def muted(effect):
    gain(effect)
    token = _off.set(effect)
    try:
        yield
    finally:
        _off.reset(token)
