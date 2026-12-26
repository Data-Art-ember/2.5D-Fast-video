"""Track a hot rim, repair the source alpha and render new backlit vapor in a bounded patch."""

import numpy as np

from .effects import gain


def rim_alpha(alpha, rim, *, depth, clearance, slope=0.0, protect=None):
    """Repair one ellipse (x,y,rx,ry) in source pixels before premultiplying RGB.
    Limit clearance to the known baked vapor. Protect fingers or other occluders.
    """
    if alpha.ndim != 2 or alpha.dtype != np.uint8 or not alpha.size:
        raise ValueError("Expected a uint8 alpha plane")
    if protect is not None and (protect.shape != alpha.shape or protect.dtype != bool):
        raise ValueError("Use a boolean holdout in source coordinates")
    x, y, rx, ry = rim
    if (
        not np.isfinite((*rim, slope, depth, clearance)).all()
        or min(rx, ry, depth) <= 0
        or clearance < 0
    ):
        raise ValueError(
            "Expected a positive rim size and depth, nonnegative clearance"
        )
    h, w = alpha.shape
    margin = 1 + ry + abs(slope) * rx
    top = max(0, int(np.floor(y - margin - clearance)))
    end = min(h, int(np.ceil(y + margin + depth)))
    left = max(0, int(np.floor(x - rx * 1.6)))
    right = min(w, int(np.ceil(x + rx * 1.6)) + 1)
    out = alpha.copy()
    if left >= right or top >= end:
        return out
    v, u = np.mgrid[top:end, left:right].astype("f")
    dx = u - x
    dy = v - y - slope * dx
    arc = ry * np.sqrt(np.maximum(0, 1 - (dx / rx) ** 2))
    cover = np.clip(
        0.5 + np.minimum(dy + arc, rx - np.abs(dx) - 0.075 * np.maximum(0, dy)) / 1.35,
        0,
        1,
    )
    roi = np.s_[top:end, left:right]
    # Preserve the outside of the gripping hand and any annotated crossing fingers.
    inside = (np.abs(dx) < 0.90 * rx) & (dy < depth)
    change = (dy <= 0.22 * ry) | inside
    if protect is not None:
        change &= ~protect[roi]
    a = out[roi]
    fill = np.uint8(cover * 255 + 0.5)
    a[change] = np.where(dy <= 0.22 * ry, fill, np.maximum(fill, a))[change]
    return out


def steam(
    rgb,
    t,
    track,
    air,
    *,
    height,
    seed=0,
    rise=1.0,
    strength=1.0,
    occluder=None,
    color=(255, 246, 224),
):
    """In-place RGB. One track per emitter: rows of absolute seconds, x, y, rim half-width.
    Positions are projected to output pixels. Use separate tracks at cuts.
    """
    if rgb.dtype != np.uint8 or rgb.ndim != 3 or rgb.shape[2] != 3:
        raise ValueError("Expected an RGB uint8 image")
    if occluder is not None and (
        occluder.shape != rgb.shape[:2] or occluder.dtype != np.uint8
    ):
        raise ValueError("Expected a matching uint8 holdout")
    path = np.asarray(track, float)
    if (
        path.ndim != 2
        or path.shape[1] != 4
        or not len(path)
        or not np.isfinite(path).all()
        or (np.diff(path[:, 0]) <= 0).any()
        or (path[:, 3] <= 0).any()
    ):
        raise ValueError("Use ordered [seconds,x,y,radius] samples")
    if (
        not np.isfinite((t, height, rise, strength, seed)).all()
        or min(height, rise) <= 0
        or not 0 <= strength <= 1
    ):
        raise ValueError("Check time, height, rise duration and strength")
    if not path[0, 0] <= t <= path[-1, 0] or not strength or not gain("steam"):
        return rgb
    clock, xs, ys, rs = path.T
    x, y, r = (np.interp(t, clock, a) for a in (xs, ys, rs))
    h, w = rgb.shape[:2]
    top = max(0, int(np.floor(y - height)))
    bottom = min(h, int(np.ceil(y)) + 1)
    if bottom <= top or x + r < 0 or x - r >= w:
        return rgb
    alt = np.maximum(y - np.arange(top, bottom, dtype="f"), 0.0)
    age = alt * (rise / height)
    old = np.maximum(t - age, clock[0])
    dx = np.interp(old, clock, xs) - x
    dy = np.interp(old, clock, ys) - y
    push = np.array([air.travel(t, x / w, start=t - s, lag=0.08) for s in age])
    center = x + 0.48 * dx + 0.21 * height * push
    pad = 2 * r + 0.56 * height
    l = max(0, int(np.floor(center.min() - pad)))
    b = min(w, int(np.ceil(center.max() + pad)) + 1)
    if b <= l:
        return rgb
    side = np.arange(l, b, dtype="f")[None, :] - center[:, None]
    phase = t - age[:, None]
    lift = np.maximum(0, alt + 0.30 * dy)[:, None]
    gust = air.strength(t, x / w, 0.08)
    density = np.zeros_like(side)
    for i in range(3):
        a = phase * (4.28 + 0.43 * i) + 1.94 * i + seed * 2.16
        bend = (
            (0.6 + 0.65 * gust)
            * lift
            * (0.093 * np.sin(a) + 0.075 * np.sin(0.57 * a + seed))
        )
        width = r * (0.216 + 0.06 * (i == 1)) + lift * (0.069 + 0.009 * np.sin(1.7 * a))
        d = (side - bend - r * (i - 1) * 0.32) / np.maximum(width, 0.6)
        pulse = 0.64 + 0.21 * np.cos(a * 1.08) + 0.15 * np.sin(1.8 * a + 0.29 * d)
        density += np.exp(-0.87 * d * d) * pulse
    v = alt[:, None] / height
    mask = (
        strength
        * np.clip(v * 22, 0, 1)
        * np.maximum(0, 1 - v) ** 1.12
        * (1 - np.exp(-0.39 * density))
    )
    if occluder is not None:
        mask *= 1 - occluder[top:bottom, l:b] / 255.0
    patch = rgb[top:bottom, l:b]
    patch[:] = np.uint8(
        np.clip(
            patch + (np.asarray(color, float) - patch) * mask[..., None] + 0.5, 0, 255
        )
    )
    return rgb
