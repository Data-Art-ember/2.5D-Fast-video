"""Regression cases for direct use of a filmed performance and its shadows."""

from pathlib import Path
import json, sys, subprocess
import cv2 as cv
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from videoart import MotionPlate, blend_plate
from pose_input import probe
from preflight import check
from inspection import build
from review_gate import fingerprint
from test_workflow3 import prepare, save, review, S


def movie(file, width=64, height=48):
    frames = np.zeros((24, height, width, 3), np.uint8)
    for i, row in enumerate(frames):
        row[12:25, 4 + i : 14 + i] = [230, 180, 80]
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "rawvideo",
            "-s",
            f"{width}x{height}",
            "-pix_fmt",
            "rgb24",
            "-r",
            "24",
            "-i",
            "-",
            "-pix_fmt",
            "yuv420p",
            file,
        ],
        input=frames.tobytes(),
        check=True,
    )


def plate_plan(root):
    d = prepare(root)
    movie(root / "clip.mp4")
    f = root / "Inventory.md"
    f.write_text(f.read_text().replace("sky", "human"))
    d.update(
        fps=24,
        size=[64, 48],
        actors=[
            dict(
                id="cloud",
                kind="human",
                box=[0, 0, 1, 1],
                start=0,
                end=1,
                probe=[0.1, 0.6],
                action="walk",
                contacts="shoes",
                walking=True,
                driver="plate",
                motion_file="clip.mp4",
                sources=[],
                source_review="Full performance at street level",
            )
        ],
    )
    save(root, "MotionPlan.json", d)
    (root / "Doi-chieu.html").write_text(build(root))
    return d


@pytest.mark.parametrize("shape", [(64, 48), (82, 62)])
def test_seek_mask(tmp_path, shape):
    f = tmp_path / "clip.mp4"
    movie(f, *shape)
    clip = MotionPlate(f)
    first = clip.sample(0)
    middle = clip.sample(6.25)
    clip.sample(23)
    np.testing.assert_array_equal(first, clip.sample(0))
    np.testing.assert_array_equal(middle, clip.sample(6.25))
    assert not first.flags.writeable
    blank = np.zeros_like(first)
    matte = np.zeros(first.shape[:2], np.float32)
    assert not blend_plate(blank, first, matte).any()
    matte[12:25, 4:14] = 1
    shifted = blend_plate(blank, first, matte, affine=[[1, 0, 10], [0, 1, 0]])
    np.testing.assert_array_equal(shifted[12:25, 14:24], first[12:25, 4:14])
    assert not shifted[:, :14].any()
    edge = np.zeros_like(first)
    edge[:, 4:14] = [250, 0, 0]
    edge[:, 14:] = [0, 255, 0]
    soft = blend_plate(blank, edge, matte, affine=[[1, 0, 0.5], [0, 1, 0]])
    assert soft[18, 14].tolist() == [125, 0, 0]
    with pytest.raises(ValueError):
        clip.sample(23.1)
    clip.close()


def test_plate_no_double_rig(tmp_path):
    d = plate_plan(tmp_path)
    assert check(tmp_path)
    a = d["actors"][0]
    a["sources"] = ["visitor"]
    save(tmp_path, "MotionPlan.json", d)
    with pytest.raises(ValueError, match="no driving"):
        check(tmp_path)
    a.update(sources=[], rate=1.2)
    save(tmp_path, "MotionPlan.json", d)
    with pytest.raises(ValueError, match="cover"):
        check(tmp_path)


def test_shared_plate_probe(tmp_path):
    a = plate_plan(tmp_path)["actors"][0]
    a.update(motion_file=str(tmp_path / "clip.mp4"))
    actors = [a, dict(a, id="other")]
    report = probe(lambda t, q: q["cloud"], actors, production=True)
    assert report["other"]["plate_region"] > 1
    with pytest.raises(ValueError, match="visible"):
        probe(lambda t, q: np.zeros((48, 64, 3), np.uint8), actors, production=True)


def test_plate_render(tmp_path):
    d = plate_plan(tmp_path)
    (tmp_path / "scene.py").write_text("def frame(t,poses): return poses['cloud']")
    key = fingerprint(tmp_path, d)
    review(tmp_path, "plan", key)
    out = tmp_path / "motion.mp4"
    subprocess.run(
        [
            sys.executable,
            S / "render.py",
            tmp_path,
            out,
            "--seconds",
            "1",
            "--stage",
            "motion",
            "--workers",
            "2",
        ],
        check=True,
    )
    rec = json.loads((tmp_path / "motion.render.json").read_text())
    assert rec["probes"]["cloud"]["plate_region"] > 1
    cap = cv.VideoCapture(str(out))
    assert cap.get(cv.CAP_PROP_FRAME_COUNT) == 24
    cap.release()
    (tmp_path / "clip.mp4").write_bytes(b"changed")
    assert fingerprint(tmp_path, d) != key


def test_cast_sheet_checks_length_and_output(tmp_path):
    from cast_sheet import export, pages

    plan = plate_plan(tmp_path)
    clip = tmp_path / "clip.mp4"
    pdf = tmp_path / "cast.pdf"
    assert len(list(pages(tmp_path, clip))) == 1
    export(tmp_path, clip, pdf)
    assert pdf.read_bytes().startswith(b"%PDF")
    with pytest.raises(ValueError, match="new PDF"):
        export(tmp_path, clip, pdf)
    plan["timeline"]["shots"][-1]["end"] = 2
    save(tmp_path, "MotionPlan.json", plan)
    with pytest.raises(ValueError, match="full length"):
        list(pages(tmp_path, clip))
