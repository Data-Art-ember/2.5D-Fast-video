"""Retain a performance from a constant-fps clip, including clothing and foot shadows."""

from functools import lru_cache
from pathlib import Path
import cv2 as cv
import numpy as np


class MotionPlate:
    """One reader per process. Source indices are fractional, RGB samples are read-only."""

    def __init__(self, path):
        self.path = Path(path)
        self.video = cv.VideoCapture(str(path))
        self.fps = self.video.get(cv.CAP_PROP_FPS)
        self.frames = int(self.video.get(cv.CAP_PROP_FRAME_COUNT))
        self.index = -1
        self.cache = {}
        self.last = None
        if not self.video.isOpened() or not self.fps > 0 or self.frames < 2:
            self.close()
            raise ValueError(f"Unreadable motion clip: {path}")

    def close(self):
        self.video.release()
        self.cache.clear()
        self.last = None

    def read(self, index):
        if type(index) is not int or not 0 <= index < self.frames:
            raise ValueError("Source frame outside clip")
        if index not in self.cache:
            if self.index + 1 != index and not self.video.set(
                cv.CAP_PROP_POS_FRAMES, index
            ):
                raise ValueError(f"Cannot seek frame {index}")
            ok, frame = self.video.read()
            if not ok:
                raise ValueError(f"Missing frame {index} in {self.path}")
            self.index = index
            if len(self.cache) >= 3:
                self.cache.pop(next(iter(self.cache)))
            self.cache[index] = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
            self.cache[index].flags.writeable = False
        return self.cache[index]

    def index_at(self, actor, seconds):
        index = actor.get("start_frame", 0) + (
            seconds - actor["start"]
        ) * self.fps * actor.get("rate", 1)
        if not -1e-8 <= index <= self.frames - 1 + 1e-8:
            raise ValueError("Motion clip does not cover " + actor["id"])
        return min(self.frames - 1, max(0, round(index, 9)))

    def sample(self, index, *, matte=None, packed=False):
        """Hội An 03/08 interpolation. At native cadence always use the decoded frame."""
        if not 0 <= index <= self.frames - 1:
            raise ValueError("Source frame outside clip")
        from .casting import isolate, unpack

        if matte is not None and packed:
            raise ValueError("Use one alpha source")

        def get(k):
            raw = self.read(k)
            return isolate(raw, matte.read(k)) if matte is not None else raw

        def rgba(k):
            item = get(k)
            return unpack(item) if packed or matte is not None else item

        j = int(index)
        u = index - j
        if u < 1e-8:
            return get(j)
        cache_key = (index, matte, packed)
        if self.last is not None and self.last[0] == cache_key:
            return self.last[1]
        a, b = rgba(j), rgba(j + 1)
        h, w = a.shape[:2]
        size = (max(1, w // 2), max(1, h // 2))
        aa, bb = [cv.cvtColor(cv.resize(x, size), cv.COLOR_RGB2GRAY) for x in (a, b)]
        flow = cv.calcOpticalFlowFarneback(aa, bb, None, 0.5, 3, 15, 3, 5, 1.1, 0)
        flow = cv.resize(flow, (w, h)) * np.float32([w / size[0], h / size[1]])
        grid = np.indices((h, w), dtype="f")[::-1].transpose(1, 2, 0).copy()

        def warp(rgb, amount):
            return cv.remap(
                rgb,
                grid + flow * amount,
                None,
                cv.INTER_LINEAR,
                borderMode=cv.BORDER_REFLECT,
            )

        image = cv.addWeighted(warp(a, -u), 1 - u, warp(b, 1 - u), u, 0)
        if packed or matte is not None:
            image = np.hstack(
                [image[:, :, :3], cv.cvtColor(image[:, :, 3], cv.COLOR_GRAY2RGB)]
            )
        image.flags.writeable = False
        self.last = cache_key, image
        return image


# Keep one decoder per active cell through a 3x3 grid. A smaller cache
# would reopen and seek all six clips on every frame of a 3x2 film.
@lru_cache(9)
def _open(path, mtime, size):
    return MotionPlate(path)


# Canvas tracks must not evict any of the nine performance decoders.
@lru_cache(4)
def _canvas(path, mtime, size):
    return MotionPlate(path)


def footage(path, *, canvas=False):
    path = Path(path).resolve(strict=True)
    stat = path.stat()
    reader = _canvas if canvas else _open
    return reader(path, stat.st_mtime_ns, stat.st_size)


def blend_plate(background, source, mask, *, affine=None):
    """Warp RGB and source matte together. Supply a clean RGB background."""
    matte = np.asarray(mask, dtype="f")
    if (
        source.ndim != 3
        or source.shape[-1] != 3
        or background.ndim != 3
        or background.shape[-1] != 3
        or source.dtype != np.uint8
        or background.dtype != np.uint8
        or matte.shape != source.shape[:2]
        or not np.isfinite(matte).all()
        or matte.min() < 0
        or matte.max() > 1
    ):
        raise ValueError("Expected RGB uint8 images and a 0..1 source mask")
    if affine is not None:
        matrix = np.asarray(affine, float)
        if matrix.shape != (2, 3) or not np.isfinite(matrix).all():
            raise ValueError("Expected 2x3 finite camera transform")
        size = background.shape[1::-1]
        premultiplied = cv.warpAffine(source * matte[..., None], matrix, size)
        matte = cv.warpAffine(matte, matrix, size)
        return np.clip(
            premultiplied + background * (1 - matte[..., None]), 0, 255
        ).astype("uint8")
    elif source.shape != background.shape:
        raise ValueError("Align footage to the destination first")
    alpha = matte[..., None]
    return (source * alpha + background * (1 - alpha)).astype("uint8")
