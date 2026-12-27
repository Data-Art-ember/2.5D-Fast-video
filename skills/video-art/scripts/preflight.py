"""Skill-local review before rendering. No global hooks, downloads or project execution."""

import json
from pathlib import Path

import numpy as np
from videoart import check_stride, profile

ROOT = Path(__file__).resolve().parents[1] / "references"


def references(style):
    if style.startswith("pencil-"):
        from style import select
        key = style[7:]
        if len(key) != 2 or key[-1] not in "AB":
            raise ValueError("Select a Pencil plate such as pencil-1B")
        return [Path(select(key)["sample"])]
    if style not in ("night", "wide", "close", "custom"):
        raise ValueError("Use night, wide, close, pencil-1A through pencil-8A (or B), or custom")
    if style == "custom":
        return []
    paths = sorted((ROOT / "frames" / style).glob("*.jpg"))
    if not paths:
        raise ValueError("Missing packaged examples for " + style)
    return paths + sorted((ROOT / "private" / style).glob("*.[jp][pn]g"))


def require(x, message):
    if not x:
        raise ValueError(message)


def check(folder):
    folder = Path(folder)
    plan = folder / "MotionPlan.json"
    require(
        plan.is_file(),
        "Create MotionPlan.json using references/workflow3.md before rendering",
    )
    d = json.loads(plan.read_text())
    require(
        (folder / "Prompt.md").is_file() and (folder / "Prompt.md").read_text().strip(),
        "Missing Prompt.md",
    )
    require(d.get("styles") and isinstance(d["styles"], dict), "Missing styles")
    for style, notes in d["styles"].items():
        require(isinstance(notes, dict), "Expected image notes")
        seen = set()
        for file in references(style):
            note = notes.get(file.name)
            require(
                isinstance(note, str) and note.strip() and note.strip() not in seen,
                f"Open {file} and record a distinct observation",
            )
            seen.add(note.strip())
        if style == "custom":
            require(notes.get("intent"), "Describe the custom direction")
    pencil = {name for name in d["styles"] if name.startswith("pencil-")}
    if pencil:
        require(d.get("workflow") == 3, "Pencil films use Workflow 3")
        from pencil_queue import asset_paths
        asset_paths(folder, d)
        for shot in d.get("timeline", {}).get("shots", []):
            if len(pencil) > 1 or "pencil" in shot:
                require(shot.get("pencil") in pencil, "Choose a reviewed Pencil style per shot")
    actors = d.get("actors")
    require(isinstance(actors, list), "Declare actors, [] only for an empty cast")
    if not actors:
        require(d.get("empty_cast_reason"), "Explain empty cast")
    ids = set()
    for a in actors:
        require(
            a.get("id") and a.get("action") and a.get("contacts"),
            "Missing ID, action or contacts",
        )
        require(a["id"] not in ids, "Duplicate actor ID")
        ids.add(a["id"])
        sources = a.get("sources", [])
        require(isinstance(sources, list), "Use a list of motion sources")
        if d.get("workflow") == 3 and a.get("driver") == "plate":
            continue  # Baked motion is checked in story, not a second walking rig.
        if d.get("workflow") == 3 and not sources:
            raise ValueError(
                f"Missing motion for {a['id']}. Assign a local source or bind a reviewed Flow cell for a clearly visible moving person."
            )
        if not sources and d.get("workflow") != 3:
            require(
                a.get("fallback") and a.get("test"),
                "Record why no matching track and how tested",
            )
        for role in sources:
            if d.get("workflow") == 3 and (
                role == "visitor" or a.get("kind") == "animal" or a.get("driver") == "pencil"
            ):
                continue
            if role in ("adult", "child", "lamp"):
                f, _ = profile(role)
                require(np.isfinite(f(0.5)).all(), "Invalid profile")
            else:
                with np.load(folder / role, allow_pickle=False) as data:
                    xyz = data["xyz"]
                    require(
                        xyz.ndim == 3
                        and xyz.shape[1:] == (64, 3)
                        and len(xyz) >= 8
                        and np.isfinite(xyz).all()
                        and np.ptp(xyz, axis=0).max() > 0,
                        "Invalid custom GNM track",
                    )
                    if d.get("workflow") == 3 or (
                        "solver" in data
                        and str(data["solver"].item()) == "gnm-directions-v1"
                    ):
                        from videoart.kinematics import check_coverage

                        check_coverage(data, a, d["fps"])
        require(type(a.get("walking")) is bool, "Declare walking true or false")
        if a["walking"]:
            require(
                isinstance(d.get("fps"), (float, int)) and d["fps"] > 0, "Missing fps"
            )
            require(
                isinstance(a.get("intervals"), list) and a.get("intervals"),
                "Export unwrapped step counts for each continuous walk",
            )
            for path in a["intervals"]:
                beats = np.load(folder / path, allow_pickle=False)
                require(
                    beats.ndim == 1 and len(beats) > d["fps"] * 0.5,
                    "Need at least a half second of step samples",
                )
                for window in (0.5, 1.0):
                    if window == 1 and len(beats) <= d["fps"]:
                        continue
                    bad = check_stride(beats, d["fps"], window)
                    if len(bad) and not a.get("intentional_change"):
                        raise ValueError(
                            f"{a['id']} review cadence near {bad[0, 0]:.2f}s in {path}"
                        )
    if "timeline" in d:
        from videoart.events import validate

        validate(d["timeline"], ids, folder)
    elif d.get("workflow") in (2, 3):
        raise ValueError("Missing timeline for workflow 2/3")
    if d.get("workflow") == 3:
        from story import story

        require(
            "timeline" in d and type(d.get("fps")) is int and d["fps"] > 0,
            "Need timeline and fps",
        )
        story(folder, d)
        from movement_plan import contract
        from techniques import decisions
        from work_plan import verify_work

        effects = decisions(folder, d)
        contract(folder, d, effects)
        verify_work(folder, d, effects)
        from motion_audit import audit

        report = audit(folder, actors)
        print(
            "Plan only (no visual verdict):",
            report["inputs"],
            "unverified origin:",
            len(report["unverified"]),
            "pairs for review:",
            sum(not p["explained"] for p in report["pairs"]),
            "see motion_audit.py PROJECT",
        )
        if d.get("render_ready") is False or d.get("blockers"):
            print("PREVIEW ONLY:", d.get("blockers", []))
    return True


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, nargs="?")
    parser.add_argument("--show")
    parser.add_argument("--stage", choices=["motion", "art", "final"])
    args = parser.parse_args()
    if args.show:
        for p in references(args.show):
            print(p)
    elif args.project:
        check(args.project)
        if args.stage:
            from readiness import ready

            ready(
                args.project,
                json.loads((args.project / "MotionPlan.json").read_text()),
                args.stage,
            )
    else:
        parser.error("Specify project or --show STYLE")
