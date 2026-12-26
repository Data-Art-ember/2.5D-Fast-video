"""Bend isolated heads or traced mesh vertices around fixed roots. No full-plate warp."""

from dataclasses import replace

import numpy as np

from .effects import gain
from .grain import Grain


class Reeds:
    def __init__(
        self,
        roots,
        lengths,
        width,
        air,
        seconds,
        *,
        start=0.0,
        seed=32,
        breeze=0.009,
        force=0.075,
    ):
        if (
            not np.isfinite((width, seconds, start, breeze, force)).all()
            or min(breeze, force) < 0
        ):
            raise ValueError("Check stem time, scale and force")
        # Keep only the shot's clock in the spring cache, including pre-roll.
        self.start = start
        self.sign = np.sign(air.speed)
        gusts = [
            replace(g, peak=g.peak - start)
            for g in air.gusts
            if -3 - g.crossing - 6 * g.width
            <= g.peak - start
            <= seconds + g.crossing + 6 * g.width
        ]
        self.spring = Grain(
            roots,
            lengths,
            width,
            gusts,
            seconds,
            seed=seed,
            breeze=breeze * self.sign,
            gain=force * air.boost / 0.52,
        )
        if not np.isfinite(self.spring.L).all():
            raise ValueError("Nonfinite reed lengths")
        self.indices = np.arange(len(roots))
        rng = np.random.default_rng(seed)
        self.lean = rng.uniform(0.75, 1.14, len(roots))
        self.delay = rng.uniform(0.01, 0.18, len(roots))
        self.frequency = rng.uniform(3.0, 5.9, len(roots))
        self.phase = rng.uniform(0.0, 2 * np.pi, len(roots))
        self.flutter = breeze if self.sign or (gusts and air.boost) else 0.0

    def angles(self, t):
        """Per-stalk bend and seed-head lag (radians) for either CPU or GPU."""
        u = t - self.start
        if not -1e-8 <= u <= self.spring.seconds + 1e-8:
            raise ValueError("Time outside reed shot")

        def sample(lag):
            frame = np.clip((u - self.delay - lag) * 60, 0, len(self.spring.angles) - 1)
            i = frame.astype(int)
            a = self.spring.angles
            return (1 - frame + i) * a[i, self.indices] + (frame - i) * a[
                np.minimum(i + 1, len(a) - 1), self.indices
            ]

        stem = sample(0)
        flutter = self.flutter * (
            0.78 * np.sin(t * self.frequency + self.phase)
            + 0.33 * np.sin(t * 0.54 * self.frequency + 1.3 * self.phase)
        )
        amount = gain("reeds") * gain("wind")
        return amount * (self.lean * stem + flutter), amount * (
            0.72 * (stem - sample(0.135)) + 0.5 * flutter
        )

    def bend(self, vertices, t):
        """N stems x K traced points x XY, in the same space as roots. Project last."""
        root = self.spring.roots[:, None, :]
        p = np.asarray(vertices, "f")
        if (
            p.ndim != 3
            or p.shape[0] != len(root)
            or p.shape[2] != 2
            or not np.isfinite(p).all()
        ):
            raise ValueError("Expected finite N x K x 2 traced vertices")
        stem, lag = self.angles(t)
        x, y = (p - root).transpose(2, 0, 1)
        q = np.clip(-y / self.spring.L[:, None], 0, 1)
        head = np.clip((q - 0.53) / 0.47, 0, 1)
        angle = stem[:, None] * q * (1.55 - 0.55 * q) + lag[:, None] * head**2 * (
            3 - 2 * head
        )
        a, b = np.sin(angle), np.cos(angle) - 1
        return p + np.stack((b * x - a * y, b * y + a * x), axis=2).astype("f")
