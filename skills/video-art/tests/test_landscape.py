"""Wind coupling, isolated stems, moving hot rims and B5 regression."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from videoart import (
    Reeds,
    Wind,
    WindField,
    bake_b5,
    cloud_drift,
    rim_alpha,
    steam,
    surface_light,
)
from videoart.effects import muted


@pytest.mark.parametrize("sign,start", [(1, 0.0), (-1, 82.0)])
def test_wind_continuity_and_roots(sign, start):
    air = WindField((Wind(start + 0.45, 0.21, 0.3, direction=sign),), speed=0.68 * sign)
    a, b, c = start, start + 0.52, start + 2
    assert sign * air.travel(c, 0.2, start=a) > 1
    assert air.travel(c, 0.2, start=a) == pytest.approx(
        air.travel(b, 0.2, start=a) + air.travel(c, 0.2, start=b)
    )
    roots = np.array([[x, 80] for x in range(0, 140, 10)])
    points = roots[:, None, :] + np.array([[0, 0], [0, -30], [0, -50]])
    field = Reeds(roots, 50, 150, air, 2, start=start)
    motion = np.stack([field.bend(points, t) for t in np.linspace(a, c, 49)])
    assert np.array_equal(motion[0], field.bend(points, a))
    np.testing.assert_allclose(
        motion[:, :, 0], np.broadcast_to(roots, motion[:, :, 0].shape)
    )
    offsets = sign * (motion[:, :, 2, 0] - roots[:, 0])
    assert offsets.mean() > 0 and np.unique(offsets.argmax(0)).size > 2
    with muted("wind"):
        assert np.array_equal(field.bend(points, b), points)
    with muted("reeds"):
        assert np.array_equal(field.bend(points, b), points) and air.travel(
            b, 0.2, start=a
        )
    with pytest.raises(ValueError):
        field.bend(points, c + 0.01)


@pytest.mark.parametrize("shape,direction", [((23, 64), 1), ((83, 31), -1)])
def test_cloud_bank_and_crest(shape, direction):
    air = WindField((), direction)
    bank = np.zeros(shape, "f")
    bank[:8] = 1
    spill = np.zeros_like(bank)
    spill[10:17] = 1
    x, y = cloud_drift(air, 2, bank, spill)
    assert x.dtype == y.dtype == np.float32
    fast, lift = cloud_drift(air, 2, bank, spill, rate=1.24)
    assert np.all(x[:8] * direction > 0) and np.all(y[10:17] > 0)
    np.testing.assert_allclose(fast[:8], x[:8] * 1.24, rtol=1e-6)
    np.testing.assert_array_equal(fast[10:], x[10:])
    np.testing.assert_array_equal(lift[10:], y[10:])
    assert not x[-4:].any() and not y[-4:].any()
    with muted("clouds"):
        assert not np.any(cloud_drift(air, 2, bank, spill))
    with pytest.raises(ValueError):
        cloud_drift(air, 0, bank, bank)


@pytest.mark.parametrize("x", [3, 45, 94])
def test_rim_and_vapour(x):
    a = np.zeros((60, 96), "u1")
    a[14:45, max(0, x - 5) : x + 6] = 255
    a[36:39, x] = 0
    protect = np.zeros_like(a, bool)
    protect[16, x] = True
    b = rim_alpha(a, (x, 34, 7, 2), depth=11, clearance=22, protect=protect)
    assert b[16, x] == 255 and b[21, x] == 0 and b[37, x] == 255 and a[37, x] == 0
    field = WindField((Wind(0.5),))
    route = [(0, x - 2, 30, 5), (1, x + 2, 38, 7)]
    ref = np.zeros((60, 96, 3), "u1")

    def draw(t, **kwargs):
        return steam(ref.copy(), t, route, field, height=53, **kwargs)

    img = draw(0.5)
    assert img[:, x].any() and not img[34:].any()
    assert not draw(-0.1).any() and not draw(1.1).any()
    assert not np.array_equal(img, draw(0.8))
    assert np.array_equal(img, draw(0.5))
    assert not draw(0.5, occluder=np.full_like(a, 255)).any()
    assert not draw(0.5, strength=0).any()
    with muted("steam"):
        assert not draw(0.5).any()
    if x < 10:
        assert not img[:, -5:].any()
    if x > 90:
        assert not img[:, :5].any()


def test_two_emitters_follow_and_stop():
    mv = [(0, 20, 60, 6), (1, 55, 60, 6)]
    stay = [(0, 110, 66, 7), (1, 107, 62, 7)]

    def draw(t):
        im = np.zeros((80, 152, 3), "u1")
        for i, track in enumerate((mv, stay)):
            steam(im, t, track, WindField(()), height=40, seed=i)
        return im

    first, last = draw(0), draw(1)
    assert first[56, 20, 0] > 30 and last[56, 20, 0] == 0
    assert last[56, 55, 0] > 30 and last[58, 107, 0] > 30
    assert not last[:, 77:83].any()


@pytest.mark.parametrize("shape", [(24, 24), (18, 31)])
def test_nonrepeating_detail_and_roughness(shape):
    rng = np.random.default_rng(40)
    mono = rng.integers(38, 225, shape, dtype="uint8")
    b = bake_b5(mono, (201, 154))
    assert np.array_equal(b, bake_b5(mono, (201, 154)))
    assert not np.array_equal(b, bake_b5(mono, (201, 154), seed=33))
    for axis, step in enumerate(shape):
        pair = np.corrcoef(b.ravel(), np.roll(b, step, axis).ravel())
        assert abs(pair[0, 1]) < 0.4 and b.std() > 20
    mat = np.zeros((*shape, 4), "f")
    mat[..., 0] = mat[..., 1] = (mono.astype(float) - 127) / 250
    mat[..., 2] = mat[..., 0] * 4
    mat[..., 3] = 0.72
    maps = bake_b5(mat, (67, 73))
    np.testing.assert_allclose(maps[..., 3], 0.72, atol=2e-6)
    np.testing.assert_array_equal(maps[..., 0], maps[..., 1])
    rgb = np.full((73, 67, 3), 130, "u1")
    mask = np.ones(rgb.shape[:2], "f")
    mask[:20] = 0

    def draw():
        return surface_light(rgb, maps, mask, light=(1, 0.5, 0.3))

    assert not np.array_equal(draw(), rgb) and np.array_equal(draw()[:20], rgb[:20])
    with muted("matsynth"):
        assert np.array_equal(draw(), rgb)
