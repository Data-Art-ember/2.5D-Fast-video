"""Structural coverage. Semantic and visual judgements require independent review."""

import re
from pathlib import Path
import numpy as np
from PIL import Image
from sana import resolve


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
    for key, shot in enumerate(shots):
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
        if a.get("sources"):
            source = a["sources"][0]
            need(
                len(a["sources"]) == 1 and complete(a["source_review"]),
                "Review one driving track per ID",
            )
            if kind == "animal" or a.get("sana_prompt"):
                need(source.endswith(".npz"), "Use measured track")
            if source.endswith(".npz"):
                from pose_input import track

                track(root / source, kind == "animal")
    resolve(root, d)
    return inventory
