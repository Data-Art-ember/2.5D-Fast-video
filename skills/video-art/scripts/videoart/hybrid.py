"""Reusable side-view performance, independent of the shot plates and of any model service."""

import atexit
import json
import os
from pathlib import Path
import subprocess
import sys

import cv2 as cv
import numpy as np

from .summer.performer import Player

KIT = Path(__file__).resolve().parents[2] / "assets/pencil/hybrid"
# Source windows in the calibrated 48 fps study. Do not loop a start, turn or stop.
SEGMENTS = {"walk": (1, 12, 355), "idle": (2, 503, 785), "run": (3, 986, 1440), "stop": (3, 1440, 1634)}
JOINTS = {"right_leg": [0, 1, 2], "left_leg": [3, 4, 5], "right_arm": [6, 7, 8], "left_arm": [9, 10, 11]}


def samples(action, frames, offset=0):
    shot, start, end = SEGMENTS[action]
    if offset < 0 or frames < 8 or start + offset + frames - 1 > end:
        raise ValueError(f"Calibrated {action} needs 8–{end - start + 1} frames including offset")
    result = subprocess.check_output(
        ["node", str(KIT / "tracks.cjs"), str(shot), str(start + offset), str(frames)],
        env={**os.environ, "PY": sys.executable},
    )
    seq = json.loads(result)
    return np.array([f["points"] for f in seq]), np.array([f["beat"] for f in seq])


def export(path, action, frames, offset=0):
    path = Path(path)
    stride = path.with_suffix(".npy")
    if path.suffix != ".npz" or path.exists() or stride.exists():
        raise ValueError("Choose a new .npz track and .npy stride name")
    points, beats = samples(action, frames, offset)
    if action in ("walk", "run"):
        np.save(stride, beats)
    np.savez_compressed(
        path,
        time=np.arange(frames) / 48,
        points=points,
        action=action,
        first=SEGMENTS[action][1] + offset,
    )
    return points


def over(canvas, premultiplied, x, y):
    """Composite a premultiplied BGRA layer onto BGR at a fractional location."""
    left, top = int(np.floor(x)), int(np.floor(y))
    h, w = premultiplied.shape[:2]
    transform = np.float32([[1, 0, x - left], [0, 1, y - top]])
    tile = cv.warpAffine(premultiplied, transform, (w + 1, h + 1))
    l, r = max(0, -left), min(w + 1, canvas.shape[1] - left)
    a, b = max(0, -top), min(h + 1, canvas.shape[0] - top)
    if r <= l or b <= a:
        return
    old = canvas[top + a : top + b, left + l : left + r]
    src = tile[a:b, l:r].astype("f")
    old[:] = np.minimum(255, src[..., :3] + old * (1 - src[..., 3:4] / 255))


class SideView:
    """An example costume. Change the drawing for a different character or style."""

    def __init__(self, track, scale=1, portrait=None):
        with np.load(track, allow_pickle=False) as data:
            action = str(data["action"].item())
            self.first = int(data["first"])
            self.x0 = data["points"][0, 12, 0]
            self.count = len(data["time"])
        self.shot, start, end = SEGMENTS[action]
        if not (start <= self.first <= self.first + self.count - 1 <= end and scale > 0):
            raise ValueError("Invalid pose range or scale")
        self.scale = scale
        self.rig = Player(portrait)
        atexit.register(self.close)

    def close(self):
        if not self.rig.ink.stdin.closed:
            self.rig.close()

    def paint(self, canvas, t, pose, origin, camera=0):
        """Use actual sampled joints. camera is the road displacement in output pixels."""
        i = round(t * 48)
        if not 0 <= i < self.count:
            raise ValueError("Use local shot time at 48 fps")
        tile, meta = self.rig.layer(self.shot, self.first + i, pose)
        factor = self.scale
        x = origin[0] + factor * (pose[12, 0] - self.x0) - camera
        y = origin[1] + factor * (pose[12, 1] - 674)
        # The ink buffer already includes the original fractional offset.
        frac = meta["px"] - round(meta["px"])
        if factor != 1:
            tile = cv.resize(
                tile,
                None,
                fx=factor,
                fy=factor,
                interpolation=cv.INTER_AREA if factor < 1 else cv.INTER_CUBIC,
            )
        over(canvas, tile, x - (222 + frac) * factor, y - 527 * factor)
