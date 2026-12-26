"""Pack local Matsynth maps for shader use. No installer, downloads or texture redistribution."""

from pathlib import Path

import cv2 as cv
import numpy as np


def material(folder, name, size="1k"):
    """Float H×W×4: tangent slopes X/Y, high frequency relief and roughness."""
    maps = []
    for suffix in ("nor_gl", "diff", "disp", "rough"):
        path = Path(folder) / f"{name}_{suffix}_{size}.png"
        if not path.is_file():
            raise FileNotFoundError(path)
        im = cv.imread(str(path), cv.IMREAD_UNCHANGED)
        if im is None or im.dtype not in (np.uint8, np.uint16):
            raise ValueError("Unreadable map " + str(path))
        im = im.astype("f") / np.iinfo(im.dtype).max
        if suffix == "nor_gl":
            if im.ndim != 3 or im.shape[2] < 3:
                raise ValueError("Expected an RGB normal map")
            im = im[:, :, [2, 1]] * 2 - 1
        elif im.ndim == 3:
            im = im[:, :, :3].mean(axis=2)
        maps.append(im)
    if len({m.shape[:2] for m in maps}) != 1:
        raise ValueError("Material maps must have matching dimensions")
    n, color, height, rough = maps
    detail = 0.55 * color + 0.45 * height
    micro = detail - cv.GaussianBlur(detail, (0, 0), 4)
    micro /= max(0.015, float(micro.std()))
    return np.dstack((n, np.clip(micro, -3, 3), rough)).astype("f")


def sample(surface, u, v):
    """Periodic UVs in world units, not screen coordinates."""
    h, w = surface.shape[:2]
    return cv.remap(
        surface,
        np.asarray(u, "f") * w,
        np.asarray(v, "f") * h,
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_WRAP,
    )
