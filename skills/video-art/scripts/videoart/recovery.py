"""Borrow visible, aligned background only where an old foreground was removed."""

import cv2 as cv
import numpy as np

from .footage import blend_plate
from .region import active_region


def recover(clean, holes, neighbours, *, tolerance=10):
    """Return RGB and coverage. Samples are (RGB, unobstructed bool mask), nearest first."""
    if (
        clean.dtype != np.uint8
        or clean.shape != (*holes.shape, 3)
        or holes.ndim != 2
        or holes.dtype != bool
        or not 0 <= tolerance <= 255
    ):
        raise ValueError("Supply RGB, a boolean hole mask and 0..255 tolerance")
    y, x = np.nonzero(holes)
    if not len(y):
        return clean, (0, 0)
    prior = clean[y, x].astype("i2")
    sums = prior.copy()
    count = np.zeros(len(y), "u1")
    for frame, clear in neighbours:
        if (
            frame.shape != clean.shape
            or frame.dtype != clean.dtype
            or clear.shape != holes.shape
            or clear.dtype != bool
        ):
            raise ValueError("Align both the frame and visibility mask")
        loc = np.flatnonzero((count < 2) & clear[y, x])
        pixels = frame[y[loc], x[loc]]
        good = np.max(np.abs(pixels - prior[loc]), axis=1) <= tolerance
        accepted = loc[good]
        sums[accepted] += pixels[good]
        count[accepted] += 1
        if count.min() == 2:
            break
    result = clean.copy()
    result[y, x] = np.rint(sums / (count[:, None] + 1)).astype("u1")
    return result, (int(np.count_nonzero(count)), len(y))


def repair(scene, reference, edit, *, alpha=None, occlusion=None, neighbours=()):
    """Scene already contains the reused actor, shadows and any new effects."""
    if (
        scene.shape != reference.shape
        or scene.dtype != np.uint8
        or edit.shape != scene.shape[:2]
    ):
        raise ValueError("Draw the scene at delivery size before applying local edits")
    box = active_region(edit, padding=0)
    coverage = (0, 0)
    if box is None:
        return reference, coverage
    layer = scene[box]
    if occlusion is not None:
        # Never paint across new hair, transparent clothing or contact edges.
        holes = edit[box] & (alpha[box] == 0) & (occlusion[box] > 0)
        layer, coverage = recover(
            layer, holes, ((im[box], free[box]) for im, free in neighbours)
        )
    out = reference.copy()
    out[box] = blend_plate(reference[box], layer, edit[box])
    return out, coverage


def clear_pixels(mask):
    return cv.dilate(mask, np.ones((11, 11), "u1")) < 2
