"""Image-space offsets for masked branch tips and wet contact events. Seconds, pixels."""

import numpy as np
from math import sin, cos, exp


def canopy(mask, tips, *, seed=0, wind_speed=950.0, direction=1):
    """tips: (x,y,radius_x,radius_y,flex_px,response_Hz). Zero mask protects all layers."""
    m = np.asarray(mask, "f")
    if (
        m.ndim != 2
        or not np.isfinite(m).all()
        or m.min() < 0
        or m.max() > 1
        or wind_speed <= 0
    ):
        raise ValueError("Expected finite H x W mask in [0,1], positive speed")
    h, w = m.shape
    rng = np.random.default_rng(seed)
    patches = []
    total = np.zeros_like(m)
    for x, y, rx, ry, flex, hz in tips:
        if min(rx, ry, hz) <= 0 or flex < 0 or not (0 <= x < w and 0 <= y < h):
            raise ValueError("Invalid tip or radius")
        box = np.s_[
            max(0, int(y - ry)) : min(h, int(y + ry) + 1),
            max(0, int(x - rx)) : min(w, int(x + rx) + 1),
        ]
        Y, X = np.mgrid[box]
        fall = np.maximum(0, 1 - ((X - x) / rx) ** 2 - ((Y - y) / ry) ** 2) ** 2
        total[box] += fall
        lag = (x if direction >= 0 else w - x) / wind_speed + rng.uniform(0, 0.25)
        patches.append(
            (box, fall * m[box] * flex, 2 * np.pi * hz, lag, rng.uniform(0, 2 * np.pi))
        )

    def displacement(t, gust=lambda _: 0.0, strength=1.0):
        dx = np.zeros_like(m)
        dy = np.zeros_like(m)
        for box, k, f, lag, p in patches:
            z = t - lag
            pulse = gust(z)
            amp = strength * k / np.maximum(1, total[box])
            dx[box] += (
                direction
                * amp
                * (pulse + 0.52 * sin(f * z + p) + 0.19 * sin(1.64 * f * z + p))
            )
            dy[box] += amp * (0.36 * pulse + 0.51 * sin(f * z + p - 0.75))
        return dx, dy

    return displacement


def rain_contact(at, origin, floor, *, seed=0, kind="petal", speed=420.0, drift=14.0):
    """One rain hit at a world anchor projected into the shot. Use the returned point for rings."""
    x, y = origin
    if floor <= y or speed <= 0 or kind not in ("petal", "drip"):
        raise ValueError("Choose a lower surface, positive speed and petal or drip")
    rng = np.random.default_rng(seed)
    delay = rng.uniform(0.07, 0.22)
    vx = rng.uniform(-drift, drift) if kind == "petal" else 0
    rate = rng.uniform(4, 7)
    tau = 0.24 if kind == "petal" else 0.11

    def depth(s):
        return speed * (s - tau * (1 - exp(-s / tau)))

    lo, hi = 0, tau + (floor - y) / speed
    for _ in range(36):
        mid = (lo + hi) / 2
        if depth(mid) < floor - y:
            lo = mid
        else:
            hi = mid

    def state(t):
        age = t - at
        if age < 0:
            return None
        s = min(max(age - delay, 0), hi)
        hit = age - delay - hi
        flutter = (
            (6 * sin(rate * s) + 3 * sin(2.3 * rate * s)) * speed / 420
            if kind == "petal"
            else 0.0
        )
        return dict(
            x=x + vx * s + flutter,
            y=floor if hit >= 0 else y + depth(s),
            angle=0 if kind == "drip" or hit >= 0 else 65 * sin(rate * s) + 44,
            phase="settled" if hit >= 0 else "fall" if age >= delay else "strike",
            splash=max(0, 1 - age / 0.1),
            hit_age=hit,
            ring=max(0, 1 - hit / 0.35) if hit >= 0 else 0.0,
        )

    return state


def leaf_drips(tips, duration, seed=0):
    """Each tip is (x,y,water_y). Return visible events in source pixels."""
    if duration <= 0 or not np.isfinite(duration):
        raise ValueError("Positive duration required")
    rng = np.random.default_rng(seed)
    events = []
    for x, y, water in tips:
        if not np.isfinite([x,y,water]).all() or water <= y:
            raise ValueError("Map each leaf to water below it")
        start = rng.uniform(.1, 3.6)
        while start < duration:
            fall = np.sqrt((water-y)/1120)
            dx = rng.uniform(-13, 7)*fall
            events.append((start, x, y, water, fall, dx))
            start += rng.uniform(2.1, 5.4)

    def sample(t):
        for start, x, y, water, fall, dx in events:
            age = t-start
            if age < -2 or age >= fall+1.54:
                continue
            f = np.clip(age/fall, 0, 1)
            hit = age-fall
            rings = []
            for delay, gain in [(0,1),(.19,.6)]:
                u = (hit-delay)/1.35
                if 0 <= u < 1:
                    rings.append((2+42*u**.75, gain*(1-u)**1.6))
            yield dict(x=x+dx*f,y=y+(water-y)*f*f,bead=max(0,1+age/2) if age<0 else 0,
                       phase="grow" if age<0 else "fall" if hit<0 else "water",
                       rings=rings)
    return sample
