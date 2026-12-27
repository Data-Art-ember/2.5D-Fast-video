"""Feed the same measured samples to the scene and an actor-specific ablation."""

from functools import lru_cache
from pathlib import Path
from videoart.kinematics import at
import numpy as np


def track(path, animal):
    path = Path(path).absolute()
    stat = path.stat()
    return _track(path, animal, stat.st_mtime_ns, stat.st_size)[0]


@lru_cache(128)
def _track(path, animal, mtime, size):
    with np.load(path, allow_pickle=False) as data:
        a = data["points" if animal else "xyz"]
        t = data["time"]
        info = (
            str(data["solver"].item()) if "solver" in data else "",
            bool(data["legs"].item()) if "legs" in data else None,
        )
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
    return (t - t[0], a), info


def metadata(path):
    path = Path(path).absolute()
    stat = path.stat()
    return _track(path, False, stat.st_mtime_ns, stat.st_size)[1]


@lru_cache(None)
def builtin(source):
    if source == "visitor":
        from videoart.visitors import visitor_cycle

        return visitor_cycle()
    from videoart import profile

    return profile(source)[0]


def sample(actor, t):
    if actor.get("driver") == "plate":
        from videoart.footage import footage

        clip = footage(actor["motion_file"])
        index = clip.index_at(actor, t)
        if actor.get("plate_layout") == "matte":
            return clip.sample(index, matte=footage(actor["matte_file"]))
        return clip.sample(index, packed=actor.get("plate_layout") == "packed")
    source = actor["sources"][0]
    u = (t - actor["start"]) * actor.get("rate", 1)
    if source in ("adult", "child"):
        return builtin(source)(u + actor.get("offset", 0))
    if source == "lamp":
        return builtin(source)(u)
    if source == "visitor":
        return builtin(source)(u, 1, actor.get("height_px", 1), actor.get("offset", 0))
    times, points = track(source, actor["kind"] == "animal" or actor.get("driver") == "pencil")
    if not -1e-9 <= u <= times[-1] + 1e-9:
        raise ValueError("Motion sample outside track time: " + actor["id"])
    return at(times, points, np.clip(u, 0, times[-1]))


def draw(frame, t, actors):
    return frame(
        t, {a["id"]: sample(a, t) for a in actors if a["start"] <= t < a["end"]}
    )


def probe(frame, actors, *, production=False):
    """Return changed pixel counts in the actor box. This is not a visual verdict."""
    report = {}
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
        original = poses[a["id"]]
        alternate = sample(a, other)
        poses[a["id"]] = alternate
        plate = a.get("driver") == "plate"
        if plate:
            # A single shot can contain several performers. Probe the shared
            # footage once per box, without claiming an independent joint test.
            for actor in actors:
                if (
                    actor["id"] in poses
                    and actor.get("driver") == "plate"
                    and actor["motion_file"] == a["motion_file"]
                    and actor.get("matte_file") == a.get("matte_file")
                    and actor["start"] == a["start"]
                    and actor.get("rate", 1) == a.get("rate", 1)
                    and actor.get("start_frame", 0) == a.get("start_frame", 0)
                ):
                    poses[actor["id"]] = alternate
        h, w = first.shape[:2]
        x, y, r, b = np.rint(np.asarray(a["box"]) * [w, h, w, h]).astype(int)
        counts = report[a["id"]] = {}

        def changed(name):
            delta = np.abs(first[y:b, x:r].astype(float) - pixels()[y:b, x:r])
            if delta.ndim == 3:
                delta = delta.max(axis=2)
            counts[name] = int(np.count_nonzero(delta > (2 if production else 0)))
            if counts[name] < (2 if production else 1):
                raise ValueError("Pose has no visible effect: " + a["id"] + ": " + name)

        changed("plate_region" if plate else "whole")
        if plate:
            continue

        groups = a.get("joint_groups")
        if (
            isinstance(original, np.ndarray)
            and original.shape == (64, 3)
            and a.get("walking")
            and a.get("kind") != "animal"
            and (production or metadata(a["sources"][0])[1] is not False)
        ):
            if groups is not None and (not isinstance(groups, dict) or not groups):
                raise ValueError("Invalid joint_groups: " + a["id"])
            groups = {
                **(groups or {}),
                "right_leg": [56, 57, 58],
                "left_leg": [60, 61, 62],
            }
        if groups is not None:
            if (
                not isinstance(original, np.ndarray)
                or original.ndim != 2
                or not isinstance(groups, dict)
                or not groups
            ):
                raise ValueError("Invalid joint_groups: " + a["id"])
            for name, indices in groups.items():
                if (
                    not isinstance(name, str)
                    or not name
                    or name == "whole"
                    or not isinstance(indices, list)
                    or not indices
                    or any(
                        type(i) is not int or i < 0 or i >= len(original)
                        for i in indices
                    )
                    or len(set(indices)) != len(indices)
                ):
                    raise ValueError("Invalid joint_groups: " + a["id"])
                if np.array_equal(original[indices], alternate[indices]):
                    raise ValueError(
                        "Joint group has no change at probe: " + a["id"] + ": " + name
                    )
                poses[a["id"]] = original.copy()
                poses[a["id"]][indices] = alternate[indices]
                changed(name)
    return report
