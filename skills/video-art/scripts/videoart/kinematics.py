"""One time query for a whole pose. Project XYZ only after interpolation."""

import numpy as np


def at(times, data, t):
    times = np.asarray(times, float)
    data = np.asarray(data)
    if (
        len(times) < 2
        or times.shape != (len(data),)
        or not np.isfinite(times).all()
        or not (np.diff(times) > 0).all()
        or not times[0] <= t <= times[-1]
    ):
        raise ValueError("Invalid clock or missing motion coverage")
    i = min(len(times) - 2, np.searchsorted(times, t, side="right") - 1)
    f = (t - times[i]) / (times[i + 1] - times[i])
    return data[i] * (1 - f) + data[i + 1] * f


def project(pose, *, yaw=0.0, distance=4.0, scale=1.0, origin=(0.0, 0.0)):
    """Camera uses +Z toward the lens, positive screen Y down. Yaw in radians."""
    p = np.asarray(pose, float)
    if p.shape[-2:] != (64, 3) or not np.isfinite(p).all() or not distance > 0:
        raise ValueError("Expected 64 finite XYZ joints and positive depth")
    x, y, z = np.moveaxis(p, -1, 0)
    c, s = np.cos(yaw), np.sin(yaw)
    depth = distance + x * s - z * c
    if np.any(depth <= 0):
        raise ValueError("Joint behind the camera")
    return (
        np.stack((x * c + z * s, -y), -1) * (scale * distance / depth[..., None])
        + origin
    )


def periodic(samples, harmonics=4, *, parents=None):
    """One trimmed cycle. Shared periodic basis preserves relative joint phases."""
    data = np.asarray(samples, float)
    if len(data) < 2 * harmonics + 1 or not np.isfinite(data).all() or harmonics < 1:
        raise ValueError("Need one sufficiently sampled complete cycle")
    if parents is not None:
        parents = np.asarray(parents)
        if (
            data.ndim != 3
            or data.shape[2] != 3
            or parents.shape != (data.shape[1],)
            or parents.dtype.kind != "i"
            or parents[0] != -1
            or any(not 0 <= parents[j] < j for j in range(1, len(parents)))
        ):
            raise ValueError("Use a topologically ordered skeleton")
        length = np.median(
            np.linalg.norm(data[:, 1:] - data[:, parents[1:]], axis=-1), axis=0
        )
    coefs = np.fft.rfft(data, axis=0)[: harmonics + 1] / len(data)
    coefs[1:] *= 2

    def sample(phase):
        if not np.isfinite(phase):
            raise ValueError("Invalid phase")
        weights = np.exp(2j * np.pi * (phase % 1) * np.arange(len(coefs)))
        pose = np.einsum("k,k...->...", weights, coefs).real
        if parents is not None:
            offsets = pose[1:] - pose[parents[1:]]
            size = np.linalg.norm(offsets, axis=1)
            if np.any((size < 1e-8) & (length > 1e-7)):
                raise ValueError("Collapsed bone after cyclic smoothing")
            offsets *= (length / np.maximum(1e-8, size))[:, None]
            for j in range(1, len(parents)):
                pose[j] = pose[parents[j]] + offsets[j - 1]
        return pose

    return sample


def check_coverage(data, actor, fps):
    """The last rendered sample, not the exclusive shot endpoint, must exist."""
    ts = np.asarray(data["time"], float)
    xyz = data["xyz"]
    rate = actor.get("rate", 1.0)
    if not fps > 0 or not rate > 0 or not np.isfinite(rate):
        raise ValueError("Invalid time scale")
    last = (np.ceil(actor["end"] * fps - 1e-8) - 1) / fps
    if (
        ts.shape != (len(xyz),)
        or not np.isfinite(ts).all()
        or not (np.diff(ts) > 0).all()
    ):
        raise ValueError("Invalid GNM clock")
    if (last - actor["start"]) * rate > ts[-1] - ts[0] + 1e-9:
        raise ValueError("Motion does not cover the shot: " + actor["id"])
    if actor.get("walking"):
        if "legs" in data and not data["legs"].item():
            raise ValueError("A walking track needs measured legs")
        xyz = xyz[ts - ts[0] <= (actor["end"] - actor["start"]) * rate + 1e-9]
        for hip in (56, 60):
            local = xyz[:, hip + 1 : hip + 3] - xyz[:, hip : hip + 1]
            if np.ptp(local, axis=0).max() < 1e-5:
                raise ValueError("Frozen leg in " + actor["id"])


def planted_path(xyz, support, start=(0.0, 0.0, 0.0)):
    """Infer horizontal root travel from stance. Pass an N x 2 contact confidence
    table (right, left) measured from the source. Never invent a mirrored leg.
    """
    q = np.asarray(xyz, float)
    w = np.asarray(support, float)
    if (
        q.ndim != 3
        or q.shape[1:] != (64, 3)
        or w.shape != (len(q), 2)
        or not np.isfinite(q).all()
        or not np.isfinite(w).all()
        or np.any(w < 0)
        or np.any(w > 1)
    ):
        raise ValueError("Expected GNM poses and two contact weights per sample")
    planted = np.minimum(w[:-1], w[1:])
    total = planted.sum(1)
    if (total <= 0).any():
        raise ValueError(
            "Missing stance across transition. Supply a measured root path"
        )
    feet = q[:, [58, 62]] - q[:, 0:1]
    delta = (
        -np.sum(np.diff(feet, axis=0) * planted[:, :, None], axis=1) / total[:, None]
    )
    delta[:, 1] = 0
    return np.vstack([start, np.asarray(start) + delta.cumsum(0)])
