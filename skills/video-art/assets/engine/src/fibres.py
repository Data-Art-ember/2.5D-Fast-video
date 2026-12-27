"""Produce a grayscale paper field, using only a seeded noise tile and the bundled Synth-6K routine."""
import sys
from pathlib import Path

import numpy as np
import cv2 as cv

# Load just the standalone material routine, without the video renderer.
repo = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(repo / "scripts/videoart"))
from synth6k import bake_b5  # noqa: E402


def pulp(seed):
    rng = np.random.default_rng(seed)
    base = rng.standard_normal((192, 192), dtype=np.float32)
    tile = 0.54 * base
    for sigma, weight in [(0.75, 0.52), (1.8, 0.38), (4.8, 0.32), (10.0, 0.24)]:
        depth = int(4 * sigma + 2)
        source = np.pad(base, depth, mode="wrap")
        blurred = cv.GaussianBlur(source, (0, 0), sigma, sigmaY=sigma * 1.28)
        band = blurred[depth:-depth, depth:-depth]
        tile += weight * (band - band.mean()) / band.std()
    tile = (tile - tile.mean()) / tile.std()
    return np.uint8(np.clip(128 + 39 * tile, 0, 255))


if __name__ == "__main__":
    paper = bake_b5(pulp(6531), (2688, 1512), seed=5853)
    sys.stdout.buffer.write(paper.tobytes())
