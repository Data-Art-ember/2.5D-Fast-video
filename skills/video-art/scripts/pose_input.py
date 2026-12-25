"""Feed the same measured samples to the scene and an actor-specific ablation."""

from functools import lru_cache
from pathlib import Path
import json
import numpy as np


@lru_cache(None)
def track(path, animal):
    with np.load(path, allow_pickle=False) as data:
        a = data["points" if animal else "xyz"]
        t = data["time"]
    if (
        a.ndim != 3
        or a.shape[2] not in (2, 3)
        or a.shape[1] < 2
        or len(a) < 8
        or t.shape != (len(a),)
        or not np.isfinite(t).all()
        or not np.isfinite(a).all()
        or not (np.diff(t) > 0).all()
        or not np.ptp(a, axis=0).max()
    ):
        raise ValueError("Invalid motion samples")
    return t - t[0], a


@lru_cache(None)
def builtin(source):
    if source == "visitor":
        from videoart.visitors import visitor_cycle

        return visitor_cycle()
    from videoart import profile

    return profile(source)[0]


def sample(actor, t):
    source = actor["sources"][0]
    u = (t - actor["start"]) * actor.get("rate", 1)
    if source in ("adult", "child", "lamp"):
        return builtin(source)(u)
    if source == "visitor":
        return builtin(source)(u, 1, 1)
    times, points = track(source, actor["kind"] == "animal")
    i = int(np.clip(np.searchsorted(times, u), 1, len(times) - 1))
    f = np.clip((u - times[i - 1]) / (times[i] - times[i - 1]), 0, 1)
    return points[i - 1] * (1 - f) + points[i] * f


def draw(frame, t, actors):
    return frame(
        t, {a["id"]: sample(a, t) for a in actors if a["start"] <= t < a["end"]}
    )


def probe(frame, actors):
    for a in actors:
        t, other = a["probe"]
        if not all(a["start"] <= s < a["end"] for s in (t, other)):
            raise ValueError("Probe outside actor interval")
        poses = {b["id"]: sample(b, t) for b in actors if b["start"] <= t < b["end"]}

        def pixels():
            return np.array(frame(t, poses)).copy()

        first = pixels()
        if not np.array_equal(first, pixels()):
            raise ValueError("Non-repeatable frame at probe")
        poses[a["id"]] = sample(a, other)
        h, w = first.shape[:2]
        x, y, r, b = np.rint(np.asarray(a["box"]) * [w, h, w, h]).astype(int)
        if np.array_equal(first[y:b, x:r], pixels()[y:b, x:r]):
            raise ValueError("Pose has no visible effect: " + a["id"])
