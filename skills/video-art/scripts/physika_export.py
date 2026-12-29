"""Project sparse gas along Y. Surface topology can change between frames."""

import numpy as np


def volume(t, kind, n):
    z, y, x = np.indices((8, 8, 8)).reshape(3, -1)
    out = []
    power = []
    for i in range(n):

        def read(f):
            return np.frombuffer(t.field(i, "fire.0", f), "<f4").reshape(-1, 512)

        origins = np.frombuffer(t.field(i, "fire.0", "keys"), "<i4").reshape(-1, 3)
        if kind == "lamp":
            a = (read("flame") + 0.6 * read("front")) * np.clip(
                (read("temperature") - 400) / 900, 0, 1
            )
        else:
            a = read("density")
        sel = a.max(1) > 1e-7 if len(a) else np.zeros(0, bool)
        ox, oy, oz = origins[sel].T[:, :, None]
        xx = ox + x + 64
        zz = oz + z
        keep = (xx >= 0) & (xx < 128) & (zz >= 0) & (zz < 160)
        d = np.bincount(
            (xx + 128 * zz)[keep], weights=a[sel][keep], minlength=128 * 160
        ).reshape(160, 128)
        power.append(d.sum())
        out.append(d)
    return dict(field=np.array(out, dtype="f")[:, ::-1], power=np.array(power))


def extract(t, kind, n):
    if kind in ("lamp", "incense"):
        return volume(t, kind, n)
    if kind == "cloth":
        return dict(
            vertices=np.array(
                [next(iter(t.surfaces(i)))[1] for i in range(n)], "f"
            ).reshape(n, 39, 11, 3)
        )
    data = {}
    for i in range(n):
        for j, (_, v, f) in enumerate(t.surfaces(i)):
            if len(f):
                data[f"v{i}_{j}"] = v.copy()
                data[f"f{i}_{j}"] = f.copy()
    return data
