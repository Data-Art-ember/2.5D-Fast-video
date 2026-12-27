"""Measure a pose cycle before compositing. Choose order by anatomy and contacts."""

import argparse
import json
import cv2 as cv
from pathlib import Path

from media_digest import digest
from pencil_queue import jobs, local, need, read
from videoart.cels import split, align, cycle, recommend


def measure(path, config):
    image = cv.imread(str(path), cv.IMREAD_UNCHANGED)
    cels = split(image, *config["grid"], config["tolerance"])
    poses = align(cels, config.get("anchors"))
    return dict(sha256=digest(path), **cycle(poses, config["order"]))


def verify(root, name, path):
    report = local(root, "Cycle-" + name + ".json")
    entry = read(report)
    need(
        entry["review"].strip() and entry["report"] == measure(path, entry),
        f"Recheck cycle and contact order for {name}",
    )
    return report


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("project", type=Path)
    arg.add_argument("id")
    arg.add_argument("--grid", nargs=2, type=int, required=True, metavar=("COLS", "ROWS"))
    arg.add_argument("--order", nargs="+", type=int)
    arg.add_argument("--anchors", help="JSON list of [x,y] pivots in cell coordinates")
    arg.add_argument("--tolerance", type=int, default=24)
    arg.add_argument("--suggest", type=int, help="Suggest N poses, preserving time order")
    arg.add_argument("--keep", type=int, nargs="+", default=[], help="Lock contact or apex cells")
    arg.add_argument("--review", help="Record the chosen order only after watching the cycle")
    a = arg.parse_args()
    sheet = next((j for j in jobs(a.project) if j["id"] == a.id and j["status"] == "ready"), None)
    need(sheet and sheet["role"] == "sheet", "Register a reviewed sheet first")
    config = dict(
        grid=a.grid,
        order=a.order or list(range(a.grid[0] * a.grid[1])),
        tolerance=a.tolerance,
        anchors=json.loads(a.anchors) if a.anchors else None,
    )
    path = local(a.project, sheet["file"])
    if a.suggest is not None:
        need(not a.review, "Inspect the suggestion before recording the final order")
        cells = split(cv.imread(str(path), cv.IMREAD_UNCHANGED), *config["grid"], a.tolerance)
        recommendation = recommend(align(cells, config["anchors"]), config["order"], a.suggest, a.keep)
        print("Proposed --order", *recommendation)
        config["order"] = recommendation
    result = measure(path, config)
    print(json.dumps(result, indent=2))
    if a.review and a.review.strip():
        output = a.project / ("Cycle-" + a.id + ".json")
        output.write_text(
            json.dumps(dict(config, review=a.review, report=result), ensure_ascii=False, indent=2) + "\n"
        )


if __name__ == "__main__":
    main()
