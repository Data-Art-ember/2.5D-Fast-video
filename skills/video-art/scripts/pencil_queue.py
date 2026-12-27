"""Plan stills, provenance and scoped retries. Only the host agent invokes image tools."""

import hashlib
import json
import re
from pathlib import Path

from media_digest import digest
from style import select

BRIEF, LOG = "PencilAssets.json", "PencilReceipts.json"
PRIMARY, BACKUP = "codex_imagegen", "google_flow_image"
LABELS = {"hybrid": "Hybrid", "pure-code": "Pure Code", "sprite": "Sprite"}
DIRECTIONS = {
    "background": "Clean background only. Leave the acting area empty. No people, captions or movable props.",
    "character": "One identity, matched front, profile, three-quarter and back views. Same proportions and clothes.",
    "idle": "Isolated full figure. Both feet planted, neutral posture, visible hands and clear outline.",
    "prop": "Isolate the whole prop on flat white. No shadow, other objects or edge clipping.",
    "closeup": "Separate fingers and readable eyes. Leave space around moving features.",
    "sheet": "Equal grid cells. One pose per cell on white. Constant scale, stable pivot, no overlap or labels.",
    "layer": "Single depth layer, consistent perspective. Keep overlap margins for the camera move.",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def method(plan):
    key = plan.get("pencil_method", "pure-code" if plan.get("code_only") else "hybrid")
    need(key in LABELS, "Use hybrid, pure-code or sprite for Pencil")
    need(not plan.get("code_only") or key == "pure-code", "code_only requires pure-code")
    need(key != "pure-code" or not plan.get("pencil_composite"), "Pure Code excludes video composites")
    return key


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def local(root, name):
    p = (root / name).resolve()
    need(
        not Path(name).is_absolute() and p.is_relative_to(root.resolve()) and p.is_file(),
        f"Use a project-local file for {name}",
    )
    return p


def key(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def brief(root):
    spec = read(local(root, BRIEF))
    mode = method(spec)
    items = spec["assets"]
    need(
        isinstance(items, list) and bool(items) == (mode != "pure-code"),
        "Pure Code takes no image jobs. Hybrid and Sprite require an asset list.",
    )
    seen = set()
    for a in items:
        name = a["id"]
        need(re.fullmatch("[a-z0-9][a-z0-9_-]*", name) and name not in seen, "Bad or repeated asset ID")
        need(a["role"] in DIRECTIONS and a["brief"].strip(), f"Missing role or brief for {name}")
        need(set(a.get("refs", [])) <= seen, f"List reference stills before {name}")
        need(re.fullmatch("[1-8][AB]", a.get("style", spec.get("style", ""))), "Choose 1A through 8B")
        need(a["role"] != "sheet" or mode == "sprite", "Only Sprite needs a pose sheet")
        seen.add(name)
    if mode == "sprite":
        need(any(a["role"] == "sheet" for a in items), "Sprite requires a pose sheet")
    return spec


def records(root):
    return read(local(root, LOG)) if (root / LOG).exists() else {}


def store(root, name, row):
    data = records(root)
    data[name] = row
    import tempfile

    with tempfile.NamedTemporaryFile("w", dir=root, delete=False, encoding="utf8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    Path(f.name).replace(root / LOG)


def offline(root, spec):
    return bool(
        spec.get("offline")
        or ((root / "MotionPlan.json").exists() and read(root / "MotionPlan.json").get("offline"))
    )


def jobs(root):
    spec, log = brief(root), records(root)
    accepted = {}
    for a in spec["assets"]:
        name = a["id"]
        previous = log.get(name, {})
        refs = a.get("refs", [])
        if any(k not in accepted for k in refs):
            yield dict(id=name, status="wait", refs=refs)
            continue
        style = select(a.get("style", spec.get("style")))
        prompt = " ".join(
            [
                spec.get("direction", ""),
                "Pencil " + style["sample_id"] + ".",
                style["brief"],
                json.dumps(style["recipe"]),
                DIRECTIONS[a["role"]],
                a["brief"],
            ]
        )
        signature = key(
            [
                method(spec),
                a,
                prompt,
                digest(style["sample"]),
                [[accepted[k]["signature"], accepted[k]["sha256"]] for k in refs],
            ]
        )
        request = dict(
            id=name,
            role=a["role"],
            signature=signature,
            prompt=prompt,
            style_reference=style["sample"],
            refs=[accepted[k]["file"] for k in refs],
        )
        if previous.get("signature") != signature:
            previous = {}
        rejected = previous.get("fallback")
        source = BACKUP if rejected else PRIMARY
        if previous.get("file") and previous.get("note", "").strip():
            need(previous["source"] in ("reuse", source), f"Invalid provenance for {name}")
            try:
                image = local(root, previous["file"])
                valid = digest(image) == previous["sha256"]
            except (ValueError, OSError):
                valid = False
            if valid:
                accepted[name] = previous
                yield dict(
                    request, status="ready", **{k: previous[k] for k in ("source", "file", "sha256")}
                )
                continue
        yield dict(
            request, status="need", source="reuse" if offline(root, spec) else source, fallback=rejected
        )


def asset_paths(root, plan):
    """Bind the accepted drawings and their inputs to both the plan and every render."""
    root = Path(root).resolve()
    mode = method(plan)
    if mode == "pure-code" and not (root / BRIEF).exists():
        return set()
    need(
        (root / BRIEF).is_file(),
        f"Pencil {mode} needs {BRIEF}. For a drawn-only legacy film set pencil_method=pure-code",
    )
    spec = brief(root)
    need(method(spec) == mode, "Match pencil_method in the asset list and motion plan")
    paths = {local(root, BRIEF)}
    if (root / "PencilScenes.json").exists():
        from pencil_plan import compile_plan

        scene_file = local(root, "PencilScenes.json")
        paths.add(scene_file)
        need(
            compile_plan(read(scene_file)) == spec,
            "Refresh PencilAssets after the scene breakdown changes",
        )
    if mode == "pure-code":
        return paths
    drawings = {}
    roles = {}
    for row, a in zip(jobs(root), spec["assets"], strict=True):
        need(row["status"] == "ready", "Missing or stale Pencil still " + row["id"])
        path = local(root, row["file"])
        style = "pencil-" + a.get("style", spec.get("style", ""))
        need(style in plan["styles"], "Review the art sample for " + style)
        drawings[row["id"]] = path
        roles[row["id"]] = (row["role"], style)
        paths.add(path)
    from story import rows

    inventory = list(rows(root / "Inventory.md"))
    for shot in plan["timeline"]["shots"]:
        names = {k for k, scene, *_ in inventory if scene == shot["id"]}
        order = shot.get("z_order", [])
        need(
            names and len(names) == len(order) and names == set(order),
            "Order all inventory IDs back to front in z_order for " + str(shot["id"]),
        )
        ids = shot.get("pencil_assets", [])
        need(ids and set(ids) <= drawings.keys(), "Declare shot pencil_assets for " + str(shot["id"]))
        if "shots" in spec:
            item = spec["shots"].get(shot["id"])
            need(
                item
                and ids == item["pencil_assets"]
                and drawings[item["plate"]] == local(root, shot["image"]),
                "Reconcile this shot with PencilScenes",
            )
        chosen = shot.get("pencil")
        need(
            any(
                drawings[k] == local(root, shot["image"]) and (not chosen or roles[k][1] == chosen)
                for k in ids
            ),
            "Use an accepted Pencil still as the shot image",
        )
    if mode == "sprite":
        from pencil_sprites import verify

        for name, (role, _) in roles.items():
            if role == "sheet":
                paths.add(verify(root, name, drawings[name]))
    paths.add(local(root, LOG))
    return paths
