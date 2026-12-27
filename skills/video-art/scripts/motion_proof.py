"""Measure encoded motion before review. Never synthesize a human approval."""

import argparse
import json
from contextlib import nullcontext
from pathlib import Path

from media_digest import digest
from motion_measure import measure, video
from movement_plan import FILE, MODES, contract, references
from story import need


def analyze(root, film, checks, mode):
    need(mode in MODES, "Unknown mode")
    results = []
    with video(film) as cap:
        for c in checks:
            src = None
            if c["test"] == "reference":
                src = next(references(root, {"checks": [c]}))
                need(
                    not src.samefile(film) and digest(src) != digest(film),
                    "Cannot self-reference the output",
                )
            with video(src) if src else nullcontext() as ref:
                results.append(measure(cap, c, ref))
    return results


def decision(mode, stage, results):
    need(mode in MODES, "Unknown mode")
    if any(row["status"] != "pass" for row in results):
        return "repair_or_inspect"
    if stage == "motion" and mode == "director":
        return "await_director"
    return "review"


def inspect(root, plan, effects, stage, film, inputs, sha):
    data = contract(root, plan, effects)
    if data is None:
        return None
    results = analyze(root, film, data["checks"], plan["mode"])
    report = dict(
        stage=stage,
        mode=plan["mode"],
        inputs=inputs,
        film=sha,
        contract=digest(root / FILE),
        results=results,
        manual=data["manual"],
        next=decision(plan["mode"], stage, results),
    )
    path = root / (stage + ".proof.json")
    from motion_review import page

    page(root / (stage + ".proof.html"), film, report, data["checks"])
    need(digest(film) == sha, "Movie changed during analysis")
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))
    return digest(path)


def verify_proof(root, plan, effects, stage, record):
    data = contract(root, plan, effects)
    if data is None:
        return
    path = root / (stage + ".proof.json")
    need(
        record.get("proof") and path.is_file() and record["proof"] == digest(path),
        "Missing or changed Motion Proof",
    )
    report = json.loads(path.read_text())
    need(
        report["film"] == record["sha256"]
        and report["inputs"] == record["inputs"]
        and report["stage"] == stage
        and report["mode"] == plan["mode"]
        and report["contract"] == digest(root / FILE)
        and report["manual"] == data["manual"],
        "Stale Motion Proof",
    )
    results = report["results"]
    need(
        len(results) == len(data["checks"])
        and all(
            all(c[k] == r[k] for k in ("id", "shot", "role", "test"))
            for c, r in zip(data["checks"], results)
        ),
        "Incomplete Motion Proof",
    )
    problems = [
        f"{r['id']}/{r['role']} at {r['time']}s"
        for r in results
        if r["status"] != "pass"
    ]
    need(not problems, "Check " + stage + ".proof.html: " + ", ".join(problems))


def main():
    parser = argparse.ArgumentParser(
        description="Read-only replay of a motion plan against an existing encode"
    )
    parser.add_argument("project", type=Path)
    parser.add_argument("film", type=Path)
    parser.add_argument("output", type=Path, help="New standalone .html review")
    args = parser.parse_args()
    root = args.project.resolve()
    plan = json.loads((root / "MotionPlan.json").read_text())
    from techniques import decisions

    data = contract(root, plan, decisions(root, plan))
    need(
        data and args.output.suffix == ".html" and not args.output.exists(),
        "Use a motion contract and new HTML path",
    )
    results = analyze(root, args.film, data["checks"], plan["mode"])
    from motion_review import page

    page(
        args.output,
        args.film,
        dict(stage="replay", mode=plan["mode"], manual=data["manual"], results=results),
        data["checks"],
    )
    print(json.dumps(results, ensure_ascii=False, indent=2))
    if decision(plan["mode"], "replay", results) == "repair_or_inspect":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
