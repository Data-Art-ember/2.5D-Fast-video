"""Fit measured 3D directions to the neutral GNM Body V4 hierarchy."""

import numpy as np

VERSION = "gnm-directions-v1"


def unit(v):
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    if (n < 1e-7).any():
        raise ValueError("Indeterminate bone or body axis")
    return v / n


def basis(left, up):
    x = unit(left)
    z = unit(np.cross(x, up))
    return np.stack((x, np.cross(z, x), z), axis=-1)


def align(rest, goal):
    """Shortest arc. Pick a perpendicular half-turn axis for opposing vectors."""
    a, b = unit(rest), unit(goal)
    v = np.cross(a, b)
    c = (b @ a).clip(-1, 1)
    k = np.zeros((len(b), 3, 3))
    k[:, [2, 0, 1], [1, 2, 0]] = v
    k -= k.transpose(0, 2, 1).copy()
    out = np.eye(3) + k + (k @ k) / np.maximum(1e-9, 1 + c[:, None, None])
    opposite = c < -1 + 1e-9
    if opposite.any():
        axis = unit(np.cross(a, np.eye(3)[np.argmin(abs(a))]))
        out[opposite] = 2 * np.outer(axis, axis) - np.eye(3)
    return out


def matrix_vectors(rotations):
    import cv2

    return np.array([cv2.Rodrigues(r)[0].ravel() for r in rotations.astype(float)])


def retarget(points, *, legs=True, model=None, translation=None):
    """World landmarks are hip-relative. Supply a separate measured path in metres."""
    a = np.asarray(points, float)
    if a.ndim != 3 or a.shape[1:] != (33, 4) or len(a) < 8 or not np.isfinite(a).all():
        raise ValueError("Need at least eight complete MediaPipe frames")
    ids = [11, 12, 13, 14, 15, 16, 23, 24] + ([25, 26, 27, 28] if legs else [])
    if np.min(a[:, ids, 3].mean(0)) < 0.5:
        raise ValueError("Insufficient visibility. Trim or recapture the hidden chain")
    if model is None:
        from gnm.shape import gnm_numpy as g

        model = g.GNM.from_remote(
            version=g.GNMMajorVersion.V4, variant=g.GNMVariant.BODY
        )
    if (
        model.num_joints != 64
        or model.joint_names[33] != "left_arm"
        or model.joint_names[56] != "right_leg"
    ):
        raise ValueError("Expected the GNM Body V4 joint order")
    n = len(a)
    path = (
        np.zeros((n, 3), "f") if translation is None else np.asarray(translation, "f")
    )
    if path.shape != (n, 3) or not np.isfinite(path).all():
        raise ValueError("Expected one XYZ translation per sample")
    p = a[:, :, :3] * [1, -1, -1]
    neutral = np.zeros((n, model.identity_dim), "f")
    bind = model.joint_positions_bind_pose(neutral[:1])[0].astype(float)
    up = (p[:, 11] + p[:, 12] - p[:, 23] - p[:, 24]) * 0.5
    root = basis(p[:, 23] - p[:, 24], np.tile([0.0, 1.0, 0.0], (n, 1)))
    chest = basis(p[:, 11] - p[:, 12], up)
    local = np.zeros((n, 64, 3), "f")
    local[:, 0] = matrix_vectors(root)
    turn = matrix_vectors(root.transpose(0, 2, 1) @ chest)
    local[:, 1:4] = turn[:, None] / 3

    def chain(parent, j, nodes):
        for first, second in zip(nodes, nodes[1:]):
            direction = p[:, second] - p[:, first]
            goal = np.einsum("nji,nj->ni", parent, direction)
            rot = align(bind[j + 1] - bind[j], goal)
            local[:, j] = matrix_vectors(rot)
            parent = parent @ rot
            j += 1

    for side, arm, leg in [(0, 33, 60), (1, 9, 56)]:
        chain(chest, arm, [11 + side, 13 + side, 15 + side])
        if legs:
            foot = [31 + side] if a[:, 31 + side, 3].mean() >= 0.5 else []
            chain(root, leg, [23 + side, 25 + side, 27 + side] + foot)
    if a[:, [7, 8], 3].mean() >= 0.5:
        neck = (p[:, 7] + p[:, 8] - p[:, 11] - p[:, 12]) * 0.5
        local[:, 4] = matrix_vectors(
            align(bind[5] - bind[4], np.einsum("nji,nj->ni", chest, neck))
        )
    if model.rotation_frame == "bone_aligned":
        local = model.world_aligned_to_bone_aligned_rotations(local)
    result = model.get_posed_joint_transforms(neutral, local, path)[:, :, :3, 3]
    if not np.isfinite(result).all():
        raise ValueError("Nonfinite GNM solve")
    return result
