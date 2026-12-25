import json, sys, subprocess
from pathlib import Path
import numpy as np
import pytest
from PIL import Image

S = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(S))
from preflight import check
from review_gate import before, finish, record, fingerprint
from pose_input import probe
import sana


def save(root, name, data):
    (root / name).write_text(json.dumps(data))


def prepare(root, mode="auto"):
    Image.new("RGB", (50, 50), "blue").save(root / "sky.png")
    (root / "scene.py").write_text(
        "from PIL import Image\ndef frame(t,poses): return Image.new('RGB',(32,32),(12,int(t*100),100))"
    )
    (root / "ArtDirection.md").write_text("Soft light falling into an empty courtyard")
    (root / "Inventory.md").write_text(
        "| cloud | A | sky | 0,0,1,1 | Bright cloud above the wall |"
    )
    (root / "Prompt.md").write_text(
        "".join(
            f"## {i}\nReview courtyard light at step {i}\n"
            + (
                "| cloud | upper right sky | drift left slowly | from zero to one | check clear edges |\n"
                if i == 8
                else ""
            )
            for i in range(1, 13)
        )
    )
    shot = dict(
        id="A",
        image="sky.png",
        grid=[f"Light in quadrant {i}" for i in range(9)],
        end=1,
        refs=["sky"],
        action="drift",
        ambience="none",
        music="none",
        events=[],
    )
    d = dict(
        workflow=3,
        mode=mode,
        styles={"custom": {"intent": "cool dawn"}},
        fps=4,
        size="32x32",
        silent=True,
        actors=[],
        empty_cast_reason="empty sky",
        timeline=dict(
            duration=1, bank={"sky": dict(source="plate", lock="blue")}, shots=[shot]
        ),
    )
    save(root, "MotionPlan.json", d)
    return d


def review(root, stage, key):
    save(
        root,
        stage + ".review.json",
        dict(
            sha256=key,
            verdict="pass",
            assessment="Inspect edge stability",
            response="Edges remain steady",
            objects={"cloud": "Cloud clears the wall"},
            reviewer_model="test-small",
            primary_model="test-large",
            independent=True,
            agent_id="fixture",
            analysis_id="fixture",
            video_analysis="Test motion at midpoint",
            naturalness="Cloud edge stays in view",
            layers=[f"Review completed on layer {i}" for i in range(12)],
            speed=1,
            shots=[dict(at=0.5, finding="Light changes at midpoint")],
        ),
    )


def test_full(tmp_path):
    d = prepare(tmp_path)
    key = fingerprint(tmp_path, d)
    review(tmp_path, "plan", key)
    with pytest.raises(FileNotFoundError):
        before(tmp_path, d, "final")
    for stage in ["motion", "art", "final"]:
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
                "2",
            ],
            check=True,
        )
        review(tmp_path, stage, sana.digest(out))
    save(tmp_path, "Observed.json", dict(sha256=sana.digest(out), fps=4, events={}))
    from screen import screen

    screen(tmp_path)
    finish(tmp_path)
    out.write_bytes(b"wrong")
    with pytest.raises(ValueError):
        finish(tmp_path)


def test_director(tmp_path):
    d = prepare(tmp_path, "director")
    review(tmp_path, "plan", fingerprint(tmp_path, d))
    with pytest.raises((KeyError, ValueError)):
        before(tmp_path, d, "motion")


@pytest.mark.parametrize(
    "file,old,new",
    [
        ("Prompt.md", "cloud", "bad"),
        ("Prompt.md", "## 6", "missing"),
        ("Inventory.md", "sky", "human"),
        ("Inventory.md", "cloud", ""),
    ],
)
def test_omissions(tmp_path, file, old, new):
    prepare(tmp_path)
    f = tmp_path / file
    f.write_text(f.read_text().replace(old, new))
    with pytest.raises(ValueError):
        check(tmp_path)


def test_ablation():
    actor = dict(
        id="p", sources=["visitor"], probe=[0.1, 0.6], start=0, end=1, box=[0, 0, 1, 1]
    )
    with pytest.raises(ValueError, match="visible"):
        probe(lambda t, p: np.zeros((4, 4)), [actor])
    probe(lambda t, p: np.full((4, 4), p["p"]["ankle"]), [actor])


def test_remote_missing(monkeypatch, tmp_path):
    calls = []

    def offline(prompt):
        calls.append(prompt)
        raise TimeoutError()

    monkeypatch.setattr(sana, "generate", offline)
    with pytest.raises(RuntimeError):
        sana.resolve(
            tmp_path,
            {
                "actors": [
                    dict(sources=[], sana_prompt="Bird landing by a lake side view")
                ]
            },
        )
    assert len(calls) == 1


