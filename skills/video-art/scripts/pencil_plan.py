"""Turn the agent's shot breakdown into a deduplicated still queue and layer order."""

import argparse
import json
from pathlib import Path

from pencil_queue import BRIEF, method, need, read

DRIVERS = {
    "walk": "Anime Pilot walk + planted soles",
    "run": "V2 stride + planted soles",
    "turn": "look, shoulders, hips, feet + depth",
    "idle": "breath, blink and gaze",
    "wave": "wrist arc and finger masks",
    "mechanism": "hinge, travel and clearance",
    "secondary": "damped spring and shared wind",
    "complex": "try measured joints, GNM or code",
    "still": "lock in camera space",
    "wind": "anchored tips with staggered lag",
}


def compile_plan(scene):
    mode = method(scene)
    cast = scene.get("cast", {})
    props = scene.get("props", {})
    need(not set(cast) & set(props), "Cast and props need distinct IDs")
    items, shots = {}, {}

    def add(name, role, text, refs=(), **extra):
        if mode == "pure-code":
            return
        item = dict(id=name, role=role, brief=text, refs=list(refs), **extra)
        need(name not in items or items[name] == item, f"Two drawings with the same ID {name}")
        items[name] = item

    for shot in scene["shots"]:
        order, actions = shot["layers"], shot.get("actions", {})
        need(shot["id"] not in shots and len(set(order)) == len(order), "Duplicate shot or layer")
        need(set(actions) <= set(order), "Every action needs a layer")
        refs, drivers = [], {}
        for actor in order:
            act = actions.get(actor, ["still"])
            need(
                isinstance(act, list) and act and set(act) <= DRIVERS.keys(),
                "Choose action keys from " + ", ".join(DRIVERS),
            )
            drivers[actor] = [DRIVERS[a] for a in act]
            if actor in cast:
                add(actor, "character", cast[actor])
                refs.append(actor)
                if "idle" in act or actor in scene.get("profiles", []):
                    add(actor + "-idle", "idle", cast[actor] + " Neutral side profile.", [actor])
                    refs.append(actor + "-idle")
                if mode == "sprite":
                    for action in act:
                        if action in ("still", "idle", "secondary"):
                            continue
                        key = actor + "-" + action
                        need(key in scene.get("sheets", {}), "Specify grid and phases for " + key)
                        add(key, "sheet", scene["sheets"][key], [actor])
                        refs.append(key)
                        drivers[actor][act.index(action)] = "Sprite · " + key
            if actor in props:
                add(actor, "prop", props[actor])
                refs.append(actor)
        plate = shot["plate"]
        role = "closeup" if shot.get("closeup") else "background"
        add(
            plate,
            role,
            shot["view"],
            refs if role == "closeup" else (),
            **{k: shot[k] for k in ("style", "min_size") if k in shot},
        )
        shots[shot["id"]] = dict(
            plate=plate,
            pencil_assets=[] if mode == "pure-code" else [plate] + refs,
            layers=order,
            actions=drivers,
        )
    need(shots, "Give at least one shot")
    return dict(
        style=scene["style"],
        pencil_method=mode,
        direction=scene["direction"],
        offline=scene.get("offline", False),
        assets=list(items.values()),
        shots=shots,
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("project", type=Path)
    cli.add_argument(
        "--refresh", action="store_true", help="Regenerate the queue after editing PencilScenes.json"
    )
    args = cli.parse_args()
    data = compile_plan(read(args.project / "PencilScenes.json"))
    with (args.project / BRIEF).open("w" if args.refresh else "x", encoding="utf8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(len(data["assets"]), "stills")
    print(json.dumps(data["shots"], ensure_ascii=False, indent=2))
