"""Mask a single drawing or a grid of poses. Preserve enclosed white regions."""

import cv2 as cv
import numpy as np


def matte(tile, tolerance=24):
    if tile.ndim != 3 or tile.shape[2] not in (3, 4) or tile.dtype != np.uint8:
        raise ValueError("Expected 8-bit BGR or BGRA cel")
    if tile.shape[2] == 4 and tile[..., 3].min() < 255:
        alpha = tile[..., 3].copy()
    else:
        # Pad the edge so the flood reaches every *outside* white island.
        pale = (tile[:, :, :3].min(axis=2) >= 255 - tolerance).astype(np.uint8)
        pad = np.pad(pale, 1, constant_values=1)
        cv.floodFill(pad, None, (0, 0), 2)
        alpha = ((pad[1:-1, 1:-1] != 2) * 255).astype(np.uint8)
    x, y, w, h = cv.boundingRect((alpha > 16).astype(np.uint8))
    if w < 2 or h < 2 or x * y == 0 or x + w == alpha.shape[1] or y + h == alpha.shape[0]:
        raise ValueError("Blank or clipped drawing. Check the grid, margins and matte.")
    return np.dstack((tile[..., :3], alpha))


def split(image, cols, rows, tolerance=24):
    if not (1 <= cols and 1 <= rows and 2 <= rows * cols <= 128 and 0 <= tolerance <= 100):
        raise ValueError("Use a grid of 2–128 poses and a tolerance of 0–100")
    h, w = image.shape[:2]
    return [
        matte(image[y * h // rows : (y + 1) * h // rows, x * w // cols : (x + 1) * w // cols], tolerance)
        for y in range(rows)
        for x in range(cols)
    ]


def align(cels, anchors=None):
    """Register at an artist's pivot. Bounding-box centre and ground are a first estimate."""
    if anchors is None:
        boxes = [cv.boundingRect(c[..., 3]) for c in cels]
        anchors = [(x + w / 2, y + h) for x, y, w, h in boxes]
    h = max(c.shape[0] for c in cels)
    w = max(c.shape[1] for c in cels)
    out = []
    for (px, py), cel in zip(anchors, cels, strict=True):
        if not (0 <= px < cel.shape[1] and 0 <= py < cel.shape[0]):
            raise ValueError("Pivot outside a drawing")
        transform = np.float32([[1, 0, w - px], [0, 1, h - py]])
        out.append(cv.warpAffine(cel, transform, (w * 2, h * 2), flags=cv.INTER_NEAREST))
    return out


def cycle(cels, order):
    """Measure transitions, including the loop seam. Do not infer anatomical order from silhouette."""
    if len(order) < 2 or len(order) != len(set(order)) or not set(order) <= set(range(len(cels))):
        raise ValueError("Supply distinct, zero-based cell indices")
    masks = [c[..., 3] > 127 for c in cels]
    edges = []
    for a, b in zip(order, order[1:] + order[:1]):
        x, y = masks[a], masks[b]
        union = int((x | y).sum())
        if not x.any() or not y.any():
            raise ValueError("Empty silhouette")
        xor = int((x ^ y).sum())
        edges.append(dict(pair=[a, b], xor=xor, iou=round(1 - xor / union, 6)))
    positive = [edge["xor"] for edge in edges if edge["xor"]]
    return dict(
        transitions=edges,
        duplicates=[e["pair"] for e in edges if not e["xor"]],
        largest=max(edges, key=lambda e: e["xor"])["pair"],
        spread=round(max(positive) / min(positive), 3) if positive else None,
    )


def recommend(cels, order, count, keep=()):
    """Pick a subsequence with even silhouette changes. Preserve time direction and locked contacts."""
    check = cycle(cels, order)
    if not 2 <= count <= len(order) or not set(keep) <= set(order):
        raise ValueError("Specify valid count and required contact frames")
    mandatory = {order[0], *keep}
    if len(mandatory) > count:
        raise ValueError("Too few poses to preserve required contacts and the start")
    if count == len(order):
        return list(order)
    # Bound memory while scoring. The final report always uses full-size masks.
    masks = [cv.resize(c[..., 3], (96, 96), interpolation=cv.INTER_AREA) > 127 for c in cels]

    def cost(a, b):
        left, right = masks[a], masks[b]
        return (left ^ right).sum() / max(1, (left | right).sum())

    target = sum(1 - e["iou"] for e in check["transitions"]) / count

    def penalty(a, b):
        distance = cost(a, b)
        return (target - distance) ** 2 + int(distance == 0)

    states = {0: (0, [order[0]])}
    for _ in range(count - 1):
        nxt = {}
        for i, (score, path) in states.items():
            for j in range(i + 1, len(order)):
                total = score + penalty(order[i], order[j])
                if j not in nxt or total < nxt[j][0]:
                    nxt[j] = (total, path + [order[j]])
                if order[j] in mandatory:
                    break
        states = nxt
    return min(
        (value + penalty(path[-1], order[0]), path)
        for value, path in states.values()
        if mandatory <= set(path)
    )[1]


def playback(sheet, report):
    """Build one reusable premultiplied BGRA tile per reviewed pose. Supply time in cycles."""
    import json
    from pathlib import Path
    from media_digest import digest

    config = json.loads(Path(report).read_text())
    cells = split(cv.imread(str(sheet), cv.IMREAD_UNCHANGED), *config["grid"], config["tolerance"])
    order = config["order"]
    frames = align(cells, config.get("anchors"))
    measured = dict(sha256=digest(sheet), **cycle(frames, order))
    if not config["review"].strip() or measured != config["report"]:
        raise ValueError("Check the approved sheet and pose order")
    for f in frames:
        f[..., :3] = (f[..., :3].astype(np.uint16) * f[..., 3:4] + 127) // 255
        f.setflags(write=False)
    return lambda phase: frames[order[int(np.floor((phase % 1) * len(order))) % len(order)]]
