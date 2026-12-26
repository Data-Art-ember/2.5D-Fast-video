"""Offline regression for the handoff between Flow, a local plate or a measured rig."""

from pathlib import Path
import sys
import subprocess
import numpy as np
import pytest
from PIL import Image

S = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(S))
from flow_board import prepare, read, layout
from flow_split import split, inspect
from flow_link import bind, verify
from media_digest import digest
from preflight import check
from inspection import build
from review_gate import fingerprint
from test_workflow3 import save, review
from test_footage import plate_plan, movie


def person(i, driver="plate"):
    return dict(
        id=f"id{i}",
        kind="human",
        driver=driver,
        sources=[],
        start=0,
        end=1,
        flow=dict(
            batch="walk",
            cell=i,
            clear=True,
            moving=True,
            prompt=f"Person {i} takes a step and pauses.",
        ),
    )


def batch(root, actors):
    save(root, "MotionPlan.json", dict(workflow=3, actors=actors))
    return prepare(root, "walk", 192, 108, 1)


def source(root, size=(192, 108)):
    f = root / "example.mp4"
    movie(f, *size)
    return f


def record(cells, name="id1", **updates):
    items = read(cells / "review.json")
    items[name].update(decision="accept", finding="Feet and heels visible at contact.")
    items[name].update(updates)
    save(cells, "review.json", items)


@pytest.mark.parametrize(
    "count,cols,rows", [(1, 1, 1), (4, 2, 2), (6, 3, 2), (8, 4, 2), (9, 3, 3)]
)
def test_grid_clocks(tmp_path, count, cols, rows):
    people = [person(i + 1) for i in range(count)]
    folder = batch(tmp_path, people + [dict(id="extra", sources=["visitor"])])
    spec = read(folder / "layout.json")
    assert (spec["columns"], spec["rows"]) == (cols, rows)
    assert len(spec["cells"]) == count
    assert "extra" not in (folder / "prompt.txt").read_text()
    assert not (folder / "start.png").exists()
    if count == 6:
        alt = layout(tmp_path, read(tmp_path / "MotionPlan.json"), "walk", 720, 1280, 8)
        assert (alt["columns"], alt["rows"]) == (2, 3)
    out = split(tmp_path, "walk", source(tmp_path))
    assert len(list(out.glob("*.mp4"))) == count
    assert inspect(out / "01.mp4")[2:] == (24, 24)
    if count in (6, 9):
        from videoart.footage import footage

        cells = sorted(out.glob("*.mp4"))
        readers = [footage(path) for path in cells]
        for path, original in zip(cells, readers):
            assert footage(path) is original
    with pytest.raises(ValueError, match="exist"):
        split(tmp_path, "walk", tmp_path / "example.mp4")


@pytest.mark.parametrize(
    "key", ["clear", "moving", "animal", "missing", "duplicate", "path", "duration"]
)
def test_invalid_selection(tmp_path, key):
    a = person(1)
    roles = [a]
    if key == "animal":
        a["kind"] = "animal"
    if key in ("clear", "moving"):
        a["flow"][key] = False
    if key == "missing":
        a["flow"]["cell"] = 2
    if key == "duplicate":
        roles.append(a)
    if key == "path":
        a["flow"]["frame"] = "../outside.png"
    if key == "duration":
        a["end"] = 3
    with pytest.raises(ValueError):
        batch(tmp_path, roles)
    assert not (tmp_path / "Flow").exists()


def test_group_and_start_picture(tmp_path):
    a, b = person(1), person(2)
    for n, p in enumerate([a, b]):
        p["flow"]["frame"] = f"face{n}.png"
        Image.new("RGB", (50, 50), ("red", "blue")[n]).save(
            tmp_path / p["flow"]["frame"]
        )
    group = dict(a, id="other")
    out = batch(tmp_path, [a, b, group])
    with Image.open(out / "start.png") as im:
        assert im.getpixel((48, 54)) == (255, 0, 0)
        assert im.getpixel((144, 54)) == (0, 0, 255)
    assert set(read(out / "layout.json")["cells"][0]["roles"]) == {"id1", "other"}
    with pytest.raises(ValueError, match="aspect ratio"):
        split(tmp_path, "walk", source(tmp_path, (80, 80)))
    (out / "prompt.txt").write_text("changed")
    with pytest.raises(ValueError, match="changed"):
        split(tmp_path, "walk", tmp_path / "example.mp4")
    assert not (out / "cells").exists()


