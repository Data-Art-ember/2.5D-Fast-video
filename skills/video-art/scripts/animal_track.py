"""Track user-inspected landmarks on an animal. No human joint assumptions."""

import argparse
from pathlib import Path
import cv2 as cv
import numpy as np
from media_digest import digest


def extract(path, output, points, start, end):
    if output.exists() or not 0 <= start < end - 7:
        raise ValueError("New output and at least eight frames required")
    cap = cv.VideoCapture(str(path))
    cap.set(cv.CAP_PROP_POS_FRAMES, start)
    fps = cap.get(cv.CAP_PROP_FPS)
    xy = np.asarray(points, np.float32).reshape(-1, 1, 2)
    frames = []
    prev = None
    try:
        for n in range(start, end):
            ok, b = cap.read()
            if not ok:
                raise ValueError("Missing frame " + str(n))
            gray = cv.cvtColor(b, cv.COLOR_BGR2GRAY)
            if prev is not None:
                nxt, ok, _ = cv.calcOpticalFlowPyrLK(prev, gray, xy, None)
                back, status, _ = cv.calcOpticalFlowPyrLK(gray, prev, nxt, None)
                if (
                    not (ok & status).all()
                    or np.linalg.norm(back - xy, axis=2).max() > 2
                ):
                    raise ValueError(
                        f"Check occlusion at frame {n}. Trim or mark points again."
                    )
                xy = nxt
            if len(xy) < 2 or not ((xy >= 0) & (xy < gray.shape[::-1])).all():
                raise ValueError("Mark two or more visible points")
            frames.append(xy[:, 0].copy())
            prev = gray
    finally:
        cap.release()
    with output.open("xb") as f:
        np.savez_compressed(
            f,
            points=frames,
            time=np.arange(start, end) / fps,
            source_sha256=digest(path),
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("video", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("start", type=int)
    p.add_argument("end", type=int)
    p.add_argument("xy", type=float, nargs="+")
    a = p.parse_args()
    extract(a.video, a.output, a.xy, a.start, a.end)
