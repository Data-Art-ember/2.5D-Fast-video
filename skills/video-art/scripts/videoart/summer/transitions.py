import numpy as np
from .surfaces import W

S2_START = 7.40  # S1 -> S2 sunlit ivory-paper dip: 7.40..8.05 (0.65s)
S1_DISS_END = 8.05
S3_START = 19.55  # S2 -> S3 motion-matched sunlit sweep while sprinting across open road (x~65%, clear of pedestal!)
S2_DISS_END = 20.20
S4_START = 34.05  # S3 -> S4 sunlit ivory-paper dip after bridge stop: 34.05..34.70 (0.65s)
S3_DISS_END = 34.70
TOTAL_DUR = 45.0


def _sunlit_paper_dip(frame_a: np.ndarray, frame_b: np.ndarray, u: float) -> np.ndarray:
    """Two-half sunlit warm-ivory dip: outgoing clears cleanly (u<0.5), incoming emerges (u>=0.5)."""
    u = float(np.clip(u, 0.0, 1.0))
    warm_ivory = np.array([228.0, 241.0, 250.0], dtype=np.float32)
    if u < 0.5:
        k = u / 0.5
        k = k * k * (3.0 - 2.0 * k)
        out = frame_a.astype(np.float32) * (1.0 - k) + warm_ivory * k
    else:
        k = (u - 0.5) / 0.5
        k = k * k * (3.0 - 2.0 * k)
        out = warm_ivory * (1.0 - k) + frame_b.astype(np.float32) * k
    return np.clip(out, 0, 255).astype(np.uint8)


def _motion_sun_sweep(frame_a: np.ndarray, frame_b: np.ndarray, u: float) -> np.ndarray:
    """Left-to-right golden sunlit momentum sweep matching the girl's rightward sprint from S2 into S3."""
    u = float(np.clip(u, 0.0, 1.0))
    ease = u * u * (3.0 - 2.0 * u)
    sweep_x = -220.0 + (W + 440.0) * ease
    xx = np.arange(W, dtype=np.float32)[None, :]
    m = np.clip((sweep_x - xx) / 220.0, 0.0, 1.0)
    m = m * m * (3.0 - 2.0 * m)
    flare = (4.0 * m * (1.0 - m)) ** 0.8 * 0.52
    blend = (
        frame_a.astype(np.float32) * (1.0 - m[:, :, None]) + frame_b.astype(np.float32) * m[:, :, None]
    )
    warm_sun = np.array([226.0, 240.0, 252.0], dtype=np.float32)
    out = blend * (1.0 - flare[:, :, None]) + warm_sun * flare[:, :, None]
    return np.clip(out, 0, 255).astype(np.uint8)
