"""Scene 2 — Railway Crossing Full Story Beat (12.8s): walk in -> wait -> train -> green light -> raise bar -> sprint!"""

from pathlib import Path
import math
import cv2
import numpy as np

from .props import build_train_consist, composite_rgba, extract_prop_on_white
from .surfaces import H, W, extract_railway_barrier_mask, prepare_clean_plate

RAILWAY_CFG = {
    "crop_frac": (0.095, 0.905, 0.080, 0.920),
    "ground_y": 995,
    "stop_x": 680.0,
    "t_stop": 2.50,  # Finishes decelerating to 2-feet upright standing wait
    "train_y_bottom": 846,  # Dead-flush on steel rails
    "train_h": 355,
    "t_train_enter": 3.05,  # Train nose enters right edge (t_global ~ 10.45s)
    "t_train_clear": 8.60,  # Train rear cab clears left edge cleanly (t_global = 16.00s)
    "t_green_on": 8.65,  # Red OFF + Bell OFF -> Green signal lamp ON!
    "t_bar_start": 9.15,  # Striped barrier arm begins pivoting 0 -> 75 deg at 48fps
    "t_bar_end": 11.15,  # Barrier reaches 75 deg open
    "t_sprint_start": 10.95,  # Girl reacts & sprints rightward; sweeps to S3 at t_s2=12.15 before pedestal!
    "pivot_xy": (1692, 718),  # Exact right pedestal bolt pivot
    "red_lens": (312, 424, 29),  # Upper red warning lamp (cx, cy, r)
    "green_lens": (286, 536, 13),  # Compact emerald bulb sitting cleanly INSIDE lower black hood!
    "arm_polys": [
        [[518, 709], [1632, 703], [1632, 740], [518, 738]],
        [[1610, 694], [1826, 702], [1826, 746], [1610, 748]],
    ],
    "static_occluder_polys": [
        [[0, 0], [70, 0], [70, 1080], [0, 1080]],
        [[68, 707], [312, 707], [326, 722], [326, 918], [311, 918], [311, 722], [68, 722]],
        [[68, 875], [316, 875], [316, 888], [68, 888]],
        [[92, 718], [103, 718], [103, 880], [92, 880]],
        [[123, 718], [133, 718], [133, 880], [123, 880]],
        [[155, 718], [165, 718], [165, 880], [155, 880]],
        [[188, 718], [198, 718], [198, 880], [188, 880]],
        [[223, 718], [233, 718], [233, 880], [223, 880]],
        [[282, 718], [292, 718], [292, 880], [282, 880]],
        [[1628, 654], [1754, 654], [1762, 672], [1762, 702], [1624, 702], [1624, 672]],
        [[1624, 738], [1762, 738], [1762, 944], [1624, 944]],
        [[1590, 938], [1802, 938], [1808, 990], [1586, 990]],
        [[221, 175], [249, 175], [250, 855], [220, 855]],
        [[214, 848], [256, 848], [282, 932], [192, 932]],
        [[152, 184], [344, 326], [322, 356], [130, 214]],
        [[322, 184], [344, 214], [152, 356], [130, 326]],
        [[246, 365], [324, 365], [364, 404], [358, 456], [318, 488], [246, 488]],
        [[238, 496], [322, 496], [308, 570], [238, 570]],
        [[236, 588], [286, 588], [286, 668], [236, 668]],
    ],
}


def _patch_narrow_strip_behind_arm(plate: np.ndarray) -> np.ndarray:
    """Directional architectural restoration behind lowered barrier arm (ZERO horizontal blur smear!)."""
    clean = plate.copy()
    # 1. Vertical architectural continuation (left shutter x=514..700, right shutter x=1245..1624, far-right door x=1758..1834)
    for x0, x1, y0, y1, dy_src in (
        (514, 700, 702, 744, -46),
        (1245, 1624, 697, 745, -49),
        (1756, 1834, 694, 752, -60),
    ):
        src = plate[y0 + dy_src : y1 + dy_src, x0:x1].astype(np.float32)
        h = y1 - y0
        fe = np.ones((h, 1, 1), dtype=np.float32)
        fe[:4], fe[-4:] = np.linspace(0, 1, 4)[:, None, None], np.linspace(1, 0, 4)[:, None, None]
        clean[y0:y1, x0:x1] = np.clip(
            clean[y0:y1, x0:x1].astype(np.float32) * (1.0 - fe) + src * fe, 0, 255
        ).astype(np.uint8)

    # 2. Open sunlit perspective road (x=700..1245): crisp vertical asphalt interpolation + matching Style 8 grain (zero TELEA blur!)
    rx0, rx1, ry0, ry1 = 700, 1245, 701, 745
    rh, rw = ry1 - ry0, rx1 - rx0
    top_strip = plate[ry0 - 8 : ry0 - 2, rx0:rx1].mean(axis=0, keepdims=True).astype(np.float32)
    bot_strip = plate[ry1 + 2 : ry1 + 8, rx0:rx1].mean(axis=0, keepdims=True).astype(np.float32)
    u = np.linspace(0.0, 1.0, rh, dtype=np.float32)[:, None, None]
    rng = np.random.default_rng(314)
    grain = rng.normal(0.0, 2.4, (rh, rw, 1)).astype(np.float32)
    road_fill = np.clip(top_strip * (1.0 - u) + bot_strip * u + grain, 0, 255).astype(np.uint8)
    clean[ry0:ry1, rx0:rx1] = road_fill

    # 3. Cleanly restore yellow-black diagonal stripes on pedestal face & sides behind rotating counterweight hub
    clean[696:746, 1614:1766] = plate[748:798, 1614:1766]
    return clean


