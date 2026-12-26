"""Regression cases for the three failures exposed by Hội An."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import numpy as np
import pytest
from videoart.kinematics import at, project, periodic, planted_path, check_coverage
from videoart.retarget import align, basis, unit


def test_bone_directions():
    x = np.array([1.0, 0.0, 0.0])
    y = unit(np.array([[0.1, 0.2, 0.9], x, -x, [0, 0, -1]]))
    rot = align(x, y)
    np.testing.assert_allclose(rot @ x, y, atol=1e-7)
    np.testing.assert_allclose(np.linalg.det(rot), 1, atol=1e-7)
    with pytest.raises(ValueError):
        basis(x, x)


def test_one_clock_independent_depth():
    q = np.zeros((2, 64, 3))
    q[1, [11, 58, 62], 2] = [0.2, 0.8, -0.3]
    p = at([0.0, 0.2], q, 0.05)
    np.testing.assert_allclose(p[[11, 58, 62], 2], [0.05, 0.2, -0.075])
    xy = project(p, yaw=np.pi / 2)
    np.testing.assert_allclose(xy[[11, 58, 62], 0], [0.05, 0.2, -0.075])
    with pytest.raises(ValueError):
        at([0, 0.2], q, 0.3)
    with pytest.raises(ValueError):
        project(q, distance=0.5)


def test_contact_preserves_distinct_swing():
    q = np.zeros((5, 64, 3))
    q[:, 58, 2] = [0, -0.1, -0.2, 0.15, 0.25]
    q[:, 62, 2] = [-0.2, 0.05, 0.3, 0.2, 0.07]
    contact = np.array([[1, 0], [1, 0], [1, 1], [0, 1], [0, 1]])
    root = planted_path(q, contact)
    np.testing.assert_allclose(root[:, 2], [0, 0.1, 0.2, 0.3, 0.43])
    assert np.ptp(q[:3, 58, 2] + root[:3, 2]) < 1e-9
    assert np.ptp(q[2:, 62, 2] + root[2:, 2]) < 1e-9
    with pytest.raises(ValueError):
        planted_path(q, contact * 0)


def test_cyclic_clock_and_no_tail_hold():
    t = np.arange(24) / 24
    pose = np.zeros((24, 64, 3))
    pose[:, 58, 2] = np.sin(2 * np.pi * t)
    pose[:, 62, 2] = np.cos(2 * np.pi * t)
    fn = periodic(pose)
    np.testing.assert_allclose(fn(0.001), fn(1.001), atol=1e-8)
    data = dict(time=t, xyz=pose, legs=np.array(True))
    actor = dict(start=2, end=3, walking=True, id="actor")
    check_coverage(data, actor, 24)
    with pytest.raises(ValueError, match="cover"):
        check_coverage(data, dict(actor, end=3.1), 24)
    pose[:, 62, 2] = 0
    with pytest.raises(ValueError, match="Frozen"):
        check_coverage(data, actor, 24)


def test_closed_curve_preserves_segment_length():
    data = np.zeros((40, 3, 3))
    t = np.arange(40) * 2 * np.pi / 40
    data[:, 1, 0] = np.cos(0.8 * np.sin(t))
    data[:, 1, 1] = np.sin(0.8 * np.sin(t))
    data[:, 2] = data[:, 1] + [0, 0, 2]
    cycle = periodic(data, 2, parents=[-1, 0, 1])
    for u in (0.1, 0.23, 0.5, 0.93):
        np.testing.assert_allclose(
            np.linalg.norm(np.diff(cycle(u), axis=0), axis=1), [1, 2]
        )
