"""Independent measurements on decoded frames, in pixels at 1080p per second."""

import math
from collections import deque
from contextlib import contextmanager

import cv2 as cv
import numpy as np
from movement_plan import validate_item
from story import need


@contextmanager
def video(path):
    cap = cv.VideoCapture(str(path))
    try:
        need(
            cap.isOpened() and cap.get(cv.CAP_PROP_FPS) > 0, "Cannot decode local movie"
        )
        yield cap
    finally:
        cap.release()


def region(gray, box):
    h, w = gray.shape[:2]
    x, y, r, b = np.rint(np.array(box) * [w, h, w, h]).astype(int)
    return gray[y:b, x:r].copy()


def box_at(c, t):
    if "track" in c:
        times, boxes = zip(*c["track"])
        return np.array([np.interp(t, times, v) for v in zip(*boxes)])
    start, end = c["window"]
    u = np.clip((t - start) / (end - start), 0, 1)
    a = np.array(c["box"])
    return a + (np.array(c.get("end_box", a)) - a) * u


def stabilized(gray, c, t):
    # Sample fractional coordinates, avoiding rounded-box jumps on slow pans.
    h, w = gray.shape[:2]
    x, y, r, b = box_at(c, t) * [w, h, w, h]
    a, d, e, f = c["box"]
    ew, eh = max(1, round(w * (e - a))), max(1, round(h * (f - d)))
    u = (np.arange(ew, dtype=np.float32) + 0.5) * (r - x) / ew + x - 0.5
    v = (np.arange(eh, dtype=np.float32) + 0.5) * (b - y) / eh + y - 0.5
    return cv.remap(gray, *np.meshgrid(u.astype("f"), v.astype("f")), cv.INTER_CUBIC)


def field(a, b):
    if min(a.shape) < 14 or a.std() < 2 or b.std() < 2:
        return None
    # A quarter-second displacement can exceed the local search radius on
    # textured diagonals. Only seed a coherent translation confirmed by pixels.
    seed, flags = None, 0
    (dx, dy), response = cv.phaseCorrelate(a.astype("f"), b.astype("f"))
    h, w = a.shape
    if (
        response > 0.4
        and math.hypot(dx, dy) > 3
        and abs(dx) < w / 3
        and abs(dy) < h / 3
    ):
        x, y = round(dx), round(dy)
        src = a[max(-y, 0) : h - max(y, 0), max(-x, 0) : w - max(x, 0)]
        dst = b[max(y, 0) : h - max(-y, 0), max(x, 0) : w - max(-x, 0)]
        if (
            src.std() > 2
            and dst.std() > 2
            and cv.matchTemplate(dst, src, cv.TM_CCOEFF_NORMED)[0, 0] > 0.8
        ):
            seed = np.full((h, w, 2), (dx, dy), dtype="f")
            flags = cv.OPTFLOW_USE_INITIAL_FLOW
    return cv.calcOpticalFlowFarneback(a, b, seed, 0.5, 3, 19, 3, 7, 1.3, flags)[
        5:-5, 5:-5
    ]


def tracks(a, b):
    if min(a.shape) < 10:
        return None
    p = cv.goodFeaturesToTrack(a, 180, 0.015, 3, blockSize=5)
    if p is None or len(p) < 6:
        return None

    def track(x, y, z):
        return cv.calcOpticalFlowPyrLK(
            x,
            y,
            z,
            None,
            winSize=(15, 15),
            maxLevel=2,
            criteria=(cv.TERM_CRITERIA_EPS | cv.TERM_CRITERIA_COUNT, 20, 0.01),
        )[:2]

    q, ok = track(a, b, p)
    back, valid = track(b, a, q)
    keep = (
        (ok.ravel() > 0)
        & (valid.ravel() > 0)
        & (np.linalg.norm((back - p)[:, 0], axis=1) < 1.0)
    )
    if keep.sum() < max(6, 0.45 * len(p)):
        return None
    return p[keep, 0], q[keep, 0]


