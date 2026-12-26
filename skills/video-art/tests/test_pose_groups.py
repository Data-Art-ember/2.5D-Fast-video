import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from pose_input import probe, sample


def actor(tmp_path, solver="", legs=True):
    path = tmp_path / "track.npz"
    xyz = np.zeros((10, 64, 3))
    xyz[:, :, 0] = np.arange(10)[:, None]
    np.savez(path, xyz=xyz, time=np.arange(10) / 10, legs=legs, solver=solver)
    return dict(
        id="p",
        kind="human",
        sources=[str(path)],
        start=0,
        end=1,
        probe=[0.1, 0.5],
        box=[0, 0, 1, 1],
        walking=True,
    )


def test_default_checks_each_leg(tmp_path):
    a = actor(tmp_path)
    only_right = lambda t, p: np.full((4, 4), p["p"][56, 0])
    with pytest.raises(ValueError, match="left_leg"):
        probe(only_right, [a])
    both = lambda t, p: np.array([[p["p"][56, 0], p["p"][60, 0]]])
    probe(both, [a])


def test_custom_groups_and_validation(tmp_path):
    a = actor(tmp_path, legs=False)
    a["joint_groups"] = {"arm": [1], "hand": [2]}
    probe(lambda t, p: np.array([[p["p"][1, 0], p["p"][2, 0]]]), [a])
    a["joint_groups"] = {"bad": [64]}
    with pytest.raises(ValueError, match="Invalid joint_groups"):
        probe(lambda t, p: np.full((4, 4), p["p"][1, 0]), [a])


def test_new_gnm_track_fails_outside_time(tmp_path):
    a = actor(tmp_path, solver="gnm-directions-v1")
    assert sample(a, 0.9)[0, 0] == pytest.approx(9)
    with pytest.raises(ValueError, match="outside track time"):
        sample(a, 0.95)
