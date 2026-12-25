"""Skill-local review before rendering. No global hooks, downloads or project execution."""

from pathlib import Path
import json, sys
import numpy as np
from videoart import profile, check_stride

ROOT = Path(__file__).resolve().parents[1] / "references"


def references(style):
    if style not in ("night", "wide", "close", "custom"):
        raise ValueError("Use night, wide, close or custom")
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
        "Create MotionPlan.json using references/hue.md before rendering",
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
        if d.get("workflow") == 3 and not sources and not a.get("sana_prompt"):
            raise ValueError("Missing MoCap: prepare generic sana_prompt for SANA")
        if not sources and d.get("workflow") != 3:
            require(
                a.get("fallback") and a.get("test"),
                "Record why no matching track and how tested",
            )
        for role in sources:
            if d.get("workflow") == 3 and (
                role == "visitor" or a.get("kind") == "animal"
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
        raise ValueError("Missing timeline for workflow 2")
    if d.get("workflow") == 3:
        from story import story

        require(
            "timeline" in d and type(d.get("fps")) is int and d["fps"] > 0,
            "Need timeline and fps",
        )
        story(folder, d)
    return True


if __name__ == "__main__":
    if sys.argv[1:2] == ["--show"]:
        for p in references(sys.argv[2]):
            print(p)
    else:
        check(sys.argv[1])
