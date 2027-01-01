"""Keep mixed objects and earlier methods visible when adding a new method."""

import pytest
from test_workflow3 import prepare, save, S
from techniques import draft, decisions
from object_traits import inventory, SUGGEST
from movement_plan import draft_checks
from videoart.effects import ALL_EFFECTS, EFFECTS, LOCAL, PHYSIKA
from videoart.casting import route


def test_inventory_and_legacy_layers(tmp_path):
    p = prepare(tmp_path)
    (tmp_path / "Inventory.md").write_text(
        "| flag | A | detail | 0,0,1,1 | wood wind cloud |\n"
        "| lamp | A | detail | 0,0,1,1 | Lửa đèn và khói nhang |\n"
        "| bank | A | detail | 0,0,1,1 | Cỏ lau, hơi nước và dòng nước chảy |\n"
    )
    before = draft(tmp_path, p)["A"]
    p["object_traits"] = {"flag": ["cloth"]}
    fx = draft(tmp_path, p)
    assert all(before[k] == fx["A"][k] for k in before)
    assert set(EFFECTS) == {"wind", "clouds", "reeds", "steam", "matsynth", "synth6k"}
    assert set(LOCAL) == set(PHYSIKA) == {"cloth", "flame", "incense", "liquid"}
    assert set(ALL_EFFECTS) == set(SUGGEST) == set(fx["A"]) - {"probe"}
    assert all(fx["A"][k] for k in ALL_EFFECTS)
    assert {"wood", "wind", "cloud", "cloth"} <= inventory(tmp_path, p)["flag"][1]
    roles = {c["role"] for c in draft_checks(tmp_path, p, fx)["checks"]}
    assert {"structure", "clouds", "steam", "tips", *PHYSIKA} <= roles
    save(tmp_path, "Techniques.json", fx)
    assert decisions(tmp_path, p) == fx
    p["exclude_traits"] = {"flag": {"cloud": "Cloud is a label on the wooden sign"}}
    assert "flag" not in (draft(tmp_path, p)["A"]["clouds"] or [])
    for tag in ("cloth", "detail", "absent"):
        p["exclude_traits"] = {"flag": {tag: "Must not remove a declared tag"}}
        with pytest.raises(ValueError, match="inferred traits"):
            inventory(tmp_path, p)


def test_no_silent_partial_omission(tmp_path):
    p = prepare(tmp_path)
    (tmp_path / "Inventory.md").write_text(
        "| gate | A | wood | 0,0,1,1 | Wooden near gate |\n"
        "| tile | A | tiled | 0,0,1,1 | Roof in mist |\n"
    )
    fx = draft(tmp_path, p)
    row = fx["A"]
    for k in EFFECTS:
        row[k] = row[k] or "No such layer in this framing"
    row["matsynth"] = ["gate"]
    save(tmp_path, "Techniques.json", fx)
    with pytest.raises(ValueError, match="omitted IDs"):
        decisions(tmp_path, p)
    row["omitted"] = {"matsynth": {"tile": "Too far to resolve normal detail"}}
    save(tmp_path, "Techniques.json", fx)
    assert decisions(tmp_path, p) == fx
    row["matsynth"].append("tile")
    save(tmp_path, "Techniques.json", fx)
    with pytest.raises(ValueError, match="stale reasons"):
        decisions(tmp_path, p)


def test_existing_routes_and_guides():
    actor = dict(kind="human", clear=True, moving=True)
    assert route(dict(actor, has_take=True), {}) == "isolated_take"
    assert route(actor, {"offline": True}) == "gnm_or_code"
    assert route(actor, {}) == "flow_cutout"
    skill = (S.parent / "SKILL.md").read_text()
    for name in (
        "planning-and-regression",
        "compositing",
        "motion-control",
        "efficiency",
        "pencil-hybrid",
        "flow-v10",
        "physika",
        "ta-xua",
    ):
        assert "references/" + name + ".md" in skill
        assert (S.parent / "references" / (name + ".md")).is_file()
    for mod in (
        "recovery",
        "seams",
        "matsynth",
        "synth6k",
        "cloth",
        "smoke",
        "fire",
        "water",
        "mocap",
        "gpu",
        "pencil",
    ):
        assert (S / "videoart" / (mod + ".py")).is_file()
