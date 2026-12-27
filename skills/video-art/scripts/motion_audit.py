"""Compare the driving takes of simultaneous performers, independently of filenames."""

from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import numpy as np

from videoart.retarget import VERSION


def actor_review(root, a, plan):
    """Separate the suggested route from the evidence for a bound source."""
    from videoart.casting import route

    advisory = route(a, plan)
    source = (a.get("sources") or [None])[0]
    if a.get("driver") == "pencil" and source:
        actual = "Pencil 2D joints"
    elif a.get("driver") == "plate" and a.get("motion_file"):
        actual = (
            "isolated performance"
            if a.get("plate_layout") in ("packed", "matte")
            else "video plate"
        )
    elif a["kind"] != "human":
        actual = "animal track" if source else "needs local action"
    elif source in ("visitor", "adult", "child", "lamp"):
        actual = "stored profile " + source
    elif source and source.endswith(".npz") and (root / source).is_file():
        from pose_input import metadata

        if metadata(root / source)[0] == VERSION:
            with np.load(root / source, allow_pickle=False) as track:
                origin = (
                    "source hash present"
                    if "source_sha256" in track and str(track["source_sha256"].item())
                    else "origin unverified"
                )
            actual = "GNM solver tag, " + origin
        else:
            actual = "XYZ track, unverified solver"
    elif a.get("walking"):
        actual = "check visitor gait, otherwise measure and fit GNM"
    else:
        actual = "check matching action, otherwise MoCap and fit GNM"
    return {"id": a["id"], "route": advisory, "source": actual}


def _path(xyz, walking):
    # Compare the shape swept out by the chain, not a synchronous sequence of poses.
    joints = [56, 57, 58, 60, 61, 62] if walking else [3, 5, 9, 10, 11, 33, 34, 35]
    x = xyz[np.linspace(0, len(xyz) - 1, min(160, len(xyz)), dtype=int)]
    return (x[:, joints] - x[:, :1]).reshape(len(x), -1).astype(float)


def separation(x, y):
    """Robust two-way nearest pose distance, relative to the smaller motion."""
    from scipy.spatial.distance import cdist

    scale = min(np.linalg.norm(q.std(axis=0)) for q in (x, y))
    if scale < 1e-5:
        return None
    distances = cdist(x, y)
    return float(max(np.quantile(distances.min(axis), 0.9) for axis in (0, 1)) / scale)


def audit(root, actors):
    counts = Counter()
    unknown = []
    custom = []
    clocks = []
    for a in actors:
        driver = a.get("driver", "track")
        if driver == "plate" or not a.get("sources"):
            counts["plate" if driver == "plate" else "missing"] += 1
            continue
        source = a["sources"][0]
        if driver == "pencil":
            from media_digest import digest
            counts["pencil"] += 1
            clocks.append((a, (digest(root / source), a.get("rate", 1), a["start"])))
            continue
        if a["kind"] != "human" or not source.endswith(".npz"):
            if source in ("adult", "child", "visitor"):
                rate = a.get("rate", 1)
                phase = (a.get("offset", 0) - a["start"] * rate) % (
                    1 if source == "visitor" else 2
                )
                clocks.append((a, (source, rate, round(phase, 8))))
            counts["animal" if a["kind"] != "human" else "profile"] += 1
            continue
        with np.load(root / source, allow_pickle=False) as data:
            solver = str(data["solver"].item()) if "solver" in data else ""
            sha = str(data["source_sha256"].item()) if "source_sha256" in data else ""
            if solver != VERSION or not sha:
                unknown.append(a["id"])
            counts["solver_tag" if solver == VERSION else "other_xyz"] += 1
            # Limit to the played take. Raw capture clocks may start after zero.
            t = data["time"]
            stop = (a["end"] - a["start"]) * a.get("rate", 1)
            x = data["xyz"][(t - t[0]) < stop]
            if len(x) < 1:
                raise ValueError("Empty motion: " + a["id"])
            span = data["source_span"] if "source_span" in data else None
            custom.append((a, sha, span, _path(x, a["walking"])))
    matches = []
    for (a, ka), (b, kb) in combinations(clocks, 2):
        if ka == kb and max(a["start"], b["start"]) < min(a["end"], b["end"]):
            matches.append(
                dict(
                    ids=[a["id"], b["id"]],
                    same_profile_clock=True,
                    explained=all(
                        len(k.get("reuse_reason", "").strip()) >= 12 for k in (a, b)
                    ),
                )
            )
    for (a, sa, ta, x), (b, sb, tb, y) in combinations(custom, 2):
        if max(a["start"], b["start"]) >= min(a["end"], b["end"]):
            continue
        if a["walking"] != b["walking"]:
            continue
        distance = separation(x, y)
        # Advisory threshold calibrated on Hội An V17/V18, not a naturalness score.
        near = distance is not None and distance < 0.10
        shared = bool(sa and sa == sb)
        if shared and ta is not None and tb is not None:
            shared = bool(max(ta[0], tb[0]) <= min(ta[1], tb[1]))
        if near or shared:
            reason = all(len(k.get("reuse_reason", "").strip()) >= 12 for k in (a, b))
            matches.append(
                dict(
                    ids=[a["id"], b["id"]],
                    shared_clip=shared,
                    distance=distance,
                    similar_path=near,
                    explained=reason,
                )
            )
    return dict(
        actors=len(actors),
        inputs=dict(counts),
        unverified=unknown,
        declared_groups=[a["id"] for a in actors if a.get("joint_groups")],
        pairs=matches,
    )


def check_reuse(report):
    flagged = ["/".join(p["ids"]) for p in report["pairs"] if not p["explained"]]
    if flagged:
        raise ValueError(
            "Overlapping performers share a clip or near-identical motion. "
            "Use distinct takes or document reuse_reason on both: "
            + ", ".join(flagged[:10])
            + f" ({len(flagged)} pairs)"
        )


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project", type=Path)
    p.add_argument("--strict", action="store_true")
    args = p.parse_args()
    actors = json.loads((args.project / "MotionPlan.json").read_text())["actors"]
    report = audit(args.project, actors)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.strict:
        check_reuse(report)
