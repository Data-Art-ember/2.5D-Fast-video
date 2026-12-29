"""Offline film tests. No model, web service or real user sign-off."""

import json
import subprocess
import sys

import cv2 as cv
import numpy as np
import pytest
from inspection import build
from media_digest import digest
from motion_measure import measure, video
from motion_proof import analyze, decision
from movement_plan import FILE, contract, draft_checks
from review_gate import before, fingerprint, next_step
from techniques import draft
from test_workflow3 import S, prepare, review, save


def clip(path, x=0, y=0, warp=False, blank=False, missing=False):
    out = cv.VideoWriter(str(path), cv.VideoWriter_fourcc(*"mp4v"), 24, (144, 144))
    assert out.isOpened()
    noise = np.random.default_rng(88).integers(0, 255, (144, 144, 3), dtype="u1")
    if blank:
        noise[:] = 42
    for i in range(30):
        im = np.roll(noise, (i * y, i * x), axis=(0, 1))
        if warp:
            im[43:96, 40:105] = np.roll(im[43:96, 40:105], i, axis=0)
        if missing and 8 <= i <= 16:
            im[41:84, 54:106] = 0
        out.write(im)
    out.release()
    return path


def check(**kw):
    return dict(
        dict(
            id="cloud",
            shot="A",
            role="clouds",
            test="drift",
            window=[0, 1],
            box=[0.1, 0.1, 0.9, 0.9],
            direction=[1, 0],
            degrees=25,
            limits=[80, 280],
        ),
        **kw,
    )


def test_inventory_hints_and_mixed_layers(tmp_path):
    plan = prepare(tmp_path)
    (tmp_path / "Inventory.md").write_text(
        "| cup | A | detail | 0,0,1,1 | Hai miệng cốc liền, mỗi cốc có hơi mảnh riêng |\n"
        "| hill | A | terrain | 0,0,1,1 | Gốc lau cố định. Tách bông lau |\n"
        "| fall | A | cascade | 0,0,1,1 | Mây đổ sau cầu |\n"
        "| steam | A | detail | 0,0,1,1 | An ambiguous item |\n"
    )
    fx = draft(tmp_path, plan)
    assert fx["A"]["steam"] == ["cup"]
    assert fx["A"]["reeds"] == fx["A"]["matsynth"] == ["hill"]
    assert fx["A"]["clouds"] == fx["A"]["synth6k"] == ["fall"]
    data = draft_checks(tmp_path, plan, fx)
    assert {c["role"] for c in data["checks"]} == {
        "steam",
        "rim",
        "structure",
        "roots",
        "tips",
        "clouds",
        "detail",
    }
    plan["object_traits"] = {"steam": ["reeds", "steam"]}
    assert draft(tmp_path, plan)["A"]["steam"] == ["cup", "steam"]
    plan["object_traits"] = {"moved": ["mist"]}
    with pytest.raises(ValueError):
        draft(tmp_path, plan)


@pytest.mark.parametrize(
    "x,y,status",
    [(1, 0, "pass"), (-1, 0, "fail"), (0, 1, "fail"), (0, 0, "fail"), (3, 0, "fail")],
)
def test_signed_motion_and_speed(tmp_path, x, y, status):
    movie = clip(tmp_path / "wind.mp4", x, y)
    for mode in ("auto", "director"):
        report = analyze(tmp_path, movie, [check()], mode)
        assert report[0]["status"] == status
        assert (decision(mode, "motion", report) == "repair_or_inspect") == (
            status != "pass"
        )


@pytest.mark.parametrize("sign,expected", [(1, "pass"), (-1, "fail")])
def test_diagonal_motion_keeps_its_sign(tmp_path, sign, expected):
    movie = clip(tmp_path / "diagonal.mp4", sign, 1)
    check_diagonal = check(direction=[1, 1])
    for mode in ("auto", "director"):
        report = analyze(tmp_path, movie, [check_diagonal], mode)[0]
        assert report["status"] == expected
        assert sign * report["vector"][0] > 0 and report["vector"][1] > 0


