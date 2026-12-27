"""Inspect a single moving actor/prop in isolation at final cadence. Also inspect a rendered MP4."""

import argparse
import importlib
import json
import os
from pathlib import Path
import sys

import cv2 as cv
import numpy as np

from media_digest import digest
from pencil_queue import method, need, read, local
from videoart.casting import is_pencil

FILE = "PencilTests.json"


def targets(plan):
    if not is_pencil(plan) or method(plan) == "pure-code":
        return []
    return [a for a in plan["actors"] if a.get("moving", True) and a.get("driver") != "plate"]


def verify_tests(root, plan, key):
    actors = targets(plan)
    if not actors:
        return
    need((root / FILE).is_file(), "Run pencil_probe.py after plan approval for individual motion tests")
    data = read(local(root, FILE))
    need(data["inputs"] == key, "Repeat isolated motion tests after input changes")
    for actor in actors:
        name = actor["id"]
        entry = data["results"].get(name)
        need(
            entry and entry["peak"] > 0 and digest(local(root, entry["file"])) == entry["sha256"],
            "Missing or changed motion strip for " + name,
        )


def strip(frames, out):
    """Rows show six consecutive crops and the per-channel difference at 6× gain."""
    need(
        len(frames) == 6
        and all(
            f.shape == frames[0].shape and f.dtype == np.uint8 and f.ndim == 3 and f.shape[2] == 3
            for f in frames
        ),
        "Expected six RGB frames",
    )
    delta = [cv.absdiff(a, b) for a, b in zip(frames, frames[1:])]
    peak = max(int(d.max()) for d in delta)
    diffs = [np.zeros_like(frames[0])] + [cv.convertScaleAbs(d, alpha=6) for d in delta]
    sheet = np.vstack((np.hstack(frames), np.hstack(diffs)))
    need(cv.imwrite(str(out), cv.cvtColor(sheet, cv.COLOR_RGB2BGR)), "Cannot write motion strip")
    return dict(peak=peak, changed=[int(np.any(d > 2, axis=2).sum()) for d in delta], sha256=digest(out))


def run(root):
    from preflight import check
    from review_gate import approved_plan
    from pose_input import sample

    root = root.resolve()
    check(root)
    plan = read(root / "MotionPlan.json")
    lock = approved_plan(root, plan, "motion")
    actors = targets(plan)
    need(actors, "No isolated Pencil actions required")
    sys.path.insert(0, str(root))
    os.chdir(root)
    isolate = importlib.import_module("scene").isolate
    results = {}
    for n, a in enumerate(actors):
        fps = plan["fps"]
        name = a["id"]
        centre = a.get("pencil_test_at", a["probe"][0])
        first = max(int(np.ceil(a["start"] * fps)), round(centre * fps) - 2)
        first = min(first, int(np.ceil(a["end"] * fps)) - 6)
        need(first / fps >= a["start"], "Allow at least six frames to inspect " + name)
        frames = []
        for i in range(first, first + 6):
            t = i / fps
            frames.append(np.array(isolate(name, t, sample(a, t)), copy=True))
        out = root / f"pencil-{n:03}.png"
        result = strip(frames, out)
        need(max(result["changed"]) > 1, "No visible change. Choose an active beat for " + name)
        results[name] = dict(file=out.name, first=first, **result)
    (root / FILE).write_text(json.dumps(dict(inputs=lock, results=results), indent=2) + "\n")
    return results


def encoded(clip, first, out, crop):
    cap = cv.VideoCapture(str(clip))
    need(first >= 0 and cap.isOpened(), "Check clip and first frame")
    frames = []
    try:
        cap.set(cv.CAP_PROP_POS_FRAMES, first)
        for _ in range(6):
            ok, bgr = cap.read()
            need(ok, "Fewer than six frames left")
            if crop:
                x, y, w, h = crop
                need(
                    min(x, y) >= 0 and min(w, h) > 0 and x + w <= bgr.shape[1] and y + h <= bgr.shape[0],
                    "Crop outside frame",
                )
                bgr = bgr[y : y + h, x : x + w]
            frames.append(cv.cvtColor(bgr, cv.COLOR_BGR2RGB))
    finally:
        cap.release()
    return strip(frames, out)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("--first", type=int, default=0)
    cli.add_argument("--out", type=Path)
    cli.add_argument("--crop", type=int, nargs=4)
    args = cli.parse_args()
    if args.source.is_dir():
        result = run(args.source)
    else:
        need(args.out and args.out.suffix.lower() == ".png" and not args.out.exists(), "Use a fresh .png")
        result = encoded(args.source, args.first, args.out, args.crop)
    print(json.dumps(result, indent=2))
