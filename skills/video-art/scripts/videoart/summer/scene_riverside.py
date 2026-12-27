"""Scene 3 — Riverside Sprint -> Decelerate -> Walk -> Natural Stop by the Bridge (15.0s)."""

from pathlib import Path
import math
import cv2
import numpy as np

from .props import composite_rgba
from .surfaces import H, W, sample_clamped_subpixel
from .river_layers import prepare_riverside_layers


def _draw_poles_and_wires(
    canvas: np.ndarray,
    pole_xs: list[int],
    pole_bgr: np.ndarray,
    pole_a: np.ndarray,
    scroll_x: float,
    y_wall: int,
    y_road: int,
) -> None:
    ph, pw = pole_bgr.shape[:2]
    y_base = y_wall + 14
    y_top = y_base - ph
    wire_col = (78, 82, 88)
    visible = [px - scroll_x for px in pole_xs if -950 < px - scroll_x < W + 950]

    for i in range(len(visible) - 1):
        x0, x1 = visible[i], visible[i + 1]
        if x1 < -20 or x0 > W + 20:
            continue
        for wy_off, sag in ((24, 24), (38, 32), (50, 20)):
            pts = [
                [
                    int(round(x0 + (x1 - x0) * (s / 16.0))),
                    int(round(y_top + wy_off + sag * 4.0 * (s / 16.0) * (1.0 - s / 16.0))),
                ]
                for s in range(17)
            ]
            cv2.polylines(canvas, [np.array(pts, dtype=np.int32)], False, wire_col, 1, cv2.LINE_AA)

    for sx in visible:
        ix = int(round(sx))
        if -50 <= ix <= W + 50:
            rx0, rx1, ry0, ry1 = max(0, ix - 10), min(W, ix + 96), y_road + 2, H - 52
            if rx1 > rx0 and ry1 > ry0:
                sub = canvas[ry0:ry1, rx0:rx1].copy()
                pts_sh = np.array(
                    [
                        [ix - 6 - rx0, 2],
                        [ix + 6 - rx0, 2],
                        [ix + 84 - rx0, ry1 - ry0],
                        [ix + 66 - rx0, ry1 - ry0],
                    ],
                    np.int32,
                )
                cv2.fillConvexPoly(sub, pts_sh, (84, 86, 88))
                cv2.addWeighted(canvas[ry0:ry1, rx0:rx1], 0.88, sub, 0.12, 0, canvas[ry0:ry1, rx0:rx1])
            composite_rgba(canvas, pole_bgr, pole_a, ix - pw // 2, y_top)


def _draw_pencil_birds(canvas: np.ndarray, t: float) -> None:
    lead = (72, 76, 82)
    for bx0, by0, vx, ph, sc in (
        (1680, 175, -52.0, 0.0, 1.00),
        (1745, 202, -48.0, 1.3, 0.85),
        (1810, 162, -55.0, 2.5, 0.78),
        (1890, 218, -46.0, 0.7, 0.70),
        (1960, 188, -50.0, 3.1, 0.65),
    ):
        bx, by = bx0 + vx * t, by0 + 10.0 * math.sin(t * 1.4 + ph)
        if -40 < bx < W + 40:
            span, tip_y = int(14 * sc), int(-8 * sc * math.sin(t * 11.5 + ph))
            cv2.line(
                canvas,
                (int(bx - span), int(by + tip_y)),
                (int(bx), int(by + int(2 * sc))),
                lead,
                1,
                cv2.LINE_AA,
            )
            cv2.line(
                canvas,
                (int(bx), int(by + int(2 * sc))),
                (int(bx + span), int(by + tip_y)),
                lead,
                1,
                cv2.LINE_AA,
            )


def _composite_reed_plane(
    canvas: np.ndarray,
    clusters: list,
    instances: list,
    scroll_x: float,
    anchor_bottom_y: int,
    t: float,
    sway_amp: float,
    sway_freq: float,
) -> None:
    for rx_world, cid, flip_h, sc_w, sc_h, ph_off, a_mul in instances:
        sx = int(round(rx_world - scroll_x))
        if sx < -420 or sx > W + 40:
            continue
        c_bgr, c_a = clusters[cid]
        if flip_h:
            c_bgr, c_a = cv2.flip(c_bgr, 1), cv2.flip(c_a, 1)
        cw_n, ch_n = max(4, int(round(c_bgr.shape[1] * sc_w))), max(4, int(round(c_bgr.shape[0] * sc_h)))
        c_bgr = cv2.resize(c_bgr, (cw_n, ch_n), interpolation=cv2.INTER_AREA)
        c_a = cv2.resize(c_a, (cw_n, ch_n), interpolation=cv2.INTER_AREA) * a_mul

        gust = math.sin(t * sway_freq + ph_off + sx * 0.0024) + 0.35 * math.sin(
            t * sway_freq * 1.85 + ph_off * 1.6
        )
        tip_dx = sway_amp * gust
        gy = np.arange(ch_n, dtype=np.float32)[:, None]
        gx = np.arange(cw_n, dtype=np.float32)[None, :]
        tip_w = ((ch_n - 1.0 - gy) / max(1.0, ch_n - 1.0)) ** 1.85
        map_x = np.broadcast_to(gx - tip_dx * tip_w, (ch_n, cw_n)).astype(np.float32)
        map_y = np.broadcast_to(gy, (ch_n, cw_n)).astype(np.float32)
        c_bgr = cv2.remap(
            c_bgr, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0)
        )
        c_a = cv2.remap(
            c_a, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0.0
        )

        dy0 = anchor_bottom_y - ch_n
        cx0, cy0, tx0, ty0 = max(0, -sx), max(0, -dy0), max(0, sx), max(0, dy0)
        bw_c, bh_c = min(cw_n - cx0, W - tx0), min(ch_n - cy0, H - ty0)
        if bw_c > 0 and bh_c > 0:
            roi = canvas[ty0 : ty0 + bh_c, tx0 : tx0 + bw_c].astype(np.float32)
            pa = c_a[cy0 : cy0 + bh_c, cx0 : cx0 + bw_c, None]
            pb = c_bgr[cy0 : cy0 + bh_c, cx0 : cx0 + bw_c].astype(np.float32)
            canvas[ty0 : ty0 + bh_c, tx0 : tx0 + bw_c] = np.clip(
                roi * (1.0 - pa) + pb * pa, 0, 255
            ).astype(np.uint8)


