"""Prepare a Flow take, split a download or bind reviewed rows. Local files only."""

import argparse
from pathlib import Path
from flow_board import prepare
from flow_split import split
from flow_link import bind


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for action in ("prepare", "split", "bind"):
        p = commands.add_parser(action)
        p.add_argument("project", type=Path)
        p.add_argument("batch")
        if action == "prepare":
            p.add_argument(
                "--size", type=int, nargs=2, default=(1280, 720), metavar=("W", "H")
            )
            p.add_argument("--seconds", type=int, default=8)
            p.add_argument("--columns", type=int)
        elif action == "split":
            p.add_argument("video", type=Path)
        else:
            p.add_argument("output", type=Path)
    choice_parser = commands.add_parser(
        "route", help="Preview the local casting decision per ID"
    )
    choice_parser.add_argument("project", type=Path)
    a = parser.parse_args()
    if a.command == "route":
        import json
        from videoart.casting import choice
        from flow_board import read

        plan = read(a.project / "MotionPlan.json")
        for actor in plan["actors"]:
            spec = actor.get("flow", actor)
            result = choice(
                clear=spec.get("clear") is True and actor.get("clear", True) is True,
                moving=spec.get("moving") is True and actor.get("moving", True) is True,
                kind=actor["kind"],
                offline=plan.get("offline", False),
                code_only=plan.get("code_only", False),
                has_take=bool(actor.get("motion_file") or actor.get("has_take")),
            )
            print(json.dumps({"id": actor["id"], "route": result}))
        return
    if a.command == "prepare":
        print(prepare(a.project, a.batch, *a.size, a.seconds, a.columns))
    elif a.command == "split":
        print(split(a.project, a.batch, a.video))
    else:
        print(bind(a.project, a.batch, a.output))


if __name__ == "__main__":
    main()
