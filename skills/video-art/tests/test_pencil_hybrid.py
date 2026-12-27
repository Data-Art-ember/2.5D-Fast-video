"""Offline controls and real 48 fps encodes. Reviews and user replies here are only fixtures."""

import shutil
import subprocess
import sys

import cv2 as cv
import numpy as np
import pytest

from test_workflow3 import S, prepare, review, save, check, build, before, fingerprint
from preflight import references
from media_digest import digest
from pencil_assets import accept, fallback, next_job
from pencil_plan import compile_plan
from pencil_queue import jobs, method, read, asset_paths, PRIMARY, BACKUP
from pencil_probe import encoded
from videoart.hybrid import JOINTS
from videoart.cels import split, align, cycle, recommend

KIT = S.parent / "assets/pencil/hybrid"


def make_brief(p):
    save(
        p,
        "PencilAssets.json",
        dict(
            style="1B", assets=[dict(id="river", role="background", brief="Side view, flat embankment")]
        ),
    )


def test_priority(tmp_path):
    p = tmp_path
    make_brief(p)
    assert next_job(p)["source"] == PRIMARY
    cv.imwrite(str(p / "a.png"), np.full((48, 64, 3), [22, 134, 42], np.uint8))
    with pytest.raises(ValueError, match="queued"):
        accept(p, "river", "a.png", BACKUP, "fixture")
    with pytest.raises(ValueError, match="technical"):
        fallback(p, "river", "refusal", "not an outage")
    assert fallback(p, "river", "unavailable", "simulated offline tool")["source"] == BACKUP
    accept(p, "river", "a.png", BACKUP, "simulated Flow image")
    assert next_job(p) == dict(status="complete", pencil_method="hybrid")
    save(p, "MotionPlan.json", {"offline": True})
    (p / "a.png").unlink()
    assert next_job(p)["source"] == "reuse"
    with pytest.raises(ValueError):
        fallback(p, "river", "unavailable", "fixture")
    with pytest.raises(ValueError):
        accept(p, "river", str(KIT / "walk.json"), "reuse", "out of scope")


def test_minimal_rebuild(tmp_path):
    data = compile_plan(read(KIT / "PencilScenes.json"))
    assert len(data["assets"]) == 7
    assert not any(x["role"] == "sheet" for x in data["assets"])
    assert data["shots"]["B"]["layers"].index("train") < data["shots"]["B"]["layers"].index("barrier")
    save(tmp_path, "PencilAssets.json", data)
    for num, item in enumerate(data["assets"]):
        file = item["id"] + ".png"
        cv.imwrite(str(tmp_path / file), np.full((48, 64, 3), [num + 1, 100, 20], np.uint8))
        accept(tmp_path, item["id"], file, "reuse", "test plate")
    assert next_job(tmp_path)["status"] == "complete"
    data["assets"][0]["brief"] += " New scarf."
    save(tmp_path, "PencilAssets.json", data)
    state = {job["id"]: job["status"] for job in jobs(tmp_path)}
    assert state["girl"] == "need" and state["wave"] == state["girl-idle"] == "wait"
    assert {k for k, v in state.items() if v == "ready"} == {"train", "river", "crossing", "alley"}


def test_sprite(tmp_path):
    sheet = np.full((64, 256, 3), 255, np.uint8)
    for i, size in enumerate([14, 14, 19, 10]):
        cv.circle(sheet, (32 + i * 64, 32), size, (40, 30, 35), 3)
    cels = split(sheet, 4, 1)
    assert all(c[32, 32, 3] == 255 and c[1, 1, 3] == 0 for c in cels)
    aligned = align(cels)
    assert cycle(aligned, [0, 1, 2, 3])["duplicates"] == [[0, 1]]
    assert cycle(aligned, [0, 2, 3])["transitions"][-1]["pair"] == [3, 0]
    assert recommend(aligned, [0, 1, 2, 3], 3, keep=[3]) == [0, 2, 3]
    with pytest.raises(ValueError):
        recommend(aligned, [0, 1, 2, 3], 2, keep=[2, 3])
    with pytest.raises(ValueError):
        cycle(aligned, [2, 2])
    save(
        tmp_path,
        "PencilAssets.json",
        dict(
            style="1B",
            pencil_method="sprite",
            assets=[dict(id="cycle", role="sheet", brief="Four poses")],
        ),
    )
    cv.imwrite(str(tmp_path / "sheet.png"), sheet)
    accept(tmp_path, "cycle", "sheet.png", "reuse", "white centers preserved")
    subprocess.run(
        [
            sys.executable,
            S / "pencil_sprites.py",
            tmp_path,
            "cycle",
            "--grid",
            "4",
            "1",
            "--order",
            "0",
            "2",
            "3",
            "--review",
            "fixture checked",
        ],
        check=True,
    )
    from pencil_sprites import verify

    cfg = verify(tmp_path, "cycle", tmp_path / "sheet.png")
    from videoart.cels import playback

    frame = playback(tmp_path / "sheet.png", cfg)
    assert frame(0) is frame(1) and not np.array_equal(frame(0), frame(0.4))
    save(tmp_path, cfg.name, dict(read(cfg), order=[3, 2, 0]))
    with pytest.raises(ValueError, match="Recheck"):
        verify(tmp_path, "cycle", tmp_path / "sheet.png")


