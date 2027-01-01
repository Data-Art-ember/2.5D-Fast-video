"""One canvas and clock per local edit. All tracks start at frame zero of their shot."""

import math
from pathlib import Path

import numpy as np

from flow_split import inspect
from media_digest import digest
from story import need
from videoart.casting import drawn_only

TRACKS = ("reference", "edit", "alpha", "occlusion", "control")


def windows(plan):
    rows = plan.get("composite", {})
    need(isinstance(rows, dict), "Index composite by shot ID")
    fps = plan["fps"]
    start = 0
    result = {}
    for shot in plan["timeline"]["shots"]:
        key, end = shot["id"], shot["end"]
        if key in rows:
            a, b = round(start * fps), round(end * fps)
            need(
                b - a >= 2
                and abs(start * fps - a) < 1e-5
                and abs(end * fps - b) < 1e-5,
                "Align edit cuts to delivery frames and supply at least two frames",
            )
            result[key] = (a, b)
        start = end
    need(result.keys() == rows.keys(), "Unknown composite shot")
    return result


def paths(root, row):
    for name in TRACKS:
        if name in row:
            value = row[name]
            need(
                isinstance(value, str) and not Path(value).is_absolute(),
                "Supply a relative project track for " + name,
            )
            path = (root / value).resolve()
            need(
                path.is_relative_to(root.resolve()) and path.is_file(),
                "Missing project track " + name,
            )
            yield name, path


def check_video(path, plan, length):
    from readiness import size_arg

    w, h, fps, n = inspect(path)
    need(
        (f"{w}x{h}", fps, n) == (size_arg(plan["size"]), plan["fps"], length),
        f"Align size, fps and frame count for {path.name}",
    )


def validate(root, plan):
    result = {}
    checked = {}
    for key, (start, stop) in windows(plan).items():
        row = plan["composite"][key]
        need(
            isinstance(row, dict)
            and not set(row).difference(TRACKS, ("aligned", "limits")),
            "Unknown composite setting for " + key,
        )
        lock = "reference" in row
        need(
            lock == ("edit" in row)
            and (lock or "alpha" in row)
            and ("control" not in row or lock),
            "Pair reference and edit, or supply alpha alone",
        )
        need(
            not lock or not drawn_only(plan),
            "A protected video reference needs permission for footage",
        )
        if "occlusion" in row:
            need(
                lock and "alpha" in row and row.get("aligned") is True,
                "Recovery needs registered frames, edit, reference and new alpha",
            )
        else:
            need("aligned" not in row, "Only set aligned for recovery")
        limits = row.get("limits", {})
        allowed = ({"min_db"} if lock else set()) | (
            {"max_flag_pct"} if "alpha" in row else set()
        )
        need(
            isinstance(limits, dict)
            and set(limits) <= allowed
            and all(
                type(x) in (float, int) and math.isfinite(x) and x >= 0
                for x in limits.values()
            )
            and limits.get("max_flag_pct", 0) <= 100,
            "Invalid composite limits or missing inputs",
        )
        hashes = {}
        for name, path in paths(root, row):
            token = path, stop - start
            if token not in checked:
                check_video(path, plan, stop - start)
                checked[token] = digest(path)
            hashes[name] = checked[token]
        need(
            "control" not in row or hashes["control"] != hashes["reference"],
            "Use a separately encoded no-edit control",
        )
        result[key] = dict(settings=row, sha256=hashes, frames=[start, stop])
    return result


def mask(frame, *, binary=False):
    if np.any(frame[:, :, 0] != frame[:, :, 1]) or np.any(
        frame[:, :, 0] != frame[:, :, 2]
    ):
        raise ValueError("Use a greyscale canvas mask")
    a = frame[:, :, 0]
    if binary:
        need(not np.any((a != 0) & (a != 255)), "Use a lossless 0/255 edit mask")
        return a == 255
    return a
