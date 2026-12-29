"""Synthetic rankings exercise policy only, never visual ratings for a real film."""

import json
import cv2 as cv

import numpy as np
import pytest
from test_work_plan import option, trial, save
from test_techniques import complete_plan
from work_plan import schedule, specification, verify_work
from inspection import build
from pilot_review import clip_info
from effect_probe import measure
from review_gate import fingerprint
from techniques import draft, decisions
from videoart.physics import PhysicalLayer


def pilot(root, plan, shot, name, ratings, **kw):
    file = f"{shot}-{name}.json"
    begin = 0 if shot == "A" else 1
    clip = root / (file + ".mp4")
    writer = cv.VideoWriter(
        str(clip), cv.VideoWriter_fourcc(*"mp4v"), plan["fps"], (32, 32)
    )
    assert writer.isOpened()
    for i in range(plan["fps"]):
        writer.write(np.full((32, 32, 3), (sum(name.encode()) + 17 * i) % 255, "u1"))
    writer.release()
    save(
        root,
        file,
        dict(
            shot=shot,
            option=name,
            window=[begin, begin + 1],
            **clip_info(root, clip.name),
            realism=ratings[0],
            smoothness=ratings[1],
            finding="Checked contact, rhythm and edge stability",
        ),
    )
    return dict(option(name, 5), pilot=file, **kw)


def light(root):
    plan, _ = complete_plan(root)
    plan["object_traits"] = {"cloud": ["flame"]}
    data = draft(root, plan)
    for k, v in data["A"].items():
        if not v:
            data["A"][k] = "Outside the pilot crop for this shot"
    save(root, "Techniques.json", data)
    fx = decisions(root, plan)
    choices = [
        pilot(
            root,
            plan,
            "A",
            "cheap",
            (5, 3),
            effects=["flame"],
            physics={"flame": {"cloud": "local"}},
            disk_mb=0,
        ),
        pilot(
            root,
            plan,
            "A",
            "rich",
            (4, 4),
            credits=1,
            time=10,
            effects=["flame"],
            physics={"flame": {"cloud": {"physika": "light.npz"}}},
            disk_mb=80,
        ),
    ]
    plan["allocation"] = dict(
        workers=1, deadline=12, credits=1, mb=80, disk_mb=100, choices={"A": choices}
    )
    save(root, "MotionPlan.json", plan)
    return plan, fx


def test_quality_first_and_evidence(tmp_path, monkeypatch):
    plan, fx = light(tmp_path)
    spec = specification(tmp_path, plan, fx)
    out = schedule(spec)
    assert out["queue"][0]["option"] == "rich" and out["quality"]["floor"] == 4
    assert out["disk_mb"] == 80
    save(tmp_path, "WorkPlan.json", out)
    verify_work(tmp_path, plan, fx)
    assert "Physika lamp" in build(tmp_path)
    for caps in [dict(credits=0), dict(disk_mb=79), dict(deadline=8)]:
        assert schedule(dict(spec, **caps))["queue"][0]["option"] == "cheap"
    monkeypatch.setenv("VIDEOART_PLANNER_PYTHON", str(tmp_path / "absent"))
    assert schedule(spec)["queue"][0]["option"] == "rich"
    pilot(tmp_path, plan, "A", "rich", (3, 3))
    with pytest.raises(ValueError, match="Stale"):
        verify_work(tmp_path, plan, fx)
    assert schedule(specification(tmp_path, plan, fx))["queue"][0]["option"] == "cheap"


def test_two_shot_bottleneck_and_tiebreak(tmp_path, monkeypatch):
    plan, fx = trial(tmp_path)
    cfg = plan["allocation"]
    for shot, base in (("A", (3, 5)), ("B", (4, 4))):
        cfg["choices"][shot] = [
            pilot(tmp_path, plan, shot, "base", base),
            pilot(
                tmp_path,
                plan,
                shot,
                "upgrade",
                (4, 4) if shot == "A" else (5, 5),
                credits=1,
            ),
        ]
    ans = schedule(specification(tmp_path, plan, fx))
    assert [x["option"] for x in ans["queue"]] == ["upgrade", "base"]
    with monkeypatch.context() as context:
        context.setenv("VIDEOART_PLANNER_PYTHON", str(tmp_path / "absent"))
        offline = schedule(specification(tmp_path, plan, fx))
        assert [x["option"] for x in offline["queue"]] == ["upgrade", "base"]
    cfg["choices"]["B"].pop()
    pilot(tmp_path, plan, "A", "base", (4, 4))
    assert schedule(specification(tmp_path, plan, fx))["credits"] == 0


def test_block_unverified_or_missing_alternatives(tmp_path):
    plan, fx = light(tmp_path)
    cfg = plan.pop("allocation")
    with pytest.raises(ValueError, match="allocation"):
        verify_work(tmp_path, plan, fx)
    plan["allocation"] = cfg
    local, rich = cfg["choices"]["A"]
    rich["physics"] = {}
    with pytest.raises(ValueError, match="physical layer"):
        specification(tmp_path, plan, fx)
    cfg["choices"]["A"].pop()
    with pytest.raises(ValueError, match="Compare local"):
        specification(tmp_path, plan, fx)
    cfg["physics_review"] = {
        "flame": {"cloud": "The simulation did not fit available storage"}
    }
    assert schedule(specification(tmp_path, plan, fx))["queue"][0]["option"] == "cheap"
    file = tmp_path / local["pilot"]
    save(tmp_path, file.name, dict(json.loads(file.read_text()), smoothness=2))
    with pytest.raises(ValueError, match="ratings"):
        specification(tmp_path, plan, fx)