class RiversideScene:
    """Scene 3 renderer (15.0s): sprint (0..11.0s) -> decel run->walk (11.0..13.85s) -> stand by bridge (13.85..15.0s)."""

    def __init__(self, bg_path: Path, asphalt_dir: Path, plaster_dir: Path) -> None:
        self.layers = prepare_riverside_layers(bg_path, asphalt_dir, plaster_dir)

        self.cadence = 1.42
        self.run_stride = 590.0
        self.walk_stride = 232.0
        self.v_sprint = self.cadence * self.run_stride  # 837.8 px/s
        self.t_decel = 11.00  # Starts slowing from sprint -> walk
        self.t_walk = 12.35  # Smoothly switches from slow jog -> walk steps
        self.t_stop = 13.85  # Comes to complete natural upright stop beside steel truss bridge!
        self.ground_y = int(H * 0.912)

        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        sun_glow = np.clip(1.0 - (xx / W * 0.65 + yy / H * 0.75), 0.0, 1.0) ** 2.2
        self.sun_tint = np.zeros((H, W, 3), dtype=np.float32)
        self.sun_tint[:, :, 2] = 15.0 * sun_glow
        self.sun_tint[:, :, 1] = 9.0 * sun_glow

        rng = np.random.default_rng(404)
        self.motes = [
            (
                float(rng.uniform(0, W)),
                float(rng.uniform(80, H - 140)),
                float(rng.uniform(140, 320)),
                float(rng.uniform(0, 6.28)),
                int(rng.integers(2, 5)),
            )
            for _ in range(28)
        ]
        self.dust_seeds = [
            (
                float(rng.uniform(-14, 14)),
                float(rng.uniform(0, 10)),
                float(-220.0 - rng.uniform(0, 80)),
                float(-20.0 - rng.uniform(0, 24)),
                float(rng.uniform(7.0, 13.5)),
            )
            for _ in range(96)
        ]

    def _kinematics(self, t: float) -> tuple[float, float]:
        """Exact analytical (scroll_dist, speed) at time t: steady sprint -> smooth cosine decel -> 0 stop."""
        tc = max(0.0, t)
        if tc <= self.t_decel:
            return tc * self.v_sprint, self.v_sprint
        d0 = self.t_decel * self.v_sprint
        span = self.t_stop - self.t_decel
        if tc >= self.t_stop:
            # Integral of 0.5*(1+cos(pi*u)) over [0..span] == 0.5 * span
            return d0 + self.v_sprint * 0.5 * span, 0.0
        dt = tc - self.t_decel
        u = dt / span
        speed = self.v_sprint * 0.5 * (1.0 + math.cos(math.pi * u))
        dist = d0 + self.v_sprint * 0.5 * (dt + (span / math.pi) * math.sin(math.pi * u))
        return dist, speed

    def _draw_dust_puffs(
        self, canvas: np.ndarray, t: float, char_x: int, speed_norm: float, alpha_mul: float
    ) -> None:
        if alpha_mul < 0.05 or speed_norm < 0.35 or char_x < 60:
            return
        cur_step = int(math.floor((t * self.cadence - 0.10) * 2.0))
        for sid in range(max(0, cur_step - 2), cur_step + 1):
            t_plant = (sid / 2.0 + 0.10) / self.cadence
            if t_plant > self.t_walk or t_plant < 0.30:
                continue
            age = t - t_plant
            if age < 0.0 or age >= 0.34:
                continue
            life = ((1.0 - age / 0.34) ** 1.15) * alpha_mul * speed_norm
            for k in range(3):
                dx0, dy0, vx, vy, r0 = self.dust_seeds[(sid * 3 + k) % len(self.dust_seeds)]
                px = int(round(char_x - 36 - k * 14 + dx0 * 0.4 + vx * age))
                py = int(round(self.ground_y - 5 - dy0 + vy * age))
                rx = max(5, int(round(r0 * (1.15 + age * 2.3))))
                ry = max(3, int(round(rx * 0.56)))
                if 28 < px < W - 28 and 28 < py < H - 28:
                    pad = rx + 10
                    x0, x1, y0, y1 = (
                        max(0, px - pad),
                        min(W, px + pad),
                        max(0, py - pad),
                        min(H, py + pad),
                    )
                    mask = np.zeros((y1 - y0, x1 - x0), dtype=np.float32)
                    cv2.ellipse(mask, (px - x0, py - y0), (rx, ry), -12, 0, 360, 1.0, -1)
                    mask = cv2.GaussianBlur(mask, (13, 9), 3.2) * (0.38 * life)
                    roi = canvas[y0:y1, x0:x1].astype(np.float32)
                    dust_col = np.array([224.0, 228.0, 232.0], dtype=np.float32)
                    blended = np.clip(
                        roi * (1.0 - mask[:, :, None]) + dust_col * mask[:, :, None], 0, 255
                    ).astype(np.uint8)
                    if life > 0.25 and k == 0:
                        arc_ov = blended.copy()
                        cv2.ellipse(
                            arc_ov,
                            (px - x0, py - y0),
                            (rx, ry),
                            -12,
                            195,
                            345,
                            (124, 122, 118),
                            1,
                            cv2.LINE_AA,
                        )
                        cv2.addWeighted(blended, 1.0 - 0.55 * life, arc_ov, 0.55 * life, 0, blended)
                    canvas[y0:y1, x0:x1] = blended

    def render(self, t: float, paint, girl_alpha: float = 1.0) -> np.ndarray:
        L = self.layers
        scroll_dist, speed = self._kinematics(t)
        speed_norm = speed / self.v_sprint
        canvas = np.zeros((H, W, 3), dtype=np.uint8)

        sky_v = sample_clamped_subpixel(L["sky_strip"], scroll_dist * 0.08, W)
        canvas[: sky_v.shape[0], :] = sky_v

        # Far steel truss bridge: offset cleanly so by t_stop the multi-span bridge frames right behind her!
        y_far = L["y_far"]
        far_v = sample_clamped_subpixel(L["far_strip"], scroll_dist * 0.115, W)
        bh_f = 18
        for by in range(bh_f):
            wm = by / float(bh_f)
            canvas[y_far + by] = (canvas[y_far + by] * (1.0 - wm) + far_v[by] * wm).astype(np.uint8)
        canvas[y_far + bh_f : y_far + far_v.shape[0]] = far_v[bh_f:]

        y_riv = L["y_riv"]
        riv_v = sample_clamped_subpixel(L["river_strip"], scroll_dist * 0.22, W).astype(np.float32)
        wb5 = L["water_b5"]
        w_ox = int(scroll_dist * 0.30 + t * 28.0) % max(1, wb5.shape[1] - W)
        shimmer = (wb5[:, w_ox : w_ox + W] - 0.5) * 18.0 * (0.6 + 0.4 * math.sin(t * 3.2))
        canvas[y_riv : y_riv + riv_v.shape[0]] = np.clip(riv_v + shimmer[:, :, None], 0, 255).astype(
            np.uint8
        )

        y_wall, y_road = L["y_wall"], L["y_road"]
        mid_v = sample_clamped_subpixel(L["mid_strip"], scroll_dist * 1.00, W)
        canvas[y_wall : y_wall + mid_v.shape[0]] = mid_v

        _draw_pencil_birds(canvas, t)
        _draw_poles_and_wires(
            canvas, L["pole_xs"], L["pole_bgr"], L["pole_a"], scroll_dist, y_wall, y_road
        )

        _composite_reed_plane(
            canvas,
            L["clusters"],
            L["back_reeds"],
            scroll_dist * 0.90,
            anchor_bottom_y=y_road + 6,
            t=t,
            sway_amp=10.0,
            sway_freq=2.7,
        )

        # Z6: Girl (Sprint -> Slow Run -> Brief Walk -> Natural Upright Stop by Bridge!)
        if girl_alpha > 0.02:
            base_x = W * 0.44 + 12.0 * math.sin(min(t, self.t_decel) * 0.65)
            if t < 0.65:
                u_in = t / 0.65
                char_x = int(round(-110.0 * (1.0 - u_in) + base_x * u_in))
            else:
                char_x = int(round(base_x))

            self._draw_dust_puffs(canvas, t, char_x, speed_norm, girl_alpha)
            paint(canvas, self.ground_y)

        # Breeze motes drift gently even after she stops!
        mote_v_scale = 0.30 + 0.70 * speed_norm
        for mx0, my0, mvx, mph, msz in self.motes:
            mx = int((mx0 - mvx * mote_v_scale * t) % (W + 80)) - 40
            my = int(my0 + 18.0 * math.sin(t * 2.2 + mph))
            if 4 < mx < W - 4 and 4 < my < H - 4:
                cv2.ellipse(
                    canvas,
                    (mx, my),
                    (msz + 1, max(1, msz - 1)),
                    int(t * 60 + mph * 50) % 180,
                    0,
                    360,
                    (240, 232, 205),
                    -1,
                    cv2.LINE_AA,
                )

        _composite_reed_plane(
            canvas,
            L["clusters"],
            L["front_reeds"],
            scroll_dist * 1.52,
            anchor_bottom_y=H,
            t=t + 0.25,
            sway_amp=14.5,
            sway_freq=3.1,
        )
        return np.clip(canvas.astype(np.float32) + self.sun_tint, 0, 255).astype(np.uint8)
