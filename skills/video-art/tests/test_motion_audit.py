import sys
import json
from pathlib import Path
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from motion_audit import audit, check_reuse
from pose_input import sample, probe
from readiness import ready, size_arg
from videoart import back_panel
from videoart.kinematics import check_coverage
from test_workflow3 import prepare


def test_duplicate_retimed_take(tmp_path):
    data = []
    for k, n in enumerate([115, 131, 145]):
        t = np.arange(n) / n
        xyz = np.zeros((n, 64, 3))
        xyz[:, 11, int(k == 2)] = np.sin(2 * np.pi * (t + k * 0.25))
        xyz[:, 35, 2] = np.cos(2 * np.pi * (t + k * 0.25))
        np.savez(tmp_path / f"{k}.npz", time=t, xyz=xyz)
        data.append(
            dict(
                id=str(k),
                kind="human",
                walking=False,
                start=0,
                end=1,
                sources=[f"{k}.npz"],
            )
        )
    result = audit(tmp_path, data)
    assert [p["ids"] for p in result["pairs"]] == [["0", "1"]]
    with pytest.raises(ValueError, match="distinct takes"):
        check_reuse(result)
    check_reuse(
        audit(
            tmp_path,
            [dict(a, reuse_reason="Synchronized group on purpose") for a in data],
        )
    )
    data[1].update(start=1, end=2)
    assert not audit(tmp_path, data)["pairs"]


def test_reused_clip_sections(tmp_path):
    data = []
    for k in range(2):
        np.savez(
            tmp_path / f"{k}.npz",
            time=np.arange(8) / 8,
            xyz=np.zeros((8, 64, 3)),
            source_sha256="a" * 64,
            source_span=[k * 3, k * 3 + 2],
        )
        data.append(
            dict(
                id=str(k),
                kind="human",
                walking=False,
                start=0,
                end=1,
                sources=[f"{k}.npz"],
            )
        )
    assert not audit(tmp_path, data)["pairs"]
    data[1]["sources"] = data[0]["sources"]
    assert json.loads(json.dumps(audit(tmp_path, data)))["pairs"][0]["shared_clip"]


def test_visitor_clock(tmp_path):
    a = dict(id="A", kind="human", start=0, end=1, sources=["visitor"])
    b = dict(a, id="B")
    with pytest.raises(ValueError):
        check_reuse(audit(tmp_path, [a, b]))
    b.update(offset=0.25, height_px=70)
    check_reuse(audit(tmp_path, [a, b]))
    assert sample(b, 0.3)["phase"] == pytest.approx(0.55)


def test_old_xyz_no_leg_flag(tmp_path):
    xyz = np.zeros((24, 64, 3))
    xyz[:, 57, 1] = np.arange(24)
    a = dict(
        id="A",
        start=0,
        end=1,
        walking=True,
        kind="human",
        sources=[str(tmp_path / "a.npz")],
        probe=[0, 0.5],
        box=[0, 0, 1, 1],
    )
    data = dict(time=np.arange(24) / 24, xyz=xyz)
    with pytest.raises(ValueError, match="Frozen"):
        check_coverage(data, a, 24)
    xyz[:, 61, 0] = np.arange(24)
    np.savez(a["sources"][0], **data)
    with pytest.raises(ValueError, match="left_leg"):
        probe(lambda t, p: np.full((8, 8), p["A"][57, 1]), [a])
    with pytest.raises(ValueError, match="outside"):
        sample(a, 0.99)


def test_stale_cache(tmp_path):
    a = dict(id="A", start=0, kind="human", sources=[str(tmp_path / "a.npz")])
    for n in (10, 11):
        np.savez(
            a["sources"][0],
            time=np.arange(n),
            xyz=np.arange(n * 192).reshape(n, 64, 3) + n,
        )
        assert sample(a, 0)[0, 0] == n


def test_tiny_probe_rejected():
    a = dict(
        id="A", start=0, end=1, probe=[0, 0.3], box=[0, 0, 1, 1], sources=["visitor"]
    )
    with pytest.raises(ValueError, match="visible"):
        probe(lambda t, p: np.array([[p["A"]["phase"] * 200]]), [a], production=True)


def test_preview_stale_and_blocked(tmp_path):
    d = prepare(tmp_path)
    assert size_arg([1280, 720]) == "1280x720"
    for invalid in ["1x1", [720], None]:
        with pytest.raises(ValueError):
            size_arg(invalid)
    for block in [dict(render_ready=False), dict(blockers=["preview only"])]:
        ready(tmp_path, dict(d, **block), "motion")
        with pytest.raises(ValueError, match="Preview only"):
            ready(tmp_path, dict(d, **block), "final")
    (tmp_path / "Doi-chieu.html").write_text("stale")
    with pytest.raises(ValueError, match="Rebuild"):
        ready(tmp_path, d, "art")


def test_scene_helper_shadows_library(tmp_path):
    d = prepare(tmp_path)
    (tmp_path / "layers.py").write_text("def ease(x): return x")
    with pytest.raises(ValueError, match="conflicts with skill: layers"):
        ready(tmp_path, d, "motion")


def test_cloth_camera_axis():
    q = np.zeros((4, 6, 3))
    q[:, :, 1] = [0.86, 0.45, 0.07] * 2
    q[:, 2, 2] = np.linspace(0, 0.16, 4)
    kw = dict(legs=tuple(range(6)))
    np.testing.assert_allclose(
        back_panel(q, **kw, z_toward_camera=True), back_panel(q * [1, 1, -1], **kw)
    )


def test_probe_evidence_must_match_cast():
    from readiness import verify_probes

    cast = [
        dict(id="step", kind="human", walking=True, sources=["legs.npz"]),
        dict(id="row", kind="human", walking=False, joint_groups={"arm": [9, 10, 11]}),
        dict(id="pair", driver="plate"),
    ]
    counts = dict(
        step=dict(whole=55, left_leg=10, right_leg=4),
        row=dict(whole=40, arm=21),
        pair=dict(plate_region=80),
    )
    verify_probes(cast, counts)
    with pytest.raises(ValueError, match="coverage"):
        verify_probes(cast, {})
    for key in counts:
        with pytest.raises(ValueError, match="probe evidence"):
            verify_probes(cast, dict(counts, **{key: {"whole": 30}}))


def test_declared_source_cannot_hide_as_other_extension(tmp_path):
    from preflight import check
    from test_workflow3 import save

    d = prepare(tmp_path)
    path = tmp_path / "Inventory.md"
    path.write_text(path.read_text().replace("sky", "human"))
    with (tmp_path / "fake.dat").open("wb") as f:
        np.savez(f, time=np.arange(8) / 8, xyz=np.arange(8 * 192).reshape(8, 64, 3))
    d.update(
        actors=[
            dict(
                id="cloud",
                kind="human",
                start=0,
                end=1,
                walking=False,
                contacts="feet",
                source_review="At the edge of the water",
                action="stand",
                probe=[0, 0.25],
                sources=["fake.dat"],
                box=[0, 0, 1, 1],
            )
        ]
    )
    save(tmp_path, "MotionPlan.json", d)
    with pytest.raises(ValueError, match="relative .npz"):
        check(tmp_path)
