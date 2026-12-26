"""Motion-compensated cleanup of isolated performances. No account or model needed."""
import cv2 as cv
import numpy as np

from .casting import isolate


def _mask(m, shape):
    if m.shape != shape or m.dtype != np.uint8:
        raise ValueError("Expected same-size uint8 grayscale alpha")
    return m


def _rgb(image):
    if image.dtype != np.uint8 or image.ndim != 3 or image.shape[2] != 3:
        raise ValueError("Expected RGB uint8 frames")
    return image.shape[:2]


def _amount(x):
    if not 0 <= x <= 1:
        raise ValueError("Strength must be in [0,1]")


def steady_matte(image, alpha, neighbors=(), *, strength=.54):
    """Align previous and next (RGB, mask) to this frame before voting on edge coverage.

    Use the same crop coordinates across the three samples. At a cut pass no
    neighbors. Do not hide segmentation failures by averaging across a gap.
    """
    h, w = _rgb(image)
    _mask(alpha, (h, w))
    _amount(strength)
    if strength == 0 or not neighbors:
        return alpha.copy()
    if len(neighbors) != 2:
        raise ValueError("Use a pair of neighbors, or none at a boundary")
    ref = cv.cvtColor(image, cv.COLOR_RGB2GRAY)
    grid = np.indices((h, w), dtype='f')[::-1].transpose(1, 2, 0)
    aligned = []
    for other, mask in neighbors:
        if _rgb(other) != (h, w):
            raise ValueError("Frames must use one crop")
        _mask(mask, (h, w))
        gray = cv.cvtColor(other, cv.COLOR_RGB2GRAY)
        shift = cv.calcOpticalFlowFarneback(ref, gray, None, .5, 3, 11, 3, 5, 1.1, 0)
        sample = grid + shift
        warped = cv.remap(mask, sample, None, cv.INTER_LINEAR)
        x, y = sample.transpose(2, 0, 1)
        valid = (x >= 0) & (x <= w-1) & (y >= 0) & (y <= h-1)
        aligned.append(np.where(valid, warped, alpha))
    # Median of three. Preserve current texture and body motion.
    mid = np.clip(alpha, np.minimum(*aligned), np.maximum(*aligned))
    return cv.addWeighted(alpha, 1-strength, mid, strength, 0)


def clean_plate(image, alpha, *, strength=.72, occluder=None):
    """Pull edge color from the opaque interior, then pack premultiplied RGB and alpha.

    A source-space uint8 occluder of 255 hides the performer completely.
    For a moving camera project foreground objects before deriving this mask.
    """
    shape = _rgb(image)
    _mask(alpha, shape)
    _amount(strength)
    if strength:
        a = alpha.astype('f') / 255.
        core = np.clip((a - .54) * 3, 0, 1)
        weight = cv.GaussianBlur(core, (5, 5), 1.05)
        inside = cv.GaussianBlur(image * core[..., None], (5, 5), 1.05)
        inside /= np.maximum(weight[..., None], 1e-5)
        amount = strength * (1-a) * np.clip(weight * 8, 0, 1)
        image = np.uint8(np.clip(image + amount[..., None] * (inside-image) + .5, 0, 255))
    if occluder is not None:
        _mask(occluder, shape)
        alpha = cv.multiply(alpha, cv.bitwise_not(occluder), scale=1/255.)
    return isolate(image, alpha)
