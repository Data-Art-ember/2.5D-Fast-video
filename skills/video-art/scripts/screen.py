"""Real-time decoding receipt. No semantic verdict is inferred from decoding."""

import hashlib, json, sys, subprocess, time
from pathlib import Path
import cv2 as cv
from sana import digest


def proof(cap, at, fps):
    cap.set(cv.CAP_PROP_POS_FRAMES, round(at * fps))
    ok, frame = cap.read()
    if not ok:
        raise ValueError("Invalid observed time")
    return hashlib.sha256(frame.tobytes()).hexdigest()


def screen(root):
    rec = json.loads((root / "final.render.json").read_text())
    path = rec["file"]
    key = digest(path)
    if rec["sha256"] != key:
        raise ValueError("Film changed")
    start = time.monotonic()
    cap = cv.VideoCapture(path)
    fps = cap.get(cv.CAP_PROP_FPS)
    n = 0
    while cap.grab():
        if not cap.retrieve()[0]:
            raise ValueError("Frame decode failed")
        n += 1
        time.sleep(max(0, start + n / fps - time.monotonic()))
    cap.release()
    (root / "Screen.json").write_text(
        json.dumps(dict(sha256=key, elapsed=time.monotonic() - start))
    )
    file = root / "Observed.json"
    obs = json.loads(file.read_text())
    if obs.get("sha256", key) != key:
        raise ValueError("Re-observe changed film")
    cap = cv.VideoCapture(path)
    for event in obs["events"].values():
        event["frame_sha256"] = proof(cap, event["picture"], obs["fps"])
    cap.release()
    obs["sha256"] = key
    file.write_text(json.dumps(obs, indent=2))


if __name__ == "__main__":
    screen(Path(sys.argv[1]))
