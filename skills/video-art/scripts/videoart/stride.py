"""An actor's clock is independent from gestures, fades and camera progress."""

import numpy as np


def beat(t, rate, offset=0, variation=0.025):
    if rate <= 0 or not 0 <= variation < 1:
        raise ValueError("Invalid cadence")
    return offset + rate * (
        t + variation * (0.31 * np.sin(1.7 * t + offset) + 0.14 * np.sin(3.1 * t))
    )


def check_stride(samples, fps, window=0.5, threshold=0.25):
    """Return (window start seconds, steps/sec) for unexpected changes during a walking interval."""
    a = np.asarray(samples, float)
    if fps <= 0 or window <= 0 or a.ndim != 1 or not np.isfinite(a).all():
        raise ValueError("Invalid unwrapped step samples")
    k = max(1, round(window * fps))
    if len(a) <= k:
        raise ValueError("Need a longer interval")
    v = (a[k:] - a[:-k]) * fps / k
    base = np.median(v)
    if base <= 0 or np.any(np.diff(a) < 0):
        raise ValueError("Stopped or reversed step phase")
    idx = np.flatnonzero(abs(v / base - 1) > threshold)
    return np.column_stack((idx / fps, v[idx]))


def sleeve_map(a, b, shoulder, elbow, width_scale=1.0):
    """Source endpoints to posed endpoints. Apply per segment with overlapping cuffs."""
    a, b, p, q = (np.asarray(x, float) for x in (a, b, shoulder, elbow))

    def basis(d):
        length = np.linalg.norm(d)
        if length < 1e-6:
            raise ValueError("Collapsed sleeve")
        return np.column_stack((d, np.array([-d[1], d[0]]) / length))

    M = basis(q - p) @ np.diag([1.0, width_scale]) @ np.linalg.inv(basis(b - a))
    return np.column_stack((M, p - M @ a))
