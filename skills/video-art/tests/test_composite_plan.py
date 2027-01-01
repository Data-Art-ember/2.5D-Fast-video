"""Exercise the planner, decoded evidence, and existing effect/actor routing."""

import json
import cv2 as cv
import numpy as np
import pytest

from composite_check import audit, verify
from composite_inputs import validate
from composite_plan import hints
from composite_render import apply
from inspection import build
from pilot_review import clip_info
from test_quality_plan import light
from test_work_plan import option
from test_workflow3 import prepare, save
from work_plan import schedule, specification, verify_work


def track(root, name, image, fps=4):
    path = root / (name + ".mkv")
    writer = cv.VideoWriter(
        str(path),
        cv.VideoWriter_fourcc(*"FFV1"),
        fps,
        image.shape[1::-1],
        image.ndim == 3,
    )
    assert writer.isOpened()
    for _ in range(4):
        writer.write(image)
    writer.release()
    return path.name


def tracks(root):
    a = np.zeros((32, 32), "u1")
    a[10:22, 10:22] = 255
    e = np.zeros_like(a)
    e[6:26, 6:26] = 255
    return {
        "A": dict(
            reference=track(root, "base", np.full((32, 32, 3), 50, "u1")),
            edit=track(root, "edit", e),
            alpha=track(root, "alpha", a),
            occlusion=track(root, "old", np.roll(a, -5, 1)),
            aligned=True,
        )
    }


def local(root, name, rating, *, damage=False, halo=False):
    image = np.full((32, 32, 3), 50, "u1")
    image[10:22, 10:22] = 120
    if damage:
        image[:4] = 230
    if halo:
        image[10:22, 9] = 255
    clip = track(root, name, image)
    save(
        root,
        name + ".json",
        dict(
            shot="A",
            option=name,
            window=[0, 1],
            **clip_info(root, clip),
            realism=rating,
            smoothness=rating,
            finding="Synthetic fixture for testing the plan",
        ),
    )
    return dict(
        option(name, 8),
        pilot=name + ".json",
        composite_cost=dict(time=4, mb=3, disk_mb=2),
    )


def project(root):
    plan = prepare(root)
    plan["composite"] = tracks(root)
    plan["composite"]["A"]["limits"] = {"min_db": 38, "max_flag_pct": 5}
    plan["allocation"] = dict(
        workers=1,
        deadline=20,
        credits=0,
        mb=24,
        disk_mb=4,
        choices={
            "A": [
                local(root, "clean", 4),
                local(root, "leak", 5, damage=True),
                local(root, "ring", 5, halo=True),
            ]
        },
    )
    save(root, "MotionPlan.json", plan)
    return plan


def test_routing_limits_and_receipts(tmp_path, monkeypatch):
    plan = project(tmp_path)
    plan["actors"] = [
        dict(
            id="cloud",
            driver="plate",
            kind="human",
            clear=True,
            moving=True,
            plate_layout="matte",
            motion_file="clean.mkv",
            matte_file="alpha.mkv",
        )
    ]
    for o in plan["allocation"]["choices"]["A"]:
        o["cast"] = {"cloud": "isolated_take"}
    spec = specification(tmp_path, plan, {})
    result = schedule(spec)
    picked = result["queue"][0]
    assert picked["option"] == "clean" and result["loads"] == [12]
    assert result["disk_mb"] == 2 and result["mb"] == 23
    assert picked["composite_qc"]["psnr_outside_db"] == "infinite"
    info = picked["composite"]
    assert info["steps"] == [
        "layer_reuse",
        "background_recovery",
        "protected_region",
        "seam_detection",
        "outside_psnr",
    ]
    assert info["reused"] == ["cloud"] and set(info["rejected"]) == {"leak", "ring"}
    assert next(hints(tmp_path, plan))["steps"] == info["steps"]
    save(tmp_path, "WorkPlan.json", result)
    verify_work(tmp_path, plan, {})
    assert "Phục hồi nền" in build(tmp_path)
    monkeypatch.setenv("VIDEOART_PLANNER_PYTHON", str(tmp_path / "absent"))
    backup = schedule(spec)
    assert backup["status"] == "HEURISTIC" and backup["queue"] == result["queue"]
    for cap in [dict(mb=22), dict(deadline=11), dict(disk_mb=1)]:
        with pytest.raises(ValueError):
            schedule(dict(spec, **cap))
    track(tmp_path, "old", np.full((32, 32), 8, "u1"))
    with pytest.raises(ValueError, match="Stale"):
        verify_work(tmp_path, plan, {})


def test_physics_and_incremental_limits(tmp_path):
    plan, effects = light(tmp_path)
    plan["composite"] = tracks(tmp_path)
    cfg = plan["allocation"]
    for o in cfg["choices"]["A"]:
        o["composite_cost"] = dict(time=3, mb=2, disk_mb=5)
    spec = specification(tmp_path, plan, effects)
    assert schedule(spec)["queue"][0]["option"] == "cheap"
    picked = schedule(dict(spec, deadline=13))["queue"][0]
    assert picked["option"] == "rich" and picked["effects"] == ["flame"]
    assert picked["physics"]["flame"]["cloud"] == {"physika": "light.npz"}
    assert picked["disk_mb"] == 85
    assert "outside_psnr" in picked["composite"]["steps"]
    cfg["choices"]["A"][0].pop("composite_cost")
    with pytest.raises(ValueError, match="composite_cost"):
        specification(tmp_path, plan, effects)


