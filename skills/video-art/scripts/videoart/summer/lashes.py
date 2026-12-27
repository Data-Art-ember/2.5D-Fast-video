"""Draw a moving lid over each iris in the original close-up."""

import numpy as np
import cv2


def blink_cel(face, closure):
    if closure < 0.012:
        return face
    dest = face.copy()
    roi = dest[134:230, 60:210]
    y, x = np.mgrid[:96, :150].astype(np.float32)
    for left in (True, False):
        start, end = (19, 46) if left else (86, 119)
        u = np.clip((x - start) / (end - start), 0, 1)
        arch = 4 * u * (1 - u)
        if left:
            contour = [
                (12, 36),
                (14, 30),
                (21, 29),
                (25, 25),
                (35, 25),
                (42, 28),
                (48, 36),
                (46, 47),
                (41, 57),
                (26, 56),
                (18, 49),
            ]
            lower = 42 - 2 * u + 13 * arch
            top = 41 - 2 * u - 12 * arch
            color = (197, 220, 243)
        else:
            contour = [
                (83, 39),
                (93, 33),
                (106, 32),
                (115, 38),
                (125, 43),
                (127, 56),
                (110, 66),
                (93, 62),
                (85, 54),
            ]
            lower = 43 + 10 * u + 13 * arch
            top = 42 + 11 * u - 11 * arch
            color = (184, 211, 240)
        mask = np.zeros((96, 150), np.uint8)
        cv2.fillPoly(mask, [np.array(contour)], 255, cv2.LINE_AA)
        cover = cv2.GaussianBlur(mask, (5, 5), 0.92).astype(np.float32) / 255
        closed = lower - 1 - 8.8 * arch
        curve = top * (1 - closure) + closed * closure
        tone = np.array(color) + np.minimum(6, np.abs(y - curve))[:, :, None] * 0.75
        visible = np.clip((curve - y + 2.6) / 1.4, 0, 1)
        strength = (
            cover * np.maximum(visible, np.clip((closure - 0.78) * 4.8, 0, 1)) * min(1.0, closure * 5.2)
        )
        roi[:] = roi * (1 - strength[..., None]) + tone * strength[..., None]
        v = np.linspace(0, 1, 32)
        tx = start + (end - start) * v
        ty = curve[0, np.rint(tx).astype(int)]
        ink = roi.copy()
        points = np.column_stack([tx, ty])
        cv2.polylines(
            ink, [np.rint(points * 16).astype("int32")], False, (43, 39, 42), 2, cv2.LINE_AA, shift=4
        )
        for j in (0, 2):
            idx = j if left else len(v) - 1 - j
            pp = points[idx]
            cv2.line(
                ink,
                tuple(np.rint(pp * 16).astype(int)),
                tuple(np.rint((pp + [-3 if left else 3, -2.6]) * 16).astype(int)),
                (48, 44, 45),
                1,
                cv2.LINE_AA,
                shift=4,
            )
        fade = min(0.88, closure * 4)
        cv2.addWeighted(ink, fade, roi, 1 - fade, 0, roi)
    return dest
