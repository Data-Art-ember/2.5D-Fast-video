"""Dispatch only the selected layer. Mute one object at a time during proof renders."""

from contextlib import contextmanager
from contextvars import ContextVar
import json
from pathlib import Path

import numpy as np

from .effects import PHYSIKA, gain

_disabled = ContextVar("disabled_physical_layer", default=None)


@contextmanager
def without_layer(shot, tag, obj):
    token = _disabled.set((shot, tag, obj))
    try:
        yield
    finally:
        _disabled.reset(token)


class PhysicalLayer:
    """Create once per scene. Both draw callbacks modify the current frame in place."""

    def __init__(self, root, shot, tag, obj):
        root = Path(root).resolve()
        queue = json.loads((root / "WorkPlan.json").read_text())["queue"]
        (item,) = (j for j in queue if j["shot"] == shot)
        source = item["physics"][tag][obj]
        self.key = shot, tag, obj
        self.file = None
        if source == "local":
            return
        self.file = (root / source["physika"]).resolve()
        if not self.file.is_relative_to(root):
            raise ValueError("Physical source outside project")
        with np.load(self.file, allow_pickle=False) as take:
            self.fps = int(take["fps"])
            self.n = int(take["frames"])
            if str(take["preset"]) != PHYSIKA[tag] or self.n < 2 or self.fps <= 0:
                raise ValueError(f"Wrong Physika take for {obj}/{tag}")
            fields = {
                "cloth": ["vertices"],
                "liquid": [],
                "flame": ["field", "power"],
                "incense": ["field", "power"],
            }[tag]
            self.data = {k: take[k] for k in fields}
            if any(
                len(a) != self.n or not np.isfinite(a).all() for a in self.data.values()
            ):
                raise ValueError("Invalid physical samples")

    def sample(self, seconds):
        pos = seconds * self.fps
        if not 0 <= pos < self.n:
            raise ValueError(f"Outside Physika take at {seconds}s for {self.key}")
        i = min(int(pos + 1e-8), self.n - 1)
        if self.key[1] == "liquid":
            # The topology changes. Read only this frame, never blend unmatched vertices.
            with np.load(self.file, allow_pickle=False) as take:
                meshes = [
                    (take[k], take["f" + k[1:]])
                    for k in take.files
                    if k.startswith(f"v{i}_")
                ]
                if not meshes:
                    raise ValueError(f"Missing water surface at frame {i}")
                return {"meshes": meshes}
        j = min(i + 1, self.n - 1)
        return {k: a[i] + (a[j] - a[i]) * (pos - i) for k, a in self.data.items()}

    def draw(self, seconds, local, simulated):
        if _disabled.get() == self.key or not gain(self.key[1]):
            return
        if self.file is None:
            local()
        else:
            simulated(self.sample(seconds))
