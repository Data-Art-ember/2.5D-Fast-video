import json
import sys
import subprocess
import pytest
from techniques import decisions
from test_techniques import complete_plan, S, save


def test_probes(tmp_path):
    plan, old = complete_plan(tmp_path)
    plan["object_traits"] = {"cloud": ["cloth", "incense", "flame", "liquid"]}
    save(tmp_path, "MotionPlan.json", plan)
    with pytest.raises(ValueError, match="Missing or unexpected"):
        decisions(tmp_path, plan)
    old["A"].update({tag: ["cloud"] for tag in plan["object_traits"]["cloud"]})
    save(tmp_path, "Techniques.json", old)
    result = subprocess.run(
        [sys.executable, S / "techniques.py", tmp_path, "--checks"],
        check=True,
        capture_output=True,
        text=True,
    )
    probes = [
        json.loads(row) for row in result.stdout.splitlines() if "physika_probe" in row
    ]
    assert {p["physika_probe"] for p in probes} == {"cloth", "incense", "lamp", "water"}
    assert all(p["id"] == "cloud" and p["shot"] == "A" for p in probes)
    assert {p["local"] for p in probes} == {"cloth.panel", "smoke", "fire", "Water"}
