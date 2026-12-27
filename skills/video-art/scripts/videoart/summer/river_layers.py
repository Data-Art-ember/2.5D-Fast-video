"""Surface preparation: unified paper tooth, clean 2K plates, barrier mask, Matsynth+Synth6K strips."""

from pathlib import Path

import cv2
import numpy as np


from videoart.matsynth import material, surface_light
from videoart.synth6k import bake_b5

W, H = 1920, 1080


def _bake_matsynth_strip(
    folder: Path, name: str, size_tag: str, out_w: int, out_h: int, seed: int
) -> np.ndarray:
    if not list(folder.glob(f"{name}_*_{size_tag}.png")):
        # Map-free fallback is procedural paper grain. A partial map set is an error.
        rng = np.random.default_rng(seed)
        grain = rng.normal(0, 0.55, (128, 128)).astype("f")
        dy, dx = np.gradient(grain)
        tile = np.dstack((dx * 0.06, dy * 0.06, grain, np.full_like(grain, 0.86)))
        return bake_b5(tile, (out_w, out_h), seed=seed)
    surf = material(folder, name, size=size_tag)
    tile = cv2.resize(surf, (256, 256), interpolation=cv2.INTER_AREA)
    return bake_b5(tile, (out_w, out_h), seed=seed)


def _horiz_bridge_fill(img: np.ndarray, y0: int, y1: int, x0: int, x1: int) -> None:
    w = x1 - x0
    if w <= 0:
        return
    left_c = img[y0:y1, max(0, x0 - 4) : x0].mean(axis=1, keepdims=True)
    right_c = img[y0:y1, x1 : min(img.shape[1], x1 + 4)].mean(axis=1, keepdims=True)
    u = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :, None]
    img[y0:y1, x0:x1] = np.clip(left_c * (1.0 - u) + right_c * u, 0, 255).astype(np.uint8)


