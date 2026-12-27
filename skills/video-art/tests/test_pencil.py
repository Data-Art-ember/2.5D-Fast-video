"""Local fixtures, not approvals or visual reviews of a published film."""
import json
import shutil
import subprocess
import sys

import numpy as np
import pytest

from test_workflow3 import S, prepare, review, save, check, build, before, fingerprint
from preflight import references
from media_digest import digest
from videoart.casting import route, validate
from work_plan import routes


def test_plates():
    samples = {references(f"pencil-{n}{side}")[0] for n in range(1, 9) for side in "AB"}
    assert len(samples) == 15 and all(p.is_file() for p in samples)
    assert references("pencil-8B") == references("pencil-8A")
    for key in ("pencil", "pencil-9B", "pencil-1", "pencil-1X"):
        with pytest.raises(ValueError):
            references(key)


def test_default_drawing(tmp_path):
    p = dict(styles={"pencil-1B": {}}, motion_policy="B")
    a = dict(kind="human", clear=True, moving=True, has_take=True)
    assert routes(a, p) == {"code", "gnm", "mocap_gnm"}
    assert route(a, dict(p, pencil_composite=True)) == "isolated_take"
    assert route(a, dict(p, styles={"wide": {}})) == "isolated_take"
    with pytest.raises(ValueError, match="video pixels"):
        validate(tmp_path, p, dict(a, driver="plate"))
    with pytest.raises(ValueError, match="video pixels"):
        validate(tmp_path, dict(p, code_only=True, pencil_composite=True), dict(a, driver="plate"))


def project(root, mode):
    d = prepare(root, mode)
    d["styles"] = {"pencil-1B": {references("pencil-1B")[0].name: "Muted river wash"}}
    d["fps"] = 24
    d["pencil_method"] = "pure-code"  # legacy drawing with no generated assets
    file = root / "Inventory.md"
    file.write_text(file.read_text().replace("sky", "human"))
    t = np.arange(25) / 24
    xy = np.zeros((len(t), 3, 2))
    xy[:, 0, 0], xy[:, 1, 1] = 8 + t*15, 26 - t*16
    np.savez(root / "swing.npz", time=t, points=xy)
    d["actors"] = [dict(id="cloud", kind="human", driver="pencil", walking=False,
        clear=True, moving=True, sources=["swing.npz"], source_review="drawn arm arc",
        action="reach", contacts="finger tips", start=0, end=1, probe=[.1, .8],
        box=[0, 0, 1, 1], joint_groups={"wrist":[0], "elbow":[1]})]
    save(root, "MotionPlan.json", d)
    (root/"Doi-chieu.html").write_text(build(root))
    (root/"scene.py").write_text("from videoart.pencil import canvas\nframe=canvas()")
    (root/"film.cjs").write_text("""
const {createCanvas}=require('@napi-rs/canvas')
module.exports={W:32,H:32,make(){
  const c=createCanvas(32,32),g=c.getContext('2d')
  return (t,poses,gain)=>{
    const [wrist, elbow]=poses.cloud
    g.fillStyle='#f6ead5'; g.fillRect(0,0,32,32)
    g.fillStyle='#442615'; g.fillRect(wrist[0],elbow[1],5,4)
    g.fillRect(0,0,gain.wind*20*t,2)
    const out=Buffer.alloc(3072),rgba=c.data()
    for(let i=0;i<3072;i++)out[i]=rgba[i+Math.floor(i/3)]
    return out
  }
}}
""")
    return d


def test_switch_medium_per_shot(tmp_path):
    d = project(tmp_path, "auto")
    d["styles"]["pencil-6A"] = {references("pencil-6A")[0].name: "White chalk on dark stock"}
    shot = d["timeline"]["shots"][0]
    for selection in (None, "pencil-2A"):
        if selection:
            shot["pencil"] = selection
        save(tmp_path, "MotionPlan.json", d)
        with pytest.raises(ValueError, match="reviewed Pencil style"):
            check(tmp_path)
    shot["pencil"] = "pencil-6A"
    save(tmp_path, "MotionPlan.json", d)
    board = build(tmp_path)
    assert "Pencil 6A" in board
    (tmp_path / "Doi-chieu.html").write_text(board)
    assert check(tmp_path)


def test_art_checks(tmp_path):
    d = project(tmp_path, "auto")
    assert check(tmp_path)
    key = fingerprint(tmp_path, d)
    (tmp_path/"film.cjs").write_text("changed")
    assert fingerprint(tmp_path, d) != key
    d["styles"]["pencil-1B"] = {}
    save(tmp_path, "MotionPlan.json", d)
    with pytest.raises(ValueError, match="observation"):
        check(tmp_path)


@pytest.mark.parametrize("mode", ["auto","director"])
def test_drawn_motion(tmp_path, mode):
    if not shutil.which("node") or subprocess.call(["node","-e",
            "require.resolve('@napi-rs/canvas')"], stderr=subprocess.DEVNULL):
        pytest.skip("Install Canvas to exercise the integration")
    d = project(tmp_path, mode)
    key = fingerprint(tmp_path, d)
    review(tmp_path, "plan", key)
    if mode == "director":
        with pytest.raises(ValueError, match="Await user approval"):
            before(tmp_path, d, "motion")
        r = json.loads((tmp_path/"plan.review.json").read_text())
        save(tmp_path, "plan.review.json", dict(r, approved=True, user_reply="fixture"))
    out = tmp_path/"motion.mp4"
    subprocess.run([sys.executable, S/"render.py", tmp_path, out, "--fps", "24",
        "--seconds","1","--workers","1","--stage","motion"], check=True)
    rec = json.loads((tmp_path/"motion.render.json").read_text())
    assert min(rec["probes"]["cloud"][k] for k in ("whole","wrist","elbow")) >= 2
    review(tmp_path, "motion", digest(out))
    if mode == "director":
        with pytest.raises(ValueError, match="Await user approval"):
            before(tmp_path,d,"art")
    else:
        assert before(tmp_path,d,"art") == key
