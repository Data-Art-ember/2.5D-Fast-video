"""Budget isolation, deterministic validation and frozen examples."""

import json
from copy import deepcopy

import pytest
from agent_opt import compare, evaluate, freeze, run
from test_motion_proof import check, clip
from test_workflow3 import prepare, save
from work_plan import greedy, receipt, routes, schedule, specification, verify_work


def option(name, cost, mb=20, credits=0, **kwargs):
    return dict(
        name=name,
        time=cost,
        mb=mb,
        credits=credits,
        pilot="Validated on the same window and size",
        effects=[],
        cast={},
        quality_ok=True,
        **kwargs,
    )


def trial(tmp_path):
    p = prepare(tmp_path)
    p["timeline"]["shots"].append(dict(p["timeline"]["shots"][0], id="B", end=2))
    p["timeline"]["duration"] = 2
    p["allocation"] = dict(
        workers=2,
        deadline=14,
        credits=1,
        mb=40,
        choices={
            "A": [
                dict(option("bad", 1), quality_ok=False),
                option("slow", 9),
                option("costly", 2, credits=3),
            ],
            "B": [option("second", 10), dict(option("skips", 1), effects=["steam"])],
        },
    )
    from techniques import draft

    return p, draft(tmp_path, p)


def test_check_inputs_and_fallback(tmp_path, monkeypatch):
    p, fx = trial(tmp_path)
    spec = specification(tmp_path, p, fx)
    assert [len(j["options"]) for j in spec["jobs"]] == [2, 1]
    monkeypatch.setenv("VIDEOART_PLANNER_PYTHON", str(tmp_path / "absent"))
    result = schedule(spec)
    assert result["status"] == "HEURISTIC" and result["credits"] == 0
    save(tmp_path, "WorkPlan.json", result)
    verify_work(tmp_path, p, fx)
    p["allocation"]["mb"] = 45
    with pytest.raises(ValueError, match="Stale"):
        verify_work(tmp_path, p, fx)
    for changes in (dict(mb=5), dict(deadline=2)):
        with pytest.raises(ValueError, match="No safe"):
            schedule(dict(spec, **changes))
    with pytest.raises(ValueError):
        receipt(spec, dict(status="OPTIMAL", picks=[[0, 1, 0], [1, 0, 1]]))
    need_same = deepcopy(spec)
    need_same["jobs"][1]["group"] = need_same["jobs"][0]["group"]
    with pytest.raises(ValueError):
        receipt(need_same, greedy(need_same))


def test_conditional_solver_and_frames(tmp_path):
    p, fx = trial(tmp_path)
    s = specification(tmp_path, p, fx)
    answer = schedule(s)
    assert answer["status"] in {"HEURISTIC", "OPTIMAL", "FEASIBLE"}
    assert answer["credits"] == 0 and max(answer["loads"]) == 10
    estimate = schedule(specification(tmp_path, p, {}, 2))
    assert estimate["unit"] == "frames" and estimate["loads"] == [4, 4]
    # The optional solver must actually choose a feasible non-greedy alternative.
    s["jobs"][0]["options"][1]["credits"] = 1
    s["jobs"][0]["options"][0]["time"] = 20
    if answer["status"] != "HEURISTIC":
        out = schedule(s)
        assert out["credits"] == 1 and out["queue"][0]["option"] == "costly"
        with pytest.raises(ValueError, match="INFEASIBLE"):
            schedule(dict(s, mb=1))


def test_cast_policy():
    a = dict(kind="human", moving=True, clear=True)
    assert routes(a, {}) == set()
    assert routes(a, {"flow_authorized": True}) == {"flow_cutout"}
    assert routes(dict(a, has_take=True), {"offline": True}) == {"isolated_take"}
    for flags in ({"code_only": True}, {"offline": True}):
        assert routes(a, dict(flags, flow_authorized=True)) == {
            "code",
            "gnm",
            "mocap_gnm",
        }


def test_frozen_trial_and_holdout(tmp_path):
    a = clip(tmp_path / "a.mp4", 1)
    b = clip(tmp_path / "b.mp4", -1)
    cases = [
        dict(video=a.name, split="dev", expected="pass", name="a", check=check()),
        dict(video=b.name, split="holdout", expected="fail", name="b", check=check()),
    ]
    manifest = dict(cases=cases, max_trials=1, max_seconds=20)
    lock = tmp_path / "benchmark.lock.json"
    lock.write_text(json.dumps(freeze(tmp_path, manifest)))
    good = evaluate(tmp_path, lock, "dev", "auto")
    bad = deepcopy(good)
    bad["rows"][0]["actual"] = "fail"
    assert compare(lock, bad, good)["eligible"]
    assert not compare(lock, good, bad)["eligible"]
    held = evaluate(tmp_path, lock, "holdout", "auto")
    assert held["rows"][0]["actual"] == "fail"
    with pytest.raises(ValueError):
        compare(lock, held, good)
    run(lock, "director", "dev")
    with pytest.raises(ValueError, match="budget"):
        run(lock, "director", "dev")
    with pytest.raises(ValueError, match="leaked"):
        freeze(tmp_path, dict(manifest, cases=[cases[0], dict(cases[1], video=a.name)]))
    b.write_bytes(b"stale")
    with pytest.raises(ValueError, match="Changed"):
        evaluate(tmp_path, lock, "holdout", "director")
