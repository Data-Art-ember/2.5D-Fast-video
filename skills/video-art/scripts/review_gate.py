"""Bind approval and screening evidence to project inputs and encoded bytes."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

import cv2 as cv
import composite_check
import movement_plan
import work_plan
from composite_inputs import paths as track_paths
from effect_probe import verify_effects
from flow_link import inputs as flow_inputs
from media_digest import digest
from motion_proof import inspect, verify_proof
from readiness import ready, size_arg, verify_probes
from story import complete, need, story
from techniques import FILE, decisions


def read(p):
    return json.loads(p.read_text())


def fingerprint(root, d):
    paths = {
        root / s
        for s in [
            "ArtDirection.md",
            "Prompt.md",
            "Inventory.md",
            "scene.py",
        ]
    }
    paths.update(root.glob("*.py"))
    if (root / FILE).is_file():
        paths.add(root / FILE)
    checks = root / movement_plan.FILE
    if checks.is_file():
        paths.add(checks)
        paths.update(movement_plan.references(root, read(checks)))
    for row in d.get("composite", {}).values():
        paths.update(root / path.relative_to(root.resolve()) for _, path in track_paths(root, row))
    if "allocation" in d:
        paths.add(root / work_plan.FILE)
        from pilot_review import paths as physical_paths

        for job in read(root / work_plan.FILE)["queue"]:
            for tag, _, file in physical_paths(job):
                p = (root / file).resolve()
                need(
                    p.is_relative_to(root.resolve()) and p.is_file(),
                    "Missing local Physika file " + file,
                )
                if tag == "liquid":
                    with np.load(p, allow_pickle=False) as take:
                        need(
                            str(take["preset"]) == "water"
                            and int(take["fps"]) >= d["fps"],
                            "Bake water at delivery fps to avoid repeated frames",
                        )
                paths.add(root / file)
    for actor in d["actors"]:
        if "flow" in actor:
            paths.update(flow_inputs(root, actor))
    paths.update(root / a["matte_file"] for a in d["actors"] if a.get("matte_file"))
    paths.update(root / s["image"] for s in d["timeline"]["shots"])
    paths.update(
        root / e["file"] for e in d["timeline"]["bank"].values() if "file" in e
    )
    paths.update(
        root / a["motion_file"] for a in d["actors"] if a.get("driver") == "plate"
    )
    paths.update(
        root / f
        for a in d["actors"]
        for f in a["sources"] + a.get("intervals", [])
        if f.endswith((".npz", ".npy"))
    )
    paths.update(root / f for f in d.get("dependencies", []) if f != "MotionPlan.json")
    # Clearing preview-only flags must not invalidate unchanged creative inputs.
    plan = {k: v for k, v in d.items() if k not in ("render_ready", "blockers")}
    skill = Path(__file__).resolve().parents[1]
    runtime = set((skill / "scripts").rglob("*.py"))
    runtime.update((skill / "assets/motion").glob("*.json"))
    from videoart.casting import is_pencil
    if is_pencil(d):
        from preflight import references
        from pencil_queue import asset_paths
        paths.update(asset_paths(root, d))
        runtime.update((skill / "assets/pencil/hybrid").glob("*.json"))
        paths.update(p for p in root.rglob("*.cjs") if "node_modules" not in p.parts)
        runtime.update((skill / "assets").rglob("*.cjs"))
        runtime.update((skill / "assets/engine").rglob("*.py"))
        runtime.add(skill / "scripts/pencil_worker.cjs")
        runtime.add(skill / "references/pencil_art_direction_lookdev.md")
        for style in d["styles"]:
            if style.startswith("pencil-"):
                runtime.update(references(style))
    project = [(str(p.relative_to(root)), digest(p)) for p in sorted(paths)]
    library = [(str(p.relative_to(skill)), digest(p)) for p in sorted(runtime)]
    return hashlib.sha256(
        json.dumps([plan, project, library], sort_keys=True).encode()
    ).hexdigest()


def verify(root, d, stage, key, objects):
    item = read(root / (stage + ".review.json"))
    need(
        item["sha256"] == key and item["verdict"] == "pass",
        "Stale review or unresolved feedback",
    )
    need(
        complete(item["assessment"]) and complete(item["response"]),
        "Review and answer feedback",
    )
    need(
        set(item["objects"]) == set(objects)
        and all(map(complete, item["objects"].values())),
        "Review every ID",
    )
    if stage in ("plan", "final"):
        need(
            item["agent_id"]
            and item["reviewer_model"]
            and item["reviewer_model"] != item["primary_model"]
            and item["independent"] is True,
            "Independent review required",
        )
    if stage == "final":
        need(
            complete(item["video_analysis"])
            and complete(item["naturalness"])
            and item["analysis_id"].strip(),
            "Video analysis and naturalness review required",
        )
    if stage == "plan":
        need(
            len(item["layers"]) == 12
            and all(map(complete, item["layers"]))
            and len(set(item["layers"])) == 12,
            "Review each layer",
        )
    else:
        if (root / movement_plan.FILE).is_file():
            manual = read(root / movement_plan.FILE)["manual"]
            findings = item.get("manual", {})
            need(
                set(manual) == set(findings) and all(map(complete, findings.values())),
                "Review every manual motion risk at 1x",
            )
        need(
            item["speed"] == 1 and len(item["shots"]) == len(d["timeline"]["shots"]),
            "Review at 1x",
        )
        start = 0
        for s, r in zip(d["timeline"]["shots"], item["shots"]):
            need(
                start <= r["at"] < s["end"] and complete(r["finding"]),
                "Timestamp each shot",
            )
            start = s["end"]
    if d["mode"] == "director" and stage in ("plan", "motion"):
        need(
            item.get("user_reply", "").strip() and item.get("approved") is True,
            "Await user approval",
        )


def next_step(root, plan):
    """Resume advice only. Never write approval or skip a regular render gate."""
    key = fingerprint(root, plan)
    print("Plan SHA256", key)
    objects = story(root, plan)
    data = decisions(root, plan)
    movement_plan.contract(root, plan, data)
    work_plan.verify_work(root, plan, data)
    for stage in ("plan", "motion", "art", "final"):
        if stage == "motion":
            from pencil_probe import verify_tests
            try:
                verify_tests(root, plan, key)
            except (ValueError, KeyError, OSError) as e:
                return f"Run pencil_probe.py: {e}"
        stamp = key
        if stage != "plan":
            try:
                rec = read(root / (stage + ".render.json"))
                need(
                    rec["inputs"] == key and digest(Path(rec["file"])) == rec["sha256"],
                    "stale file",
                )
                verify_probes(plan["actors"], rec.get("probes", {}))
                verify_effects(data, rec.get("effects", {}))
                verify_proof(root, plan, data, stage, rec)
                composite_check.verify(root, plan, stage, rec)
                stamp = rec["sha256"]
            except (OSError, ValueError, KeyError, TypeError) as e:
                return f"Next render or repair: {stage} ({e})"
        try:
            verify(root, plan, stage, stamp, objects)
        except (OSError, ValueError, KeyError, TypeError) as e:
            return f"Next review: {stage} ({e})"
    return "Verify delivery with review_gate.py before handing over."


def approved_plan(root, d, stage):
    need(d == read(root / "MotionPlan.json"), "Reload changed MotionPlan.json")
    objects = story(root, d)
    ready(root, d, stage)
    effects = decisions(root, d)
    movement_plan.contract(root, d, effects)
    work_plan.verify_work(root, d, effects)
    key = fingerprint(root, d)
    print("Plan SHA256", key, flush=True)
    verify(root, d, "plan", key, objects)
    return key


def before(root, d, stage):
    from pencil_probe import verify_tests
    key = approved_plan(root, d, stage)
    verify_tests(root, d, key)
    objects = story(root, d)
    effects = decisions(root, d)
    for prev in ["motion", "art", "final"]:
        if prev == stage:
            break
        rec = read(root / (prev + ".render.json"))
        film = Path(rec["file"])
        need(rec["inputs"] == key and rec["sha256"] == digest(film), "Stale " + prev)
        verify_probes(d["actors"], rec.get("probes", {}))
        verify_effects(effects, rec.get("effects", {}))
        verify_proof(root, d, effects, prev, rec)
        composite_check.verify(root, d, prev, rec)
        verify(root, d, prev, rec["sha256"], objects)
    return key


def record(root, stage, out, key, probes=None, effects=None, composite=None):
    data = dict(inputs=key, file=str(out), sha256=digest(out), probes=probes or {})
    data["effects"] = effects or {}
    plan = read(root / "MotionPlan.json")
    if stage == "final" and plan.get("composite"):
        need(composite and composite["sha256"] == data["sha256"], "Measure the encoded edit")
        data["composite"] = composite
    if movement_plan.required(plan) or (root / movement_plan.FILE).exists():
        selected = decisions(root, plan)
        data["proof"] = inspect(root, plan, selected, stage, out, key, data["sha256"])
    (root / (stage + ".render.json")).write_text(json.dumps(data, indent=2))
    if "proof" in data:
        verify_proof(root, plan, selected, stage, data)
    print(stage, data["sha256"])


def finish(root):
    from preflight import check
    from sync_qc import audit

    check(root)
    d = read(root / "MotionPlan.json")
    need(d["workflow"] == 3, "Expected workflow 3")
    before(root, d, "delivery")
    rec = read(root / "final.render.json")
    obs = read(root / "Observed.json")
    need(
        obs["sha256"] == rec["sha256"] and obs["fps"] == d["fps"], "Wrong observed film"
    )
    errors = audit(d["timeline"], obs["events"], d["fps"])
    need(not errors, str(errors))
    playback = read(root / "Screen.json")
    need(
        playback["sha256"] == rec["sha256"]
        and playback["elapsed"] >= d["timeline"]["duration"] - 0.5,
        "Run screen.py",
    )
    cap = cv.VideoCapture(rec["file"])
    need(cap.isOpened(), "Unreadable film")
    for key, e in obs["events"].items():
        cap.set(cv.CAP_PROP_POS_FRAMES, round(e["picture"] * d["fps"]))
        ok, frame = cap.read()
        need(
            ok and hashlib.sha256(frame.tobytes()).hexdigest() == e["frame_sha256"],
            "Frame proof " + key,
        )
    cap.release()
    subprocess.run(
        [
            sys.executable,
            Path(__file__).with_name("check.py"),
            rec["file"],
            "--fps",
            str(d["fps"]),
            "--seconds",
            str(d["timeline"]["duration"]),
            "--size",
            size_arg(d["size"]),
        ]
        + (["--silent"] if d.get("silent") else []),
        check=True,
    )
    receipt = dict(
        film=rec["sha256"],
        files={
            f: digest(root / f)
            for f in [
                "Observed.json",
                "Screen.json",
                "plan.review.json",
                "motion.review.json",
                "art.review.json",
                "final.review.json",
            ]
        },
    )
    from pencil_probe import targets
    if targets(d):
        receipt["files"]["PencilTests.json"] = digest(root / "PencilTests.json")
    if "composite" in rec:
        receipt["files"]["final.render.json"] = digest(root / "final.render.json")
    if "proof" in rec:
        for stage in ("motion", "art", "final"):
            receipt["files"][stage + ".proof.json"] = digest(
                root / (stage + ".proof.json")
            )
    (root / "Delivery.json").write_text(json.dumps(receipt, indent=2))
    print("Delivery checks complete", rec["sha256"])


if __name__ == "__main__":
    finish(Path(sys.argv[1]).resolve())