def motion(a, b, anchor, test, factor):
    if test == "appearance":
        # Compare the central part of a moving silhouette after fitting translation.
        # A rigid cut-out stays similar. This does not observe hidden joints.
        h, w = a.shape
        if min(h, w) < 16:
            return None
        patch = a[h // 4 : h - h // 4, w // 4 : w - w // 4]
        if patch.std() < 4 or b.std() < 4:
            return None
        score = cv.matchTemplate(b, patch, cv.TM_CCOEFF_NORMED)
        return max(0.0, 1.0 - float(score.max())), None
    if test == "drift":
        flow = field(a, b)
        if flow is None:
            return None
        if anchor:
            fixed = tracks(*anchor)
            if fixed is None:
                return None
            flow -= np.median(fixed[1] - fixed[0], axis=0)
        # Keep signed motion and separately catch fast local streaks.
        speed = np.percentile(np.linalg.norm(flow, axis=2), 90)
        return float(speed * factor), (flow.mean(axis=(0, 1)) * factor).tolist()
    match = tracks(a, b)
    if match is None:
        return None
    p, q = match
    shift = np.median(q - p, axis=0)
    # Translation, zoom, rotation and shear are not local bending.
    matrix, mask = cv.estimateAffine2D(p, q, ransacReprojThreshold=1.5)
    if matrix is None or mask.sum() < 0.5 * len(p):
        return None
    residual = q - cv.transform(p[:, None], matrix)[:, 0]
    score = np.percentile(np.linalg.norm(residual, axis=1), 90)
    return float(score * factor), [float(x * factor) for x in shift]


def summarize(c, samples, count):
    result = {
        "test": c["test"],
        "pairs": len(samples),
        "expected": count,
        "status": "review",
        "id": c["id"],
        "role": c["role"],
        "shot": c["shot"],
    }
    if len(samples) < max(4, 0.7 * count):
        result["reason"] = "insufficient tracking or missing frames"
        return result
    values = np.array([s[1] for s in samples])
    lo, hi = c["limits"]
    # Brief contour loss and local distortions must not be averaged away.
    index = 90 if c["test"] in ("reference", "coverage", "rigid") else 50
    if c["test"] == "coverage":
        index = 5 if np.percentile(values, 5) < lo else 95
    score = float(np.percentile(values, index))
    reasons = []
    if c["test"] == "drift":
        vectors = np.array([s[2] for s in samples])
        vec = np.median(vectors, axis=0)
        target = np.asarray(c["direction"], float)
        target /= np.linalg.norm(target)
        along = vectors @ target
        speed = np.linalg.norm(vectors, axis=1)
        agree = float(np.mean(along >= speed * math.cos(math.radians(c["degrees"]))))
        result.update(vector=vec.tolist(), aligned=round(agree, 4))
        if agree < 0.7 or vec @ target <= 0:
            reasons.append("wrong or unstable direction")
        if np.percentile(values, 90) > hi:
            reasons.append("speed peak")
    if score < lo:
        reasons.append("below minimum")
    if score > hi:
        reasons.append("above maximum")
    worst = int(np.argmax(values) if score >= lo else np.argmin(values))
    if c["test"] == "drift" and result["aligned"] < 0.7:
        worst = int(np.argmin(along))
    result.update(
        status="fail" if reasons else "pass",
        value=round(score, 5),
        reason=", ".join(reasons),
        frame=samples[worst][0],
        percentile=index,
    )
    return result


def measure(cap, c, ref=None):
    validate_item(c)
    fps = cap.get(cv.CAP_PROP_FPS)
    start, stop = c["window"]
    first, last = math.ceil(start * fps - 1e-6), math.ceil(stop * fps - 1e-6)
    lag = 0 if c["test"] in {"coverage", "reference"} else max(1, round(fps * 0.25))
    need(last - first > lag, "Motion window too short for this frame rate")
    cap.set(cv.CAP_PROP_POS_FRAMES, first)
    if c["test"] == "reference":
        need(ref is not None, "Provide a clean reference")
        ref_fps = ref.get(cv.CAP_PROP_FPS)
        ref_start = round((first / fps + c.get("offset", 0)) * ref_fps)
        need(ref_start >= 0, "Reference starts before first frame")
        ref.set(cv.CAP_PROP_POS_FRAMES, ref_start)
        ref_position = ref_start - 1
    samples = []
    history = deque(maxlen=lag or 1)
    for frame in range(first, last):
        ok, bgr = cap.read()
        if not ok:
            break
        gray = cv.cvtColor(bgr, cv.COLOR_BGR2GRAY)
        roi = box_at(c, frame / fps)
        patch = (
            stabilized(gray, c, frame / fps)
            if "track" in c or "end_box" in c
            else region(gray, roi)
        )
        if min(patch.shape) < 4:
            break
        if c["test"] == "reference":
            target = round((frame / fps + c.get("offset", 0)) * ref_fps)
            while ref_position < target:
                ok, src = ref.read()
                need(ok, "Missing reference frame")
                ref_position += 1
            need(
                abs(src.shape[1] / src.shape[0] - gray.shape[1] / gray.shape[0]) < 0.01,
                "Reference must match the encoded aspect ratio",
            )
            if src.shape != bgr.shape:
                src = cv.resize(src, gray.shape[::-1], interpolation=cv.INTER_AREA)
            other = cv.cvtColor(src, cv.COLOR_BGR2GRAY)
            refpatch = (
                stabilized(other, c, frame / fps)
                if "track" in c or "end_box" in c
                else region(other, roi)
            )
            value = np.percentile(cv.absdiff(patch, refpatch), 98)
            samples.append((frame, float(value), None))
        elif c["test"] == "coverage":
            samples.append((frame, float(np.mean(patch >= c["luma"])), None))
        else:
            anchor = region(gray, c["anchor"]) if "anchor" in c else None
            if len(history) == lag:
                old, prev = history[0]
                target = (
                    cv.resize(patch, old.shape[::-1])
                    if patch.shape != old.shape
                    else patch
                )
                pair = motion(
                    old,
                    target,
                    (prev, anchor) if prev is not None else None,
                    c["test"],
                    1080 / gray.shape[0] * fps / lag,
                )
                if pair is not None:
                    samples.append((frame, *pair))
            history.append((patch, anchor))
    output = summarize(c, samples, last - first - lag)
    if frame != last - 1 or not ok:
        output.update(status="review", reason="incomplete burst")
    output["fps"] = fps
    output["time"] = round(output.get("frame", first) / fps, 4)
    return output
