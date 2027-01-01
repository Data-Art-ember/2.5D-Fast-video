"""Plan effect tests by shot. No prompts, downloads, model calls or approvals."""

import argparse
import json
from pathlib import Path

import movement_plan
from motion_audit import actor_review
from object_traits import SUGGEST, inventory
from story import complete, need, rows
from videoart.effects import ALL_EFFECTS, EFFECTS, LOCAL, PHYSIKA

FILE = "Techniques.json"


def required(plan):
    timeline = plan["timeline"]
    return (
        plan.get("motion_policy") == "B"
        or len(timeline["shots"]) > 1
        or timeline["duration"] >= 15
    )


def draft(root, plan):
    data = {}
    begin = 0
    objects = inventory(root, plan)
    for shot in plan["timeline"]["shots"]:
        end = shot["end"]
        key = shot["id"]
        row = {"probe": [round(begin + (end - begin) * u, 6) for u in (0.29, 0.72)]}
        for name, kinds in SUGGEST.items():
            ids = [
                k for k, (s, tags, _) in objects.items() if s == key and tags & kinds
            ]
            if ids or name in EFFECTS:
                row[name] = ids or ""
        data[key] = row
        begin = end
    return data


def decisions(root, plan):
    file = root / FILE
    if not file.exists() and not required(plan):
        if (root / "Inventory.md").is_file():
            need(
                not any(
                    tags & PHYSIKA.keys()
                    for _, tags, _ in inventory(root, plan).values()
                ),
                "Review physical effects with techniques.py PROJECT --init",
            )
        return {}
    need(
        file.is_file(),
        "Run techniques.py PROJECT --init, complete each shot and rebuild inspection.py",
    )
    for a in plan["actors"]:
        if a.get("kind") == "human":
            info = a.get("flow", a)
            need(
                type(info.get("clear")) is bool and info.get("moving") is True,
                "Review each moving human at output scale: set clear and moving for "
                + a["id"],
            )
    data = json.loads(file.read_text())
    shots = plan["timeline"]["shots"]
    need(
        isinstance(data, dict) and set(data) == {s["id"] for s in shots},
        "Techniques.json must cover exactly the current shots",
    )
    ids = {k: s for k, s, *_ in rows(root / "Inventory.md")}
    suggested = draft(root, plan)
    begin = 0
    for s in shots:
        key = s["id"]
        row = data[key]
        need(
            isinstance(row, dict) and set(row) - {"omitted"} == set(suggested[key]),
            "Missing or unexpected techniques for "
            + key
            + ". Expected "
            + str(sorted(suggested[key])),
        )
        times = row["probe"]
        need(
            isinstance(times, list)
            and len(times) == 2
            and all(type(t) in (float, int) for t in times)
            and begin <= times[0] < times[1] < s["end"],
            "Choose two probe times inside " + key,
        )
        omitted = row.get("omitted", {})
        need(isinstance(omitted, dict), "Map omitted effects to IDs and reasons")
        missing = {}
        for effect in ALL_EFFECTS:
            if effect not in row:
                continue
            item = row[effect]
            need(
                complete(item)
                or (
                    isinstance(item, list)
                    and item
                    and all(isinstance(k, str) and ids.get(k) == key for k in item)
                    and len(set(item)) == len(item)
                ),
                f"{key}/{effect}: list the in-shot inventory IDs or explain why omitted",
            )
            if isinstance(item, list):
                candidates = set(suggested[key][effect])
                if effect in PHYSIKA:
                    need(
                        set(item) <= candidates,
                        "Add the physical trait to each ID for " + effect,
                    )
                if candidates - set(item):
                    missing[effect] = candidates - set(item)
        need(
            set(omitted) == set(missing)
            and all(
                isinstance(omitted[f], dict)
                and set(omitted[f]) == names
                and all(map(complete, omitted[f].values()))
                for f, names in missing.items()
            ),
            f"{key}: review omitted IDs or stale reasons {missing}",
        )
        begin = s["end"]
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument(
        "--checks",
        action="store_true",
        help="Draft missing motion checks for an existing project",
    )
    parser.add_argument(
        "--init",
        action="store_true",
        help="Create a draft once. Empty decisions require visual review.",
    )
    args = parser.parse_args()
    root = args.project.resolve()
    plan = json.loads((root / "MotionPlan.json").read_text())
    for a in plan["actors"]:
        print(json.dumps(actor_review(root, a, plan), ensure_ascii=False))
    if (root / "Inventory.md").is_file():
        from composite_plan import hints
        for hint in hints(root, plan):
            print(json.dumps(hint, ensure_ascii=False))
        for name, (shot, tags, _) in inventory(root, plan).items():
            for tag in sorted(tags & PHYSIKA.keys()):
                print(
                    json.dumps(
                        dict(
                            shot=shot,
                            id=name,
                            physika_probe=PHYSIKA[tag],
                            local=LOCAL[tag],
                            guide="references/physika.md",
                        )
                    )
                )
    path = root / FILE
    if args.init:
        if path.exists():
            parser.error(
                "Keep existing Techniques.json. Run without --init to check it."
            )
        data = draft(root, plan)
        with path.open("x") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print("Draft only. Check IDs, times and blank decisions:", path)
    else:
        data = decisions(root, plan)
        if not data:
            print("No effect plan on this older short. Use --init for a new project.")
    if args.checks or (
        args.init and (required(plan) or movement_plan.has_physics(data))
    ):
        checks = root / movement_plan.FILE
        if checks.exists():
            if args.checks:
                parser.error("Keep the current MotionChecks.json. Edit it in place.")
        else:
            with checks.open("x") as f:
                json.dump(
                    movement_plan.draft_checks(root, plan, data),
                    f,
                    indent=2,
                    ensure_ascii=False,
                )
            print("Review regions, calibrate limits and fill missing values:", checks)
    for key, row in data.items():
        print(
            key,
            " ".join(
                name
                + "="
                + (
                    ",".join(row[name])
                    if isinstance(row[name], list)
                    else ("skip" if row[name] else "?")
                )
                for name in ALL_EFFECTS
                if name in row
            ),
        )
    if not (args.init or args.checks):
        from work_plan import FILE as work_file
        from work_plan import schedule, specification, verify_work

        if "allocation" in plan:
            path = root / work_file
            if not path.exists():
                selected = schedule(specification(root, plan, data))
                with path.open("x") as f:
                    json.dump(selected, f, indent=2, ensure_ascii=False)
            verify_work(root, plan, data)
            print("Preparation queue:", path)
        else:
            verify_work(root, plan, data)
        for name in ("ArtDirection.md", "Prompt.md", "Doi-chieu.html", "scene.py"):
            if not (root / name).is_file():
                print("Next: complete", name)
                return
        from inspection import check_page

        check_page(root)
        from review_gate import next_step

        print(next_step(root, plan))


if __name__ == "__main__":
    main()
