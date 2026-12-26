"""Body fitting and compatibility profiles. MediaPipe and Google GNM are optional at render time."""

import numpy as np


def body_track(points, *, legs=True, model=None, translation=None, legacy=False):
    """Fit the entire measured hierarchy. Use legacy only for V8 replay."""
    if legacy:
        if translation is not None:
            raise ValueError("Legacy tracks do not support root translation")
        return _v8(points, legs=legs, model=model)
    from .retarget import retarget

    return retarget(points, legs=legs, model=model, translation=translation)


def _v8(points, *, legs=True, model=None):
    """One tracked subject, N x 33 x (XYZ, visibility). Return N x 64 x 3."""
    a = np.asarray(points, float)
    if a.ndim != 3 or a.shape[1:] != (33, 4) or len(a) < 8 or not np.isfinite(a).all():
        raise ValueError("Need at least eight complete pose frames")
    ids = [11, 12, 13, 14, 15, 16] + ([23, 24, 25, 26, 27, 28] if legs else [])
    if np.min(a[:, ids, 3].mean(0)) < 0.5:
        raise ValueError("Poor visibility. Trim or use a better clip for this limb")
    if model is None:
        from gnm.shape import gnm_numpy as g

        model = g.GNM.from_remote(
            version=g.GNMMajorVersion.V4, variant=g.GNMVariant.BODY
        )
    m = model
    if (
        m.num_joints != 64
        or m.joint_names[33] != "left_arm"
        or m.joint_names[56] != "right_leg"
    ):
        raise ValueError("Expect Google GNM Body V4 skeleton")
    B = m.bone_aligned_template_joint_orientations
    r = np.zeros((len(a), 64, 3), "f")
    # Measured shoulder tilt and yaw spread across thoracic spine and clavicles.
    d = a[:, 11, :3] - a[:, 12, :3]
    twist = np.arctan2(d[:, 2], abs(d[:, 0]))
    roll = np.arctan2(-d[:, 1], abs(d[:, 0]))
    for axis, signal, lim in [(1, twist, 0.18), (2, roll, 0.095)]:
        z = np.clip(signal - np.median(signal), -lim, lim)
        for j, w in [(2, 0.33), (3, 0.67), (4, -0.72)]:
            r[:, j] += w * z[:, None] * B[j, axis, :]
    for side in [0, 1]:
        for idx, j in [(11, 33 - 24 * side), (23, 60 - 4 * side)]:
            if idx == 23 and not legs:
                continue
            prev = 0
            for k in [0, 1]:
                i = idx + side + 2 * k
                d = a[:, i + 2, :3] - a[:, i, :3]
                angle = np.unwrap(np.arctan2(d[:, 2], d[:, 1]))
                angle -= np.median(angle)
                angle = np.clip(angle, -0.55, 0.55)
                r[:, j + k] = (angle - prev)[:, None] * B[j + k, 0, :]
                if idx == 11:
                    out = np.unwrap(np.arctan2(d[:, 0], d[:, 1]))
                    r[:, j + k] += (
                        np.clip(out - np.median(out), -0.22, 0.22)[:, None]
                        * B[j + k, 2, :]
                    )
                prev = angle
    ident = np.zeros((len(a), m.identity_dim), "f")
    xyz = m.get_posed_joint_transforms(ident, r, np.zeros((len(a), 3), "f"))[
        :, :, :3, 3
    ]
    if not np.isfinite(xyz).all():
        raise ValueError("Nonfinite body solve")
    return xyz


def channels(xyz):
    """Measured deltas before projection. Rows are time, columns named below."""
    p = np.asarray(xyz)
    if p.ndim != 3 or p.shape[1:] != (64, 3) or not np.isfinite(p).all():
        raise ValueError("Expected N x 64 x 3 joint positions")
    return np.column_stack(
        (
            p[:, 33, 1] - p[:, 9, 1],
            p[:, 33, 2] - p[:, 9, 2],
            p[:, 10, 2] - p[:, 9, 2],
            p[:, 11, 2] - p[:, 9, 2],
            p[:, 35, 0] - p[:, 33, 0],
            p[:, 35, 1] - p[:, 33, 1],
            p[:, [34, 35, 10, 11, 61, 62, 57, 58], 2],
        )
    )


def cycle(values):
    """Fit one trimmed two-step period. Sample by continuous step count."""
    a = np.asarray(values, float)
    if a.ndim != 2 or len(a) < 10 or not np.isfinite(a).all():
        raise ValueError("Expected one finite cycle of at least ten frames")
    a = a - a.mean(0)
    a /= np.maximum(0.008, abs(a).max(0))
    spec = np.fft.rfft(a.T, axis=1)[:, 1:5] * [1, 0.76, 0.39, 0.12] * 2 / len(a)
    return lambda beat: (spec @ np.exp(1j * np.pi * (beat + 1) * np.arange(1, 5))).real


def gesture(values, seconds):
    """Non-periodic reach or lift, clamped at both ends."""
    a = np.asarray(values, float)
    if a.ndim != 2 or len(a) < 2 or not np.isfinite(a).all() or not seconds > 0:
        raise ValueError("Invalid gesture")
    a = a - a.mean(0)
    a /= np.maximum(0.008, abs(a).max(0))

    def at(t):
        u = np.clip(t / seconds, 0, 1) * (len(a) - 1)
        k = min(int(u), len(a) - 2)
        return a[k] + (u - k) * (a[k + 1] - a[k])

    return at


def profile(role):
    """Return (sample, duration). Adult and child take beats, lamp takes seconds."""
    from pathlib import Path
    import json

    if role not in ("adult", "child", "lamp"):
        raise ValueError("Choose adult, child or lamp")
    d = json.loads(
        (Path(__file__).resolve().parents[2] / "assets/motion/hue.json").read_text()
    )[role]
    return (
        gesture(d["signals"], d["seconds"]) if role == "lamp" else cycle(d["signals"])
    ), d["seconds"]