def test_weak_signal_warp_and_reference_loss(tmp_path):
    blank = clip(tmp_path / "blank.mp4", blank=True)
    with video(blank) as src:
        assert measure(src, check())["status"] == "review"
    base = clip(tmp_path / "base.mp4")
    wave = clip(tmp_path / "wave.mp4", warp=True)
    lock = check(test="rigid", limits=[0, 8])
    assert analyze(tmp_path, base, [lock], "auto")[0]["status"] == "pass"
    assert analyze(tmp_path, wave, [lock], "auto")[0]["status"] == "fail"
    damaged = clip(tmp_path / "gap.mp4", missing=True)
    edge = check(test="reference", limits=[0, 20], reference=base.name)
    assert analyze(tmp_path, damaged, [edge], "director")[0]["status"] == "fail"
    with pytest.raises(ValueError, match="self-reference"):
        analyze(tmp_path, base, [edge], "auto")
    with pytest.raises(ValueError, match="local file"):
        analyze(tmp_path, damaged, [dict(edge, reference="../outside")], "auto")


def test_invalid_or_absent_contract(tmp_path):
    p = prepare(tmp_path)
    p["timeline"]["duration"] = 15
    with pytest.raises(ValueError, match="Generate"):
        contract(tmp_path, p, {})
    p["object_traits"] = {"cloud": ["cloud"]}
    for row in [
        check(shot="B"),
        check(window=[0, 1.1]),
        check(limits=[0, 20]),
        check(direction=[0, 0]),
        check(box=[0.4, 0.2, 0.1, 0.5]),
        check(role="something else"),
    ]:
        save(tmp_path, FILE, dict(version=1, checks=[row], manual={}))
        with pytest.raises(ValueError):
            contract(tmp_path, p, {})


@pytest.mark.parametrize("mode", ["auto", "director"])
@pytest.mark.parametrize("sign", [1, -1])
def test_encoder_and_review_boundary(tmp_path, mode, sign):
    plan = prepare(tmp_path, mode)
    plan.update(size="144x144", fps=24, object_traits={"cloud": ["cloud"]})
    save(tmp_path, "MotionPlan.json", plan)
    save(tmp_path, FILE, dict(version=1, checks=[check()], manual={}))
    (tmp_path / "scene.py").write_text(f"""import numpy as np
noise=np.random.default_rng(93).integers(0,255,(144,144,3),dtype='u1')
def frame(t,poses):
    return np.roll(noise,{sign}*round(t*24),axis=1)
""")
    (tmp_path / "Doi-chieu.html").write_text(build(tmp_path))
    key = fingerprint(tmp_path, plan)
    review(tmp_path, "plan", key)
    if mode == "director":
        with pytest.raises(ValueError, match="Await user approval"):
            before(tmp_path, plan, "motion")
        data = json.loads((tmp_path / "plan.review.json").read_text())
        save(
            tmp_path,
            "plan.review.json",
            dict(data, approved=True, user_reply="Test fixture only"),
        )
    movie = tmp_path / "preview.mp4"
    proc = subprocess.run(
        [
            sys.executable,
            S / "render.py",
            tmp_path,
            movie,
            "--stage",
            "motion",
            "--seconds",
            "1",
        ],
        capture_output=True,
        text=True,
    )
    assert movie.exists(), proc.stderr
    proof = tmp_path / "motion.proof.json"
    assert (tmp_path / "motion.proof.html").exists(), proc.stderr
    assert "data:image" in (tmp_path / "motion.proof.html").read_text()
    audit = json.loads(proof.read_text())
    assert audit["film"] == digest(movie)
    review(tmp_path, "motion", digest(movie))
    if sign < 0:
        assert proc.returncode and "repair: motion" in next_step(tmp_path, plan)
        with pytest.raises(ValueError, match="proof.html"):
            before(tmp_path, plan, "art")
        return
    assert proc.returncode == 0, proc.stderr
    if mode == "director":
        assert audit["next"] == "await_director"
        with pytest.raises(ValueError, match="Await user approval"):
            before(tmp_path, plan, "art")
    else:
        assert before(tmp_path, plan, "art") == key
    proof.write_text("{}")
    with pytest.raises(ValueError, match="changed Motion Proof"):
        before(tmp_path, plan, "art")
