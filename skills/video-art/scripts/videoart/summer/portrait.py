"""Profile from the original standing cel. Animate the eyelid and the ends of the bob."""

from math import sin, cos, exp
import cv2
import numpy as np


def ease(a):
    a = np.clip(a, 0.0, 1.0)
    return a * a * (3 - 2 * a)


def blink(t, times):
    return max(exp(-(((t - b) / (0.049 if t <= b else 0.067)) ** 2)) for b in times)


def eyelid(src, bounds, closure, left=False):
    x0, y0, w, h = bounds
    if closure < 0.006:
        return src
    # Erase the open eye inside its outline, scale the lid down and draw the eyelash.
    photo = src.copy()
    patch = photo[y0 : y0 + h, x0 : x0 + w]
    m = np.zeros((h, w), np.uint8)
    cv2.ellipse(m, (w // 2, h // 2), (w // 2 - 3, h // 2 - 2), 0, 0, 360, 255, -1)
    fixed = cv2.inpaint(patch, m, 4, cv2.INPAINT_TELEA)
    yy, xx = np.mgrid[:h, :w].astype(np.float32)
    c = 0.68 * h
    ys = c + (yy - c) / max(0.055, 1.0 - closure)
    re = cv2.remap(patch, xx, ys, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    area = cv2.remap(m, xx, ys, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT).astype(np.float32) / 255
    patch[:] = fixed * (1 - area[..., None]) + re * area[..., None]
    if closure > 0.52:
        line = patch.copy()
        cv2.ellipse(
            line,
            (w // 2, int(c - 2)),
            (int(w * 0.36), int(h * 0.11)),
            5 if left else -5,
            2,
            179,
            (36, 34, 39),
            max(1, w // 14),
            cv2.LINE_AA,
        )
        cv2.addWeighted(
            line, min(1, (closure - 0.52) * 2.5), patch, max(0, 1 - (closure - 0.52) * 2.5), 0, patch
        )
    return photo


class Portrait:
    def __init__(self, path, crop=(800, 160, 1200, 570)):
        source = cv2.imread(str(path))
        left, top, right, bottom = crop
        if source is None or not (
            0 <= left < right <= source.shape[1] and 0 <= top < bottom <= source.shape[0]
        ):
            raise ValueError("Calibrate the profile crop around the standing character")
        src = cv2.resize(source[top:bottom, left:right], (400, 410))
        # Use the original silhouette to preserve fine black strands, trim along the hood.
        lab = src.astype(np.float32)
        contrast = np.linalg.norm(lab - np.array([228, 238, 245], np.float32), axis=2)
        matte = ease((contrast - 17.0) / 34.0)
        cut = np.array(
            [
                (0, 0),
                (400, 0),
                (400, 395),
                (259, 395),
                (252, 376),
                (232, 362),
                (203, 350),
                (169, 341),
                (141, 338),
                (107, 340),
                (0, 357),
            ],
            np.int32,
        )
        keep = np.zeros(src.shape[:2], np.uint8)
        cv2.fillPoly(keep, [cut], 255, lineType=cv2.LINE_AA)
        cv2.fillPoly(
            keep,
            [
                np.array(
                    [
                        (164, 106),
                        (235, 95),
                        (285, 121),
                        (329, 186),
                        (332, 238),
                        (302, 294),
                        (267, 312),
                        (247, 351),
                        (206, 342),
                        (161, 307),
                    ]
                )
            ],
            255,
        )
        # Closed areas of the face include white paper highlights.
        cv2.fillPoly(
            matte,
            [
                np.array(
                    [(203, 138), (300, 152), (328, 210), (328, 256), (277, 309), (248, 340), (210, 315)]
                )
            ],
            1,
        )
        enclosed = cv2.morphologyEx(
            (matte > 0.68).astype("uint8"), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)
        )
        cv2.floodFill(enclosed, None, (0, 0), 2)
        matte[enclosed == 0] = 1
        cv2.fillPoly(
            matte,
            [
                np.array(
                    [
                        (252, 224),
                        (325, 224),
                        (342, 244),
                        (337, 271),
                        (321, 301),
                        (314, 322),
                        (294, 323),
                        (267, 316),
                    ]
                )
            ],
            1,
        )
        self.src = src
        self.mask = matte * (keep / 255.0).astype(np.float32)
        self.y, self.x = np.mgrid[-104:54, -126:91].astype(np.float32)

    def draw(self, board, q):
        t = q["time"]
        k = q["k"]
        a = q["lean"]
        b = 0.33 * k
        xc = 222 + q["px"] - round(q["px"]) + k * (33 * cos(a) + 164 * sin(a))
        yc = 527 + k * (q["y"] - 674 + 33 * sin(a) - 164 * cos(a))
        theta = a + q["nod"] + 0.056
        dx = self.x + int(xc) - xc
        dy = self.y + int(yc) - yc
        u = 212 + (cos(theta) * dx + sin(theta) * dy) / b
        v = 332 + (cos(theta) * dy - sin(theta) * dx) / b
        lift = q["air"]
        gust = sin(t * 3.15 + 0.3) + 0.6 * sin(t * 5.83 + 0.92)
        back = ease((200 - u) / 130)
        flexibility = ease((v - 90) / 245)
        drift = back * flexibility
        yy = v + drift * (8 + 45 * lift + 5 * gust - 0.72 * q["lag"][3] + 6 * np.sin(v * 0.06 + t * 7.7))
        xx = u + ease((197 - u) / 183) * ease((yy - 74) / 245) * (
            7 + 62 * lift + 5 * gust + 8 * np.sin(v * 0.044 - t * 5.2)
        )
        off = ease((yy - 198) / 154) * ease((283 - xx) / 36) * ease((xx - 190) / 30)
        xx += off * (8 * lift + 4 * sin(7.3 * t + 0.5) + q["lag"][2] * 0.4)
        src = eyelid(
            self.src,
            (281, 193, 43, 41),
            blink(t, [2.12, 6.25, 9.77, 12.81, 15.35, 17.98, 22.36, 27.17, 30.5, 33.66]),
        )
        rgba = np.dstack([src.astype(np.float32) * self.mask[..., None], self.mask])
        dst = cv2.remap(rgba, xx, yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        roi = board[int(yc) - 104 : int(yc) + 54, int(xc) - 126 : int(xc) + 91]
        if roi.shape != dst.shape:
            raise RuntimeError((q["time"], roi.shape, xc, yc))
        roi[:, :, :3] = np.clip(roi[:, :, :3] * (1 - dst[:, :, 3:4]) + dst[:, :, :3], 0, 255)
        roi[:, :, 3] = np.clip(roi[:, :, 3] * (1 - dst[:, :, 3]) + 255 * dst[:, :, 3], 0, 255)
