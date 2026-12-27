"""Genga close-up. Reuse the actual fingers, bridge and shading from the last drawing."""

from math import sin, cos, exp, pi
import numpy as np
import cv2
from .scene_wave import WaveGoodbyeScene
from .portrait import ease, blink
from .lashes import blink_cel

# Coordinates measured on a 3x enlargement of the original wrist, not on the moving camera.
# Each Bezier segment runs around one side of the fingers, palm or forearm.
CURVES = [
    (307, 725),
    (304, 631, 310, 563, 293, 480),
    (256, 451, 253, 414, 219, 365),
    (196, 331, 166, 329, 142, 277),
    (134, 258, 151, 261, 164, 274),
    (195, 296, 225, 319, 240, 323),
    (253, 320, 215, 264, 189, 222),
    (168, 188, 167, 154, 191, 177),
    (221, 208, 256, 269, 277, 284),
    (280, 274, 241, 186, 225, 147),
    (214, 110, 229, 102, 246, 123),
    (268, 151, 297, 232, 317, 261),
    (322, 261, 326, 261, 329, 258),
    (325, 216, 310, 158, 305, 131),
    (301, 103, 313, 89, 327, 109),
    (348, 146, 365, 271, 393, 311),
    (405, 304, 405, 251, 430, 232),
    (450, 210, 465, 220, 454, 243),
    (449, 267, 438, 307, 441, 337),
    (445, 374, 424, 431, 407, 450),
    (404, 533, 412, 609, 432, 687),
    (429, 724, 356, 780, 307, 761),
    (307, 745, 307, 733, 307, 725),
]


def silhouette():
    points = [np.array(CURVES[0], float)]
    for bez in CURVES[1:]:
        a = points[-1]
        b, c, d = np.array(bez).reshape(3, 2)
        for r in np.linspace(0.05, 1.0, 20):
            v = 1.0 - r
            points.append(v**3 * a + 3 * r * v * v * b + 3 * r * r * v * c + r**3 * d)
    return np.array(points)


def pose(t):
    # A greeting, a faster answer, then a quiet settling back on the paper.
    active = ease((t - 0.31) / 0.7) * (1 - ease((t - 3.68) / 1.13))
    w = 2 * pi * (0.947 * t + 0.047 * sin(2.54 * t)) - 0.79
    strength = 1.07 - 0.36 * ease((t - 2.1) / 1.67)
    hand = active * (-0.093 + strength * (0.212 * sin(w - 0.33) + 0.021 * sin(w * 2 + 0.61)))
    arm = active * (-0.049 + strength * 0.066 * sin(w + 0.53))
    return arm, hand, w, active * strength


# Each finger follows its knuckle, measured in the original sheet, with its own delay.
# Keep the ink and shade attached, and do one colour sample only after all joint rotations.
FINGERS = (
    (105, 119, 76, 95, 0.104, 0.63),
    (115, 107, 87, 64, 0.077, 0.42),
    (128, 99, 105, 44, 0.054, 0.25),
    (143, 96, 133, 41, 0.043, 0.11),
    (161, 119, 179, 80, 0.079, 0.26),
)


def fingers(x, y, w, strength):
    dx, dy = np.zeros_like(x), np.zeros_like(y)
    for i, (a, b, c, d, bend, lag) in enumerate(FINGERS):
        u, v = x - a, y - b
        length = np.hypot(c - a, d - b)
        cx, cy = (c - a) / length, (d - b) / length
        amount = ease((u * cx + v * cy + 2) / (length * 0.68))
        edge = ease((16 - np.abs(u * cy - v * cx)) / 8)
        change = -cos(w - 0.33 - lag) + (0.36 - i * 0.14) * sin(w - 0.37)
        k = (strength * bend * change * amount * edge).astype(np.float32)
        dx += k * v - 0.5 * k * k * u
        dy -= k * u + 0.5 * k * k * v
    return x + dx, y + dy


