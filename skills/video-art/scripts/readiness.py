"""Stage-specific checks shared by the renderer and project-specific previews."""

import re
import numpy as np
from inspection import check_page
from motion_audit import audit, check_reuse
from story import need
from videoart.events import cues, events


def size_arg(size):
    if isinstance(size, list) and len(size) == 2 and all(type(x) is int for x in size):
        size = "x".join(map(str, size))
    need(
        isinstance(size, str)
        and re.fullmatch(r"[1-9]\d*x[1-9]\d*", size)
        and all(int(x) % 2 == 0 for x in size.split("x")),
        "Use even frame size WxH",
    )
    return size


def verify_probes(actors, probes):
    need(
        set(probes) == {a["id"] for a in actors},
        "Probe coverage does not match active cast",
    )
    for a in actors:
        counts = probes[a["id"]]
        required = {"whole", *a.get("joint_groups", {})}
        if a.get("driver") == "plate":
            required = {"plate_region"}
        elif a["kind"] == "human" and a["walking"] and a["sources"][0].endswith(".npz"):
            required.update(("right_leg", "left_leg"))
        need(
            all(type(counts.get(k)) is int and counts[k] >= 2 for k in required),
            "Missing production probe evidence: " + a["id"],
        )


def ready(root, plan, stage):
    need(stage in ("motion", "art", "final", "delivery"), "Unknown render stage")
    final = stage in ("final", "delivery")
    size_arg(plan["size"])
    need(type(plan.get("silent")) is bool, "Specify silent as true or false")
    if final:
        need(
            plan.get("render_ready", True) is True and not plan.get("blockers"),
            "Preview only: resolve blockers and update render_ready before final",
        )
        if plan["silent"]:
            need(not cues(events(plan["timeline"])), "Silent final has sound cues")
    from techniques import decisions

    decisions(root, plan)
    check_page(root)
    for file in plan.get("dependencies", []):
        need((root / file).is_file(), "Missing dependency " + file)
    for name in (
        "videoart",
        "pencil_probe",
        "pencil_queue",
        "pencil_sprites",
        "pencil_assets",
        "style",
        "pose_input",
        "story",
        "review_gate",
        "media_digest",
        "flow_board",
        "flow_link",
        "flow_grid",
        "flow_split",
        "readiness",
        "layers",
        "airflow",
        "techniques",
        "pilot_review",
        "schedule_fallback",
        "work_plan",
        "object_traits",
        "effect_probe",
        "inspection",
        "motion_audit",
    ):
        need(
            not ((root / name).is_dir() or (root / (name + ".py")).exists()),
            "Local module conflicts with skill: " + name + ". Use a project namespace.",
        )
    fps = plan["fps"] if final else 24
    for a in plan["actors"]:
        last = (np.ceil(a["end"] * fps - 1e-8) - 1) / fps
        if a.get("driver") == "plate":
            from videoart.footage import footage

            footage(root / a["motion_file"]).index_at(a, last)
            continue
        source = a["sources"][0]
        if not source.endswith(".npz"):
            continue
        if a["kind"] == "human" and not a["walking"]:
            need(a.get("joint_groups"), "Declare the visible joint_groups: " + a["id"])
        from pose_input import track

        times, _ = track(root / source, a["kind"] == "animal" or a.get("driver") == "pencil")
        need(
            (last - a["start"]) * a.get("rate", 1) <= times[-1] + 1e-9,
            f"Motion too short at {fps} fps: " + a["id"],
        )
    report = audit(root, plan["actors"])
    check_reuse(report)
    return report
