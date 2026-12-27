"""Complete occluded pencil lines once, before animating the barrier and wind."""

import cv2
import numpy as np


def road(layer):
    plate, patch = layer.plate, layer.plate_no_arm
    # Trace back from the real ends of the interrupted kerbs and the diagonal shadow.
    y, x = np.mgrid[700:745, 700:1245].astype(np.float32)
    u = np.clip((y - 702) / 34, 0, 1)
    light = 207 - 7 * u + np.clip((x - 951) / 17, 0, 1) * 14 * u
    paint = np.stack([light, light + 17, light + 23], axis=2)
    left = 792 - 1.31 * (y - 704)
    right = 1108 + 1.28 * (y - 704)
    for dist, width in ((x - left, 18), (x - right, 15)):
        paint += np.clip(np.minimum(dist, width - dist), 0, 1)[..., None] * 16
    shadow = np.clip((694 + 0.145 * (x - 950) - y + 1.8) / 3, 0, 1)
    gray = 173 - 17 * np.exp(-(((x - 1065) / 45) ** 2)) + np.clip((x - 1120) / 60, 0, 1) * 6
    shade = np.stack([gray, gray + 0.3, gray + 0.6], axis=2)
    paint += (shade - paint) * shadow[..., None]
    paint += np.random.default_rng(95).normal(0, 3.1, y.shape)[..., None]
    # Keep the timber jambs beyond the pavement.
    blend = np.clip((x - 720 + 1.37 * (y - 703)) / 7, 0, 1) * np.clip(
        (1192 - x + 1.65 * (y - 704)) / 7, 0, 1
    )
    part = patch[700:745, 700:1245]
    paint = paint * blend[..., None] + part * (1 - blend[..., None])
    mix = np.clip((y - 700) / 4, 0, 1) * np.clip((739 - y) / 5, 0, 1)
    part[:] = np.clip(paint * mix[..., None] + plate[700:745, 700:1245] * (1 - mix[..., None]), 0, 255)
    for p, q, g in [
        ((768, 702), (713, 738), 103),
        ((773, 702), (720, 738), 117),
        ((796, 702), (752, 738), 136),
        ((812, 702), (770, 738), 151),
        ((1107, 702), (1149, 738), 121),
        ((1121, 702), (1165, 738), 130),
        ((1147, 702), (1200, 741), 83),
        ((1143, 702), (1195, 741), 103),
        ((717, 702), (717, 709), 65),
        ((717, 709), (686, 724), 119),
    ]:
        cv2.line(patch, p, q, (g - 6, g + 6, g + 11), 1, cv2.LINE_AA)
    cv2.line(patch, (960, 700), (960, 741), (163, 157, 142), 1, cv2.LINE_AA)
    # Rotate around the centre of the drawn nut. Leave the cabinet and post behind it.
    layer.cfg["pivot_xy"] = (1726, 723)
    # The cabinet stripe repeats vertically every ninety pixels.
    patch[683:754, 1631:1766] = plate[773:844, 1631:1766]
    patch[696:740, 1317:1480] = plate[656:700, 1317:1480]
    patch[688:748, 1766:1834] = plate[625:685, 1766:1834]
    patch[699:745, 1789:1834] = plate[627:673, 1789:1834]
    for i in range(2):
        cv2.line(patch, (1790, 724 + i * 10), (1835, 724 + i * 10), (102, 106, 110), 1, cv2.LINE_AA)
    patch[680:753, 1600:1631] = plate[607:680, 1600:1631]
    patch[679:752, 1605:1631] = plate[618:691, 1507:1533]
    cv2.line(patch, (1601, 675), (1602, 758), (108, 110, 114), 1, cv2.LINE_AA)
    for x, y in [
        ((1211, 699), (1214, 723)),
        ((1214, 723), (1242, 733)),
        ((1245, 696), (1247, 732)),
        ((1192, 702), (1214, 715)),
        ((1235, 701), (1236, 725)),
    ]:
        cv2.line(patch, x, y, (113, 121, 125), 1, cv2.LINE_AA)
    # During the train pass the post must occlude the carriages. Once clear, only the
    # small pivot cap sits in front of the moving lever.
    waiting = layer.static_mask.copy()
    waiting[658:950, 1635:1762] = 1.0
    cap = np.zeros_like(waiting)
    cv2.circle(cap, layer.cfg["pivot_xy"], 9, 1, -1)
    render = layer.render

    def ordered(t, **kw):
        layer.static_mask = waiting if t < layer.cfg["t_bar_start"] else cap
        return render(t, **kw)

    layer.render = ordered
    mask = np.zeros(plate.shape[:2], np.uint8)
    cv2.fillPoly(
        mask,
        [
            np.int32(
                [
                    (521, 711),
                    (550, 709),
                    (1150, 704),
                    (1604, 702),
                    (1605, 690),
                    (1648, 687),
                    (1658, 703),
                    (1694, 703),
                    (1706, 693),
                    (1723, 690),
                    (1738, 694),
                    (1747, 704),
                    (1776, 704),
                    (1776, 696),
                    (1816, 696),
                    (1818, 705),
                    (1829, 706),
                    (1829, 737),
                    (1817, 737),
                    (1815, 744),
                    (1777, 744),
                    (1777, 737),
                    (1748, 737),
                    (1739, 747),
                    (1723, 750),
                    (1706, 745),
                    (1697, 737),
                    (1657, 737),
                    (1652, 745),
                    (1614, 744),
                    (1610, 737),
                    (1150, 733),
                    (526, 731),
                    (520, 728),
                ]
            )
        ],
        255,
        cv2.LINE_AA,
    )
    layer.arm_mask = mask.astype(np.float32) / 255.0
    reveal = cv2.dilate(mask, np.ones((3, 3), np.uint8))
    patch[reveal == 0] = plate[reveal == 0]
    assert layer.arm_mask[723, 1726] == 1 and layer.arm_mask[689, 1122] == 0
    return layer