class Farewell(WaveGoodbyeScene):
    def __init__(self, path):
        super().__init__(path)
        self.original = self.full_sheet.copy()
        patch = self.original[314:584, 892:1100]
        poly = silhouette() + [84, 18]
        high = np.zeros((810, 624), np.uint8)
        cv2.fillPoly(high, [np.rint(poly).astype(np.int32)], 255, cv2.LINE_AA)
        high = cv2.dilate(high, np.ones((5, 5), np.uint8))
        m = cv2.resize(high, (208, 270), interpolation=cv2.INTER_AREA)
        self.alpha = (m / 255).astype(np.float32)
        clear = cv2.dilate(m, np.ones((5, 5), np.uint8))
        clear[236:] = 0
        fixed = cv2.inpaint(patch, clear, 5, cv2.INPAINT_TELEA)
        # Continue the existing bridge truss behind the forearm.
        fixed[188:232, 121:173] = patch[188:232, 69:121]
        # Keep the cut edge at the cuff exactly where the arm exits the sleeve.
        self.base = fixed
        self.ly, self.lx = np.mgrid[0:270, 0:208].astype(np.float32)
        self.active = (clear > 0).astype(np.float32) * ease((237 - self.ly) / 22.0)
        self.art = np.dstack([patch.astype(np.float32) * self.alpha[:, :, None], self.alpha])
        y, x = np.mgrid[0:464, 0:448].astype(np.float32)
        self.x, self.y = x, y
        # Limits: clear the hand, protect bridge, page guides and the roof lines.
        self.falloff = (
            ease((x - 5) / 45) * ease((445 - x) / 43) * ease((y - 1) / 12) * ease((414 - y) / 110)
        )
        self.fringe = ease((x - 218) / 130) * ease((y - 69) / 168) * ease((350 - y) / 72)
        self.side = ease((77 - x) / 34) * ease((y - 121) / 95) * ease((326 - y) / 44)
        self.antenna = ease((82 - y) / 52) * ease((x - 65) / 85) * ease((248 - x) / 69)
        self.face = self.original[160:624, 1070:1518].copy()
        self.look = ease((x - 8) / 34) * ease((410 - x) / 68) * ease((y - 2) / 30) * ease((323 - y) / 80)

    def wave(self, sheet, t):
        arm, hand, w, strength = pose(t)
        if abs(arm) + abs(hand) < 0.0001:
            return
        x, y = self.lx, self.ly
        # Inverse rigid transforms of forearm at the cuff and palm at the wrist.
        aa = arm * ease((237 - y) / 57)
        ux = x - 150
        uy = y - 241
        rx = 150 + np.cos(aa) * ux + np.sin(aa) * uy
        ry = 241 - np.sin(aa) * ux + np.cos(aa) * uy
        a = hand * ease((187 - ry) / 39)
        ux = rx - 144
        uy = ry - 164
        mx = 144 + np.cos(a) * ux + np.sin(a) * uy
        my = 164 - np.sin(a) * ux + np.cos(a) * uy
        mx, my = fingers(mx, my, w, strength)
        dst = cv2.remap(
            self.art,
            mx.astype(np.float32),
            my.astype(np.float32),
            cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT,
        )
        p = sheet[314:584, 892:1100]
        base = p * (1 - self.active[..., None]) + self.base * self.active[..., None]
        out = base * (1 - dst[:, :, 3:4]) + dst[:, :, :3]
        weight = ease((237 - y) / 22.0)[..., None]
        p[:] = np.clip(p * (1 - weight) + out * weight, 0, 255)

    def expression(self, sheet, t):
        amp = 1 - ease((t - 5.85) / 2.38)
        if amp < 0.0001:
            return
        shut = blink(t, [1.23, 4.59, 6.75])
        f = blink_cel(self.face, shut)
        x, y = self.x, self.y
        # Head follows a small nod. The locks trail it with different periods.
        nod = (
            0.023 * exp(-(((t - 1.30) / 0.30) ** 2))
            - 0.012 * exp(-(((t - 1.92) / 0.53) ** 2))
            + 0.005 * sin(2.42 * t)
        )
        breath = sin(2.78 * t + 0.28)
        gust = np.sin(2.85 * t - 0.006 * y) + 0.31 * np.sin(0.112 * y + 5.1 * t)
        ends = self.fringe * (5.6 * gust + 2.7 * sin(4.1 * t) + 1.5)
        dx = (
            (y - 268) * nod * self.look
            + ends
            + self.side * (3.2 * gust)
            + self.antenna * 4.6 * sin(4 * t)
        )
        dy = -(x - 168) * nod * self.look + 1.35 * breath + 1.8 * exp(-(((t - 1.3) / 0.28) ** 2))
        dy += self.fringe * (3.1 * np.sin(3.7 * t - 0.036 * x) + 1.25 * np.cos(y * 0.054 - 5 * t))
        dy += self.side * 1.72 * sin(t * 3.4) + self.antenna * sin(5.23 * t)
        mx = x + amp * dx * self.falloff
        my = y + amp * dy * self.falloff
        moved = cv2.remap(
            f,
            mx.astype(np.float32),
            my.astype(np.float32),
            cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REPLICATE,
        )
        roi = sheet[160:624, 1070:1518]
        alpha = ease(self.falloff * 3.0)[..., None]
        roi[:] = np.clip(roi * (1 - alpha) + moved * alpha, 0, 255)

    def _animate_living_scene(self, sheet, t):
        self.expression(sheet, t)
        self.wave(sheet, t)
        super()._animate_living_scene(sheet, t)
