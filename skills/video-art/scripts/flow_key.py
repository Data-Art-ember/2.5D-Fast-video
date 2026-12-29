"""Generate an initial per-frame matte. Human review remains required."""

import argparse
from pathlib import Path
import subprocess
import tempfile
import cv2 as cv
from flow_solo import key, COLORS
from flow_split import inspect


def generate(src, out, screen):
    if out.exists() or out.suffix != ".mkv":
        raise ValueError("Choose a new .mkv output")
    w, h, fps, n = inspect(src)
    out.parent.mkdir(parents=True, exist_ok=True)
    touched = []
    with tempfile.TemporaryDirectory(dir=out.parent) as d:
        path = Path(d) / "mask.mkv"
        cmd = [
            "ffmpeg",
            "-loglevel",
            "error",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "gray",
            "-s",
            f"{w}x{h}",
            "-r",
            str(fps),
            "-i",
            "-",
            "-c:v",
            "ffv1",
            str(path),
        ]
        cap = cv.VideoCapture(str(src))
        try:
            with subprocess.Popen(cmd, stdin=subprocess.PIPE) as writer:
                for i in range(n):
                    ok, bgr = cap.read()
                    if not ok:
                        raise ValueError(f"Decode failed at {i}")
                    mask = key(bgr[:, :, ::-1], screen)
                    if mask.max() < 128:
                        raise ValueError(f"Empty mask at {i}")
                    if max(mask[[0, -1]].max(), mask[:, [0, -1]].max()) > 127:
                        touched.append(i)
                    writer.stdin.write(mask.tobytes())
        finally:
            cap.release()
        if writer.returncode or inspect(path) != (w, h, fps, n):
            raise ValueError("Matte timing mismatch")
        out.hardlink_to(path)
    print("Review edge contact:", len(touched), "of", n, "frames", touched[:12])
    return touched


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("screen", choices=COLORS)
    a = cli.parse_args()
    generate(a.source, a.output, a.screen)