def test_delivery_evidence_and_mask_scope(tmp_path):
    p = project(tmp_path)
    clip = tmp_path / "clean.mkv"
    report = audit(tmp_path, p, clip)
    data = dict(file=str(clip), composite=report)
    verify(tmp_path, p, "final", data)
    report["shots"]["A"]["frames"] = 0
    with pytest.raises(ValueError, match="stale"):
        verify(tmp_path, p, "final", data)
    with pytest.raises(ValueError, match="limits failed"):
        audit(tmp_path, p, tmp_path / "leak.mkv")
    p["composite"]["A"] = {"alpha": "alpha.mkv"}
    assert validate(tmp_path, p)
    item = audit(tmp_path, p, clip)["shots"]["A"]
    assert "psnr_outside_db" not in item and "reference_flag_pct" not in item
    p["composite"]["A"] = dict(reference="base.mkv", edit="edit.mkv")
    assert "flag_pct" not in audit(tmp_path, p, clip)["shots"]["A"]
    out = apply(tmp_path, json.dumps(p), 0.0, np.full((32, 32, 3), 80, "u1"))
    assert out[10, 10, 0] == 80 and out[0, 0, 0] == 50


def test_bad_inputs_do_not_turn_into_unmeasured_success(tmp_path):
    p = project(tmp_path)
    a = p["composite"]["A"]
    for bad in (
        dict(aligned=False),
        dict(alpha="../bad"),
        dict(edit="missing"),
        dict(limits={"unknown": 1}),
        dict(control="base.mkv"),
    ):
        with pytest.raises(ValueError):
            validate(tmp_path, dict(p, composite={"A": dict(a, **bad)}))
    with pytest.raises(ValueError):
        validate(tmp_path, dict(p, code_only=True))
    with pytest.raises(ValueError):
        validate(tmp_path, dict(p, composite={"X": a}))
    with pytest.raises(ValueError, match="allocation"):
        verify_work(tmp_path, {k: v for k, v in p.items() if k != "allocation"}, {})
    track(tmp_path, "edit", np.full((32, 32), 255, "u1"))
    with pytest.raises(ValueError, match="protected"):
        audit(tmp_path, p, tmp_path / "clean.mkv")
    track(tmp_path, "edit", np.zeros((32, 32), "u1"), fps=5)
    with pytest.raises(ValueError, match="Align"):
        validate(tmp_path, p)


def test_overlapping_reused_takes_stay_on_one_worker(tmp_path):
    from work_plan import routes

    animal = dict(
        driver="plate", plate_layout="matte", motion_file="a.mov", kind="animal"
    )
    assert routes(animal, {"offline": True}) == {"isolated_take"}
    assert not routes(animal, {"code_only": True})
    assert not routes(animal, {"styles": {"pencil-1B": {}}})
    shots = [dict(id=name, end=i + 1) for i, name in enumerate("ABCD")]
    actors, inventory = [], []
    for s, takes in zip(shots, [["a", "b"], ["./b", "c"], ["c"], ["other"]]):
        for file in takes:
            key = str(len(actors))
            actors.append(dict(animal, id=key, motion_file=file + ".mov"))
            inventory.append(f"| {key} | {s['id']} |")
    (tmp_path / "Inventory.md").write_text("\n".join(inventory))
    plan = dict(actors=actors, fps=4, timeline=dict(duration=4, shots=shots))
    spec = specification(tmp_path, plan, {}, frames=2)
    workers = [item["worker"] for item in schedule(spec)["queue"]]
    assert workers[0] == workers[1] == workers[2] != workers[3]


def test_mixed_job_preserves_all_effects(tmp_path):
    from videoart.effects import ALL_EFFECTS, PHYSIKA

    plan = project(tmp_path)
    ids = {"A": {k: ["cloud"] for k in ALL_EFFECTS}}
    config = plan["allocation"]
    config["physics_review"] = {
        k: {"cloud": "Local only in this test fixture"} for k in PHYSIKA
    }
    for opt in config["choices"]["A"]:
        opt.update(
            effects=list(ALL_EFFECTS),
            disk_mb=1,
            physics={k: {"cloud": "local"} for k in PHYSIKA},
        )
    result = schedule(specification(tmp_path, plan, ids))["queue"][0]
    assert set(result["effects"]) == set(ALL_EFFECTS)
    assert set(result["physics_review"]) == set(PHYSIKA)
    assert len(result["composite"]["steps"]) == 4
    with pytest.raises(ValueError, match="own reference"):
        audit(tmp_path, plan, tmp_path / "base.mkv")
    config["choices"]["A"][0]["effects"].remove("matsynth")
    with pytest.raises(ValueError, match="No pilot meets"):
        specification(tmp_path, plan, ids)
