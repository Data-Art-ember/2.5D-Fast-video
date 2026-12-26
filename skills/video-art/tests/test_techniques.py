"""A short end-to-end fixture for the long-form production gates."""

import json
import subprocess
import sys

import numpy as np
import pytest
from effect_probe import measure, verify_effects
from motion_audit import actor_review
from review_gate import before, next_step
from techniques import FILE, decisions, draft, required
from test_workflow3 import S, build, fingerprint, prepare, review, save
from videoart.effects import EFFECTS, gain, muted


def complete_plan(root):
    p = prepare(root)
    p["motion_policy"] = "B"
    save(root, "MotionPlan.json", p)
    data = draft(root, p)
    for name in EFFECTS:
        data["A"][name] = "Interior frame, no outdoor elements in view"
    data["A"]["steam"] = ["cloud"]
    save(root, FILE, data)
    (root / "Doi-chieu.html").write_text(build(root))
    return p, data


def test_short_legacy_and_automatic_long_gate(tmp_path):
    plan = prepare(tmp_path)
    assert not required(plan)
    plan["timeline"]["duration"] = 60.0
    assert required(plan)
    plan["timeline"]["duration"] = 1.0
    plan["timeline"]["shots"].append(
        dict(plan["timeline"]["shots"][0], id="B", end=2.0)
    )
    assert required(plan)
    with pytest.raises(ValueError, match="--init"):
        decisions(tmp_path, plan)
    data = draft(tmp_path, plan)
    data.pop("B")
    save(tmp_path, FILE, data)
    with pytest.raises(ValueError, match="cover exactly"):
        decisions(tmp_path, plan)


def test_two_shots_inventory_and_resume(tmp_path):
    p = prepare(tmp_path)
    p["timeline"]["duration"] = 2
    p["timeline"]["shots"].append(dict(p["timeline"]["shots"][0], id="B", end=2.0))
    save(tmp_path, "MotionPlan.json", p)
    (tmp_path / "Inventory.md").write_text(
        "| hot | A | steam | 0,0,1,1 | Tea held by a window |\n"
        "| sky | B | cloudfall | 0,0,1,1 | Vapor above a ridge |\n"
        "| tips | B | reeds | 0,0,1,1 | Stems above the trail |\n"
        "| ground | B | terrain | 0,0,1,1 | Exposed red soil |\n"
    )
    cmd = [sys.executable, S / "techniques.py", tmp_path, "--init"]
    subprocess.run(cmd, check=True)
    data = json.loads((tmp_path / FILE).read_text())
    assert data["A"]["steam"] == ["hot"]
    b = data["B"]
    assert b["clouds"] == b["synth6k"] == ["sky"]
    assert b["wind"] == ["sky", "tips"] and b["reeds"] == ["tips"]
    assert b["matsynth"] == ["ground"]
    assert 1 < b["probe"][0] < b["probe"][1] < 2
    with pytest.raises(ValueError, match="A/reeds"):
        decisions(tmp_path, p)
    for row in data.values():
        for k in EFFECTS:
            row[k] = row[k] or "Not visible in this crop of the test scene"
    save(tmp_path, FILE, data)
    assert decisions(tmp_path, p) == data
    assert subprocess.run(cmd, capture_output=True, check=False).returncode != 0
    assert decisions(tmp_path, p) == data
    b["steam"] = ["hot"]
    save(tmp_path, FILE, data)
    with pytest.raises(ValueError, match="B/steam"):
        decisions(tmp_path, p)


