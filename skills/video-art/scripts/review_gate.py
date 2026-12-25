"""Bind approval and screening evidence to project inputs and encoded bytes."""

import json, hashlib, sys, subprocess
from pathlib import Path
import cv2 as cv
from story import need, complete, story
from sana import digest


def read(p):
    return json.loads(p.read_text())


def fingerprint(root, d):
    paths = {
        root / s
        for s in [
            "ArtDirection.md",
            "Prompt.md",
            "Inventory.md",
            "MotionPlan.json",
            "scene.py",
        ]
    }
    paths.update(root.glob("*.py"))
    paths.update(root / s["image"] for s in d["timeline"]["shots"])
    paths.update(
        root / f
        for a in d["actors"]
        for f in a["sources"] + a.get("intervals", [])
        if f.endswith((".npz", ".npy"))
    )
    paths.update(root / f for f in d.get("dependencies", []))
    return hashlib.sha256(
        json.dumps(
            [(str(p.relative_to(root)), digest(p)) for p in sorted(paths)]
        ).encode()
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


def before(root, d, stage):
    objects = story(root, d)
    key = fingerprint(root, d)
    print("Plan SHA256", key, flush=True)
    verify(root, d, "plan", key, objects)
    for prev in ["motion", "art", "final"]:
        if prev == stage:
            break
        rec = read(root / (prev + ".render.json"))
        film = Path(rec["file"])
        need(rec["inputs"] == key and rec["sha256"] == digest(film), "Stale " + prev)
        verify(root, d, prev, rec["sha256"], objects)
    return key


def record(root, stage, out, key):
    data = dict(inputs=key, file=str(out), sha256=digest(out))
    (root / (stage + ".render.json")).write_text(json.dumps(data, indent=2))
    print(stage, data["sha256"])


def finish(root):
    from sync_qc import audit
    from preflight import check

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
            d["size"],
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
    (root / "Delivery.json").write_text(json.dumps(receipt, indent=2))
    print("Delivery checks complete", rec["sha256"])


if __name__ == "__main__":
    finish(Path(sys.argv[1]).resolve())