def test_layer_dispatch_and_per_object_mute(tmp_path):
    plan, fx = light(tmp_path)
    out = schedule(specification(tmp_path, plan, fx))
    save(tmp_path, "WorkPlan.json", out)
    with pytest.raises(ValueError, match="Missing local"):
        fingerprint(tmp_path, plan)
    file = tmp_path / "light.npz"
    np.savez(
        file,
        preset="lamp",
        fps=2,
        frames=2,
        field=np.ones((2, 5, 5)),
        power=[0.0, 10.0],
    )
    before = fingerprint(tmp_path, plan)
    layer = PhysicalLayer(tmp_path, "A", "flame", "cloud")

    def draw(t):
        rgb = np.zeros((32, 32, 3), "u1")
        layer.draw(
            t, lambda: pytest.fail("Wrong backend"), lambda s: rgb.fill(int(s["power"]))
        )
        return rgb

    assert draw(0.25)[0, 0, 0] == 5
    assert measure(tmp_path, fx, draw)["A"]["flame"]["cloud"][2] == 1024
    with pytest.raises(ValueError, match="No visible"):
        measure(tmp_path, fx, lambda t: np.full((32, 32, 3), round(t * 100), "u1"))
    with pytest.raises(ValueError, match="Outside Physika"):
        draw(1)
    np.savez(file, preset="cloth", fps=2, frames=2)
    assert before != fingerprint(tmp_path, plan)
    with pytest.raises(ValueError, match="Wrong Physika"):
        PhysicalLayer(tmp_path, "A", "flame", "cloud")
    out = schedule(dict(specification(tmp_path, plan, fx), credits=0))
    save(tmp_path, "WorkPlan.json", out)
    layer = PhysicalLayer(tmp_path, "A", "flame", "cloud")
    ran = []
    layer.draw(
        0.5, lambda: ran.append("local"), lambda s: pytest.fail("Unexpected simulation")
    )
    assert ran == ["local"]


def test_changed_media_and_duplicate_scores(tmp_path):
    plan, fx = light(tmp_path)
    cfg = plan["allocation"]
    record = tmp_path / cfg["choices"]["A"][1]["pilot"]
    data = json.loads(record.read_text())
    clip = tmp_path / data["clip"]
    original = clip.read_bytes()
    alternate = record.with_name("A-cheap.json.mp4")
    clip.write_bytes(alternate.read_bytes())
    with pytest.raises(ValueError, match="footage changed"):
        specification(tmp_path, plan, fx)
    save(tmp_path, record.name, dict(data, **clip_info(tmp_path, clip.name)))
    with pytest.raises(ValueError, match="same clip"):
        specification(tmp_path, plan, fx)
    clip.write_bytes(original)
    save(tmp_path, record.name, data)
    spec = specification(tmp_path, plan, fx)
    assert spec["jobs"][0]["options"][1]["clip_sha256"] == data["clip_sha256"]


def test_native_water_cadence(tmp_path):
    plan, _ = light(tmp_path)
    plan["fps"] = 48
    save(
        tmp_path,
        "WorkPlan.json",
        dict(
            queue=[
                dict(shot="A", physics={"liquid": {"cloud": {"physika": "water.npz"}}})
            ]
        ),
    )
    pts = np.ones((3, 3))
    faces = np.array([[0, 1, 2]])

    def write(fps):
        np.savez(
            tmp_path / "water.npz",
            preset="water",
            fps=fps,
            frames=2,
            v0_0=pts,
            v1_0=pts * 2,
            f0_0=faces,
            f1_0=faces,
        )

    write(24)
    with pytest.raises(ValueError, match="delivery fps"):
        fingerprint(tmp_path, plan)
    write(48)
    assert fingerprint(tmp_path, plan)
    layer = PhysicalLayer(tmp_path, "A", "liquid", "cloud")
    assert layer.sample(1 / 48)["meshes"][0][0][0, 0] == 2


def test_no_sharing_one_probe_between_two_lamps(tmp_path):
    (tmp_path / "Inventory.md").write_text(
        "| a | A | flame | 0,0,1,1 | Light on left |\n"
        "| b | A | flame | 0,0,1,1 | Light on right |\n"
    )
    save(
        tmp_path,
        "WorkPlan.json",
        dict(queue=[dict(shot="A", physics={"flame": {"a": "local", "b": "local"}})]),
    )
    a = PhysicalLayer(tmp_path, "A", "flame", "a")
    fx = {"A": {"probe": [0.1, 0.9], "flame": ["a", "b"]}}

    def draw(t):
        rgb = np.zeros((16, 16, 3), "u1")
        a.draw(t, lambda: rgb.fill(int(t * 100)), None)
        return rgb

    with pytest.raises(ValueError, match="A/flame/b"):
        measure(tmp_path, fx, draw)