# Paths follow the two original drawings at 3x. The short variants are crops of these.
_PLUMES = (
    [
        [
            (252, 277),
            (278, 156),
            (321, 76),
            (375, 0),
            (405, 0),
            (364, 68),
            (410, 37),
            (347, 109),
            (409, 96),
            (387, 127),
            (305, 199),
            (286, 229),
        ],
        [
            (334, 372),
            (369, 252),
            (415, 184),
            (477, 128),
            (477, 171),
            (450, 193),
            (474, 183),
            (430, 227),
            (465, 203),
            (440, 240),
            (468, 244),
            (403, 289),
        ],
        [(7, 89), (72, 209), (108, 330), (133, 502), (113, 513), (85, 347), (62, 255)],
        [(175, 172), (193, 205), (225, 300), (243, 391), (239, 466), (210, 331)],
    ],
    [
        [(126, 77), (175, 112), (136, 16), (162, 13), (211, 109), (241, 270), (193, 230), (155, 171)],
        [
            (355, 292),
            (384, 126),
            (464, 0),
            (494, 0),
            (442, 91),
            (493, 50),
            (429, 143),
            (494, 108),
            (440, 176),
            (490, 158),
            (414, 231),
        ],
    ],
)


def _tips(bgr, alpha, side):
    h, w = alpha.shape
    mask = np.zeros((3 * h, 3 * w), np.uint8)
    cv2.fillPoly(mask, [np.int32(p) for p in _PLUMES[side]], 255, cv2.LINE_AA)
    allow = cv2.resize(mask, (w, h), interpolation=cv2.INTER_AREA) / 255.0
    allow = np.maximum(allow, np.clip((np.arange(h)[:, None] - 74) / 8, 0, 1))
    cut = (allow * alpha).astype(np.float32)
    tone = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    marker = cv2.inRange(tone, (78, 12, 0), (123, 255, 255))
    cut[marker > 0] = 0
    pic = cv2.inpaint(bgr, cv2.dilate(marker, np.ones((4, 4), np.uint8)), 3, cv2.INPAINT_TELEA)
    # Continue individual leaves across the two fine ruling lines at their base.
    for start, end in [(179, 184), (192, 196)]:
        for y in range(start + 1, end):
            f = (y - start) / (end - start)
            cut[y] = cut[start] * (1 - f) + cut[end] * f
            pic[y] = pic[start] * (1 - f) + pic[end] * f
    return pic, cut


def reeds(layer):
    old = layer.layers["clusters"]
    samples = [_tips(*old[i], i) for i in range(2)]
    fresh = []
    for i, (x, y) in enumerate(((0, 0), (0, 0), (2, 20), (45, 20), (18, 78), (15, 78))):
        h, w = old[i][1].shape
        bgr, alpha = samples[i % 2]
        im, a = bgr[y : y + h, x : x + w], alpha[y : y + h, x : x + w].copy()
        a *= np.clip(np.arange(h)[:, None] / 10.0, 0, 1)
        if i >= 2:
            a *= np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / 11.0, 0, 1)
        assert a.shape == (h, w) and a.max() <= 1 and a.sum() > 0.07 * a.size
        fresh.append((im.copy(), a))
    layer.layers["clusters"] = fresh
    # Integrate speed so the floating specks don't race backwards at the stop.
    motes = layer.motes
    render, dust = layer.render, layer._draw_dust_puffs

    def drift(t, **kw):
        dist, speed = layer._kinematics(t)
        delta = 0.7 * (dist - speed * t) / layer.v_sprint
        layer.motes = [(x - v * delta, y, v, p, r) for x, y, v, p, r in motes]
        return render(t, **kw)

    def release(frame, t, x, speed, opacity):
        # Ground contact at 20.05, release just after it. Match the new step clock.
        dust(frame, t - 0.172, x, speed, opacity)

    layer._draw_dust_puffs = release
    layer.render = drift
    return layer
