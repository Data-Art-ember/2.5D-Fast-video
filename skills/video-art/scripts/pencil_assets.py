"""Give the agent the next local still or generation request, one job at a time."""

import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from media_digest import digest
from pencil_queue import PRIMARY, BACKUP, brief, jobs, local, method, need, store


def job(root, name):
    result = next((j for j in jobs(root) if j["id"] == name), None)
    need(result and result["status"] != "wait", f"Unknown job or missing reference for {name}")
    return result


def fallback(root, name, reason, note):
    j = job(root, name)
    need(j["status"] == "need" and j["source"] == PRIMARY, "Flow only follows a failed Codex still")
    need(
        reason in {"unavailable", "technical-error", "unusable"} and note.strip(),
        "Document a technical failure or a failed visual check. Do not route a refusal.",
    )
    store(root, name, dict(signature=j["signature"], fallback=dict(reason=reason, note=note)))
    return job(root, name)


def accept(root, name, file, source, note):
    j = job(root, name)
    need(j["status"] == "need" and source in ("reuse", j["source"]), "Use the queued image source")
    need(note.strip(), "Record a real 1:1 visual check")
    path = local(root, file)
    need(
        path.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") and cv2.imcount(str(path)) == 1,
        "Use one still image",
    )
    img = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    need(img is not None and img.ndim == 3 and img.shape[2] in (3, 4), "Cannot decode RGB/RGBA drawing")
    h, w = img.shape[:2]
    spec = next(a for a in brief(root)["assets"] if a["id"] == name)
    mw, mh = spec.get("min_size", [32, 32])
    need(w >= mw and h >= mh, f"Image {w}x{h} is below the specified size")
    if img.shape[2] == 4:
        need(np.any(img[..., 3]), "Blank transparent image")
    if spec.get("transparent"):
        need(img.shape[2] == 4 and np.any(img[..., 3] == 0), "Expected transparency")
    store(
        root,
        name,
        dict(
            file=path.relative_to(root.resolve()).as_posix(),
            source=source,
            sha256=digest(path),
            size=[w, h],
            signature=j["signature"],
            fallback=j.get("fallback"),
            note=note.strip(),
        ),
    )
    return job(root, name)


def next_job(root):
    return next(
        (j for j in jobs(root) if j["status"] != "ready"),
        dict(status="complete", pencil_method=method(brief(root))),
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("project", type=Path)
    commands = cli.add_subparsers(dest="action", required=True)
    commands.add_parser("next")
    commands.add_parser("list")
    backup = commands.add_parser("fallback")
    backup.add_argument("id")
    backup.add_argument("reason", choices=["unavailable", "technical-error", "unusable"])
    add = commands.add_parser("accept")
    add.add_argument("id")
    add.add_argument("file")
    add.add_argument("--source", choices=[PRIMARY, BACKUP, "reuse"], required=True)
    for cmd in (add, backup):
        cmd.add_argument("--note", required=True)
    args = cli.parse_args()
    root = args.project.resolve()
    if args.action == "accept":
        accept(root, args.id, args.file, args.source, args.note)
    if args.action == "fallback":
        fallback(root, args.id, args.reason, args.note)
    print(
        json.dumps(
            list(jobs(root)) if args.action == "list" else next_job(root), ensure_ascii=False, indent=2
        )
    )


if __name__ == "__main__":
    main()
