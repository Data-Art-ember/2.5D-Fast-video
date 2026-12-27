"""Attach the rig to the compositing point in each original shot, before foreground occlusion."""

import json
import sys
import subprocess
from pathlib import Path
import cv2
import numpy as np


class Player:
    def __init__(self, portrait=None):
        self.head = portrait
        import os

        script = Path(__file__).resolve().parents[3] / "assets/pencil/hybrid/ink.cjs"
        self.ink = subprocess.Popen(
            ["node", str(script), "portrait" if portrait else "draw"],
            env={**os.environ, "PY": sys.executable},
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            bufsize=4 * 1024 * 1024,
        )

    def close(self):
        self.ink.stdin.close()
        if self.ink.wait():
            raise RuntimeError("Pencil renderer failed")

    def layer(self, s, i, points=None):
        data = [s, i, None if points is None else np.asarray(points).tolist()]
        self.ink.stdin.write((json.dumps(data, allow_nan=False) + "\n").encode())
        self.ink.stdin.flush()
        q = json.loads(self.ink.stdout.readline())
        raw = np.frombuffer(self.ink.stdout.read(1104 * 888 * 4), np.uint8).reshape(1104, 888, 4)
        # @napi-rs/canvas returns premultiplied RGBA.
        tile = cv2.cvtColor(
            cv2.resize(raw, (444, 552), interpolation=cv2.INTER_AREA), cv2.COLOR_RGBA2BGRA
        )
        if self.head is None:
            return tile, q
        turn = q.get("look", 0.0)
        if turn <= 0:
            self.head.draw(tile, q)
        elif turn < 1:
            # Original face progressively disappears behind the temple and the bob.
            face = np.zeros_like(tile)
            self.head.draw(face, q)
            ratio = 1.0 - turn**1.5 * 0.196
            center = 228.0
            trans = np.array([[ratio, 0, center * (1 - ratio) + turn * 6.2], [0, 1, 0]], np.float32)
            face = cv2.warpAffine(face, trans, (444, 552))
            dx = np.arange(444, dtype=np.float32)[None, :]
            dy = np.arange(552, dtype=np.float32)[:, None] - 83.0
            temple = 146.0 + 153.0 * turn - 6.5 * np.sin((dy + 11.0) * 0.04) + 0.005 * dy**2
            w = np.clip((dx - temple) / 9.0, 0, 1)
            # Keep the chin clear of the collar as it recedes.
            w *= 1.0 - np.clip((dy - 33.0) / 13.0, 0.0, 1.0) * np.clip((turn - 0.62) / 0.15, 0.0, 1.0)
            fg = face.astype(np.float32) * (w * w * (3.0 - 2.0 * w))[:, :, None]
            tile[:] = np.minimum(255, tile * (1 - fg[:, :, 3:4] / 255.0) + fg)
        return tile, q

    def paint(self, canvas, s, i, ground_y, weight=1.0):
        tile, q = self.layer(s, i)
        x0 = round(q["px"]) - 222
        y0 = round(q.get("ground", ground_y)) - 527 + 16 * int(q.get("look", 0.0) >= 1)
        a, b = max(0, -x0), min(444, canvas.shape[1] - x0)
        u, v = max(0, -y0), min(552, canvas.shape[0] - y0)
        if a >= b or u >= v:
            return
        dst = canvas[y0 + u : y0 + v, x0 + a : x0 + b]
        fg = tile[u:v, a:b].astype(np.float32)
        dst[:] = np.minimum(255, dst * (1 - fg[:, :, 3:4] * (weight / 255.0)) + fg[:, :, :3] * weight)