def _clone_truss_over_pole(img: np.ndarray, y0: int, y1: int, x0: int, x1: int, dx_src: int) -> None:
    patch = img[y0:y1, x0 + dx_src : x1 + dx_src].astype(np.float32)
    w = x1 - x0
    feather = np.ones((1, w, 1), dtype=np.float32)
    f = min(4, w // 4)
    feather[:, :f, :] = np.linspace(0.0, 1.0, f, dtype=np.float32)[None, :, None]
    feather[:, -f:, :] = np.linspace(1.0, 0.0, f, dtype=np.float32)[None, :, None]
    dst = img[y0:y1, x0:x1].astype(np.float32)
    img[y0:y1, x0:x1] = np.clip(dst * (1.0 - feather) + patch * feather, 0, 255).astype(np.uint8)


def _extract_handdrawn_pole_sprite(art: np.ndarray, px: int) -> tuple[np.ndarray, np.ndarray]:
    """Extract the real hand-drawn Style 8 utility pole (shaft + crossarm + insulators) from the plate."""
    # Center pole in art spans y=506..888, crossarm width ~64px, shaft width ~16px
    y0, y1 = 504, 888
    half_w = 34
    patch = art[y0:y1, px - half_w : px + half_w].copy()
    ph, pw = patch.shape[:2]
    cx = half_w

    # Build tight geometric silhouette around the hand-drawn pole shaft + crossarm + insulator caps
    mask = np.zeros((ph, pw), dtype=np.uint8)
    # Tapered concrete pole body
    pts_shaft = np.array([[cx - 6, 4], [cx + 6, 4], [cx + 9, ph - 2], [cx - 9, ph - 2]], dtype=np.int32)
    cv2.fillConvexPoly(mask, pts_shaft, 255)
    # Top crossarm bar + insulators (around local y=18..48)
    arm_band = patch[12:56, :]
    arm_gray = cv2.cvtColor(arm_band, cv2.COLOR_BGR2GRAY)
    arm_ink = (arm_gray < 192).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    arm_ink = cv2.morphologyEx(arm_ink, cv2.MORPH_CLOSE, k, iterations=2)
    mask[12:56, :] = np.maximum(mask[12:56, :], arm_ink)

    alpha = cv2.GaussianBlur(mask, (3, 3), 0.55).astype(np.float32) / 255.0
    return patch, alpha


def _extract_pure_reed_clusters(
    art: np.ndarray, pole_centers: list[int]
) -> list[tuple[np.ndarray, np.ndarray]]:
    """Extract 6 varied asymmetric opaque reed clusters (crisp stems, zero gray halos or curbs)."""
    p_left, _, p_right = pole_centers
    lx1 = max(120, p_left - 24)
    rx0 = min(W - 120, p_right + 24)
    # 6 distinct asymmetric silhouettes (tall plumes, narrow sprays, low dense tufts)
    regions = [
        (8, lx1, 848, 1076),  # 0: Tall wide left plumes
        (rx0, W - 8, 848, 1076),  # 1: Tall wide right plumes
        (10, lx1 - 45, 868, 1076),  # 2: Narrow left lean spray
        (rx0 + 45, W - 10, 868, 1076),  # 3: Narrow right lean spray
        (26, lx1 - 15, 926, 1076),  # 4: Low dense left grass tuft
        (rx0 + 15, W - 26, 926, 1076),  # 5: Low dense right grass tuft
    ]
    clusters = []
    for x0, x1, y0, y1 in regions:
        patch = art[y0:y1, x0:x1].copy()
        gray = cv2.cvtColor(patch, cv2.COLOR_BGR2GRAY).astype(np.float32)
        hsv = cv2.cvtColor(patch, cv2.COLOR_BGR2HSV).astype(np.float32)
        ink_a = np.clip((202.0 - gray) / 56.0, 0.0, 1.0)
        col_a = np.clip((hsv[:, :, 1] - 28.0) / 44.0, 0.0, 1.0)
        raw_a = np.maximum(ink_a, col_a)

        # Suppress horizontal neutral-gray concrete road-curb slabs
        neutral = (hsv[:, :, 1] < 24.0) & (gray > 110.0)
        for cy0, cy1 in ((886, 922), (1004, 1030)):
            ly0, ly1 = max(0, cy0 - y0), min(patch.shape[0], cy1 - y0)
            if ly1 > ly0:
                raw_a[ly0:ly1, :] = np.where(neutral[ly0:ly1, :], 0.0, raw_a[ly0:ly1, :])

        # Harden alpha cleanly (smoothstep 0.28..0.64 -> 0..1) so stems are CRISP with ZERO gray leg smudge!
        a = np.clip((raw_a - 0.28) / 0.36, 0.0, 1.0)
        a = a * a * (3.0 - 2.0 * a)
        cw = patch.shape[1]
        fe = np.ones((1, cw), dtype=np.float32)
        fe[:, :12] = np.linspace(0.0, 1.0, 12)
        fe[:, -12:] = np.linspace(1.0, 0.0, 12)
        a = cv2.GaussianBlur(a * fe, (3, 3), 0.5)
        clusters.append((patch, np.clip(a, 0.0, 1.0)))
    return clusters


def prepare_riverside_layers(bg_path: Path, asphalt_dir: Path, plaster_dir: Path) -> dict:
    """Build Scene 3 non-repeating Matsynth+Synth6K strips, hand-drawn pole sprite, verge & 2-layer reeds."""
    raw = cv2.imread(str(bg_path), cv2.IMREAD_COLOR)
    if raw is None:
        raise FileNotFoundError(f"Missing riverside plate: {bg_path}")
    bh, bw = raw.shape[:2]
    art = raw[int(bh * 0.145) : int(bh * 0.858), int(bw * 0.088) : int(bw * 0.912)]
    art = cv2.resize(art, (W, H), interpolation=cv2.INTER_LANCZOS4)

    gray_band = cv2.cvtColor(art[560:720, :], cv2.COLOR_BGR2GRAY).mean(axis=0)
    pole_centers = [
        lo + int(np.argmin(gray_band[lo:hi])) for lo, hi in ((100, 260), (880, 1040), (1650, 1840))
    ]
    p_left, p_mid, p_right = pole_centers
    pole_bgr, pole_a = _extract_handdrawn_pole_sprite(art, p_mid)

    # 1. Sky + Clouds cropped strictly INSIDE all cyan Genga lines (y=84..492, x=180..1740)
    y_far, y_riv, y_wall, y_road = 575, 754, 815, 895
    sky_src = art[84:492, 180:1740].copy()
    _horiz_bridge_fill(sky_src, 0, sky_src.shape[0], (p_mid - 180) - 6, (p_mid - 180) + 8)
    sky_strip = cv2.resize(sky_src, (2880, y_far + 26), interpolation=cv2.INTER_LANCZOS4)
    sky_tile = cv2.cvtColor(sky_src[20:148, 20:148], cv2.COLOR_BGR2GRAY)
    sky_det = bake_b5(sky_tile, (2880, sky_strip.shape[0]), seed=19).astype(np.float32) - 128.0
    sky_strip = np.clip(sky_strip.astype(np.float32) + sky_det[:, :, None] * 0.07, 0, 255).astype(
        np.uint8
    )

    # 2. Far Bridge, Hills & Town (strictly inside cyan sides x=180..1740, razor-sharp truss clone!)
    far_clean = art[y_far : y_riv + 16, :].copy()
    fh = far_clean.shape[0]
    _horiz_bridge_fill(far_clean, 0, fh, p_left - 13, p_left + 15)
    _horiz_bridge_fill(far_clean, 0, fh, p_right - 13, p_right + 15)
    _clone_truss_over_pole(far_clean, 0, fh, p_mid - 14, p_mid + 16, dx_src=186)
    far_strip = cv2.resize(far_clean[:, 180:1740], (3200, fh), interpolation=cv2.INTER_LANCZOS4)

    # 3. River Surface (clean horizontal fill across poles, cyan-free)
    riv_clean = art[y_riv : y_wall + 10, :].copy()
    rh = riv_clean.shape[0]
    for pc in pole_centers:
        _horiz_bridge_fill(riv_clean, 0, rh, pc - 15, pc + 17)
    river_strip = cv2.resize(riv_clean[:, 180:1740], (4200, rh), interpolation=cv2.INTER_LANCZOS4)
    riv_tile = cv2.resize(
        cv2.cvtColor(riv_clean[:, 180:1740], cv2.COLOR_BGR2GRAY), (192, 96), interpolation=cv2.INTER_AREA
    )
    water_b5 = bake_b5(riv_tile, (4200, rh), seed=41).astype(np.float32) / 255.0

    # 4. Non-repeating Matsynth + Synth-6K wall, road & continuous grassy dirt verge (14,000px)
    road_w = 14000
    wall_h, pave_h, mid_h = y_road - y_wall, H - y_road, H - y_wall
    wall_rgb = np.repeat(art[y_wall:y_road, 420:1480].mean(axis=1, keepdims=True), road_w, axis=1).astype(
        np.uint8
    )[:, :, ::-1]
    pave_rgb = np.repeat(
        art[y_road : y_road + 105, 420:1480].mean(axis=1, keepdims=True), road_w, axis=1
    ).astype(np.uint8)[:, :, ::-1]
    pave_rgb = cv2.resize(pave_rgb, (road_w, pave_h), interpolation=cv2.INTER_LINEAR)

    plaster_m = cv2.resize(
        _bake_matsynth_strip(plaster_dir, "worn_cracked_plaster", "1k", road_w // 2, wall_h, 73),
        (road_w, wall_h),
    )
    asphalt_m = cv2.resize(
        _bake_matsynth_strip(asphalt_dir, "worn_asphalt", "512", road_w // 2, pave_h, 107),
        (road_w, pave_h),
    )
    sun_dir = (-0.55, -0.35, 0.76)
    wall_lit = surface_light(
        wall_rgb, plaster_m, np.ones((wall_h, road_w), np.float32), light=sun_dir, strength=0.78
    )[:, :, ::-1]
    pave_lit = surface_light(
        pave_rgb, asphalt_m, np.ones((pave_h, road_w), np.float32), light=sun_dir, strength=0.72
    )[:, :, ::-1]

    mid_strip = np.zeros((mid_h, road_w, 3), dtype=np.uint8)
    mid_strip[:wall_h] = wall_lit
    mid_strip[wall_h:] = pave_lit

    # Bake continuous sandy-grassy roadside bottom verge into bottom 54px of road (anchors foreground reeds!)
    verge_h = 54
    vy0 = mid_h - verge_h
    verge_col = np.array([154.0, 178.0, 186.0], dtype=np.float32)  # Warm sandy-olive verge BGR
    grad = np.linspace(0.0, 1.0, verge_h, dtype=np.float32)[:, None, None] ** 0.75
    mid_strip[vy0:] = np.clip(
        mid_strip[vy0:].astype(np.float32) * (1.0 - 0.58 * grad) + verge_col * (0.58 * grad), 0, 255
    ).astype(np.uint8)

    rng = np.random.default_rng(2026)
    lead, lead_soft = (56, 62, 70), (88, 95, 104)
    cv2.line(mid_strip, (0, 2), (road_w, 2), lead, 2, cv2.LINE_AA)
    cv2.line(mid_strip, (0, 13), (road_w, 13), lead_soft, 1, cv2.LINE_AA)
    cv2.line(mid_strip, (0, wall_h - 2), (road_w, wall_h - 2), lead, 2, cv2.LINE_AA)
    cv2.line(mid_strip, (0, wall_h + 12), (road_w, wall_h + 12), lead, 1, cv2.LINE_AA)
    cv2.line(mid_strip, (0, vy0 + 2), (road_w, vy0 + 2), lead_soft, 1, cv2.LINE_AA)

    x = 180
    while x < road_w - 100:
        cv2.line(mid_strip, (x, 3), (x + int(rng.integers(-2, 3)), wall_h - 2), lead_soft, 1, cv2.LINE_AA)
        if rng.random() < 0.65:
            pw, ph = int(rng.integers(26, 76)), int(rng.integers(10, 22))
            py = wall_h - ph - 2
            mid_strip[py : py + ph, x : x + pw] = (
                mid_strip[py : py + ph, x : x + pw].astype(np.float32) * 0.89
            ).astype(np.uint8)
        for _ in range(int(rng.integers(6, 13))):
            px = x + int(rng.integers(-140, 200))
            py = wall_h + int(rng.integers(18, pave_h - 8))
            if 10 < px < road_w - 25:
                col = (72, 108, 86) if py > vy0 else lead_soft
                cv2.line(
                    mid_strip,
                    (px, py),
                    (px + int(rng.integers(5, 24)), py + int(rng.integers(-2, 2))),
                    col,
                    1,
                    cv2.LINE_AA,
                )
        x += int(rng.integers(230, 410))

    pole_xs, px = [], 460
    while px < road_w - 300:
        pole_xs.append(px)
        px += int(rng.integers(680, 880))

    clusters = _extract_pure_reed_clusters(art, pole_centers)

    def scatter_organic(
        max_x: int, sc_lo: float, sc_hi: float, a_lo: float, a_hi: float, dense: bool
    ) -> list:
        out, rx = [], 140
        while rx < max_x:
            # Organic clusters: 1–2 grouped reeds followed by varied open breathing space
            n_group = 2 if (dense and rng.random() < 0.42) else 1
            for g in range(n_group):
                out.append(
                    (
                        rx + g * int(rng.integers(75, 165)),
                        int(rng.integers(0, len(clusters))),
                        bool(rng.random() < 0.5),
                        float(rng.uniform(sc_lo, sc_hi)),
                        float(rng.uniform(sc_lo * 0.92, sc_hi * 1.06)),
                        float(rng.uniform(0, 2 * np.pi)),
                        float(rng.uniform(a_lo, a_hi)),
                    )
                )
            rx += int(rng.integers(260, 740) if dense else rng.integers(360, 820))
        return out

    return {
        "sky_strip": sky_strip,
        "far_strip": far_strip,
        "river_strip": river_strip,
        "water_b5": water_b5,
        "mid_strip": mid_strip,
        "pole_xs": pole_xs,
        "pole_bgr": pole_bgr,
        "pole_a": pole_a,
        "clusters": clusters,
        "back_reeds": scatter_organic(14000, 0.44, 0.72, 0.78, 0.94, dense=False),
        "front_reeds": scatter_organic(22000, 0.76, 1.24, 0.88, 0.98, dense=True),
        "y_far": y_far,
        "y_riv": y_riv,
        "y_wall": y_wall,
        "y_road": y_road,
    }
