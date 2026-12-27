"""Study frames only. Final films still use render.py and review_gate.py."""

from pathlib import Path
import numpy as np
from . import transitions as src
from .surfaces import prepare_paper_overlay, apply_paper_harmony
from .performer import Player
from .portrait import Portrait
from .plates import road, reeds
from .farewell import Farewell
from .scene_alley import AlleyScene
from .scene_railway import RailwayScene
from .scene_riverside import RiversideScene

FPS = 48


class Film:
    def __init__(self, files, maps, profile_crop=(800, 160, 1200, 570)):
        self.files = files
        self.maps = Path(maps)
        head = Portrait(files["idle"], profile_crop) if "idle" in files else None
        self.rig = Player(head)
        self.paper = prepare_paper_overlay(1920, 1080, seed=108)
        self.layers = {}
        self.weights = np.array([232, 240, 246], np.float32)

    def close(self):
        self.rig.close()

    def paint(self, s, i, a=1.0):
        f = self.files
        if s not in self.layers:
            self.layers[s] = {
                1: lambda: AlleyScene(f["alley"]),
                2: lambda: road(RailwayScene(f["crossing"], f["train"])),
                3: lambda: reeds(RiversideScene(f["river"], self.maps, self.maps)),
                4: lambda: Farewell(f["wave"]),
            }[s]()

        def paint(canvas, ground):
            self.rig.paint(canvas, s, i, ground, a)

        t = i / FPS - [0, 0, src.S2_START, src.S3_START, src.S4_START][s]
        layer = self.layers[s]
        if s == 4:
            return layer.render(t)
        return layer.render(t, paint=paint, girl_alpha=a)

    def frame(self, i):
        t = i / FPS

        def mix(a, b, s):
            r = (t - a) / (b - a)
            if s == 2:
                wa = float(np.clip((0.548 - r) / 0.066, 0, 1))
                wb = float(np.clip((r - 0.536) / 0.195, 0, 1))
                op = src._motion_sun_sweep
            else:
                wa = float(np.clip((0.46 - r) / 0.36, 0, 1))
                wb = float(np.clip((r - 0.54) / 0.36, 0, 1))
                op = src._sunlit_paper_dip
            return op(self.paint(s, i, wa), self.paint(s + 1, i, wb), r)

        if t < src.S2_START:
            raw = self.paint(1, i)
        elif t < src.S1_DISS_END:
            raw = mix(src.S2_START, src.S1_DISS_END, 1)
        elif t < src.S3_START:
            raw = self.paint(2, i)
        elif t < src.S2_DISS_END:
            raw = mix(src.S3_START, src.S2_DISS_END, 2)
        elif t < src.S4_START:
            raw = self.paint(3, i)
        elif t < src.S3_DISS_END:
            raw = mix(src.S4_START, src.S3_DISS_END, 3)
        else:
            raw = self.paint(4, i)
        pic = apply_paper_harmony(raw, self.paper)
        alpha = min(t / 0.45, (45 - t) / 0.85, 1.0)
        if alpha < 1:
            pic = np.clip(pic.astype(np.float32) * alpha + (1.0 - alpha) * self.weights, 0, 255).astype(
                np.uint8
            )
        return pic
