"""Surface preparation: unified paper tooth, clean 2K plates, barrier mask, Matsynth+Synth6K strips."""

from pathlib import Path

import cv2
import numpy as np


W, H = 1920, 1080


def prepare_paper_overlay(w: int = W, h: int = H, seed: int = 108) -> np.ndarray:
    """Precompute unified warm sketchbook paper tooth multiplier."""
    rng = np.random.default_rng(seed)
    fine = rng.normal(0.0, 0.011, (h, w)).astype(np.float32)
    coarse = cv2.resize(
        rng.normal(0.0, 0.013, (max(2, h // 6), max(2, w // 6))).astype(np.float32),
        (w, h),
        interpolation=cv2.INTER_LINEAR,
    )
    fibers = cv2.GaussianBlur(rng.normal(0.0, 0.007, (h, max(2, w // 8))).astype(np.float32), (1, 3), 0.5)
    fibers = cv2.resize(fibers, (w, h), interpolation=cv2.INTER_LINEAR)
    return np.clip(1.0 + fine + coarse + fibers, 0.945, 1.055)[:, :, None]


def apply_paper_harmony(canvas: np.ndarray, paper_mul: np.ndarray) -> np.ndarray:
    """Apply subtle unified paper multiply tooth so sprites, props, and BG share one sheet."""
    return np.clip(canvas.astype(np.float32) * paper_mul, 0.0, 255.0).astype(np.uint8)


def prepare_clean_plate(
    path: Path,
    out_w: int,
    out_h: int,
    crop_frac: tuple[float, float, float, float] | None = None,
) -> np.ndarray:
    """Load a clean 0-person 2K background plate strictly inside inner artwork (zero cyan lines)."""
    raw = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if raw is None:
        raise FileNotFoundError(f"Missing clean background plate: {path}")
    bh, bw = raw.shape[:2]
    if crop_frac is not None:
        fy0, fy1, fx0, fx1 = crop_frac
        raw = raw[int(bh * fy0) : int(bh * fy1), int(bw * fx0) : int(bw * fx1)]
    return cv2.resize(raw, (out_w, out_h), interpolation=cv2.INTER_LANCZOS4)


def extract_railway_barrier_mask(plate: np.ndarray, solid_polys: list[list[list[int]]]) -> np.ndarray:
    """Build razor-sharp antialiased foreground mask from exact geometric occluder polygons (zero halos)."""
    ph, pw = plate.shape[:2]
    mask = np.zeros((ph, pw), dtype=np.uint8)
    for poly in solid_polys:
        cv2.fillPoly(mask, [np.asarray(poly, dtype=np.int32)], 255)
    return cv2.GaussianBlur(mask, (3, 3), 0.55).astype(np.float32) / 255.0


def sample_clamped_subpixel(strip: np.ndarray, offset_x: float, width: int) -> np.ndarray:
    """Sub-pixel 1-way pan without wrap or mirror tiling."""
    max_ox = max(0.0, float(strip.shape[1] - width - 2))
    ox = float(np.clip(offset_x, 0.0, max_ox))
    i0 = int(np.floor(ox))
    frac = ox - i0
    if frac < 1e-4:
        return strip[:, i0 : i0 + width].copy()
    a = strip[:, i0 : i0 + width].astype(np.float32)
    b = strip[:, i0 + 1 : i0 + 1 + width].astype(np.float32)
    return (a * (1.0 - frac) + b * frac).astype(np.uint8)
