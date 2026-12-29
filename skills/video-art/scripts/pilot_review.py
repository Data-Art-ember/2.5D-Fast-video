"""Validate the alternatives that go into one measured preparation job."""

import json
import math
from pathlib import Path

from flow_split import inspect
from media_digest import digest
from story import complete, need
from videoart.effects import PHYSIKA


def layers(row):
    return {tag: set(row[tag]) for tag in PHYSIKA if isinstance(row.get(tag), list)}


def paths(option):
    for tag, items in option.get("physics", {}).items():
        for name, source in items.items():
            if source != "local":
                yield tag, name, source["physika"]


def check_sources(root, option, required):
    selected = option.get("physics", {})
    need(
        isinstance(selected, dict) and selected.keys() == required.keys(),
        "Specify every physical layer",
    )
    for tag, ids in required.items():
        by_id = selected[tag]
        need(
            isinstance(by_id, dict) and by_id.keys() == ids,
            "Cover the exact IDs for " + tag,
        )
        for name, src in by_id.items():
            if src == "local":
                continue
            need(
                isinstance(src, dict)
                and set(src) == {"physika"}
                and isinstance(src["physika"], str),
                f"Use local or a Physika file for {name}/{tag}",
            )
            file = Path(src["physika"])
            need(
                file.suffix == ".npz"
                and not file.is_absolute()
                and (root / file).resolve().is_relative_to(root.resolve()),
                "Use a project-local Physika .npz",
            )
    if required:
        disk = option.get("disk_mb")
        need(
            type(disk) is int and int(any(paths(option))) <= disk <= 10**8,
            "Supply peak disk_mb including Physika intermediates",
        )


def clip_info(root, filename):
    need(
        isinstance(filename, str) and not Path(filename).is_absolute(),
        "Supply a local pilot clip",
    )
    path = (root / filename).resolve()
    need(
        path.is_relative_to(root.resolve()) and path.is_file(),
        "Missing local pilot clip",
    )
    width, height, fps, count = inspect(path)
    return dict(
        clip=filename,
        clip_sha256=digest(path),
        size=f"{width}x{height}",
        fps=float(fps),
        frames=count,
    )


def read_pilot(root, option, shot, start, end, plan):
    name = option["name"]
    file = Path(option["pilot"])
    path = (root / file).resolve()
    need(
        not file.is_absolute()
        and path.is_relative_to(root.resolve())
        and path.suffix == ".json"
        and path.is_file(),
        f"Missing local pilot JSON for {shot}/{name}",
    )
    review = json.loads(path.read_text())
    from readiness import size_arg

    need(
        isinstance(review, dict)
        and review.get("shot") == shot
        and review.get("option") == name
        and review.get("size") == size_arg(plan["size"])
        and review.get("fps") == plan["fps"]
        and complete(review.get("finding")),
        "Review the matching shot, option, size and fps at 1x for " + name,
    )
    window = review.get("window")
    need(
        isinstance(window, list)
        and len(window) == 2
        and all(type(x) in (float, int) and math.isfinite(x) for x in window)
        and start <= window[0] < window[1] <= end
        and (window[1] - window[0]) * plan["fps"] >= 2 - 1e-6,
        "Use a comparable in-shot burst for " + name,
    )
    actual = clip_info(root, review.get("clip"))
    need(
        all(review.get(k) == v for k, v in actual.items())
        and abs(actual["frames"] - (window[1] - window[0]) * plan["fps"]) <= 0.5,
        "Pilot footage changed or mismatched timing for " + name,
    )
    quality = {k: review.get(k) for k in ("realism", "smoothness")}
    need(
        all(type(n) is int and 3 <= n <= 5 for n in quality.values()),
        "Only admit reviewed ratings 3–5 on both axes for " + name,
    )
    return dict(
        option,
        quality=quality,
        pilot_sha256=digest(path),
        clip_sha256=actual["clip_sha256"],
    ), window


def reviewed(root, plan, shot, start, end, row, options, budget):
    required = layers(row)
    need(
        not required or "disk_mb" in budget,
        "Set allocation.disk_mb for physical effects",
    )
    # Legacy single-source jobs have no alternative to rank.
    eligible = sum(
        all(
            o[k] <= budget[b]
            for k, b in (("time", "deadline"), ("credits", "credits"), ("mb", "mb"))
        )
        for o in options
    )
    windows = []
    for i, opt in enumerate(options):
        need(
            not {"quality", "pilot_sha256", "clip_sha256"}.intersection(opt),
            "Keep ratings in pilot JSON, not the choice",
        )
        check_sources(root, opt, required)
        if required or eligible > 1 or opt["pilot"].endswith(".json"):
            options[i], window = read_pilot(root, opt, shot, start, end, plan)
            windows.append(window)
    need(
        all(w == windows[0] for w in windows),
        "Compare the same time window across pilots",
    )
    clips = [opt["clip_sha256"] for opt in options if "clip_sha256" in opt]
    need(
        len(clips) == len(set(clips)),
        "Do not score the same clip as different alternatives",
    )
    reasons = {}
    for tag, ids in required.items():
        for name in sorted(ids):
            sources = {opt["physics"][tag][name] == "local" for opt in options}
            if len(sources) == 1:
                reason = (
                    plan["allocation"].get("physics_review", {}).get(tag, {}).get(name)
                )
                need(
                    complete(reason),
                    f"Compare local and Physika or explain missing alternative for {name}/{tag}",
                )
                reasons.setdefault(tag, {})[name] = reason
    return reasons


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Read timing and identity of a project-local pilot"
    )
    parser.add_argument("project", type=Path)
    parser.add_argument("clip")
    args = parser.parse_args()
    print(json.dumps(clip_info(args.project, args.clip), indent=2, ensure_ascii=False))
