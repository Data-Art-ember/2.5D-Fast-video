"""Translate actual plate and canvas inputs into an ordered part of a shot job."""

import json
import os

from composite_check import measure, within
from story import need, rows
from videoart.casting import isolated
from videoart.footage import MotionPlate

LABELS = {
    "layer_reuse": "Dùng lại lớp đã tách",
    "background_recovery": "Phục hồi nền",
    "protected_region": "Khóa vùng giữ nguyên",
    "seam_detection": "Dò viền",
    "outside_psnr": "Đo PSNR ngoài vùng sửa",
}


def steps(people, row):
    reuse = [a["id"] for a in people if isolated(a)]
    tasks = []
    if reuse:
        tasks.append("layer_reuse")
    if "occlusion" in row:
        tasks.append("background_recovery")
    if "edit" in row:
        tasks.append("protected_region")
    if "alpha" in row:
        tasks.append("seam_detection")
    if "edit" in row:
        tasks.append("outside_psnr")
    return dict(steps=tasks, reused=reuse)


def hints(root, plan):
    by_id = {key: shot for key, shot, *_ in rows(root / "Inventory.md")}
    for shot in plan["timeline"]["shots"]:
        key = shot["id"]
        people = [a for a in plan["actors"] if by_id.get(a["id"]) == key]
        row = plan.get("composite", {}).get(key, {})
        info = steps(people, row)
        if info["steps"] or any(
            a.get("flow") or a.get("driver") == "plate" for a in people
        ):
            yield dict(
                shot=key,
                **info,
                needs_canvas_alpha="alpha" not in row,
                guide="references/compositing.md",
            )


def take_groups(by_shot):
    """Co-locate overlapping sets of takes, including A+B, B+C and C alone."""
    sets, members = {}, {}
    for shot, people in by_shot.items():
        names = {
            os.path.normpath(a["motion_file"]) for a in people if a.get("motion_file")
        }
        if names:
            members[shot] = min(names)
            group = names.union(*(sets.get(name, set()) for name in names))
            for name in group:
                sets[name] = group
    return {shot: json.dumps(sorted(sets[name])) for shot, name in members.items()}


def charge(opt, active, budget):
    """Composite pass is incremental. Never silently assign zero cost to a requested check."""
    need("composite_qc" not in opt, "Pilot metrics are computed from decoded files")
    if not active:
        need("composite_cost" not in opt, "No composite tracks for these costs")
        return opt
    cost = opt.get("composite_cost")
    need(
        "disk_mb" in budget
        and isinstance(cost, dict)
        and set(cost) == {"time", "mb", "disk_mb"}
        and all(
            type(n) is int and int(k != "disk_mb") <= n <= 10**8
            for k, n in cost.items()
        ),
        "Supply allocation.disk_mb and measured incremental composite_cost (time, mb, disk_mb)",
    )
    need(opt["pilot"].endswith(".json"), "Review a matching composite pilot JSON")
    return dict(opt, **{k: opt.get(k, 0) + n for k, n in cost.items()})


def screen(root, plan, key, start, options):
    row = plan["composite"][key]
    good, rejected = [], {}
    for opt in options:
        proof = json.loads((root / opt["pilot"]).read_text())
        offset = (proof["window"][0] - start) * plan["fps"]
        clip = MotionPlate(root / proof["clip"])
        try:
            need(
                abs(offset - round(offset)) < 1e-5, "Align the pilot to delivery frames"
            )
            report = measure(root, row, clip, 0, clip.frames, round(offset))
        finally:
            clip.close()
        if within(row, report):
            good.append(dict(opt, composite_qc=report))
        else:
            rejected[opt["name"]] = report
    need(good, f"No pilot meets composite limits for {key}: {rejected}")
    options[:] = good
    return rejected
