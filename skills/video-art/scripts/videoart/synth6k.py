"""CPU port of the bundled Synth-6K B5 blend. © 2026 Ian Cadle, MIT, assets/materials/LICENSE.
Bake once per plate. This reduces spatial tiling, never sets speed or loops time.
"""

import cv2 as cv
import numpy as np


def _offset(i, j, seed):
    x = (
        (i.astype("int32").view("uint32") * np.uint32(374761393))
        ^ (j.astype("int32").view("uint32") * np.uint32(668265263))
        ^ np.uint32((seed * 2246822519) & 0xFFFFFFFF)
    )
    x = (x ^ (x >> 13)) * np.uint32(1274126177)
    y = (x ^ (x >> 16)) * np.uint32(2246822519)
    return (x & 65535).astype("f") / 65536.0, (y & 65535).astype("f") / 65536.0


def _band(src, x, y, seed):
    h, w = src.shape[:2]
    u, v = np.broadcast_arrays(
        ((x + 0.5) / w - 0.5 * (y + 0.5) / h) * 1.74, ((y + 0.5) / h) * 1.74
    )
    i, j = np.floor(u), np.floor(v)
    a, b = u - i, v - j
    parts = []
    for di, dj, f in (
        (0, 0, 1 - np.maximum(a, b)),
        (a > b, a <= b, np.abs(a - b)),
        (1, 1, np.minimum(a, b)),
    ):
        ox, oy = _offset(i + di, j + dj, seed)
        p = cv.remap(
            src, x + ox * w, y + oy * h, cv.INTER_LINEAR, borderMode=cv.BORDER_WRAP
        )
        height = p if src.ndim == 2 else p[..., 2]
        weight = np.maximum(1e-4, f + 0.55 * 0.42 * (height - 0.5)) ** 3
        parts.append((p, weight))
    total = sum(weight for _, weight in parts)
    weights = [weight / total for _, weight in parts]
    norm = np.sqrt(np.maximum(0.34, sum(k * k for k in weights)))
    contrast = 1 + 0.89 * (np.minimum(1 / norm, 1.55) - 1)
    if src.ndim == 2:
        return 0.5 + (sum(p * k for (p, _), k in zip(parts, weights)) - 0.5) * contrast
    mixed = sum(p * k[..., None] for (p, _), k in zip(parts, weights))
    mixed[..., :3] = 0.5 + (mixed[..., :3] - 0.5) * contrast[..., None]
    return mixed


def bake_b5(tile, size, *, seed=73):
    """Seamless uint8 grayscale detail or float Matsynth maps in, same format out.
    size is (width,height). Use the resulting field without wrapping its outer edge.
    """
    w, h = size
    if (
        not all(isinstance(n, int) and 0 < n < 32767 for n in size)
        or tile.ndim not in (2, 3)
        or min(tile.shape[:2]) < 2
        or max(tile.shape[:2]) >= 32767
        or not isinstance(seed, int)
        or not 0 <= seed < 2**32
    ):
        raise ValueError("Check source and output dimensions, and uint32 seed")
    mono = tile.ndim == 2
    if mono and tile.dtype == np.uint8:
        src = tile.astype("f") / 255
    elif (
        not mono
        and tile.shape[2] == 4
        and tile.dtype.kind == "f"
        and np.isfinite(tile).all()
    ):
        src = tile.astype("f", copy=True)
        src[..., :2] = 0.5 + 0.49 * src[..., :2]
        src[..., 2] = 0.5 + 0.15 * src[..., 2]
        np.clip(src, 0.0, 1.0, out=src)
    else:
        raise ValueError("Expected gray uint8 or H x W x 4 finite Matsynth maps")
    out = np.empty((h, w) + tile.shape[2:], dtype="f")
    x = np.arange(w, dtype="f")[None, :]
    for row in range(0, h, 64):
        y = np.arange(row, min(row + 64, h), dtype="f")[:, None]
        out[row : row + 64] = _band(src, x, y, seed)
    np.clip(out, 0.0, 1.0, out=out)
    if mono:
        return np.uint8(out * 255 + 0.5)
    out[..., :2] = np.clip((out[..., :2] - 0.5) / 0.49, -1, 1)
    out[..., 2] = np.clip((out[..., 2] - 0.5) / 0.15, -3, 3)
    return out
