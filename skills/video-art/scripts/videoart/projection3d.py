"""Indexed triangle surfaces, closed architectural masses and turned shapes."""

import numpy as np


def world(x, y, z, *, focal=930.0, center=(640.0, 360.0)):
    """Unproject a visible point with positive camera depth. Y is up."""
    x, y, z = np.broadcast_arrays(x, y, z)
    if (
        not np.isfinite(focal)
        or focal <= 0
        or not np.isfinite(z).all()
        or np.any(z <= 0)
        or not np.isfinite(x).all()
        or not np.isfinite(y).all()
    ):
        raise ValueError("Expected a finite pinhole projection in front of the camera")
    return np.stack(((x - center[0]) * z / focal, (center[1] - y) * z / focal, z), -1)


def screen(cam, point, *, center=(640.0, 360.0)):
    """Project XYZ using eye, world-to-camera basis and focal length in pixels."""
    eye, axes, focal = cam
    x, y, z = np.einsum("...j,ij->i...", np.asarray(point) - eye, axes)
    if (
        np.any(z <= 0)
        or not np.isfinite(z).all()
        or not np.isfinite(focal)
        or focal <= 0
    ):
        raise ValueError("Expected a positive camera depth and focal length")
    return np.array([center[0] + focal * x / z, center[1] - focal * y / z])


class Mesh:
    """Photo-projected triangles in a 1280 x 720 reference gate, focal length 930 px.
    Use consistent scene units for all depth, thickness and camera translations.
    """

    def __init__(self):
        self.verts = []
        self.tris = []
        self.count = 0
        self.solids = 0

    def grid(self, x, y, z, mat=0, kind=0, uv=None):
        x, y, z = np.broadcast_arrays(x, y, z)
        a, b = uv if uv is not None else (x, y)
        h, w = x.shape
        pts = world(x, y, z)
        data = np.dstack(
            (
                pts,
                a / 1280,
                b / 720,
                np.full_like(x, mat, dtype="f"),
                np.full_like(x, kind, dtype="f"),
            )
        )
        self.verts.append(data.reshape(-1, 7).astype("f"))
        ix = self.count + np.arange(h * w, dtype=np.int32).reshape(h, w)[:-1, :-1]
        self.tris.append((ix[:, :, None] + np.int32([0, w, 1, 1, w, w + 1])).flatten())
        self.count += w * h

    def quad(self, xy, z, mat, kind=0):
        q = np.float32(xy).reshape(2, 2, 2)
        self.grid(q[:, :, 0], q[:, :, 1], np.broadcast_to(z, (2, 2)), mat, kind)

    def frustum(self, top, bottom, z, back, mat, kind=0):
        # A tapered column or a cornice with separate returns on all four sides.
        p, q, y1 = top
        l, r, y2 = bottom
        xy = np.float32([(p, y1), (q, y1), (l, y2), (r, y2)])
        front = np.broadcast_to(np.float32(z), (2, 2)).ravel()
        rear = front + back
        self.quad(xy, front.reshape(2, 2), mat, kind)
        self.quad(xy, rear.reshape(2, 2), mat, kind)
        for a, b in [(0, 1), (1, 3), (3, 2), (2, 0)]:
            # Side UVs come from the edge of the original photograph.
            self.quad(
                xy[[a, b, a, b]], np.array([front[[a, b]], rear[[a, b]]]), mat, kind
            )
        self.solids += 1

    def lathe(self, cx, profile, z, mat, kind=0):
        t = np.linspace(-np.pi, np.pi, 57)[None, :]
        yy, radius = np.array(profile).T[:, :, None]
        d = z + np.sin(t) * radius * z / 930
        x = cx + np.cos(t) * radius * z / d
        y = 360 + (yy - 360) * z / d
        self.grid(x, y, d, mat, kind)
        self.solids += 1

    def roof(self, l, r, y, ridge, z, kind=0):
        # Concave eaves. Ridge lies behind front, end caps project forward.
        x = np.linspace(-1, 1, 55)[None, :]
        q = np.linspace(0, 1, 12)[:, None]
        width = (r - l) / 2
        xx = (r + l) * 0.5 + x * width * (0.47 + 0.53 * q)
        yy = (
            ridge
            + (y - ridge) * (q**0.75)
            - np.abs(x) ** 4 * (y - ridge) * (0.08 + 0.31 * q)
        )
        zz = z * (1 + 0.066 * (1 - q) - 0.012 * x**4)
        self.grid(xx, yy, zz, 3, kind)
        for row in [0, -1]:
            self.grid(
                np.vstack([xx[row], xx[row]]),
                np.vstack([yy[row], yy[row] + 6]),
                np.vstack([zz[row], zz[row] + 0.05]),
                3,
                kind,
            )
        for col in [0, -1]:
            self.grid(
                np.column_stack([xx[:, col], xx[:, col]]),
                np.column_stack([yy[:, col], yy[:, col] + 7]),
                np.column_stack([zz[:, col], zz[:, col] + 0.25]),
                3,
                kind,
            )
        self.solids += 1

    def steps(self, cx, lines, w0, w1, near, far, tilt=0):
        edges = np.linspace(0, 1, len(lines))
        widths = w0 + (w1 - w0) * edges
        depths = near + (far - near) * edges
        for i, (y1, y2) in enumerate(zip(lines, lines[1:])):
            a, b = widths[i : i + 2]
            l, r = depths[i : i + 2]
            h = y1 + (y2 - y1) * 0.73

            def row(w, y):
                return [(cx - w, y - w * tilt), (cx + w, y + w * tilt)]

            self.quad(row(a, y1) + row(b, h), [[l, l], [r, r]], 1)
            self.quad(row(b, h) + row(b, y2), r, 1)
            self.solids += 1

    def arrays(self):
        return np.vstack(self.verts), np.concatenate(self.tris).astype("i")