def test_fail_closed_and_restore(tmp_path):
    p, data = complete_plan(tmp_path)

    def still(t):
        return np.zeros((8, 8, 3), "u1")

    with pytest.raises(ValueError, match="No visible contribution"):
        measure(tmp_path, data, still)

    def frozen(t):
        return still(t) + int(40 * gain("steam"))

    with pytest.raises(ValueError, match="No change"):
        measure(tmp_path, data, frozen)
    with pytest.raises(RuntimeError), muted("steam"):
        raise RuntimeError
    assert gain("steam") == 1
    with pytest.raises(ValueError):
        verify_effects(data, {})
    key = fingerprint(tmp_path, p)
    data["A"]["probe"] = [0.3, 0.6]
    save(tmp_path, FILE, data)
    assert key != fingerprint(tmp_path, p)
    data["A"]["probe"] = [0.9, 1.1]
    save(tmp_path, FILE, data)
    with pytest.raises(ValueError):
        decisions(tmp_path, p)


def test_real_render_and_stale_receipt(tmp_path):
    p, _data = complete_plan(tmp_path)
    (tmp_path / "scene.py").write_text("""import numpy as np
from videoart import WindField,steam
def frame(t,poses):
    return steam(np.full((32,32,3),32,'u1'),t,[(0,10,22,3),(1,20,25,4)],WindField(()),height=19)
""")
    assert "steam" in build(tmp_path)
    review(tmp_path, "plan", fingerprint(tmp_path, p))
    cmd = [
        sys.executable,
        S / "render.py",
        tmp_path,
        tmp_path / "proof.mp4",
        "--stage",
        "motion",
        "--seconds",
        "1",
    ]
    subprocess.run(cmd, check=True)
    receipt = json.loads((tmp_path / "motion.render.json").read_text())
    assert min(receipt["effects"]["A"]["steam"]["cloud"]) > 1
    review(tmp_path, "motion", receipt["sha256"])
    before(tmp_path, p, "art")
    assert "repair: art" in next_step(tmp_path, p)
    del receipt["effects"]
    save(tmp_path, "motion.render.json", receipt)
    assert "repair: motion" in next_step(tmp_path, p)
    with pytest.raises(ValueError, match="No visible contribution"):
        before(tmp_path, p, "art")


def test_cast_choice_respects_exclusions(tmp_path):
    a = {"id": "h", "kind": "human", "clear": True, "moving": True, "sources": []}
    assert actor_review(tmp_path, a, {})["route"] == "flow_cutout"
    assert actor_review(tmp_path, a, {"code_only": True})["route"] == "gnm_or_code"
    assert actor_review(tmp_path, a, {"offline": True})["route"] == "gnm_or_code"
    a.update(clear=False)
    assert "MoCap" in actor_review(tmp_path, a, {})["source"]
    a.update(sources=["visitor"], walking=True)
    assert actor_review(tmp_path, a, {}) == {
        "id": "h",
        "route": "gnm_or_code",
        "source": "stored profile visitor",
    }
    a.update(
        clear=True,
        sources=[],
        motion_file="take.mkv",
        driver="plate",
        plate_layout="packed",
    )
    assert actor_review(tmp_path, a, {}) == {
        "id": "h",
        "route": "isolated_take",
        "source": "isolated performance",
    }


def test_crop_preserves_source_coordinates_and_missing_local_weights(tmp_path):
    from capture_body import crop_actor, local_body

    rgb = np.arange(100 * 80 * 3, dtype=np.uint8).reshape(100, 80, 3)
    np.testing.assert_array_equal(
        crop_actor(rgb, (0.25, 0.75), (0.5, 0.8)), rgb[50:80, 20:60]
    )
    np.testing.assert_array_equal(crop_actor(rgb, (0, 1), (0, 1)), rgb)
    for invalid in ((0.8, 0.4), (-0.1, 0.2), (0.0001, 0.0002)):
        with pytest.raises(ValueError):
            crop_actor(rgb, (0.1, 0.9), invalid)
    with pytest.raises(FileNotFoundError):
        local_body(tmp_path / "missing.npz")


def test_missing_visibility_review(tmp_path):
    p, _ = complete_plan(tmp_path)
    p["actors"] = [{"id": "h", "kind": "human", "moving": True}]
    with pytest.raises(ValueError, match="clear and moving"):
        decisions(tmp_path, p)
    p["actors"][0]["clear"] = False
    assert decisions(tmp_path, p)
