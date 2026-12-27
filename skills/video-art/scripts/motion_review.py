"""Offline shot notes with consecutive frames and film-time links."""

import math
import os
from base64 import b64encode
from html import escape
from urllib.parse import quote

import cv2 as cv
from motion_measure import box_at, region, video

STYLE = """
:root{color-scheme:dark}body{background:#101210;color:#f3eee3;font:16px/1.5 system-ui;margin:auto;padding:3vw;max-width:960px}
h1{font:normal clamp(28px,4vw,46px) Georgia}article{margin:1em 0;background:#1c201e;padding:1em;border-radius:14px}
a{color:#ebc994}small,p{color:#c3cac4}.strip{display:flex;gap:3px;overflow:hidden;border-radius:7px}
img{width:19.6%;object-fit:contain;max-height:19vh}svg{vertical-align:middle}strong{color:#b5dbc2}.warn{color:#ffbd96}
button{font:inherit;color:inherit;background:#303730;padding:.5em 1em;border:none;border-radius:12px;cursor:pointer}
body.filter .ok{display:none}summary{cursor:pointer}details{margin-top:.7em}
"""
LABEL = {
    "pass": "Trong ngưỡng",
    "fail": "Lệch kế hoạch",
    "review": "Chưa đủ bằng chứng",
}
REASONS = {
    "above maximum": "Cao hơn mức dự kiến",
    "below minimum": "Thấp hơn mức dự kiến",
    "wrong or unstable direction": "Hướng chưa ổn định hoặc sai hướng",
    "speed peak": "Có đoạn quá nhanh",
    "insufficient tracking or missing frames": "Chưa theo dõi đủ điểm hoặc thiếu hình",
    "incomplete burst": "Đoạn phim thiếu hình",
}


def arrow(v):
    if not v or not math.hypot(*v):
        return "—"
    angle = math.degrees(math.atan2(v[1], v[0]))
    return f'<svg width="38" height="38" viewBox="-20 -20 40 40"><path transform="rotate({angle})" d="M-15 0H15L8 -6M15 0L8 6" fill="none" stroke="currentColor" stroke-width="2"/></svg>'


def strip(cap, c, r):
    if "frame" not in r:
        idx = round(c["window"][0] * r["fps"])
    else:
        idx = r["frame"]
    fps = r["fps"]
    start = max(math.ceil(c["window"][0] * fps), idx - 2)
    stop = min(math.ceil(c["window"][1] * fps), start + 5)
    start = max(math.ceil(c["window"][0] * fps), stop - 5)
    cap.set(cv.CAP_PROP_POS_FRAMES, start)
    images = []
    for f in range(start, stop):
        ok, frame = cap.read()
        if not ok:
            break
        # Preserve context around tiny props, e.g. a cup under a steam probe.
        x, y, right, bottom = box_at(c, f / fps)
        px, py = min(right - x, 0.045), min(bottom - y, 0.07)
        patch = region(
            frame,
            [max(0, x - px), max(0, y - py), min(1, right + px), min(1, bottom + py)],
        )
        h, w = patch.shape[:2]
        if min(h, w) < 1:
            break
        scale = min(280 / w, 210 / h)
        pic = cv.resize(patch, (max(1, round(w * scale)), max(1, round(h * scale))))
        encoded = b64encode(cv.imencode(".jpg", pic)[1]).decode()
        images.append(
            f'<img alt="Hình {f}" title="{f / fps:.3f} s" src="data:image/jpeg;base64,{encoded}">'
        )
    return '<div class="strip">' + "".join(images) + "</div>"


def page(out, film, report, checks):
    source = quote(os.path.relpath(film, out.parent))
    results = report["results"]
    n = sum(s["status"] != "pass" for s in results)
    body = [
        f"""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Kiểm tra chuyển động</title><style>{STYLE}</style><body>
    <small>VIDEO ART　/　{escape(report["mode"].upper())}　/　{escape(report["stage"])}</small>
    <h1>Kiểm tra chuyển động</h1><p>{n} trong {len(results)} phép đo cần xem lại. Mỗi dải hiển thị các hình liên tiếp.
    Bấm vào thời gian để xem đoạn phim gốc ở tốc độ thật.</p>
    <button aria-pressed="false" onclick="this.setAttribute('aria-pressed',document.body.classList.toggle('filter'))">Chỉ hiện vùng cần xem lại</button>"""
    ]
    with video(film) as cap:
        for c, r in zip(checks, results, strict=True):
            label = escape(f"{r['shot']} · {r['id']} · {r['role']}")
            ok = r["status"] == "pass"
            unit = {
                "coverage": "tỉ lệ vùng sáng",
                "reference": "mức sáng",
                "appearance": "độ đổi hình",
            }.get(c["test"], "px/s ở 1080p")
            a, b = c["window"]
            extra = ""
            if "direction" in c:
                extra = (
                    f"Kế hoạch {arrow(c['direction'])} Đã đo {arrow(r.get('vector'))}"
                )
            reason = " · ".join(
                REASONS.get(msg, msg) for msg in r["reason"].split(", ")
            )
            body.append(f"""<article class="{"ok" if ok else ""}"><strong class="{"ok" if ok else "warn"}">{LABEL[r["status"]]}</strong>
            　{label}　<a href="{source}#t={a},{b}">{r["time"]:.2f} s ↗</a>
            <p>{extra} {c["test"]} · {r.get("value", "—")} {unit} · Khoảng dự kiến {c["limits"][0]} – {c["limits"][1]}</p>
            {strip(cap, c, r)}<small>{r["pairs"]}/{r["expected"]} mẫu đủ dữ liệu　{escape(reason)}</small></article>""")
    for name, reason in report.get("manual", {}).items():
        body.append(f"<p>Cần xem trực tiếp · {escape(name)} · {escape(reason)}</p>")
    out.write_text("".join(body) + "</body></html>")