def test_no_plan(tmp_path):
    (tmp_path / "scene.py").write_text("raise AssertionError")
    r = subprocess.run(
        [sys.executable, S / "render.py", tmp_path, tmp_path / "x.mp4"],
        capture_output=True,
        text=True,
    )
    assert "workflow 3" in r.stderr and "AssertionError" not in r.stderr


def test_reviewer_required(tmp_path):
    d = prepare(tmp_path)
    key = fingerprint(tmp_path, d)
    review(tmp_path, "plan", key)
    r = json.loads((tmp_path / "plan.review.json").read_text())
    r["reviewer_model"] = r["primary_model"]
    save(tmp_path, "plan.review.json", r)
    with pytest.raises(ValueError, match="Independent"):
        before(tmp_path, d, "motion")


def test_director_motion_stop(tmp_path):
    d = prepare(tmp_path, "director")
    key = fingerprint(tmp_path, d)
    review(tmp_path, "plan", key)
    r = json.loads((tmp_path / "plan.review.json").read_text())
    save(
        tmp_path,
        "plan.review.json",
        dict(r, approved=True, user_reply="Agree to the stills"),
    )
    assert before(tmp_path, d, "motion") == key
    file = tmp_path / "mock.mp4"
    file.write_bytes(b"test file")
    record(tmp_path, "motion", file, key)
    review(tmp_path, "motion", sana.digest(file))
    with pytest.raises((KeyError, ValueError)):
        before(tmp_path, d, "art")


def test_stale_picture(tmp_path):
    d = prepare(tmp_path)
    review(tmp_path, "plan", fingerprint(tmp_path, d))
    Image.new("RGB", (50, 50), "red").save(tmp_path / "sky.png")
    with pytest.raises(ValueError, match="Stale"):
        before(tmp_path, d, "motion")


def test_animal(tmp_path):
    d = prepare(tmp_path)
    f = tmp_path / "Inventory.md"
    f.write_text(f.read_text().replace("sky", "animal"))
    file = tmp_path / "a.npz"
    np.savez(file, time=np.arange(10) / 10, points=np.arange(40).reshape(10, 2, 2))
    a = dict(
        id="cloud",
        kind="animal",
        sources=["a.npz"],
        source_review="Visible contact in side view",
        action="turn",
        contacts="feet",
        walking=False,
        start=0,
        end=1,
        probe=[0.1, 0.5],
        box=[0, 0, 1, 1],
    )
    d["actors"] = [a]
    save(tmp_path, "MotionPlan.json", d)
    assert check(tmp_path)
    probe(
        lambda t, p: np.full((4, 4), p["cloud"][0, 0]), [dict(a, sources=[str(file)])]
    )


def test_missing_analysis(tmp_path):
    from review_gate import verify

    d = prepare(tmp_path)
    review(tmp_path, "final", "key")
    r = json.loads((tmp_path / "final.review.json").read_text())
    save(tmp_path, "final.review.json", dict(r, analysis_id=""))
    with pytest.raises(ValueError, match="Video analysis"):
        verify(tmp_path, d, "final", "key", ["cloud"])


def test_real_gait_render(tmp_path):
    d = prepare(tmp_path)
    f = tmp_path / "Inventory.md"
    f.write_text(f.read_text().replace("sky", "human"))
    d["actors"] = [
        dict(
            id="cloud",
            kind="human",
            sources=["visitor"],
            source_review="Ordinary slow adult gait",
            action="step",
            contacts="feet",
            walking=True,
            intervals=["beats.npy"],
            start=0,
            end=1,
            probe=[0.1, 0.5],
            box=[0, 0, 1, 1],
        )
    ]
    np.save(tmp_path / "beats.npy", np.arange(4) / 2)
    save(tmp_path, "MotionPlan.json", d)
    (tmp_path / "scene.py").write_text(
        "from PIL import Image\ndef frame(t,poses): return Image.new('RGB',(32,32),(12,int(128+100*poses['cloud']['ankle']),100))"
    )
    review(tmp_path, "plan", fingerprint(tmp_path, d))
    subprocess.run(
        [
            sys.executable,
            S / "render.py",
            tmp_path,
            tmp_path / "visitor.mp4",
            "--stage",
            "motion",
            "--seconds",
            "1",
            "--workers",
            "2",
        ],
        check=True,
    )
