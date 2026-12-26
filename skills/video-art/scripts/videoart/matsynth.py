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


def surface_light(rgb, maps, mask, *, light, strength=0.6):
    """Apply Matsynth tangent slopes, relief and roughness to an aligned RGB patch."""
    from .effects import gain

    if (
        rgb.dtype != np.uint8
        or rgb.ndim != 3
        or rgb.shape[2] != 3
        or maps.shape != rgb.shape[:2] + (4,)
        or mask.shape != rgb.shape[:2]
        or not np.all((0 <= mask) & (mask <= 1))
        or not np.isfinite(maps).all()
        or not 0 <= strength <= 1
    ):
        raise ValueError(
            "Expected RGB, aligned material maps, mask and strength in [0,1]"
        )
    direction = np.asarray(light, "f")
    if direction.shape != (3,) or not np.isfinite(direction).all() or direction[2] <= 0:
        raise ValueError("Light needs a positive tangent-space Z")
    lx, ly, lz = direction / np.linalg.norm(direction)
    x, y, micro, rough = maps.transpose(2, 0, 1)
    norm = np.sqrt(1 + x * x + y * y)
    diffuse = (lx * x + ly * y + lz) / norm - lz
    cosine = np.clip(
        (lx * x + ly * y + lz + 1) / (norm * np.sqrt(2 + 2 * lz)), 0.0, 1.0
    )
    gloss = 1.0 - np.clip(rough, 0, 1)
    specular = gloss * cosine ** (4 + 76 * gloss)
    delta = (
        rgb * (0.128 * diffuse + 0.033 * micro)[..., None] + (13 * specular)[..., None]
    )
    return np.uint8(
        np.clip(
            rgb + delta * (strength * gain("matsynth") * mask)[..., None] + 0.5, 0, 255
        )
    )
