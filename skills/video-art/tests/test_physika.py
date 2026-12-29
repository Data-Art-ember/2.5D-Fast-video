import json
import sys
import subprocess
from test_techniques import complete_plan, S, save


def test_probes(tmp_path):
    plan, _ = complete_plan(tmp_path)
    plan["object_traits"] = {"cloud": ["cloth", "incense", "flame", "liquid"]}
    save(tmp_path, "MotionPlan.json", plan)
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
