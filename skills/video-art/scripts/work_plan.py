"""Pick eligible preparation tasks before expensive calls. Never touch the frame order."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import composite_plan
from composite_inputs import validate as composite_inputs
from story import complete, need, rows
from videoart.casting import route
from videoart.effects import ALL_EFFECTS
from pilot_review import layers, reviewed
from schedule_fallback import greedy, fallback

FILE = "WorkPlan.json"


def positive(n, minimum=1):
    return type(n) is int and minimum <= n <= 10**8


def routes(actor, plan):
    from videoart.casting import drawn_only

    if actor.get("driver") == "plate" and drawn_only(plan):
        return set()
    method = route(actor, plan)
    if method == "gnm_or_code":
        return {"code", "gnm", "mocap_gnm"}
    if method == "flow_cutout":
        return {"flow_cutout"} if plan.get("flow_authorized") is True else set()
    return {method}


def specification(root, plan, effects, frames=None):
    """Explicit budgets use measured candidates. Frame-only estimates cannot approve a recipe."""
    config = plan.get("allocation") if frames is None else None
    actors = {a["id"]: a for a in plan["actors"]}
    by_shot = defaultdict(list)
    for key, shot, *_ in rows(root / "Inventory.md"):
        if key in actors:
            by_shot[shot].append(actors[key])
    shared = composite_plan.take_groups(by_shot)
    shots = plan["timeline"]["shots"]
    need(
        {a["id"] for group in by_shot.values() for a in group} == actors.keys(),
        "Missing cast in inventory",
    )
    if frames is not None:
        spec = dict(
            workers=frames,
            mb=frames,
            credits=0,
            deadline=round(plan["timeline"]["duration"] * plan["fps"]),
            unit="frames",
        )
    else:
        need(
            isinstance(config, dict)
            and set(config["choices"]) == {s["id"] for s in shots},
            "Supply measured options for every shot",
        )
        spec = {k: config[k] for k in ("workers", "mb", "credits", "deadline")}
        if "disk_mb" in config:
            need(positive(config["disk_mb"]), "Set a positive disk budget in MiB")
            spec["disk_mb"] = config["disk_mb"]
        spec["unit"] = "ms"
    need(
        positive(spec["workers"])
        and spec["workers"] <= 32
        and positive(spec["mb"])
        and positive(spec["deadline"])
        and positive(spec["credits"], 0),
        "Invalid budget",
    )
    edits = composite_inputs(root, plan) if frames is None else {}
    jobs = spec["jobs"] = []
    previous = 0
    start = 0
    for s in shots:
        key = s["id"]
        people = by_shot[key]
        group = shared.get(key, "shot-" + key)
        options = []
        reasons = {}
        if frames is not None:
            end = round(s["end"] * plan["fps"])
            need(end > previous, "Subframe shot")
            options.append(dict(name=key, time=end - previous, mb=1, credits=0))
            previous = end
        else:
            needed = {
                f for f in ALL_EFFECTS if isinstance(effects.get(key, {}).get(f), list)
            }
            allowed = {a["id"]: routes(a, plan) for a in people}
            for opt in config["choices"][key]:
                if opt.get("quality_ok") is not True:
                    continue
                if set(opt["effects"]) != needed or set(opt["cast"]) != allowed.keys():
                    continue
                if any(v not in allowed[k] for k, v in opt["cast"].items()):
                    continue
                need(
                    isinstance(opt.get("pilot"), str)
                    and (complete(opt["pilot"]) or opt["pilot"].endswith(".json"))
                    and isinstance(opt["name"], str)
                    and opt["name"]
                    and positive(opt["time"])
                    and positive(opt["mb"])
                    and positive(opt["credits"], 0),
                    "Supply pilot evidence, milliseconds, MiB and credits for " + key,
                )
                need(
                    positive(opt.get("disk_mb", 0), 0)
                    and (not opt.get("disk_mb") or "disk_mb" in spec),
                    "Check disk_mb budget",
                )
                options.append(opt)
            need(
                options and len({o["name"] for o in options}) == len(options),
                "No eligible or unique choices for " + key,
            )
            reasons = reviewed(
                root, plan, key, start, s["end"], effects.get(key, {}), options, spec
            )
        job = dict(shot=key, group=group, options=options)
        if frames is None:
            options[:] = [composite_plan.charge(opt, key in edits, spec) for opt in options]
            info = composite_plan.steps(people, edits.get(key, {}).get("settings", {}))
            if key in edits:
                info["tracks"] = edits[key]
                info["rejected"] = composite_plan.screen(root, plan, key, start, options)
            if info["steps"]:
                job["composite"] = info
        if reasons:
            job["physics_review"] = reasons
        jobs.append(job)
        start = s["end"]
    return spec


def fingerprint(spec):
    return hashlib.sha256(
        json.dumps(spec, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()


def receipt(spec, answer):
    need(
        answer["status"] in {"HEURISTIC", "FEASIBLE", "OPTIMAL"},
        "No verified schedule: " + answer["status"],
    )
    jobs = spec["jobs"]
    need(
        [p[0] for p in answer["picks"]] == list(range(len(jobs))),
        "Missing or reordered jobs",
    )
    loads = [0] * spec["workers"]
    peaks = loads.copy()
    group = {}
    credits = 0
    disk = 0
    queue = []
    for i, j, w in answer["picks"]:
        need(
            type(w) is int
            and 0 <= w < len(loads)
            and type(j) is int
            and 0 <= j < len(jobs[i]["options"]),
            "Invalid task index",
        )
        job = jobs[i]
        opt = job["options"][j]
        need(group.setdefault(job["group"], w) == w, "Shared take split across workers")
        queue.append(
            dict(
                shot=job["shot"],
                worker=w,
                start=loads[w],
                option=opt["name"],
                effects=opt.get("effects", []),
                cast=opt.get("cast", {}),
            )
        )
        loads[w] += opt["time"]
        for field in ("quality", "pilot_sha256", "clip_sha256", "physics", "disk_mb"):
            if field in opt:
                queue[-1][field] = opt[field]
        if "composite" in job:
            queue[-1]["composite"] = job["composite"]
            for name in ("composite_cost", "composite_qc"):
                if name in opt:
                    queue[-1][name] = opt[name]
        if "physics_review" in job:
            queue[-1]["physics_review"] = job["physics_review"]
        if "quality" in opt:
            queue[-1]["pilot"] = opt["pilot"]
        disk += opt.get("disk_mb", 0)
        peaks[w] = max(peaks[w], opt["mb"])
        credits += opt["credits"]
    need(
        max(loads) <= spec["deadline"]
        and disk <= spec.get("disk_mb", 0)
        and credits <= spec["credits"]
        and sum(peaks) <= spec["mb"],
        "No safe schedule from this method. Check budget or enable OR-Tools.",
    )
    result = dict(
        spec=fingerprint(spec),
        status=answer["status"],
        unit=spec["unit"],
        picks=answer["picks"],
        loads=loads,
        credits=credits,
        mb=sum(peaks) if spec["unit"] == "ms" else None,
        queue=queue,
    )
    if "disk_mb" in spec:
        result["disk_mb"] = disk
    ratings = [item["quality"].values() for item in queue if "quality" in item]
    if ratings:
        result["quality"] = {
            "floor": min(map(min, ratings)),
            "sum_min": sum(map(min, ratings)),
            "total": sum(map(sum, ratings)),
        }
    return result


def schedule(spec):
    if (len(spec["jobs"]) == 1 or spec["workers"] == 1) and all(
        len(j["options"]) == 1 and "composite" not in j for j in spec["jobs"]
    ):
        return receipt(spec, greedy(spec))
    default = Path.home() / ".local/share/video-art/planner/bin/python"
    python = os.environ.get(
        "VIDEOART_PLANNER_PYTHON", str(default) if default.is_file() else sys.executable
    )
    try:
        worker = Path(__file__).with_name("cp_schedule.py")
        proc = subprocess.run(
            [python, "-I", worker],
            input=json.dumps(spec),
            text=True,
            capture_output=True,
            timeout=20,
            check=False,
        )
        if proc.returncode:
            if "No module named 'ortools'" in proc.stderr:
                return fallback(spec, receipt)
            raise RuntimeError(proc.stderr[-500:])
        result = json.loads(proc.stdout)
        return (
            fallback(spec, receipt)
            if result["status"] == "UNKNOWN"
            else receipt(spec, result)
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return fallback(spec, receipt)


def verify_work(root, plan, effects):
    if "allocation" not in plan:
        need(not plan.get("composite"), "Supply measured allocation for local edit passes")
        need(
            not any(layers(row) for row in effects.values()),
            "Measure local and Physika pilots, then add allocation for active physical layers",
        )
        return
    path = root / FILE
    need(path.is_file(), "Run work_plan.py PROJECT first")
    current = json.loads(path.read_text())
    spec = specification(root, plan, effects)
    need(receipt(spec, current) == current, "Stale WorkPlan.json")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project", type=Path)
    p.add_argument(
        "--frames",
        type=int,
        metavar="WORKERS",
        help="Estimate only, no budget or file changes",
    )
    args = p.parse_args()
    root = args.project.resolve()
    plan = json.loads((root / "MotionPlan.json").read_text())
    from techniques import decisions

    effects = decisions(root, plan) if args.frames is None else {}
    spec = specification(root, plan, effects, args.frames)
    result = schedule(spec)
    text = json.dumps(result, indent=2, ensure_ascii=False)
    if args.frames is None:
        (root / FILE).write_text(text)
    print(text)


if __name__ == "__main__":
    main()