def test_partial_retry_and_integrity(tmp_path):
    a, b = person(1), person(2)
    batch(tmp_path, [a, b])
    out = split(tmp_path, "walk", source(tmp_path))
    candidate = tmp_path / "candidate.json"
    with pytest.raises(ValueError, match="Review"):
        bind(tmp_path, "walk", candidate)
    record(out)
    record(out, "id2", decision="reject")
    bind(tmp_path, "walk", candidate)
    accepted, rejected = read(candidate)["actors"]
    assert rejected == b
    verify(tmp_path, accepted)
    with pytest.raises(ValueError, match="Review"):
        verify(tmp_path, rejected)
    with pytest.raises(ValueError, match="Wrong person"):
        verify(tmp_path, dict(accepted, flow=dict(a["flow"], cell=2)))
    with pytest.raises(FileExistsError):
        bind(tmp_path, "walk", candidate)
    (out / "01.mp4").write_bytes(b"changed")
    with pytest.raises(ValueError, match="Changed Flow"):
        verify(tmp_path, accepted)


def test_track_provenance(tmp_path):
    batch(tmp_path, [person(1, "hybrid")])
    out = split(tmp_path, "walk", source(tmp_path))
    candidate = tmp_path / "candidate.json"
    record(out, track="take.npz")
    np.savez(tmp_path / "take.npz", source_sha256="wrong")
    with pytest.raises(ValueError, match="not captured"):
        bind(tmp_path, "walk", candidate)
    np.savez(tmp_path / "take.npz", source_sha256=digest(out / "01.mp4"))
    bind(tmp_path, "walk", candidate)
    a = read(candidate)["actors"][0]
    assert a["sources"] == ["take.npz"]
    verify(tmp_path, a)


def test_cli_to_renderer(tmp_path):
    d = plate_plan(tmp_path)
    a = d["actors"][0]
    a["flow"] = person(1)["flow"]
    del a["motion_file"]
    save(tmp_path, "MotionPlan.json", d)
    assert "chờ duyệt" in build(tmp_path)

    def call(cmd, *args):
        subprocess.run(
            [sys.executable, S / "flow_grid.py", cmd, tmp_path, "walk", *args],
            check=True,
        )

    call("prepare", "--size", "64", "48", "--seconds", "1")
    call("split", tmp_path / "clip.mp4")
    out = tmp_path / "Flow/walk/cells"
    record(out, "cloud")
    call("bind", tmp_path / "next.json")
    (tmp_path / "next.json").replace(tmp_path / "MotionPlan.json")
    linked = read(tmp_path / "MotionPlan.json")
    assert check(tmp_path)
    (tmp_path / "scene.py").write_text("def frame(t,poses): return poses['cloud']")
    (tmp_path / "Doi-chieu.html").write_text(build(tmp_path))
    key = fingerprint(tmp_path, linked)
    review(tmp_path, "plan", key)
    film = tmp_path / "result.mp4"
    subprocess.run(
        [
            sys.executable,
            S / "render.py",
            tmp_path,
            film,
            "--seconds",
            "1",
            "--stage",
            "motion",
            "--workers",
            "2",
        ],
        check=True,
    )
    assert inspect(film)[2:] == (24, 24)
    assert read(tmp_path / "motion.render.json")["probes"]["cloud"]["plate_region"] > 0
    record(out, "cloud", decision="reject")
    assert key != fingerprint(tmp_path, linked)
    with pytest.raises(ValueError, match="Review"):
        check(tmp_path)


def test_inventory_rules_and_local_provenance(tmp_path):
    # Marking a background prop as clear never overrides the inventory.
    (tmp_path / "Inventory.md").write_text(
        "| id1 | A | fixed | 0,0,1,1 | a still stone |"
    )
    with pytest.raises(ValueError, match="inventory"):
        batch(tmp_path, [person(1)])
    ref = dict(sources=["take.npz"], reference_sha256="recorded")
    np.savez(tmp_path / "take.npz", source_sha256="recorded")
    verify(tmp_path, ref)
    np.savez(tmp_path / "take.npz", source_sha256="removed")
    with pytest.raises(ValueError, match="Local capture"):
        verify(tmp_path, ref)


def test_pending_plate_stays_offline(tmp_path):
    d = plate_plan(tmp_path)
    a = d["actors"][0]
    a["flow"] = person(1)["flow"]
    save(tmp_path, "MotionPlan.json", d)
    with pytest.raises(ValueError, match="Pending Flow"):
        check(tmp_path)
    assert not (tmp_path / "Flow").exists()


def test_missing_reference_never_requests_video(tmp_path):
    d = plate_plan(tmp_path)
    d["actors"][0].update(driver="track", sources=[])
    save(tmp_path, "MotionPlan.json", d)
    with pytest.raises(ValueError, match="Missing motion"):
        check(tmp_path)
    assert not (tmp_path / "Flow").exists()
