"""Scene 1 — Old-Quarter Alley Walk (0.0s..8.0s): cyan-free 0-person plate + foliage breeze + locked walk."""

from pathlib import Path
import math
import cv2
import numpy as np


from .surfaces import H, W, prepare_clean_plate, sample_clamped_subpixel

# Exact cyan-free inner-artwork calibration against bg_scene01_alley_empty.jpg
ALLEY_CFG = {
    "crop_frac": (0.095, 0.905, 0.080, 0.920),  # Strictly inside all cyan Genga lines!
    "plate_w": 2160,
    "pan_total": 200.0,  # Smooth 1-way horizontal pan over 8.0s (25.0 px/s)
    "ground_y": 1005,  # Sidewalk pavement contact line (bike wheels sit at y=955)
    "foliage_y_max": 235,  # Upper tree canopy band (above wires & roof tiles)
}


def _build_foliage_mask(plate: np.ndarray, y_max: int) -> np.ndarray:
    band = plate[:y_max, :]
    hsv = cv2.cvtColor(band, cv2.COLOR_BGR2HSV)
    leaf = (
        (hsv[:, :, 0] >= 22) & (hsv[:, :, 0] <= 92) & (hsv[:, :, 1] >= 28) & (hsv[:, :, 2] < 235)
    ).astype(np.float32)
    yy = np.linspace(1.0, 0.0, y_max, dtype=np.float32)[:, None]
    mask = cv2.GaussianBlur(leaf * np.clip(yy * 2.2, 0.0, 1.0), (19, 19), 6.0)
    return np.clip(mask, 0.0, 1.0)


class AlleyScene:
    """Scene 1 renderer (8.0s): sunlit Vietnamese old-quarter alley walk with tight foot-locking."""

    def __init__(self, bg_path: Path, cfg: dict | None = None) -> None:
        self.cfg = {**ALLEY_CFG, **(cfg or {})}
        self.dur = 8.0
        self.plate = prepare_clean_plate(bg_path, self.cfg["plate_w"], H, self.cfg["crop_frac"])
        self.foliage_mask = _build_foliage_mask(self.plate, self.cfg["foliage_y_max"])

        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        sun_glow = np.clip(1.0 - (xx / W * 0.58 + yy / H * 0.82), 0.0, 1.0) ** 2.3
        self.sun_tint = np.zeros((H, W, 3), dtype=np.float32)
        self.sun_tint[:, :, 2] = 14.0 * sun_glow
        self.sun_tint[:, :, 1] = 8.5 * sun_glow

        rng = np.random.default_rng(101)
        self.leaves = [
            (
                float(rng.uniform(80, W + 220)),
                float(rng.uniform(-120, H * 0.6)),
                float(rng.uniform(-58, -28)),
                float(rng.uniform(34, 62)),
                float(rng.uniform(0, 6.28)),
                int(rng.integers(5, 9)),
                (82, 138, 174) if rng.random() < 0.6 else (76, 126, 98),
            )
            for _ in range(18)
        ]

    def _apply_foliage_breeze(self, view: np.ndarray, pan_x: float, t: float) -> None:
        ym = self.cfg["foliage_y_max"]
        band = view[:ym, :]
        ox = int(np.clip(round(pan_x), 0, self.plate.shape[1] - W))
        fmask = self.foliage_mask[:, ox : ox + W]
        if float(fmask.max()) < 0.05:
            return
        dx = 3.8 * math.sin(t * 1.85) + 1.6 * math.sin(t * 3.4 + 0.7)
        dy = 1.4 * math.cos(t * 1.4)
        M = np.float32([[1.0, 0.0, dx], [0.0, 1.0, dy]])
        swayed = cv2.warpAffine(band, M, (W, ym), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        a3 = fmask[:, :, None]
        view[:ym, :] = np.clip(
            band.astype(np.float32) * (1.0 - a3) + swayed.astype(np.float32) * a3, 0, 255
        ).astype(np.uint8)

    def _draw_falling_leaves(self, canvas: np.ndarray, t: float) -> None:
        lead = (74, 78, 84)
        for x0, y0, vx, vy, ph, sz, col in self.leaves:
            lx = (x0 + vx * t + 26.0 * math.sin(t * 1.5 + ph)) % (W + 160) - 80
            ly = (y0 + vy * t + 12.0 * math.cos(t * 2.1 + ph)) % (H + 100) - 50
            if 6 < lx < W - 6 and 6 < ly < H - 6:
                ang = int((t * 55.0 + ph * 60.0) % 180)
                pt = (int(round(lx)), int(round(ly)))
                cv2.ellipse(canvas, pt, (sz, max(2, sz // 2)), ang, 0, 360, col, -1, cv2.LINE_AA)
                cv2.ellipse(canvas, pt, (sz, max(2, sz // 2)), ang, 0, 360, lead, 1, cv2.LINE_AA)

    def render(self, t: float, paint, girl_alpha: float = 1.0) -> np.ndarray:
        """Render one 1920x1080 BGR frame at local time t in [0..8.0]."""
        tc = float(np.clip(t, 0.0, self.dur + 1.0))
        cam_vx = self.cfg["pan_total"] / self.dur
        pan_x = cam_vx * tc

        canvas = sample_clamped_subpixel(self.plate, pan_x, W)
        self._apply_foliage_breeze(canvas, pan_x, tc)

        if girl_alpha > 0.02:
            paint(canvas, self.cfg["ground_y"])

        self._draw_falling_leaves(canvas, tc)
        return np.clip(canvas.astype(np.float32) + self.sun_tint, 0, 255).astype(np.uint8)
