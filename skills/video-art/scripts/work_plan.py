"""Pick eligible preparation tasks before expensive calls. Never touch the frame order."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

from story import complete, need, rows
from videoart.casting import route
from videoart.effects import EFFECTS

FILE = "WorkPlan.json"


def positive(n, minimum=1):
    return type(n) is int and minimum <= n <= 10**8


def routes(actor, plan):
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
        spec["unit"] = "ms"
    need(
        positive(spec["workers"])
        and spec["workers"] <= 32
        and positive(spec["mb"])
        and positive(spec["deadline"])
        and positive(spec["credits"], 0),
        "Invalid budget",
    )
    jobs = spec["jobs"] = []
    previous = 0
    for s in shots:
        key = s["id"]
        people = by_shot[key]
        sources = sorted(a["motion_file"] for a in people if a.get("motion_file"))
        group = json.dumps(sources) if sources else "shot-" + key
        options = []
        if frames is not None:
            end = round(s["end"] * plan["fps"])
            need(end > previous, "Subframe shot")
            options.append(dict(name=key, time=end - previous, mb=1, credits=0))
            previous = end
        else:
            needed = {
                f for f in EFFECTS if isinstance(effects.get(key, {}).get(f), list)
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
                    complete(opt["pilot"])
                    and isinstance(opt["name"], str)
                    and opt["name"]
                    and positive(opt["time"])
                    and positive(opt["mb"])
                    and positive(opt["credits"], 0),
                    "Supply pilot evidence, milliseconds, MiB and credits for " + key,
                )
                options.append(opt)
            need(
                options and len({o["name"] for o in options}) == len(options),
                "No eligible or unique choices for " + key,
            )
        jobs.append(dict(shot=key, group=group, options=options))
    return spec


def greedy(spec):
    """No solver needed for simple plans. Validate even when dependencies are absent."""
    groups = defaultdict(list)
    for i, j in enumerate(spec["jobs"]):
        best = min(
            range(len(j["options"])),
            key=lambda x: tuple(j["options"][x][f] for f in ("credits", "time", "mb")),
        )
        groups[j["group"]].append((i, best, j["options"][best]["time"]))
    loads = [0] * spec["workers"]
    picks = []
    for group in sorted(groups.values(), key=lambda rows: -sum(r[2] for r in rows)):
        w = loads.index(min(loads))
        for i, j, t in group:
            loads[w] += t
            picks.append([i, j, w])
    return dict(status="HEURISTIC", picks=sorted(picks))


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
        peaks[w] = max(peaks[w], opt["mb"])
        credits += opt["credits"]
    need(
        max(loads) <= spec["deadline"]
        and credits <= spec["credits"]
        and sum(peaks) <= spec["mb"],
        "No safe schedule from this method. Check budget or enable OR-Tools.",
    )
    return dict(
        spec=fingerprint(spec),
        status=answer["status"],
        unit=spec["unit"],
        picks=answer["picks"],
        loads=loads,
        credits=credits,
        mb=sum(peaks) if spec["unit"] == "ms" else None,
        queue=queue,
    )


def schedule(spec):
    fallback = greedy(spec)
    if (len(spec["jobs"]) == 1 or spec["workers"] == 1) and all(
        len(j["options"]) == 1 for j in spec["jobs"]
    ):
        return receipt(spec, fallback)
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
                return receipt(spec, fallback)
            raise RuntimeError(proc.stderr[-500:])
        result = json.loads(proc.stdout)
        return receipt(spec, fallback if result["status"] == "UNKNOWN" else result)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return receipt(spec, fallback)


def verify_work(root, plan, effects):
    if "allocation" not in plan:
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
