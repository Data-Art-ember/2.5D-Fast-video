"""Bind approved cells to performers and recheck both pixels and extracted motion."""

from pathlib import Path
import numpy as np

from flow_board import batch_dir, local, read, request, require, save
from media_digest import digest


def inputs(root, actor):
    directory = batch_dir(root, actor["flow"]["batch"])
    return [
        directory / "layout.json",
        directory / "cells/index.json",
        directory / "cells/review.json",
        directory / "cells" / f"{actor['flow']['cell']:02}.mp4",
    ]


def binding(root, actor):
    name = actor["id"]
    config = request(root, actor)
    cell = actor["flow"]["cell"]
    board_path, receipt_path, review_path, clip = inputs(root, actor)
    require(
        receipt_path.is_file() and review_path.is_file() and clip.is_file(),
        "Pending Flow cell for " + name + ". Split, review and bind before rendering.",
    )
    board = read(board_path)
    receipt = read(receipt_path)
    require(
        board["batch"] == actor["flow"]["batch"]
        and digest(board_path) == receipt["layout_sha256"]
        and 1 <= cell <= len(board["cells"]) == len(receipt["cells"]),
        "Wrong grid for " + name,
    )
    slot = board["cells"][cell - 1]
    require(
        slot["roles"].get(name) == actor["driver"] and slot["request"] == config,
        "Wrong person, driver, prompt or frame for " + name,
    )
    note = read(review_path).get(name, {})
    require(
        note.get("cell") == cell
        and note.get("decision") == "accept"
        and isinstance(note.get("finding"), str)
        and len(note["finding"].strip()) >= 12,
        "Review this actor at 1x before use: " + name,
    )
    key = receipt["cells"][cell - 1]["sha256"]
    require(key == digest(clip), "Changed Flow crop: " + name)
    link = dict(
        reference_sha256=key,
        flow_index_sha256=digest(receipt_path),
        source_review=note["finding"],
    )
    if actor["driver"] == "plate":
        link.update(motion_file=clip.relative_to(root).as_posix(), sources=[])
        if actor.get("plate_layout") == "matte":
            mask = note.get("matte")
            require(
                isinstance(mask, str) and mask and local(root, mask).is_file(),
                "Supply a reviewed per-person matte for " + name,
            )
            link.update(matte_file=mask, matte_sha256=digest(local(root, mask)))
    else:
        take = note.get("track", "")
        require(
            isinstance(take, str) and take.endswith(".npz"),
            "Supply the per-cell capture for " + name,
        )
        with np.load(local(root, take), allow_pickle=False) as data:
            require(
                "source_sha256" in data and str(data["source_sha256"].item()) == key,
                "Motion was not captured from this cell: " + name,
            )
        link.update(sources=[take])
    return link


def verify(root, actor):
    if "flow" not in actor:
        # Older measured projects can still pin their local capture by its digest.
        if actor.get("reference_sha256") and actor.get("sources"):
            source = actor["sources"][0]
            require(source.endswith(".npz"), "Expected a measured reference")
            with np.load(root / source, allow_pickle=False) as data:
                require(
                    "source_sha256" in data
                    and str(data["source_sha256"].item()) == actor["reference_sha256"],
                    "Local capture does not match the reviewed reference",
                )
        require("flow_index_sha256" not in actor, "Missing Flow attribution")
        return
    link = binding(root, actor)
    require(
        all(actor.get(k) == v for k, v in link.items()),
        "Rebind changed Flow source for " + actor["id"],
    )


def bind(root, batch, output):
    plan = read(root / "MotionPlan.json")
    reviews = read(batch_dir(root, batch) / "cells/review.json")
    count = 0
    for actor in plan["actors"]:
        if actor.get("flow", {}).get("batch") != batch:
            continue
        decision = reviews[actor["id"]]["decision"]
        require(decision in ("accept", "reject"), "Review all roles before binding")
        if decision == "reject":
            # Keep the role for a smaller retry without carrying an old take.
            for key in (
                "flow_index_sha256",
                "reference_sha256",
                "motion_file",
                "matte_file",
                "matte_sha256",
                "source_review",
            ):
                actor.pop(key, None)
            actor["sources"] = []
            continue
        if plan.get("motion_policy") == "B" and actor.get("driver", "plate") == "plate":
            actor.setdefault("plate_layout", "matte")
            require(
                actor["plate_layout"] == "matte", "A grid cell needs a separate matte"
            )
        actor.update(binding(root, actor))
        if actor["driver"] != "plate":
            actor.pop("motion_file", None)
        count += 1
    require(count, "No accepted cells")
    require(Path(output).suffix == ".json", "Use a new JSON plan file")
    save(output, plan)
    return output
