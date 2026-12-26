"""A single time base for wind, delay and cloud travel in reference-image pixels."""

from dataclasses import dataclass

import numpy as np
from airflow import Wind

from .effects import gain


@dataclass(frozen=True)
class WindField:
    gusts: tuple[Wind, ...]
    speed: float = 0.68
    boost: float = 0.52

    def __post_init__(self):
        object.__setattr__(self, "gusts", tuple(self.gusts))
        if not np.isfinite((self.speed, self.boost)).all() or self.boost < 0:
            raise ValueError("Use a finite signed speed and nonnegative gust gain")
        if any(
            not isinstance(g, Wind)
            or not np.isfinite((g.peak, g.width, g.crossing, g.center)).all()
            for g in self.gusts
        ):
            raise ValueError("Expected finite Wind events")

    def strength(self, t, x, lag=0):
        return gain("wind") * sum(g.pulse(t, x, lag) for g in self.gusts)

    def travel(self, t, x, *, start=0.0, lag=0.0):
        return gain("wind") * (
            self.speed * (t - start)
            + sum(
                g.shift(t, x, start=start, boost=self.boost, lag=lag)
                for g in self.gusts
            )
        )

    def edges(self, t, *, origin=0.0):
        """Shader uniform: signed travel L/R then pulse strength L/R."""
        return tuple(
            self.travel(t, x, start=origin, lag=0.41) for x in (0.0, 1.0)
        ) + tuple(self.strength(t, x, 0.18) for x in (0.0, 1.0))


def cloud_drift(air, t, bank, spill=None, *, origin=0.0, rate=1.0, lift=0.7, fall=0.45):
    """Return (dx, dy) for backwards sampling at (x-dx, y-dy) before the camera.
    Use the same origin across cuts. Mask out peaks, foreground and the skyline.
    """
    m = np.asarray(bank, "f")
    c = np.zeros_like(m) if spill is None else np.asarray(spill, "f")
    if (
        m.ndim != 2
        or not m.size
        or c.shape != m.shape
        or not np.all((m >= 0) & (c >= 0) & (m + c <= 1.00001))
    ):
        raise ValueError("Disjoint bank and spill weights, total in [0,1]")
    if (
        not np.isfinite((t, origin, rate, lift, fall)).all()
        or min(rate, lift, fall) < 0
    ):
        raise ValueError("Expected finite clock and nonnegative cloud controls")
    h, w = m.shape
    left, right, *_ = air.edges(t, origin=origin)
    shift = np.linspace(left, right, w, dtype="f")[None, :]
    y, x = np.ogrid[:h, :w]
    x = x.astype("f") * (1280 / w)
    y = y.astype("f") * (720 / h)
    shape = 0.5 + 0.5 * np.sin(0.011 * y + 0.014 * x - 0.21 * t)
    bob = 0.65 * np.sin(0.008 * x + 0.014 * y - 0.51 * t) + 0.35 * np.sin(
        0.012 * x - 0.39 * t
    )
    # Keep a cloudfall slow. Increasing the bank rate never speeds up the spill.
    amount = gain("clouds") * gain("wind")
    dx = shift * (rate * m * (1.24 + 0.33 * shape) + 0.52 * c)
    dy = (
        shift * 0.12 * rate * m
        + lift * m * bob
        + np.abs(shift) * fall * c * np.sign(t - origin)
    )
    return np.asarray(dx * amount, "f"), np.asarray(dy * amount, "f")
