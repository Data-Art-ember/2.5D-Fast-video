"""Small offline agent-opt loop. Freeze examples, evaluate a build, compare once."""

import argparse
import json
import time
from collections import Counter
from pathlib import Path

from media_digest import digest
from motion_proof import analyze
from movement_plan import MODES, references, validate_item
from story import need

OUTCOMES = {"pass", "fail", "review"}


def read(file):
    return json.loads(file.read_text())


def freeze(root, manifest):
    cases = manifest["cases"]
    need(
        len({r["name"] for r in cases}) == len(cases)
        and {r["split"] for r in cases} == {"dev", "holdout"},
        "Use unique cases and both splits",
    )
    hashes = {}
    seen = {}
    for case in cases:
        need(case["expected"] in OUTCOMES, "Expected pass, fail or review")
        check = case["check"]
        validate_item(check)
        for path in [root / case["video"], *references(root, {"checks": [check]})]:
            rel = str(path.relative_to(root))
            if rel not in hashes:
                hashes[rel] = digest(path)
            split = case["split"]
            need(
                seen.setdefault(hashes[rel], split) == split,
                "Film leaked between splits",
            )
    for key in ("max_seconds", "max_trials"):
        need(type(manifest[key]) is int and manifest[key] > 0, "Specify " + key)
    return dict(manifest=manifest, media=hashes)


def evaluate(root, lock, split, mode, runner=analyze):
    key = digest(lock)
    data = read(lock)
    spec = data["manifest"]
    need(split in {"dev", "holdout"} and mode in MODES, "Check split and mode")
    # Labels never enter the detector. The runner receives one check at a time.
    rows = []
    started = time.monotonic()
    used = set()
    for case in spec["cases"]:
        if case["split"] != split:
            continue
        check = case["check"]
        film = root / case["video"]
        for path in [film, *references(root, {"checks": [check]})]:
            if path not in used:
                need(
                    digest(path) == data["media"][str(path.relative_to(root))],
                    "Changed test media",
                )
                used.add(path)
        value = runner(root, film, [check], mode)[0]
        need(value["status"] in OUTCOMES, "Missing decision")
        rows.append(
            dict(name=case["name"], expected=case["expected"], actual=value["status"])
        )
        need(
            time.monotonic() - started <= spec["max_seconds"], "Evaluation over budget"
        )
    need(digest(lock) == key, "Benchmark changed during the run")
    return dict(
        lock=key,
        split=split,
        mode=mode,
        seconds=round(time.monotonic() - started, 4),
        rows=rows,
    )


def compare(lock, base, trial):
    data = read(lock)["manifest"]
    keys = ["split", "mode", "lock"]
    need(
        all(base[k] == trial[k] for k in keys)
        and trial["lock"] == digest(lock)
        and trial["mode"] in MODES
        and trial["split"] in {"dev", "holdout"},
        "Different benchmarks",
    )
    label = [
        (r["name"], r["expected"])
        for r in data["cases"]
        if r["split"] == trial["split"]
    ]

    def errors(run):
        need(
            0 <= run["seconds"] <= data["max_seconds"]
            and [(r["name"], r["expected"]) for r in run["rows"]] == label
            and label
            and all(r["actual"] in OUTCOMES for r in run["rows"]),
            "Incomplete or over budget",
        )
        return {r["name"] for r in run["rows"] if r["expected"] != r["actual"]}

    a, b = errors(base), errors(trial)
    missed = [
        r["name"]
        for r in trial["rows"]
        if r["expected"] == "fail" and r["actual"] == "pass"
    ]
    return dict(
        eligible=not (b - a or missed)
        and (not b if trial["split"] == "holdout" else b < a),
        regressions=sorted(b - a),
        fixed=sorted(a - b),
        remaining=sorted(b),
        missed=missed,
    )


def write(path, content):
    with path.open("x") as out:
        json.dump(content, out, indent=2, ensure_ascii=False, allow_nan=False)


def run(lock, mode, split):
    """An attempt consumes its slot even if a detector fails or exceeds the budget."""
    folder = lock.parent / (lock.stem + "-" + digest(lock)[:16])
    folder.mkdir(exist_ok=True)
    limit = read(lock)["manifest"]["max_trials"] if split == "dev" else 2
    for i in range(limit):
        target = folder / f"{mode}-{split}-{i + 1}.json"
        try:
            target.touch(exist_ok=False)
        except FileExistsError:
            continue
        report = evaluate(lock.parent, lock, split, mode)
        report["implementation"] = {
            p.name: digest(p) for p in Path(__file__).parent.glob("*.py")
        }
        target.write_text(json.dumps(report, ensure_ascii=False, indent=2))
        scores = Counter((r["expected"], r["actual"]) for r in report["rows"])
        print(target, dict(scores), report["seconds"], "s")
        return
    raise ValueError("Trial budget exhausted")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest="action", required=True)
    f = commands.add_parser("freeze")
    f.add_argument("manifest", type=Path)
    r = commands.add_parser("run")
    r.add_argument("lock", type=Path)
    r.add_argument("mode", choices=sorted(MODES))
    r.add_argument("split", choices=["dev", "holdout"])
    c = commands.add_parser("compare")
    for key in ("lock", "baseline", "candidate"):
        c.add_argument(key, type=Path)
    a = p.parse_args()
    if a.action == "freeze":
        path = a.manifest.resolve()
        write(path.with_suffix(".lock.json"), freeze(path.parent, read(path)))
    elif a.action == "run":
        run(a.lock.resolve(), a.mode, a.split)
    else:
        report = compare(a.lock, read(a.baseline), read(a.candidate))
        print(json.dumps(report, ensure_ascii=False, indent=2))
        if not report["eligible"]:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