def test_mode():
    assert method({}) == "hybrid"
    assert method({"code_only": True}) == "pure-code"
    with pytest.raises(ValueError):
        method(dict(pencil_method="sprite", code_only=True))
    with pytest.raises(ValueError):
        method(dict(pencil_method="pure-code", pencil_composite=True))


def side_view(p, mode, external=None):
    plan = prepare(p, mode)
    if external:
        for file in ("PencilAssets.json", "PencilReceipts.json", "river.png"):
            shutil.copy2(external / file, p / file)
    else:
        make_brief(p)
        cv.imwrite(str(p / "river.png"), np.full((540, 960, 3), [195, 218, 243], np.uint8))
        accept(p, "river", "river.png", "reuse", "blank fixture behind the drawing")
    plan["styles"] = {
        "pencil-1B": {references("pencil-1B")[0].name: "Ivory paper with graphite contours"}
    }
    plan["fps"], plan["size"] = 48, "960x540"
    plan["timeline"]["shots"][0].update(image="river.png", pencil_assets=["river"], z_order=["walker"])
    plan["actors"] = [
        dict(
            id="walker",
            kind="human",
            driver="pencil",
            walking=True,
            clear=True,
            moving=True,
            sources=["walk.npz"],
            intervals=["walk.npy"],
            action="walk right",
            contacts="sole on path",
            source_review="Pilot walk with V2 sole constraints",
            start=0,
            end=1,
            probe=[0.21, 0.49],
            box=[0.12, 0.3, 0.60, 1],
            joint_groups=JOINTS,
        )
    ]
    (p / "Inventory.md").write_text(
        "| walker | A | human | 0.12,0.3,0.60,1 | Walker in yellow on the foreground path |"
    )
    (p / "Prompt.md").write_text(
        (p / "Prompt.md")
        .read_text()
        .replace(
            "cloud | upper right sky | drift left slowly",
            "walker | soles on the path | walk to the right",
        )
    )
    save(p, "MotionPlan.json", plan)
    (p / "Doi-chieu.html").write_text(build(p))
    shutil.copy2(KIT / "side_view.py", p / "scene.py")
    subprocess.run(
        [sys.executable, S / "pencil_track.py", p / "walk.npz", "walk", "--frames", "48"], check=True
    )
    return plan


def fixture_review(p, stage, key, approval=False):
    review(p, stage, key)
    f = p / (stage + ".review.json")
    save(
        p,
        f.name,
        dict(
            read(f),
            objects={"walker": "Test in isolated temporary directory"},
            approved=approval,
            user_reply="test fixture only" if approval else "",
        ),
    )


def fixture_run(p, mode, external=None):
    d = side_view(p, mode, external)
    check(p)
    assert "Hybrid" in (p / "Doi-chieu.html").read_text()
    key = fingerprint(p, d)
    fixture_review(p, "plan", key)
    if mode == "director":
        with pytest.raises(ValueError, match="Await user approval"):
            before(p, d, "motion")
        fixture_review(p, "plan", key, True)
    with pytest.raises(ValueError, match="pencil_probe"):
        before(p, d, "motion")
    subprocess.run([sys.executable, S / "pencil_probe.py", p], check=True)
    for stage in ("motion", "art", "final"):
        out = p / (stage + ".mp4")
        subprocess.run(
            [
                sys.executable,
                S / "render.py",
                p,
                out,
                "--fps",
                "48",
                "--stage",
                stage,
                "--seconds",
                "1",
                "--workers",
                "1",
            ],
            check=True,
        )
        rec = read(p / (stage + ".render.json"))
        assert min(rec["probes"]["walker"].values()) >= 2
        fixture_review(p, stage, digest(out))
        if stage == "motion" and mode == "director":
            with pytest.raises(ValueError, match="Await user approval"):
                before(p, d, "art")
            fixture_review(p, stage, digest(out), True)
    assert before(p, d, "delivery") == key
    assert encoded(out, 11, p / "crop.png", (245, 345, 150, 150))["peak"] > 10
    subprocess.run(
        [
            sys.executable,
            S / "check.py",
            out,
            "--seconds",
            "1",
            "--fps",
            "48",
            "--silent",
            "--size",
            "960x540",
        ],
        check=True,
    )


@pytest.mark.parametrize("mode", ["auto", "director"])
def test_hybrid_render(tmp_path, mode):
    if not shutil.which("node") or subprocess.call(
        ["node", "-e", "require.resolve('@napi-rs/canvas')"], stderr=subprocess.DEVNULL
    ):
        pytest.skip("Install Canvas to exercise the integration")
    fixture_run(tmp_path, mode)
    d = read(tmp_path / "MotionPlan.json")
    d["timeline"]["shots"][0]["z_order"] = []
    with pytest.raises(ValueError, match="z_order"):
        asset_paths(tmp_path, d)
    (tmp_path / "river.png").unlink()
    with pytest.raises(ValueError, match="stale"):
        fingerprint(tmp_path, read(tmp_path / "MotionPlan.json"))
