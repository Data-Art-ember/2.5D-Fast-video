"""The shot-level motion contract shared by Auto and Director."""

import json
import math

from object_traits import CLOUD, MATERIAL, inventory
from videoart.effects import PHYSIKA
from story import complete, need

FILE = "MotionChecks.json"
TESTS = {"drift", "rigid", "flex", "coverage", "reference", "appearance"}
MODES = {"auto", "director"}


def required(plan):
    timeline = plan["timeline"]
    return len(timeline["shots"]) > 1 or timeline["duration"] >= 15


def risks(root, plan, effects):
    """One decision for each risk, including overlapping risks in a single box."""
    actors = {a["id"]: a for a in plan["actors"]}
    for key, (shot, tags, box) in inventory(root, plan).items():
        row = effects.get(shot, {})
        active = {
            k
            for k, v in row.items()
            if k != "probe" and isinstance(v, list) and key in v
        }
        tests = {}
        if tags & (MATERIAL | {"fixed"}):
            tests["structure"] = "rigid"
        if tags & CLOUD or "clouds" in active:
            tests["clouds"] = "drift"
        if "steam" in tags | active:
            tests.update(steam="coverage", rim="reference")
        if "reeds" in active or tags & {"reeds", "grass", "tree"}:
            tests.update(roots="rigid", tips="flex")
        if "edge" in tags and "rim" not in tests:
            tests["edge"] = "reference"
        for tag in sorted(active & PHYSIKA.keys()):
            tests[tag] = "coverage" if tag in ("incense", "flame") else "flex"
        if key in actors:
            if actors[key].get("walking") or "walk" in tags:
                tests["gait"] = "appearance"
            else:
                tests["action"] = "flex"
        if not tests and ("detail" in tags or "wind" in active):
            tests["detail"] = "drift"
        for role, test in tests.items():
            yield key, shot, box, role, test


def draft_checks(root, plan, effects):
    shots = {}
    begin = 0
    for shot in plan["timeline"]["shots"]:
        end = shot["end"]
        shots[shot["id"]] = (begin, end)
        begin = end
    actors = {a["id"]: a for a in plan["actors"]}
    checks = []
    for key, shot, box, role, test in risks(root, plan, effects):
        start, end = shots[shot]
        actor = actors.get(key, {})
        start = max(start, actor.get("start", start))
        end = min(end, actor.get("end", end))
        mid = (start + end) / 2
        half = min(0.75, (end - start) * 0.4)
        item = dict(
            id=key,
            shot=shot,
            role=role,
            test=test,
            box=box,
            window=[round(mid - half, 6), round(mid + half, 6)],
            limits=[None, None],
        )
        if test == "drift":
            item["direction"] = None
            item["degrees"] = 45
        if test == "reference":
            item["reference"] = ""
        if test == "coverage":
            item["luma"] = None
        checks.append(item)
    return {"version": 1, "checks": checks, "manual": {}}


def number(n):
    return type(n) in (float, int) and math.isfinite(n)


def rectangle(box):
    return (
        isinstance(box, list)
        and len(box) == 4
        and all(map(number, box))
        and 0 <= box[0] < box[2] <= 1
        and 0 <= box[1] < box[3] <= 1
    )


