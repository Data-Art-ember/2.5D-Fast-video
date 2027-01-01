"""The workflow-3 render must apply the lock in both single and spawned workers."""

import json
import subprocess
import sys

import numpy as np
import pytest

from composite_render import apply
from inspection import build
from media_digest import digest
from review_gate import before, fingerprint
from test_composite_plan import project, track
from test_workflow3 import S, review, save
from videoart.footage import MotionPlate
from work_plan import schedule, specification


def test_cut_isolation_and_read_only_sources(tmp_path):
    plan = project(tmp_path)
    row = plan["composite"]["A"]
    plan["timeline"]["shots"].insert(0, {"id": "lead", "end": 1})
    plan["timeline"]["shots"][1]["end"] = 2
    plan["timeline"]["duration"] = 2
    scene = np.full((32, 32, 3), 54, "u1")
    cfg = json.dumps(plan)
    assert apply(tmp_path, cfg, 0.99, scene) is scene
    for t in (1.0, 1.75, 1.25):
        out = apply(tmp_path, cfg, t, scene)
        assert out[0, 0, 0] == 50 and out[13, 13, 0] == 54
    assert np.all(scene == 54)
    row["occlusion"] = track(tmp_path, "zero", np.zeros((32, 32), "u1"))
    assert apply(tmp_path, json.dumps(plan), 1.0, scene)[13, 13, 0] == 54


def test_multiworker_render_and_final_evidence(tmp_path):
    plan = project(tmp_path)
    plan["allocation"]["choices"]["A"] = plan["allocation"]["choices"]["A"][:1]
    plan["composite"]["A"].pop("limits")
    save(tmp_path, "MotionPlan.json", plan)
    save(tmp_path, "WorkPlan.json", schedule(specification(tmp_path, plan, {})))
    (tmp_path / "Doi-chieu.html").write_text(build(tmp_path))
    review(tmp_path, "plan", fingerprint(tmp_path, plan))
    for stage in ("motion", "art", "final"):
        out = tmp_path / (stage + ".mp4")
        subprocess.run(
            [
                sys.executable,
                S / "render.py",
                tmp_path,
                out,
                "--fps",
                "4",
                "--stage",
                stage,
                "--seconds",
                "1",
                "--workers",
                "2" if stage != "art" else "1",
            ],
            check=True,
        )
        review(tmp_path, stage, digest(out))
    before(tmp_path, plan, "delivery")
    report = json.loads((tmp_path / "final.render.json").read_text())
    assert report["composite"]["shots"]["A"]["frames"] == 4
    assert report["composite"]["sha256"] == digest(out)
    clip = MotionPlate(out)
    try:
        assert np.abs(clip.read(0)[0, 0].astype(int) - 50).max() < 8
        assert clip.read(0)[16, 16, 2] > 80
    finally:
        clip.close()
    report.pop("composite")
    save(tmp_path, "final.render.json", report)
    with pytest.raises(ValueError, match="stale composite"):
        before(tmp_path, plan, "delivery")
