"""Apply the shot's protected area after drawing the existing scene, before scaling."""

from functools import lru_cache
import json

import numpy as np

from composite_inputs import mask, windows
from videoart.footage import footage
from videoart.recovery import clear_pixels, repair


@lru_cache(1)
def ranges(config):
    plan = json.loads(config)
    return plan["fps"], [
        (a, b, plan["composite"][key]) for key, (a, b) in windows(plan).items()
    ]


def apply(root, config, t, scene):
    fps, shots = ranges(config)
    position = round(t * fps, 8)
    for start, stop, row in shots:
        if not start <= position < stop or "reference" not in row:
            continue
        i = min(round(position) - start, stop - start - 1)

        def track(name):
            return footage(root / row[name], canvas=True)

        base = track("reference")
        editable = mask(track("edit").read(i), binary=True)
        extra = {}
        if "occlusion" in row:
            old = track("occlusion")

            def candidates():
                for j in (i - 1, i + 1):
                    if 0 <= j < stop - start:
                        yield base.read(j), clear_pixels(mask(old.read(j)))

            extra = dict(
                alpha=mask(track("alpha").read(i)),
                occlusion=mask(old.read(i)),
                neighbours=candidates(),
            )
        return repair(np.asarray(scene), base.read(i), editable, **extra)[0]
    return scene
