"""Screen the same silhouette in two decoded RGB frames for local luma excursions."""

import cv2 as cv
import numpy as np

from .region import active_region


def contour(alpha):
    a = cv.GaussianBlur(alpha, (5, 5), 1.0).astype("f")
    rim = cv.morphologyEx(
        (a > 128).astype("u1"), cv.MORPH_GRADIENT, np.ones((3, 3), "u1")
    )
    dx, dy = cv.Sobel(a, -1, 1, 0), cv.Sobel(a, -1, 0, 1)
    norm = cv.magnitude(dx, dy)
    y, x = np.nonzero((rim != 0) & (norm > 75))
    step = np.arange(-5, 6, dtype="f")[None, :]
    # OpenCV remap has a signed 16-bit limit on the number of sample rows.
    for start in range(0, len(y), 16000):
        i, j = y[start : start + 16000], x[start : start + 16000]
        mx = j[:, None] + step * (dx[i, j] / norm[i, j])[:, None]
        my = i[:, None] + step * (dy[i, j] / norm[i, j])[:, None]
        ok = (
            (mx >= 0) & (my >= 0) & (mx <= a.shape[1] - 1) & (my <= a.shape[0] - 1)
        ).all(1)
        if ok.any():
            yield mx[ok].astype("f"), my[ok].astype("f")


def compare(before, after, alpha):
    """Return sample count and flags before/after. Flags are review cues, not defects."""
    box = active_region(alpha, padding=10)
    counts = [0, 0, 0]
    if box is None:
        return counts
    images = [cv.cvtColor(im[box], cv.COLOR_RGB2GRAY) for im in (before, after)]
    for xy in contour(alpha[box]):
        counts[0] += len(xy[0])
        for k, im in enumerate(images, 1):
            p = cv.remap(im, *xy, cv.INTER_LINEAR).astype("f")
            lo, hi = p[:, :2].mean(1), p[:, -2:].mean(1)
            mid = p[:, 3:8]
            light = mid.max(1) - np.maximum(lo, hi)
            dark = np.minimum(lo, hi) - mid.min(1)
            counts[k] += int(np.count_nonzero(np.maximum(light, dark) > 12))
    return counts
