"""Measure decoded edits against a frozen reference and the same silhouette."""

import argparse
from contextlib import ExitStack
import json
import math
from pathlib import Path

import cv2 as cv

from composite_inputs import check_video, mask, paths, validate, windows
from media_digest import digest
from story import need
from videoart.footage import MotionPlate
from videoart.seams import compare


def db(squared, pixels):
    return 10 * math.log10(255**2 * 3 * pixels / squared) if squared else "infinite"


def measure(root, row, movie, first, last, offset=0):
    """Movie starts at first. Offset is the corresponding shot-local track index."""
    pixels = outside = error = control_error = samples = initial = flags = 0
    worst_edge = worst_noise = None
    with ExitStack() as close:
        tracks = {}
        for name, path in paths(root, row):
            if name in ("reference", "control"):
                need(
                    not path.samefile(movie.path)
                    and digest(path) != digest(movie.path),
                    "Do not use the film under test as its own reference or control",
                )
            tracks[name] = MotionPlate(path)
            close.callback(tracks[name].close)
        for f in range(first, last):
            i = offset + f - first
            out = movie.read(f)
            base = tracks["reference"].read(i) if "reference" in tracks else out
            if "edit" in tracks:
                edit = mask(tracks["edit"].read(i), binary=True)
                free = (~edit).astype("u1")
                n = cv.countNonZero(free)
                need(n > 0, "The edit mask leaves no protected pixels")
                pixels += edit.size
                outside += n
                sse = int(cv.norm(base, out, cv.NORM_L2SQR, free))
                error += sse
                if worst_noise is None or sse / n > worst_noise[0]:
                    worst_noise = (sse / n, i, db(sse, n))
                if "control" in tracks:
                    control_error += int(
                        cv.norm(base, tracks["control"].read(i), cv.NORM_L2SQR, free)
                    )
            if "alpha" in tracks:
                alpha = mask(tracks["alpha"].read(i))
                count, old, new = compare(base, out, alpha)
                samples += count
                initial += old
                flags += new
                if count and (worst_edge is None or new / count > worst_edge[0]):
                    worst_edge = (new / count, i)
    result = dict(frames=last - first)
    if "edit" in row:
        need(outside < pixels, "No edit area in this window")
        result.update(
            outside_pct=100 * outside / pixels,
            psnr_outside_db=db(error, outside),
            worst_db=worst_noise[2],
            worst_db_frame=worst_noise[1],
        )
        if "control" in row:
            result["psnr_control_db"] = db(control_error, outside)
    if "alpha" in row:
        need(samples > 0, "No measurable contour in this window")
        result.update(
            samples=samples,
            flag_pct=100 * flags / samples,
            worst_edge_frame=worst_edge[1],
        )
        if "reference" in row:
            result["reference_flag_pct"] = 100 * initial / samples
    return result


def within(row, result):
    limits = row.get("limits", {})
    value = result.get("psnr_outside_db", "infinite")
    return (value == "infinite" or value >= limits.get("min_db", 0)) and result.get(
        "flag_pct", 0
    ) <= limits.get("max_flag_pct", 100)


def audit(root, plan, video):
    check_video(video, plan, round(plan["timeline"]["duration"] * plan["fps"]))
    results = {}
    film = MotionPlate(video)
    try:
        for key, (start, stop) in windows(plan).items():
            row = plan["composite"][key]
            result = measure(root, row, film, start, stop)
            need(within(row, result), f"Composite limits failed for {key}: {result}")
            results[key] = result
    finally:
        film.close()
    return dict(sha256=digest(video), shots=results)


def verify(root, plan, stage, record):
    if stage == "final" and plan.get("composite"):
        need(
            audit(root, plan, Path(record["file"])) == record.get("composite"),
            "Missing or stale composite evidence",
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project", type=Path)
    p.add_argument("video", type=Path)
    args = p.parse_args()
    root = args.project.resolve()
    plan = json.loads((root / "MotionPlan.json").read_text())
    need(validate(root, plan), "Define composite tracks in MotionPlan.json")
    print(json.dumps(audit(root, plan, args.video), indent=2))
