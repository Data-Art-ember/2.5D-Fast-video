"""Plan effect tests by shot. No prompts, downloads, model calls or approvals."""

import argparse
import json
from pathlib import Path

from motion_audit import actor_review
from story import complete, need, rows
from videoart.effects import EFFECTS

FILE = "Techniques.json"
# Exact, structured Inventory kinds. Never infer absence from prose or a filename.
SUGGEST = {
    "wind": {
        "wind",
        "grass",
        "reeds",
        "tree",
        "cloud",
        "cloudfall",
        "atmosphere",
        "steam",
    },
    "reeds": {"reeds", "grass"},
    "clouds": {"cloud", "cloudfall", "atmosphere"},
    "steam": {"steam"},
    "matsynth": {"material", "terrain", "surface", "stone", "wood", "tiled"},
    "synth6k": {"cloud", "cloudfall", "atmosphere", "tiled", "repeat"},
}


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
    objects = list(rows(root / "Inventory.md"))
    for shot in plan["timeline"]["shots"]:
        end = shot["end"]
        key = shot["id"]
        row = {"probe": [round(begin + (end - begin) * u, 6) for u in (0.29, 0.72)]}
        for name, kinds in SUGGEST.items():
            row[name] = [
                k for k, s, kind, *_ in objects if s == key and kind in kinds
            ] or ""
        data[key] = row
        begin = end
    return data


def decisions(root, plan):
    file = root / FILE
    if not file.exists() and not required(plan):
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
    begin = 0
    for s in shots:
        key = s["id"]
        row = data[key]
        need(
            isinstance(row, dict) and set(row) == {"probe", *EFFECTS},
            "Missing or unexpected techniques for " + key,
        )
        times = row["probe"]
        need(
            isinstance(times, list)
            and len(times) == 2
            and all(type(t) in (float, int) for t in times)
            and begin <= times[0] < times[1] < s["end"],
            "Choose two probe times inside " + key,
        )
        for effect in EFFECTS:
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
        begin = s["end"]
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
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
                for name in EFFECTS
            ),
        )
    if not args.init:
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
