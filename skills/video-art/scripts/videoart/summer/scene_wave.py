"""Scene 4 — Living 48fps Riverside Wave Goodbye & Genga Ending Card (10.85s): water ripples, bobbing boats, swaying reeds, isolated wrist and fingers."""

from pathlib import Path
import math
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .surfaces import H, W


def _load_vn_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    cands = (
        [
            "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        ]
        if bold
        else [
            "/System/Library/Fonts/Supplemental/Georgia.ttf",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        ]
    )
    for fp in cands:
        if Path(fp).is_file():
            return ImageFont.truetype(fp, size)
    try:
        return ImageFont.truetype("DejaVuSans.ttf", size)
    except OSError:
        return ImageFont.load_default()


def _render_title_card_rgba() -> tuple[np.ndarray, np.ndarray]:
    bw, bh = W, 140
    img = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    f_main, f_sub = _load_vn_font(44, bold=True), _load_vn_font(20, bold=False)
    title, sub = "ĐƯỜNG VỀ MÙA HÈ", "GENGA PENCIL ANIME  ·  48 FPS"
    tw = draw.textbbox((0, 0), title, font=f_main)[2]
    draw.text(((bw - tw) // 2, 16), title, font=f_main, fill=(58, 52, 46, 245))
    rule_w = max(240, tw + 40)
    draw.line([((bw - rule_w) // 2, 74), ((bw + rule_w) // 2, 74)], fill=(128, 118, 106, 175), width=1)
    sw = draw.textbbox((0, 0), sub, font=f_sub)[2]
    draw.text(((bw - sw) // 2, 86), sub, font=f_sub, fill=(82, 74, 66, 240))
    arr = np.array(img)
    return arr[:, :, [2, 1, 0]].copy(), arr[:, :, 3].astype(np.float32) / 255.0


def _prepare_genga_sheet(raw: np.ndarray) -> np.ndarray:
    sheet = cv2.resize(raw, (W, H), interpolation=cv2.INTER_LANCZOS4)
    hole_col, rim_col = (212, 206, 194), (158, 152, 142)
    cv2.circle(sheet, (W // 2, 34), 11, hole_col, -1, cv2.LINE_AA)
    cv2.circle(sheet, (W // 2, 34), 11, rim_col, 1, cv2.LINE_AA)
    for hx in (int(W * 0.30), int(W * 0.70)):
        cv2.rectangle(sheet, (hx - 24, 27), (hx + 24, 41), hole_col, -1)
        cv2.rectangle(sheet, (hx - 24, 27), (hx + 24, 41), rim_col, 1, cv2.LINE_AA)
    return sheet


def _extract_boat_layer(
    sheet: np.ndarray, bbox: tuple[int, int, int, int]
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Extract boat sprite + clean horizontal water fill patch underneath so bobbing leaves ZERO seam!"""
    x0, y0, x1, y1 = bbox
    patch = sheet[y0:y1, x0:x1].copy()
    bh, bw = patch.shape[:2]
    gray = cv2.cvtColor(patch, cv2.COLOR_BGR2GRAY).astype(np.float32)
    hsv = cv2.cvtColor(patch, cv2.COLOR_BGR2HSV).astype(np.float32)
    # Boat wood/ink is darker or warmer than pale calm river water; close cabin interior so zero translucency!
    raw_a = np.maximum(
        np.clip((196.0 - gray) / 48.0, 0.0, 1.0), np.clip((hsv[:, :, 1] - 30.0) / 42.0, 0.0, 1.0)
    )
    bin_a = (raw_a > 0.32).astype(np.uint8) * 255
    bin_a = cv2.morphologyEx(
        bin_a, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)), iterations=2
    )
    a = np.maximum(np.clip((raw_a - 0.25) / 0.40, 0.0, 1.0), (bin_a / 255.0) * 0.96)
    # Softly fade outer 6px edge of bbox so boat blends seamlessly into river
    fe_x = np.minimum(np.linspace(0, 1, 7), 1.0)
    mask_box = np.ones((bh, bw), dtype=np.float32)
    mask_box[:, :7] *= fe_x[None, :]
    mask_box[:, -7:] *= fe_x[::-1][None, :]
    mask_box[:7, :] *= fe_x[:, None]
    mask_box[-7:, :] *= fe_x[::-1, None]
    a = cv2.GaussianBlur(a * mask_box, (3, 3), 0.7)

    # Build clean horizontal water-interpolated fill for behind the boat's ±3.5px vertical bob
    lft = sheet[y0:y1, max(0, x0 - 12) : x0].mean(axis=1, keepdims=True).astype(np.float32)
    rgt = sheet[y0:y1, x1 : min(W, x1 + 12)].mean(axis=1, keepdims=True).astype(np.float32)
    u = np.linspace(0.0, 1.0, bw, dtype=np.float32)[None, :, None]
    water_fill = np.clip(lft * (1.0 - u) + rgt * u, 0, 255).astype(np.uint8)
    return patch, np.clip(a, 0.0, 1.0), water_fill


class WaveGoodbyeScene:
    """Scene 4 (10.85s): living 48fps water ripples, 2 bobbing boats, 3 swaying reed/flower zones, untouched waving hand."""

    def __init__(self, wave_path: Path) -> None:
        raw = cv2.imread(str(wave_path), cv2.IMREAD_COLOR)
        if raw is None:
            raise FileNotFoundError(f"Missing Scene 4 artwork: {wave_path}")
        self.full_sheet = _prepare_genga_sheet(raw)

        # Warm cream drawing-desk mat
        rng = np.random.default_rng(707)
        mat = np.full((H, W, 3), (222, 232, 240), dtype=np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        vig = 1.0 - 0.08 * (((xx - W * 0.5) / (W * 0.6)) ** 2 + ((yy - H * 0.5) / (H * 0.6)) ** 2)
        mat = mat * vig[:, :, None] + rng.normal(0.0, 1.8, (H, W, 1)).astype(np.float32)
        self.desk_mat = np.clip(mat, 0, 255).astype(np.uint8)

        # 1. River water mask (strictly inside river water; zero stone bank, zero bridge piers, zero girl!)
        self.water_mask = np.zeros((H, W), dtype=np.float32)
        pts_riv = np.array(
            [
                [152, 608],
                [325, 606],
                [510, 588],
                [975, 588],
                [992, 676],
                [825, 682],
                [655, 745],
                [510, 815],
                [320, 845],
                [152, 820],
            ],
            dtype=np.int32,
        )
        cv2.fillPoly(self.water_mask, [pts_riv], 1.0)
        self.water_mask = cv2.GaussianBlur(self.water_mask, (27, 19), 9.0)

        # 2. Extract both wooden boats strictly below far tree canopy (zero background tree box!)
        self.boats = [
            ((322, 566, 466, 612), 4.0, 1.55, 0.0, 2.24),  # Far-left boat hull/cabin (period ~2.8s)
            ((852, 578, 1002, 676), 4.8, 1.80, 1.9, 1.90),  # Mid-center wooden boat (period ~3.3s)
        ]
        self.boat_layers = [_extract_boat_layer(self.full_sheet, b[0]) for b in self.boats]
        # Clean sheet with both boats replaced by calm water so water ripples flow naturally beneath them!
        self.sheet_no_boats = self.full_sheet.copy()
        for (bbox, *_), (_, ba, wfill) in zip(self.boats, self.boat_layers):
            x0, y0, x1, y1 = bbox
            roi = self.sheet_no_boats[y0:y1, x0:x1].astype(np.float32)
            a3 = ba[:, :, None]
            self.sheet_no_boats[y0:y1, x0:x1] = np.clip(
                roi * (1.0 - a3) + wfill.astype(np.float32) * a3, 0, 255
            ).astype(np.uint8)

        # 3. Three root-anchored foliage sway zones (±11-15px upper-tip sway, 100% outside girl!)
        self.foliage_zones = [
            ((148, 645, 595, 995), 14.5, 2.65, 0.0, None),  # Bottom-left lush tall reeds
            (
                (600, 655, 992, 855),
                10.5,
                2.95,
                1.4,
                np.array([[0, 175], [160, 118], [392, 42], [392, 0], [0, 0]], np.int32),
            ),
            ((1482, 700, 1785, 990), 11.5, 2.75, 2.7, None),  # Bottom-right wildflowers & grass
        ]
        self.title_bgr, self.title_a = _render_title_card_rgba()
        self.motes = [
            (
                float(rng.uniform(140, W - 140)),
                float(rng.uniform(120, H - 180)),
                float(rng.uniform(-44.0, -18.0)),
                float(rng.uniform(0, 6.28)),
                int(rng.integers(2, 4)),
            )
            for _ in range(26)
        ]

    def _animate_living_scene(self, sheet: np.ndarray, t: float) -> None:
        """Animate 48fps river ripples, bobbing boats, swaying reeds/flowers, clouds & birds (hand 100% untouched!)."""
        # A. Vibrant shimmering river water ripples + micro-refraction (±5.8px, strictly inside left river mask!)
        wy0, wy1, wx0, wx1 = 575, 855, 145, 1005
        wh, ww = wy1 - wy0, wx1 - wx0
        src_w = self.sheet_no_boats[wy0:wy1, wx0:wx1]
        gy, gx = np.mgrid[0:wh, 0:ww].astype(np.float32)
        wm = self.water_mask[wy0:wy1, wx0:wx1]
        dx = (4.4 * np.sin(gy * 0.22 - t * 3.4 + gx * 0.018) + 2.2 * np.cos(gy * 0.39 + t * 2.5)) * wm
        dy = (1.1 * np.sin(gx * 0.032 - t * 2.1 + gy * 0.14)) * wm
        rippled = cv2.remap(
            src_w, gx + dx, gy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE
        ).astype(np.float32)
        glint = (
            (
                np.clip(np.sin(gx * 0.052 + t * 2.8) * np.sin(gy * 0.26 - t * 2.1), 0.0, 1.0)
                + 0.45 * np.clip(np.cos(gx * 0.085 - t * 3.6 + gy * 0.18), 0.0, 1.0)
            )
            * 24.0
            * wm
        )
        rippled[:, :, 0] += glint * 0.62
        rippled[:, :, 1] += glint * 0.90
        rippled[:, :, 2] += glint * 1.00
        orig_w = sheet[wy0:wy1, wx0:wx1].astype(np.float32)
        sheet[wy0:wy1, wx0:wx1] = np.clip(
            orig_w * (1.0 - wm[:, :, None]) + rippled * wm[:, :, None], 0, 255
        ).astype(np.uint8)

        # B. Gently bobbing wooden boats on independent wave phases
        for (bbox, amp_y, amp_deg, ph, freq), (b_bgr, b_a, _) in zip(self.boats, self.boat_layers):
            x0, y0, x1, y1 = bbox
            bh, bw = y1 - y0, x1 - x0
            dy = amp_y * math.sin(t * freq + ph)
            ang = amp_deg * math.cos(t * freq * 0.85 + ph)
            M = cv2.getRotationMatrix2D((bw * 0.5, bh * 0.72), ang, 1.0)
            M[1, 2] += dy
            rb = cv2.warpAffine(
                b_bgr,
                M,
                (bw, bh),
                flags=cv2.INTER_LINEAR,
                borderMode=cv2.BORDER_CONSTANT,
                borderValue=(0, 0, 0),
            )
            ra = cv2.warpAffine(
                b_a, M, (bw, bh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0.0
            )
            roi = sheet[y0:y1, x0:x1].astype(np.float32)
            a3 = ra[:, :, None]
            sheet[y0:y1, x0:x1] = np.clip(roi * (1.0 - a3) + rb.astype(np.float32) * a3, 0, 255).astype(
                np.uint8
            )

        # C. Root-anchored quadratic wind-swaying reeds & wildflowers (strictly outside girl!)
        for (x0, y0, x1, y1), amp, freq, ph, poly_clip in self.foliage_zones:
            fh, fw = y1 - y0, x1 - x0
            patch = sheet[y0:y1, x0:x1].copy()
            gy, gx = np.mgrid[0:fh, 0:fw].astype(np.float32)
            # Root anchored at bottom (y=fh -> 0px shift); upper tips sway smoothly in multi-harmonic gusts!
            tip_w = ((fh - 1.0 - gy) / max(1.0, fh - 1.0)) ** 1.75
            gust = math.sin(t * freq + ph) + 0.35 * math.sin(t * freq * 1.9 + ph * 1.5)
            wave_x = amp * gust * tip_w * (0.85 + 0.15 * np.sin(gx * 0.025 + t * 1.8))
            swayed = cv2.remap(patch, gx - wave_x, gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
            # Soft mask keeps edges & stone curb 100% crisp
            fmask = np.ones((fh, fw), dtype=np.float32)
            if poly_clip is not None:
                fmask[:] = 0.0
                cv2.fillPoly(fmask, [poly_clip], 1.0)
                fmask = cv2.GaussianBlur(fmask, (17, 17), 5.0)
            else:
                fmask[:, :14] *= np.linspace(0, 1, 14)[None, :]
                fmask[:, -14:] *= np.linspace(1, 0, 14)[None, :]
                fmask[:14, :] *= np.linspace(0, 1, 14)[:, None]
            a3 = fmask[:, :, None]
            sheet[y0:y1, x0:x1] = np.clip(
                patch.astype(np.float32) * (1.0 - a3) + swayed.astype(np.float32) * a3, 0, 255
            ).astype(np.uint8)

        # D. Subtle sunlit sky cloud drift (left sky x=160..940, y=120..420, safely behind girl!) + pencil swallows
        lead = (78, 82, 88)
        for bx0, by0, vx, ph, sc in (
            (920, 210, -44.0, 0.0, 0.90),
            (980, 236, -40.0, 1.4, 0.78),
            (1045, 194, -48.0, 2.7, 0.72),
            (1120, 250, -38.0, 0.9, 0.66),
        ):
            bx, by = bx0 + vx * t, by0 + 8.0 * math.sin(t * 1.5 + ph)
            if 170 < bx < 920:
                span, tip_y = int(12 * sc), int(-7 * sc * math.sin(t * 10.5 + ph))
                cv2.line(
                    sheet, (int(bx - span), int(by + tip_y)), (int(bx), int(by + 2)), lead, 1, cv2.LINE_AA
                )
                cv2.line(
                    sheet, (int(bx), int(by + 2)), (int(bx + span), int(by + tip_y)), lead, 1, cv2.LINE_AA
                )

        # E. Floating sunlit breeze motes across riverside
        for mx0, my0, vx, ph, sz in self.motes:
            mx = int((mx0 + vx * t - 140) % (W - 280)) + 140
            my = int(my0 + 12.0 * math.sin(t * 1.6 + ph))
            if 110 < my < H - 110:
                cv2.ellipse(
                    sheet,
                    (mx, my),
                    (sz + 1, max(1, sz - 1)),
                    int(t * 35 + ph * 40) % 180,
                    0,
                    360,
                    (244, 238, 218),
                    -1,
                    cv2.LINE_AA,
                )

    def render(self, t: float) -> np.ndarray:
        """Render one 1920x1080 living 48fps BGR frame at local scene time t in [0..10.85]."""
        sheet = self.full_sheet.copy()
        self._animate_living_scene(sheet, t)

        # Phase A (0.0..5.8s): Balanced cyan-free living close-up (1.25 -> 1.21) framing lush swaying reeds & boats!
        if t < 5.8:
            u_b = t / 5.8
            scale = 1.25 - 0.04 * (0.5 - 0.5 * math.cos(math.pi * u_b))
            cy_shift = -16.0
            pull_u = 0.0
        else:
            u = float(np.clip((t - 5.8) / 3.0, 0.0, 1.0))
            ease = u * u * (3.0 - 2.0 * u)
            scale = 1.21 * (1.0 - ease) + 0.775 * ease
            cy_shift = -16.0 * (1.0 - ease) - 44.0 * ease
            pull_u = ease

        if scale >= 1.0:
            M = np.float32(
                [[scale, 0.0, W * 0.5 * (1.0 - scale)], [0.0, scale, H * 0.5 * (1.0 - scale) + cy_shift]]
            )
            return cv2.warpAffine(
                sheet, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE
            )

        canvas = self.desk_mat.copy()
        sw, sh = int(round(W * scale)), int(round(H * scale))
        small = cv2.resize(sheet, (sw, sh), interpolation=cv2.INTER_AREA)
        x0, y0 = (W - sw) // 2, int(round((H - sh) * 0.5 + cy_shift))

        shadow_m = np.zeros((H, W), dtype=np.float32)
        shadow_m[max(0, y0 + 8) : min(H, y0 + sh + 16), max(0, x0 + 6) : min(W, x0 + sw + 14)] = (
            0.14 * pull_u
        )
        shadow_m = cv2.GaussianBlur(shadow_m, (45, 45), 16.0)
        canvas = np.clip(canvas.astype(np.float32) * (1.0 - shadow_m[:, :, None]), 0, 255).astype(
            np.uint8
        )

        sx0, sy0, dx0, dy0 = max(0, -x0), max(0, -y0), max(0, x0), max(0, y0)
        cw_s, ch_s = min(sw - sx0, W - dx0), min(sh - sy0, H - dy0)
        if cw_s > 0 and ch_s > 0:
            canvas[dy0 : dy0 + ch_s, dx0 : dx0 + cw_s] = small[sy0 : sy0 + ch_s, sx0 : sx0 + cw_s]
        cv2.rectangle(
            canvas,
            (max(0, x0), max(0, y0)),
            (min(W - 1, x0 + sw - 1), min(H - 1, y0 + sh - 1)),
            (178, 172, 162),
            1,
            cv2.LINE_AA,
        )

        if t > 8.10 and (y0 + sh) < (H - 138):
            ta = float(np.clip((t - 8.10) / 0.90, 0.0, 1.0))
            ta = ta * ta * (3.0 - 2.0 * ta)
            ty0 = y0 + sh + 16
            th_t = min(self.title_bgr.shape[0], H - ty0 - 4)
            if th_t > 20:
                a3 = (self.title_a[:th_t] * ta)[:, :, None]
                roi = canvas[ty0 : ty0 + th_t, :].astype(np.float32)
                canvas[ty0 : ty0 + th_t, :] = np.clip(
                    roi * (1.0 - a3) + self.title_bgr[:th_t].astype(np.float32) * a3, 0, 255
                ).astype(np.uint8)
        return canvas