def validate_item(c):
    need(
        isinstance(c, dict)
        and all(
            isinstance(c.get(k), str) and c[k].strip()
            for k in ("id", "test", "role", "shot")
        ),
        "Identify each object, shot and motion test",
    )
    name = str(c.get("id")) + "/" + str(c.get("role"))
    test = c.get("test")
    need(
        test in TESTS and rectangle(c.get("box")),
        "Check test and normalized box for " + name,
    )
    for field in ("anchor", "end_box"):
        if field in c:
            need(rectangle(c[field]), "Check " + field + " for " + name)
    if "anchor" in c:
        need(
            test == "drift" and "track" not in c and "end_box" not in c,
            "Use one camera correction only",
        )
    window = c.get("window")
    need(
        isinstance(window, list)
        and len(window) == 2
        and all(map(number, window))
        and 0 <= window[0] < window[1] <= window[0] + 4,
        "Use a burst of at most 4s for " + name,
    )
    if "track" in c:
        keys = c["track"]
        need(
            isinstance(keys, list)
            and len(keys) >= 2
            and "end_box" not in c
            and all(number(t) and rectangle(box) for t, box in keys)
            and all(a[0] < b[0] for a, b in zip(keys, keys[1:]))
            and keys[0][0] <= window[0] < window[1] <= keys[-1][0],
            "Check camera keys " + name,
        )
    bounds = c.get("limits")
    need(
        isinstance(bounds, list)
        and len(bounds) == 2
        and all(map(number, bounds))
        and 0 <= bounds[0] < bounds[1],
        "Set measured limits for " + name,
    )
    if test == "drift":
        v = c.get("direction")
        need(
            isinstance(v, list)
            and len(v) == 2
            and all(map(number, v))
            and math.hypot(*v) > 0
            and number(c.get("degrees"))
            and 0 < c["degrees"] <= 90
            and bounds[0] > 0,
            "Set a direction, positive speed range and tolerance for " + name,
        )
    if test == "coverage":
        need(
            number(c.get("luma")) and 0 < c["luma"] < 255 and bounds[1] <= 1,
            "Use a luma threshold and fractional coverage for " + name,
        )
    if test == "reference":
        need(
            isinstance(c.get("reference"), str)
            and c["reference"].strip()
            and number(c.get("offset", 0)),
            "Missing independent reference for " + name,
        )
    if test in ("flex", "appearance"):
        need(bounds[0] > 0, "Specify minimum movement for " + name)
    if test == "appearance":
        need(bounds[1] <= 2, "Appearance distance is in [0,2]")


def references(root, data):
    for c in data["checks"]:
        if c["test"] == "reference":
            p = (root / c["reference"]).resolve()
            need(
                p.is_relative_to(root.resolve()) and p.is_file(),
                "Reference must be a local file",
            )
            yield p


def has_physics(effects):
    return any(
        isinstance(row.get(tag), list) for row in effects.values() for tag in PHYSIKA
    )


def contract(root, plan, effects):
    path = root / FILE
    if not path.is_file() and not required(plan) and not has_physics(effects):
        return None
    need(
        path.is_file(), "Generate MotionChecks.json with techniques.py PROJECT --checks"
    )
    data = json.loads(path.read_text())
    need(
        plan["mode"] in MODES
        and data["version"] == 1
        and isinstance(data["checks"], list)
        and isinstance(data["manual"], dict),
        "Invalid motion contract",
    )
    expected = {k + "/" + role for k, _, _, role, _ in risks(root, plan, effects)}
    items = inventory(root, plan)
    times = {}
    begin = 0
    for s in plan["timeline"]["shots"]:
        times[s["id"]] = (begin, s["end"])
        begin = s["end"]
    handled = set()
    for c in data["checks"]:
        validate_item(c)
        need(
            c["id"] in items and items[c["id"]][0] == c["shot"],
            "Wrong shot for " + c["id"],
        )
        start, end = times[c["shot"]]
        a, b = c["window"]
        need(start <= a < b <= end, "Check crosses a cut for " + c["id"])
        for actor in plan["actors"]:
            if actor["id"] == c["id"]:
                need(
                    actor["start"] <= a < b <= actor["end"],
                    "Check outside actor interval",
                )
        handled.add(c["id"] + "/" + c["role"])
    manual = data["manual"]
    need(
        set(manual) == expected - handled and all(map(complete, manual.values())),
        "Resolve missing or stale motion risks: "
        + str(sorted((expected - handled) ^ set(manual))),
    )
    need(
        data["checks"] or not expected,
        "No measured motion check in a film with identified risks",
    )
    measured = {c["shot"] for c in data["checks"]}
    for key in expected:
        need(
            items[key.rsplit("/", 1)[0]][0] in measured,
            "Measure a visible control in every affected shot",
        )
    list(references(root, data))
    return data
