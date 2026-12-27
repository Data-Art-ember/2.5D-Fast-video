"""Isolate and layer the train using an outside flood fill."""

from pathlib import Path
import cv2
import numpy as np


def _decontaminate_edges(bgr: np.ndarray, alpha: np.ndarray, bg_bgr: np.ndarray) -> np.ndarray:
    out = bgr.astype(np.float32)
    edge = (alpha > 0.05) & (alpha < 0.92)
    if np.any(edge):
        a = np.maximum(alpha[edge, None], 0.25)
        out[edge] = np.clip((out[edge] - bg_bgr[None, :] * (1.0 - a)) / a, 0.0, 255.0)
    return out.astype(np.uint8)


def _harmonize_paper_tone(bgr: np.ndarray, warm_b: float = 0.968, warm_r: float = 1.016) -> np.ndarray:
    f = bgr.astype(np.float32)
    f[:, :, 0] *= warm_b
    f[:, :, 2] *= warm_r
    return np.clip(f, 0.0, 255.0).astype(np.uint8)


def _flood_exterior_bg(bg_cand: np.ndarray) -> np.ndarray:
    ch, cw = bg_cand.shape
    work = bg_cand.copy()
    mask = np.zeros((ch + 2, cw + 2), np.uint8)
    for bx in range(0, cw, 2):
        if work[1, bx] == 255 and mask[2, bx + 1] == 0:
            cv2.floodFill(work, mask, (bx, 1), 128)
        if work[ch - 2, bx] == 255 and mask[ch - 1, bx + 1] == 0:
            cv2.floodFill(work, mask, (bx, ch - 2), 128)
    for by in range(0, ch, 2):
        if work[by, 1] == 255 and mask[by + 1, 2] == 0:
            cv2.floodFill(work, mask, (1, by), 128)
        if work[by, cw - 2] == 255 and mask[by + 1, cw - 1] == 0:
            cv2.floodFill(work, mask, (cw - 2, by), 128)
    return (work != 128).astype(np.uint8) * 255


def extract_prop_on_white(
    path: Path,
    target_h: int,
    bg_thresh: float = 22.0,
    max_y: int | None = None,
    flip_h: bool = False,
) -> tuple[np.ndarray, np.ndarray]:
    """Extract a hand-drawn 2K prop (e.g. prop_train_genga.jpg) cleanly from a pure white background."""
    img = cv2.imread(str(path), cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(f"Missing prop image: {path}")
    if max_y is not None:
        img = img[:max_y, :].copy()
    if flip_h:
        img = cv2.flip(img, 1)
    h, w = img.shape[:2]
    border = np.concatenate(
        [
            img[4:20, 4:20].reshape(-1, 3),
            img[4:20, w - 20 : w - 4].reshape(-1, 3),
            img[h - 20 : h - 4, 4:20].reshape(-1, 3),
        ],
        axis=0,
    )
    bg_bgr = border.mean(axis=0).astype(np.float32)

    diff = np.linalg.norm(img.astype(np.float32) - bg_bgr[None, None, :], axis=2)
    bg_cand = (diff < bg_thresh).astype(np.uint8) * 255
    fg = _flood_exterior_bg(bg_cand)

    num_l, labels, stats, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    clean_fg = np.zeros_like(fg)
    for li in range(1, num_l):
        if stats[li, cv2.CC_STAT_AREA] >= 600:
            clean_fg[labels == li] = 255

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    clean_fg = cv2.erode(clean_fg, kernel, iterations=1)
    alpha = cv2.GaussianBlur(clean_fg, (3, 3), 0.7).astype(np.float32) / 255.0

    ys, xs = np.where(alpha > 0.15)
    y0, y1 = max(0, int(ys.min()) - 2), min(h, int(ys.max()) + 3)
    x0, x1 = max(0, int(xs.min()) - 2), min(w, int(xs.max()) + 3)

    crop_bgr = _decontaminate_edges(img[y0:y1, x0:x1], alpha[y0:y1, x0:x1], bg_bgr)
    crop_a = alpha[y0:y1, x0:x1]

    scale = target_h / float(crop_bgr.shape[0])
    nw = max(1, int(round(crop_bgr.shape[1] * scale)))
    rs_bgr = _harmonize_paper_tone(
        cv2.resize(crop_bgr, (nw, target_h), interpolation=cv2.INTER_AREA), 0.952, 1.022
    )
    rs_a = cv2.resize(crop_a, (nw, target_h), interpolation=cv2.INTER_AREA)
    return rs_bgr, rs_a


def build_train_consist(
    train_bgr: np.ndarray, train_a: np.ndarray, repeats: int = 3
) -> tuple[np.ndarray, np.ndarray]:
    """Assemble realistic EMU commuter consist: [Lead Cab] - [Middle Coach] x N - [Rear Cab].
    Input `train_bgr` (after optional flip_h=True for R->L) has Lead Cab on left half & Coach on right half.
    """
    th, tw = train_bgr.shape[:2]
    # Split cleanly at the inter-car gangway midpoint (approx 50.2% of the 2-car sprite)
    mid = int(round(tw * 0.502))
    lead_bgr, lead_a = train_bgr[:, :mid], train_a[:, :mid]
    coach_bgr, coach_a = train_bgr[:, mid:], train_a[:, mid:]
    rear_bgr, rear_a = cv2.flip(lead_bgr, 1), cv2.flip(lead_a, 1)

    n_coaches = max(1, repeats * 2 - 2)
    cars_b = [lead_bgr] + [coach_bgr] * n_coaches + [rear_bgr]
    cars_a = [lead_a] + [coach_a] * n_coaches + [rear_a]
    gap = 6
    total_w = sum(c.shape[1] for c in cars_b) + gap * (len(cars_b) - 1)
    out_bgr = np.zeros((th, total_w, 3), dtype=np.uint8)
    out_a = np.zeros((th, total_w), dtype=np.float32)

    cur_x = 0
    for i, (cb, ca) in enumerate(zip(cars_b, cars_a)):
        cw = cb.shape[1]
        out_bgr[:, cur_x : cur_x + cw] = cb
        out_a[:, cur_x : cur_x + cw] = ca
        if i < len(cars_b) - 1:
            gx0, gx1 = cur_x + cw - 3, cur_x + cw + gap + 3
            cy0, cy1 = int(th * 0.36), int(th * 0.84)
            out_bgr[cy0:cy1, gx0:gx1] = (74, 72, 68)
            out_a[cy0:cy1, gx0:gx1] = 0.94
            for vx in range(gx0 + 2, gx1 - 1, 3):
                out_bgr[cy0:cy1, vx] = (54, 52, 48)
        cur_x += cw + gap
    return out_bgr, out_a


def composite_rgba(canvas: np.ndarray, fg_bgr: np.ndarray, fg_a: np.ndarray, x0: int, y0: int) -> None:
    """Fast ROI-clamped alpha composite of fg onto canvas in-place."""
    H, W = canvas.shape[:2]
    fh, fw = fg_bgr.shape[:2]
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    bw = min(fw - sx0, W - dx0)
    bh = min(fh - sy0, H - dy0)
    if bw <= 0 or bh <= 0:
        return
    roi = canvas[dy0 : dy0 + bh, dx0 : dx0 + bw].astype(np.float32)
    a3 = fg_a[sy0 : sy0 + bh, sx0 : sx0 + bw, None]
    pb = fg_bgr[sy0 : sy0 + bh, sx0 : sx0 + bw].astype(np.float32)
    canvas[dy0 : dy0 + bh, dx0 : dx0 + bw] = np.clip(roi * (1.0 - a3) + pb * a3, 0, 255).astype(np.uint8)
