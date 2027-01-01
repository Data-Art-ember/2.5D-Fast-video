"""Pixel-level invariants. These fixtures do not judge the look of a film."""

import cv2 as cv
import numpy as np
import pytest

from composite_inputs import mask
from videoart.recovery import recover, repair
from videoart.seams import compare


def test_recovery_rejects_ghosts_and_stops_at_two():
    clean = np.full((32, 32, 3), 100, "u1")
    holes = np.zeros((32, 32), bool)
    holes[5, 5:8] = True
    clear = holes.copy()
    clear[5, 6] = False
    cloud = clean + 6
    cloud[5, 7, 1] += 20
    layers = [
        (cloud, clear),
        (clean + 9, clear),
        (clean + 45, holes),
        (clean + 2, clear),
    ]
    out, count = recover(clean, holes, layers)
    assert count == (2, 3)
    assert list(out[5, 5:8, 0]) == [105, 100, 104]
    assert np.all(out[~holes] == 100) and np.all(clean == 100)
    assert recover(clean, holes, [])[1] == (0, 3)
    assert recover(clean, ~np.ones_like(holes), [])[1] == (0, 0)
    with pytest.raises(ValueError, match="Align"):
        recover(clean, holes, [(clean[:1], clear)])


def test_lock_keeps_translucency_and_stays_exact():
    back = np.full((32, 32, 3), 80, "u1")
    layer = back + 20
    edit = np.zeros((32, 32), bool)
    edit[10:20, 10:20] = True
    alpha = np.zeros_like(edit, "u1")
    alpha[11, 15] = 1
    occlusion = np.full_like(alpha, 255)
    out, counts = repair(
        layer,
        back,
        edit,
        alpha=alpha,
        occlusion=occlusion,
        neighbours=[(layer + 6, edit)],
    )
    assert counts == (99, 99)
    assert out[11, 15, 0] == 100 and out[11, 14, 0] == 103
    assert np.array_equal(back[~edit], out[~edit])
    with pytest.raises(ValueError, match="lossless"):
        mask(layer, binary=True)
    with pytest.raises(ValueError, match="greyscale"):
        mask(layer + np.array([1, 0, 0], "u1"))


@pytest.mark.parametrize("luma", [0, 255])
def test_ring_injection_and_wide_contours(luma):
    y, x = np.indices((720, 720))
    a = ((x % 20 < 10) & (y > 10) & (y < 710)).astype("u1") * 255
    rgb = np.repeat(np.where(a > 0, 150, 85).astype("u1")[:, :, None], 3, axis=2)
    injected = rgb.copy()
    injected[cv.dilate(a, np.ones((3, 3), "u1")) > a] = luma
    samples, initial, new = compare(rgb, injected, a)
    assert samples > 32767 and new > initial + samples // 2
    assert compare(rgb, injected, a * 0) == [0, 0, 0]
