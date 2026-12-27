"""Structural coverage. Semantic and visual judgements require independent review."""

import re
from pathlib import Path
import numpy as np
from PIL import Image
from flow_link import verify as verify_flow
from videoart.events import number


def need(value, msg):
    if not value:
        raise ValueError(msg)


def rows(file):
    for line in file.read_text().splitlines():
        if line.startswith("| "):
            fields = [v.strip() for v in line.strip("|").split("|")]
            if fields[0] != "ID" and not fields[0].startswith("-"):
                yield fields


def complete(s):
    return (
        isinstance(s, str)
        and len(s.strip()) >= 12
        and s.strip().lower() not in ("todo", "tbd", "placeholder")
    )


def story(root, d):
    need(d["mode"] in ("auto", "director"), "Select mode")
    need(complete((root / "ArtDirection.md").read_text()), "Missing visual direction")
    inventory = {}
    prompts = {}
    actors = {a["id"]: a for a in d["actors"]}
    slots = set()
    shots = d["timeline"]["shots"]
    start = 0
    for shot in shots:
        need(
            shot.get("start", start) == start, "Shot start disagrees with previous cut"
        )
        start = shot["end"]
        need(shot["id"] not in slots, "Duplicate shot")
        slots.add(shot["id"])
        with Image.open(root / shot["image"]) as im:
            im.verify()
        need(
            len(shot["grid"]) == 9
            and len(set(shot["grid"])) == 9
            and all(map(complete, shot["grid"])),
            "Inspect nine cells",
        )
    for name, shot, kind, box, detail in rows(root / "Inventory.md"):
        coords = list(map(float, box.split(",")))
        x, y, r, b = coords
        need(
            name
            and name not in inventory
            and shot in slots
            and kind
            and complete(detail)
            and 0 <= x < r <= 1
            and 0 <= y < b <= 1,
            "Invalid inventory " + name,
        )
        inventory[name] = (shot, kind, coords)
    need({x[0] for x in inventory.values()} == slots, "Missing shot inventory")
    text = (root / "Prompt.md").read_text()
    parts = re.split(r"(?m)^## (\d+)\b[^\n]*\n", text)
    need(parts[1::2] == list(map(str, range(1, 13))), "Expected 12 ordered layers")
    bodies = [x.strip() for x in parts[2::2]]
    need(
        len(set(bodies)) == 12 and all(complete(x) for x in bodies),
        "Missing or repeated layer",
    )
    for line in bodies[7].splitlines():
        if not line.startswith("| "):
            continue
        name, *fields = [v.strip() for v in line.strip("|").split("|")]
        if name == "ID" or name.startswith("-"):
            continue
        need(
            name not in prompts and len(fields) == 4 and all(map(complete, fields)),
            "Describe each ID in layer 8",
        )
        prompts[name] = fields
    need(
        set(prompts) == set(inventory),
        "Prompt B mismatch " + str(set(prompts) ^ set(inventory)),
    )
    need(
        set(actors)
        == {n for n, (_, k, _) in inventory.items() if k in ("human", "animal")},
        "Actor coverage",
    )
    for name, a in actors.items():
        shot, kind, box = inventory[name]
        idx = next(i for i, v in enumerate(shots) if v["id"] == shot)
        need(
            a["kind"] == kind
            and a["box"] == box
            and (shots[idx - 1]["end"] if idx else 0)
            <= a["start"]
            < a["end"]
            <= shots[idx]["end"],
            "Actor extent " + name,
        )
        driver = a.get("driver", "track")
        need(driver in ("track", "hybrid", "plate", "pencil"), "Unknown driver " + name)
        need(type(a.get("walking")) is bool, "Declare walking " + name)
        times = a.get("probe", [])
        rate = a.get("rate", 1)
        need(
            number(rate)
            and rate > 0
            and isinstance(times, list)
            and len(times) == 2
            and times[0] != times[1]
            and all(number(t) and a["start"] <= t < a["end"] for t in times),
            "Check rate and two distinct probe times: " + name,
        )
        verify_flow(root, a)
        from videoart.casting import validate

        validate(root, d, a)
        if driver == "plate":
            from videoart.footage import footage

            need(
                a.get("sources") == []
                and not a.get("joint_groups")
                and complete(a.get("source_review"))
                and a.get("motion_file")
                and not Path(a["motion_file"]).is_absolute()
                and (root / a["motion_file"]).is_file()
                and number(a.get("start_frame", 0))
                and a.get("start_frame", 0) >= 0,
                "Plate requires motion_file, review and no driving track: " + name,
            )
            clip = footage(root / a["motion_file"])
            last = (np.ceil(a["end"] * d["fps"] - 1e-8) - 1) / d["fps"]
            clip.index_at(a, max(last, *times))
            continue
        if driver == "hybrid":
            need(complete(a.get("constraints")), "Describe manual constraints " + name)
        need(a.get("sources"), "Supply reviewed motion for " + name)
        source = a["sources"][0]
        if driver == "pencil":
            groups = a.get("joint_groups")
            need(isinstance(groups, dict) and groups and isinstance(source, str) and source.endswith(".npz")
                 and (root / source).resolve().is_relative_to(root.resolve())
                 and not Path(source).is_absolute() and "offset" not in a,
                 "Use a local Pencil .npz and visible joint_groups: " + name)
            if a["walking"] and kind == "human":
                need({"left_leg", "right_leg"} <= groups.keys() and groups["left_leg"] != groups["right_leg"],
                     "Test both Pencil legs: " + name)
        if "offset" in a:
            need(
                source in ("adult", "child", "visitor") and number(a["offset"]),
                "Offset requires a cyclic profile: " + name,
            )
        if "height_px" in a:
            need(
                source == "visitor" and number(a["height_px"]) and a["height_px"] > 0,
                "height_px needs a visitor with positive height: " + name,
            )
        need(
            len(a["sources"]) == 1 and complete(a["source_review"]),
            "Review one driving track per ID",
        )
        if kind == "animal" or source not in ("visitor", "adult", "child", "lamp"):
            need(
                source.endswith(".npz") and not Path(source).is_absolute(),
                "Use relative .npz track",
            )
        if source.endswith(".npz"):
            from pose_input import track

            t, points = track(root / source, kind == "animal" or driver == "pencil")
            if driver == "pencil":
                need(points.shape[-1] == 2 and all(
                    isinstance(indices, list) and indices and
                    all(type(i) is int and 0 <= i < points.shape[1] for i in indices)
                    for indices in groups.values()), "Invalid 2D Pencil joints: " + name)
            last = (np.ceil(a["end"] * d["fps"] - 1e-8) - 1) / d["fps"]
            need(
                (max(last, *times) - a["start"]) * rate <= t[-1] + 1e-9,
                "No motion coverage through last frame/probe: " + name,
            )
    for shot in shots:
        for event in shot["events"]:
            if event.get("actor") is not None:
                actor = actors[event["actor"]]
                need(
                    actor["start"] <= event["at"] < actor["end"],
                    "Event outside actor interval: " + event["id"],
                )
    return inventory
