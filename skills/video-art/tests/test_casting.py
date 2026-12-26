"""Isolated actors, local fallback and world-space PBR imports."""

from pathlib import Path
import sys
import cv2 as cv
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from videoart.casting import choice, validate, isolate, unpack
from videoart.matsynth import material, sample
from test_flow_grid import person, batch, source, split, record, bind, read, verify


def test_defaults(tmp_path):
    assert choice(clear=True, moving=True) == "flow_cutout"
    assert choice(clear=True, moving=True, has_take=True) == "isolated_take"
    assert choice(clear=False, moving=True) == "gnm_or_code"
    assert choice(clear=True, moving=False) == "code"
    assert choice(clear=True, moving=True, kind="animal") == "code"
    for key in ("offline", "code_only"):
        assert choice(clear=True, moving=True, **{key: True}) == "gnm_or_code"
    for field in ("moving", "clear"):
        actor = dict(
            id="small",
            kind="human",
            driver="plate",
            moving=True,
            clear=True,
            origin="flow",
        )
        actor[field] = False
        with pytest.raises(ValueError, match="clearly visible"):
            validate(tmp_path, {}, actor)
    with pytest.raises(ValueError, match="isolated"):
        validate(
            tmp_path, dict(motion_policy="B"), dict(actor, moving=True, clear=True)
        )


def test_new_flow_assignment_needs_matte(tmp_path):
    a = person(1)
    del a["driver"]
    batch(tmp_path, [a])
    folder = split(tmp_path, "walk", source(tmp_path))
    record(folder)
    out = tmp_path / "candidate.json"
    with pytest.raises(ValueError, match="matte"):
        bind(tmp_path, "walk", out)
    record(folder, matte="example.mp4")
    bind(tmp_path, "walk", out)
    actor = read(out)["actors"][0]
    assert actor["driver"] == "plate" and actor["plate_layout"] == "matte"
    verify(tmp_path, actor)
    (tmp_path / "example.mp4").write_bytes(b"changed")
    with pytest.raises(ValueError, match="Rebind"):
        verify(tmp_path, actor)


def test_isolate():
    rgb = np.full((2, 3, 3), 255, np.uint8)
    mask = np.array([[0, 128, 255]] * 2, np.uint8)
    cut = unpack(isolate(rgb, mask))
    assert cut[0, 1].tolist() == [128] * 4
    assert not cut[:, 0].any()
    with pytest.raises(ValueError):
        unpack(np.hstack([rgb, np.zeros_like(rgb)]))


def test_uv(tmp_path):
    for name in ("nor_gl", "diff", "disp", "rough"):
        a = np.arange(8 * 8 * 3, dtype=np.uint8).reshape(8, 8, 3)
        cv.imwrite(str(tmp_path / f"stone_{name}_1k.png"), a)
    p = material(tmp_path, "stone")
    assert p.shape == (8, 8, 4) and np.isfinite(p).all()
    y, x = np.mgrid[:4, :4].astype("f") / 4
    assert np.allclose(sample(p, x, y), sample(p, x + 1, y - 1))
    with pytest.raises(FileNotFoundError):
        material(tmp_path, "missing")


def test_photographic_projection():
    from videoart.projection3d import world, screen, Mesh

    x = np.array([154.0, 154.0])
    y = np.array([109.0, 109.0])
    p = world(x, y, [5.0, 31.0])
    cam = np.zeros(3), np.eye(3), 930.0
    assert np.allclose(screen(cam, p), [x, y])
    cam[0][0] = 0.4
    moved = screen(cam, p)
    assert abs(moved[0, 0] - 154) > abs(moved[0, 1] - 154)
    with pytest.raises(ValueError):
        world(x, y, [5.0, 0.0])
    model = Mesh()
    model.frustum((230, 260, 221), (225, 265, 580), 4.0, 0.35, 2)
    vertices, indices = model.arrays()
    assert model.solids == 1 and len(indices) == 36 and np.ptp(vertices[:, 2]) > 0


def test_fractional_matte(tmp_path):
    from videoart.footage import footage

    rgb = footage(source(tmp_path))
    out = rgb.sample(1.5, matte=rgb)
    assert unpack(out).shape[:2] == rgb.read(0).shape[:2]
    assert rgb.sample(1.5).shape == rgb.read(0).shape
