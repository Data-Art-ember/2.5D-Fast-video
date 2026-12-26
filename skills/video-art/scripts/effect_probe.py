"""In-frame A/B differences on the same compositor, clock, poses and camera."""

import numpy as np
from story import need, rows
from videoart.effects import EFFECTS, muted


def active(data):
    for key, row in data.items():
        for name in EFFECTS:
            if isinstance(row[name], list):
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
        if name in ("wind", "reeds", "clouds", "steam"):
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
        names = [name for name in EFFECTS if isinstance(row[name], list)]
        if not names:
            continue
        # Probe one effect at a time to keep peak memory independent of cast size.
        images = [pixels(t) for t in row["probe"]]
        h, w = images[0].shape[:2]
        need(images[0].shape == images[1].shape, "Probe frames have different sizes")
        report[key] = {}
        for name in names:
            delta = []
            for t, base in zip(row["probe"], images):
                with muted(name):
                    alt = pixels(t)
                need(base.shape == alt.shape, "Effect changed frame size")
                delta.append(np.subtract(base, alt, dtype=np.int16))
                need(
                    np.array_equal(base, pixels(t)),
                    f"Non-repeatable frame after {key}/{name} probe",
                )
            result = report[key][name] = {}
            for obj in row[name]:
                x, y, r, b = np.rint(np.array(bounds[obj]) * [w, h, w, h]).astype(int)
                a, c = (d[y:b, x:r] for d in delta)
                result[obj] = [count(a), count(c), count(a != c)]
            del delta
    verify_effects(data, report)
    return report
