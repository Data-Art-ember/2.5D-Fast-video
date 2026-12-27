"""Inspection for this Pencil study. Run with video-art's scripts directory on PYTHONPATH."""

import argparse
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2
import numpy as np
from motion_proof import analyze
from videoart.stride import check_stride


def model_checks():
    report = json.loads(
        subprocess.check_output(
            ["node", str(Path(__file__).with_name("check.cjs")), "--beats"]
        )
    )
    samples = np.asarray(report.pop("beats"))
    for shot in (0, 1, 2, 3, 5):
        beats = samples[samples[:, 0] == shot, 1]
        if len(check_stride(beats, 24)):
            raise ValueError(f"Unexpected cadence in shot {shot + 1}")
    return report


def reference_frames():
    with TemporaryDirectory() as work:
        subprocess.run(
            ["node", str(Path(__file__).with_name("render.cjs")), "key", work],
            check=True,
        )
        return {
            round(t * 24): cv2.resize(
                cv2.imread(str(Path(work) / f"{i:02}.jpg")),
                (160, 90),
                interpolation=cv2.INTER_AREA,
            )
            for i, t in enumerate((6.5, 8, 14, 20, 24, 31.5, 33.5, 37.7), 1)
        }


def inspect_frames(film):
    references = reference_frames()
    cap = cv2.VideoCapture(str(film))
    try:
        if cap.get(cv2.CAP_PROP_FPS) != 24:
            raise ValueError("Expected 24 fps")
        last, count = None, 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if frame.shape != (900, 1600, 3) or frame[::6, ::6].std() < 8:
                raise ValueError(f"Wrong size or empty frame {count}")
            if last is not None and np.array_equal(last, frame):
                raise ValueError(f"Repeated frame at {count}")
            if count in references:
                view = cv2.resize(frame, (160, 90), interpolation=cv2.INTER_AREA)
                if cv2.absdiff(view, references[count]).mean() > 3:
                    raise ValueError(f"Frame {count} differs from this study")
            last = frame
            count += 1
        if count != 960:
            raise ValueError(f"Expected 960 frames, got {count}")
        return count
    finally:
        cap.release()


# Local intervals in the example only. The thresholds are diagnostic, not aesthetic scores.
def probes():
    rows = [
        ("C1", "H01", "appearance", [0.28, 0.54, 0.45, 0.88], [0.4, 2.7], [0.03, 1]),
        ("C2", "H01", "appearance", [0.13, 0.29, 0.43, 0.82], [7.2, 9.6], [0.001, 1]),
        ("C3", "H01", "appearance", [0.29, 0.55, 0.48, 0.89], [12, 14.5], [0.04, 1]),
        ("C4", "H01", "appearance", [0.30, 0.56, 0.51, 0.86], [19.4, 20.8], [0.04, 1]),
        ("C5", "S01", "appearance", [0.08, 0.49, 0.6, 0.88], [22.4, 25.6], [0.001, 1]),
        ("C6", "H01", "appearance", [0.42, 0.39, 0.68, 0.82], [29.5, 31.2], [0.01, 1]),
        ("C7", "H01", "appearance", [0.30, 0.10, 0.41, 0.37], [35.5, 38], [0.01, 1]),
        ("C7", "T01", "rigid", [0.45, 0.09, 0.85, 0.30], [36.7, 39.7], [0, 1]),
    ]
    return [
        {
            "shot": shot,
            "id": f"{who}-{shot}",
            "role": "detail",
            "test": method,
            "box": box,
            "window": window,
            "limits": limits,
        }
        for shot, who, method, box, window, limits in rows
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path)
    movie = parser.parse_args().movie.resolve()
    report = {"model": model_checks(), "decoded": inspect_frames(movie)}
    report["measurements"] = analyze(movie.parent, movie, probes(), "auto")
    print(json.dumps(report, indent=2))
    if any(m["status"] != "pass" for m in report["measurements"]):
        raise SystemExit("Inspect flagged excerpts before using the study.")