def _apply_h_soften(bgr: np.ndarray, alpha: np.ndarray, ksize: int = 5) -> tuple[np.ndarray, np.ndarray]:
    kern = np.ones((1, ksize), dtype=np.float32) / ksize
    return (
        cv2.filter2D(bgr, -1, kern, borderType=cv2.BORDER_REPLICATE),
        cv2.filter2D(alpha, -1, kern, borderType=cv2.BORDER_REPLICATE),
    )


class RailwayScene:
    """Scene 2 renderer (12.8s): wait on 2-feet stand -> train behind barrier -> green light -> raise arm -> sprint."""

    def __init__(self, bg_path: Path, train_path: Path, cfg: dict | None = None) -> None:
        self.cfg = {**RAILWAY_CFG, **(cfg or {})}
        self.dur = 12.80
        self.plate = prepare_clean_plate(bg_path, W, H, self.cfg["crop_frac"])
        self.plate_no_arm = _patch_narrow_strip_behind_arm(self.plate)
        self.static_mask = extract_railway_barrier_mask(self.plate, self.cfg["static_occluder_polys"])
        # Add circular steel pivot bolt cap right over (1692, 718) so rotating arm pivots cleanly around bolt
        bolt = np.zeros((H, W), dtype=np.uint8)
        cv2.circle(bolt, self.cfg["pivot_xy"], 20, 255, -1, cv2.LINE_AA)
        self.static_mask = np.maximum(
            self.static_mask, cv2.GaussianBlur(bolt, (3, 3), 0.5).astype(np.float32) / 255.0
        )
        self.arm_mask = extract_railway_barrier_mask(self.plate, self.cfg["arm_polys"])

        # Pre-crop compact barrier arm RGBA canvas for fast 48fps rotation around pivot (1692, 718)

        unit_bgr, unit_a = extract_prop_on_white(
            train_path, target_h=self.cfg["train_h"], max_y=937, flip_h=True
        )
        consist_bgr, consist_a = build_train_consist(unit_bgr, unit_a, repeats=3)
        self.train_bgr, self.train_a = _apply_h_soften(consist_bgr, consist_a, ksize=5)
        self.consist_w = self.train_bgr.shape[1]
        # Exact constant speed so nose enters x=W+40 at t_train_enter and tail clears x=-40 at t_train_clear
        travel = float(W + 80 + self.consist_w)
        self.train_speed = travel / (self.cfg["t_train_clear"] - self.cfg["t_train_enter"])

        rng = np.random.default_rng(202)
        self.leaves = [
            (
                float(rng.uniform(0, W + 400)),
                float(rng.uniform(220, H - 110)),
                float(rng.uniform(-980, -520)),
                float(rng.uniform(-45, 75)),
                float(rng.uniform(0, 6.28)),
                int(rng.integers(5, 10)),
                (78, 134, 172) if rng.random() < 0.55 else (72, 120, 94),
            )
            for _ in range(26)
        ]

    def _get_train_head_x(self, t: float) -> float:
        return float(W + 40) - self.train_speed * (t - self.cfg["t_train_enter"])

    def _draw_signals(self, canvas: np.ndarray, t: float) -> None:
        """Red ON/OFF alternation (1.65 Hz) until t_green_on, then Red DARK OFF + Green BRIGHT ON!"""
        rx, ry, rr = self.cfg["red_lens"]
        gx, gy, gr = self.cfg["green_lens"]
        is_green = t >= self.cfg["t_green_on"]

        if is_green:
            red_on = 0.0
            green_on = float(np.clip((t - self.cfg["t_green_on"]) / 0.18, 0.0, 1.0))
        else:
            s = math.sin(2.0 * math.pi * 1.65 * t)
            red_on = float(np.clip((s + 0.15) / 0.55, 0.0, 1.0)) if t > 0.15 else 0.0
            green_on = 0.0

        # Darken red painted lens when OFF
        if red_on < 0.95:
            pad = rr + 6
            x0, x1, y0, y1 = max(0, rx - pad), min(W, rx + pad), max(0, ry - pad), min(H, ry + pad)
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            lm = np.clip((rr - np.sqrt((xx - rx) ** 2 + (yy - ry) ** 2)) / 4.0, 0.0, 1.0) * (
                0.85 * (1.0 - red_on)
            )
            roi = canvas[y0:y1, x0:x1].astype(np.float32)
            unlit = np.array([34.0, 32.0, 56.0], dtype=np.float32)
            canvas[y0:y1, x0:x1] = np.clip(
                roi * (1.0 - lm[:, :, None]) + unlit * lm[:, :, None], 0, 255
            ).astype(np.uint8)

        if red_on > 0.08:
            rad = 84
            x0, x1, y0, y1 = max(0, rx - rad), min(W, rx + rad), max(0, ry - rad), min(H, ry + rad)
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            d2 = ((xx - rx) ** 2 + (yy - ry) ** 2) / (36.0**2)
            halo, core = np.exp(-d2) * (0.76 * red_on), np.exp(-d2 * 5.2) * (0.95 * red_on)
            roi = canvas[y0:y1, x0:x1].astype(np.float32)
            roi[:, :, 2] += halo * 215.0 + core * 125.0
            roi[:, :, 1] += halo * 34.0 + core * 95.0
            roi[:, :, 0] += halo * 20.0 + core * 65.0
            canvas[y0:y1, x0:x1] = np.clip(roi, 0, 255).astype(np.uint8)

        # Lower signal lamp: compact bright emerald bulb strictly INSIDE dark hood + soft translucent halo!
        if green_on > 0.05:
            rad = 48
            x0, x1, y0, y1 = max(0, gx - rad), min(W, gx + rad), max(0, gy - rad), min(H, gy + rad)
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
            dist = np.sqrt((xx - gx) ** 2 + (yy - gy) ** 2)
            lens = np.clip((gr - dist) / 2.5, 0.0, 1.0) * green_on
            d2 = (dist**2) / (22.0**2)
            halo = np.exp(-d2) * (0.58 * green_on)
            roi = canvas[y0:y1, x0:x1].astype(np.float32)
            emerald = np.array([124.0, 242.0, 72.0], dtype=np.float32)
            roi = roi * (1.0 - lens[:, :, None] * 0.90) + emerald * (lens[:, :, None] * 0.90)
            roi[:, :, 1] += halo * 155.0
            roi[:, :, 0] += halo * 75.0
            roi[:, :, 2] += halo * 28.0
            canvas[y0:y1, x0:x1] = np.clip(roi, 0, 255).astype(np.uint8)

    def _composite_barrier_arm(self, canvas: np.ndarray, t: float, rumble_y: int) -> None:
        """Composite real hand-drawn striped barrier arm, smoothly pivoting 0 -> 75 deg around right pedestal."""
        t0, t1 = self.cfg["t_bar_start"], self.cfg["t_bar_end"]
        if t <= t0:
            # Arm resting horizontally at 0 deg: direct copy with zero resampling blur!
            am = np.roll(self.arm_mask, rumble_y, axis=0) if rumble_y else self.arm_mask
            src = np.roll(self.plate, rumble_y, axis=0) if rumble_y else self.plate
            a3 = am[:, :, None]
            canvas[:] = np.clip(
                canvas.astype(np.float32) * (1.0 - a3) + src.astype(np.float32) * a3, 0, 255
            ).astype(np.uint8)
            return

        u = float(np.clip((t - t0) / (t1 - t0), 0.0, 1.0))
        ease = u * u * (3.0 - 2.0 * u)
        # Negative angle in cv2.getRotationMatrix2D rotates left arm UPWARD (+75 deg clockwise in screen space!)
        angle_deg = -75.0 * ease
        M = cv2.getRotationMatrix2D(self.cfg["pivot_xy"], angle_deg, 1.0)
        rot_bgr = cv2.warpAffine(
            self.plate,
            M,
            (W, H),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=(0, 0, 0),
        )
        rot_a = cv2.warpAffine(
            self.arm_mask,
            M,
            (W, H),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_CONSTANT,
            borderValue=0.0,
        )
        a3 = rot_a[:, :, None]
        canvas[:] = np.clip(
            canvas.astype(np.float32) * (1.0 - a3) + rot_bgr.astype(np.float32) * a3, 0, 255
        ).astype(np.uint8)

    def _draw_slipstream_leaves(self, canvas: np.ndarray, t: float, head_x: float, tail_x: float) -> None:
        if head_x > W + 80 or tail_x < -120:
            return
        env = float(
            np.clip((W + 80 - head_x) / 500.0, 0.0, 1.0) * np.clip((tail_x + 120) / 500.0, 0.0, 1.0)
        )
        lead = (70, 74, 80)
        t_rel = max(0.0, t - 2.6)
        for x0, y0, vx, vy, ph, sz, col in self.leaves:
            lx = (x0 + vx * t_rel) % (W + 320) - 160
            ly = y0 + vy * math.sin(t_rel * 1.4 + ph) + 18.0 * math.cos(t_rel * 4.2 + ph)
            if 8 < lx < W - 8 and 8 < ly < H - 8:
                ang = int((t_rel * 210.0 + ph * 80.0) % 180)
                pt = (int(round(lx)), int(round(ly)))
                rx0, rx1, ry0, ry1 = (
                    max(0, pt[0] - sz - 3),
                    min(W, pt[0] + sz + 3),
                    max(0, pt[1] - sz - 3),
                    min(H, pt[1] + sz + 3),
                )
                sub = canvas[ry0:ry1, rx0:rx1].copy()
                cv2.ellipse(
                    sub,
                    (pt[0] - rx0, pt[1] - ry0),
                    (sz, max(2, sz // 2)),
                    ang,
                    0,
                    360,
                    col,
                    -1,
                    cv2.LINE_AA,
                )
                cv2.ellipse(
                    sub,
                    (pt[0] - rx0, pt[1] - ry0),
                    (sz, max(2, sz // 2)),
                    ang,
                    0,
                    360,
                    lead,
                    1,
                    cv2.LINE_AA,
                )
                cv2.addWeighted(
                    canvas[ry0:ry1, rx0:rx1],
                    1.0 - 0.85 * env,
                    sub,
                    0.85 * env,
                    0,
                    canvas[ry0:ry1, rx0:rx1],
                )

    def render(self, t: float, paint, girl_alpha: float = 1.0) -> np.ndarray:
        tc = float(np.clip(t, 0.0, self.dur + 1.0))
        head_x = self._get_train_head_x(tc)
        tail_x = head_x + self.consist_w
        train_present = (head_x < W + 40) and (tail_x > -40)
        rumble_y = (
            int(round(1.3 * math.sin(tc * 38.0) + 0.7 * math.cos(tc * 61.0))) if train_present else 0
        )

        # Z1: Clean railway plate (with narrow behind-arm strip patched so lifting barrier reveals clean road!)
        base = self.plate_no_arm if tc > self.cfg["t_bar_start"] else self.plate
        canvas = np.roll(base, rumble_y, axis=0) if rumble_y else base.copy()

        # Z2: Hand-drawn 2K EMU train dead-flush on rails BEHIND barrier & shopfront
        if train_present:
            bounce = int(round(1.2 * math.sin(tc * 29.0)))
            train_y0 = self.cfg["train_y_bottom"] - self.train_bgr.shape[0] + bounce + rumble_y
            composite_rgba(canvas, self.train_bgr, self.train_a, int(round(head_x)), train_y0)

        # Z3A: Pivoting hand-drawn barrier arm (stays in front of train at 0 deg, smoothly lifts 0 -> 75 deg on green!)
        if train_present or tc > self.cfg["t_bar_start"]:
            self._composite_barrier_arm(canvas, tc, rumble_y)
            # Z3B: Static foreground occluders (pedestal bolt cap, signal post, guardrail, left shopfront) OVER hub!
            sm = np.roll(self.static_mask, rumble_y, axis=0) if rumble_y else self.static_mask
            src = np.roll(self.plate, rumble_y, axis=0) if rumble_y else self.plate
            a3 = sm[:, :, None]
            canvas = np.clip(
                canvas.astype(np.float32) * (1.0 - a3) + src.astype(np.float32) * a3, 0, 255
            ).astype(np.uint8)

        self._draw_signals(canvas, tc)

        # Keep the runner in front of the barrier.
        if girl_alpha > 0.02:
            paint(canvas, self.cfg["ground_y"] + rumble_y)

        self._draw_slipstream_leaves(canvas, tc, head_x, tail_x)
        return canvas
