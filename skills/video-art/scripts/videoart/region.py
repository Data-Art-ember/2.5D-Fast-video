"""Plan a fixed local work area once. Coordinates are in mask pixels."""
from operator import index
import numpy as np

def active_region(mask, *, padding, align=1):
    """Return (row_slice, column_slice) or None. Mask must cover every frame.
    Include travel, filter support and interpolation in padding. Alignment
    rounds out to the grid, except at the actual image boundary.
    """
    mask = np.asarray(mask)
    padding, align = index(padding), index(align)
    if mask.ndim != 2 or padding < 0 or align < 1:
        raise ValueError("Expected 2D mask, nonnegative padding and positive alignment")
    rows = np.flatnonzero(mask.any(axis=1))
    if not rows.size:
        return None
    cols = np.flatnonzero(mask.any(axis=0))
    def bounds(ids, limit):
        start = max(0, int(ids[0]) - padding)
        stop = int(ids[-1]) + padding + 1
        return slice(start // align * align, min(limit, (stop + align - 1) // align * align))
    return bounds(rows, mask.shape[0]), bounds(cols, mask.shape[1])
