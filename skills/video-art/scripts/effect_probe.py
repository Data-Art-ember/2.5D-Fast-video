"""In-frame A/B differences on the same compositor, clock, poses and camera."""

import numpy as np
from story import need, rows
from videoart.effects import ALL_EFFECTS, PHYSIKA, muted
from videoart.physics import without_layer


def active(data):
    for key, row in data.items():
        for name in ALL_EFFECTS:
            if isinstance(row.get(name), list):
                for obj in row[name]:
                    yield key, name, obj


def verify_effects(data, report):
    need(isinstance(report, dict), "Missing effect evidence")
    for key, name, obj in active(data):
        counts = report.get(key, {}).get(name, {}).get(obj)
        what = f"{key}/{name}/{obj}"
        need(
            isinstance(counts, list)
            and len(counts) == 3
            and all(type(n) is int and n >= 0 for n in counts)
            and max(counts[:2]) >= 2,
            "No visible contribution for " + what,
        )
        if name in ("wind", "reeds", "clouds", "steam") or name in PHYSIKA:
            need(counts[2] >= 2, "No change between effect probes for " + what)


def measure(root, data, draw):
    """Measure on/off counts at two times and the change in their signed difference."""
    bounds = {
        k: list(map(float, box.split(",")))
        for k, _, _, box, _ in rows(root / "Inventory.md")
    }

    def pixels(t):
        frame = np.asarray(draw(t))
        need(
            frame.dtype == np.uint8 and frame.ndim == 3 and frame.shape[2] == 3,
            "Expected RGB frame at effect probe",
        )
        return frame.copy()

    def count(a):
        return int(np.count_nonzero(np.any(a, axis=2)))

    report = {}
    for key, row in data.items():
        names = [name for name in ALL_EFFECTS if isinstance(row.get(name), list)]
        if not names:
            continue
        # Probe one effect at a time to keep peak memory independent of cast size.
        images = [pixels(t) for t in row["probe"]]
        h, w = images[0].shape[:2]
        need(images[0].shape == images[1].shape, "Probe frames have different sizes")
        report[key] = {}
        batches = (
            (name, [obj] if obj is not None else row[name], obj)
            for name in names
            for obj in (row[name] if name in PHYSIKA else [None])
        )
        for name, objects, isolated in batches:
            delta = []
            for t, base in zip(row["probe"], images):
                with (
                    without_layer(key, name, isolated)
                    if isolated is not None
                    else muted(name)
                ):
                    alt = pixels(t)
                need(base.shape == alt.shape, "Effect changed frame size")
                delta.append(np.subtract(base, alt, dtype=np.int16))
                need(
                    np.array_equal(base, pixels(t)),
                    f"Non-repeatable frame after {key}/{name} probe",
                )
            result = report[key].setdefault(name, {})
            for obj in objects:
                x, y, r, b = np.rint(np.array(bounds[obj]) * [w, h, w, h]).astype(int)
                a, c = (d[y:b, x:r] for d in delta)
                result[obj] = [count(a), count(c), count(a != c)]
            del delta
    verify_effects(data, report)
    return report
