"""Serve seekable Canvas drawings to the ordinary Workflow 3 frame and probe calls."""

import atexit
import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np

from .effects import ALL_EFFECTS, gain


def canvas(name="film.cjs"):
    """Load a project-local drawing once per renderer process. No external service."""
    root = Path.cwd().resolve()
    file = (root / name).resolve()
    if not file.is_relative_to(root) or not file.is_file() or file.suffix != ".cjs":
        raise ValueError("Expected a project-local Pencil .cjs file")
    worker = Path(__file__).resolve().parents[1] / "pencil_worker.cjs"
    process = subprocess.Popen(
        ["node", str(worker), str(file)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        env={**os.environ, "PY": sys.executable},
    )

    @atexit.register
    def close():
        process.stdin.close()
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
        process.stdout.close()

    dimensions = process.stdout.readline(80)
    if not dimensions:
        raise RuntimeError("Pencil worker failed at startup. Check NODE_PATH and the drawing.")
    w, h = json.loads(dimensions)
    size = w * h * 3

    def frame(t, poses):
        data = [t, poses, {k: gain(k) for k in ALL_EFFECTS}]
        line = json.dumps(data, default=lambda item: item.tolist(), allow_nan=False)
        process.stdin.write(line.encode() + b"\n")
        process.stdin.flush()
        rgb = process.stdout.read(size)
        if len(rgb) != size:
            raise RuntimeError(f"Incomplete Pencil frame at {t}s")
        return np.frombuffer(rgb, dtype=np.uint8).reshape(h, w, 3)

    return frame
