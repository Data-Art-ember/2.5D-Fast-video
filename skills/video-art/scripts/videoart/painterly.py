"""Fit on a neutral pose once, then grade every frame with fixed Lab statistics."""
import cv2 as cv
import numpy as np


def _alpha(alpha, rgb):
    a = np.asarray(alpha)
    if a.shape == rgb.shape[:2] + (1,):
        a = a[..., 0]
    if a.shape != rgb.shape[:2]:
        raise ValueError("Expected one alpha value per pixel")
    return a


def fit(rgb, alpha, swatch, strength=.4):
    """Return a reusable grade(frame_rgb, frame_alpha) for a whole shot."""
    a = _alpha(alpha, rgb)
    mask = a > (127 if a.max() > 1 else .5)
    if not mask.any() or not 0 <= strength <= 1:
        raise ValueError("Check mask and strength")
    src = cv.cvtColor(rgb, cv.COLOR_RGB2LAB)[mask].astype(float)
    ref = cv.cvtColor(swatch, cv.COLOR_RGB2LAB).reshape(-1, 3)
    gain = np.clip(ref.std(0) / np.maximum(src.std(0), 1), .75, 1.25)
    origin, target = src.mean(0), ref.mean(0)

    def grade(frame, opacity):
        visible = _alpha(opacity, frame) > 0
        if not strength or not visible.any():
            return frame.copy()
        lab = cv.cvtColor(frame, cv.COLOR_RGB2LAB).astype(float)
        corrected = (lab - origin) * gain + target
        mixed = np.clip(lab + strength * (corrected - lab), 0, 255)
        out = cv.cvtColor(mixed.round().astype('uint8'), cv.COLOR_LAB2RGB)
        return np.where(visible[..., None], out, frame)

    return grade


def match(rgb, alpha, swatch, strength=.4):
    """Single still only. Use fit once outside the animation loop."""
    return fit(rgb, alpha, swatch, strength)(rgb, alpha)
