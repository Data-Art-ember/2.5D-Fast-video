"""Compare each planned actor box to the same region in the encoded film."""

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps
from story import need, rows
from videoart.footage import footage


def panel(image, box, width=338, height=182):
    if box:
        x, y, r, b = box
        need(0 <= x < r <= 1 and 0 <= y < b <= 1, "Bad actor box")
        w, h = image.size
        cx, cy = (x + r) * w / 2, (y + b) * h / 2
        half = max(24, (r - x) * w * 0.9, (b - y) * h * 0.8 * width / height)
        dy = half * height / width
        image = image.crop(
            (max(0, cx - half), max(0, cy - dy), min(w, cx + half), min(h, cy + dy))
        )
    return ImageOps.contain(image, (width, height), Image.Resampling.LANCZOS)


def pages(root, film, font=None):
    d = json.loads((root / "MotionPlan.json").read_text())
    by_id = {k: shot for k, shot, *_ in rows(root / "Inventory.md")}
    clip = footage(film)
    fps = clip.fps
    shots = d["timeline"]["shots"]
    need(
        abs(clip.frames - shots[-1]["end"] * fps) <= 1,
        "Use a full length film aligned with the plan",
    )

    def face(px):
        return (
            ImageFont.truetype(str(font), px)
            if font
            else ImageFont.load_default(size=px)
        )

    title, label, small = face(34), face(21), face(17)
    start = 0
    for s in shots:
        code = str(s["id"])
        actors = [a for a in d["actors"] if by_id[a["id"]] == code]
        with Image.open(root / s["image"]) as image:
            original = image.convert("RGB")
        for i in range(0, len(actors), 5):
            batch = actors[i : i + 5]
            sheet = Image.new("RGB", (1610, 400 + 226 * len(batch)), "#faf8f2")
            draw = ImageDraw.Draw(sheet)
            name = f"{code}   /   {start:g} – {s['end']:g} s"
            if len(actors) > 5:
                name += f"      {i // 5 + 1}/{math.ceil(len(actors) / 5)}"
            draw.text((42, 32), name, fill="#152d36", font=title)
            info = (
                "Khung theo hồ sơ · Không tự bám người"
                if font
                else "Fixed plan regions, no automatic tracking"
            )
            draw.text((1570, 44), info, anchor="ra", fill="#38535a", font=label)
            captions = (
                ["Ảnh kế hoạch", "Đầu", "Giữa", "Cuối"]
                if font
                else ["Plan", "Early", "Middle", "Late"]
            )
            for j, cap in enumerate(captions):
                draw.text(
                    (174 + 356 * j + 169, 100),
                    cap,
                    anchor="ma",
                    fill="#38535a",
                    font=label,
                )
            for line, a in enumerate(
                [dict(id=code, start=start, end=s["end"]), *batch]
            ):
                top = 143 + line * 226
                box = a.get("box")
                first = math.ceil(a["start"] * fps - 1e-8)
                last = math.ceil(a["end"] * fps - 1e-8) - 1
                need(0 <= first <= last < clip.frames, "No film samples for " + a["id"])
                draw.text((32, top + 80), a["id"], fill="#152d36", font=small)
                for j, part in enumerate([None, 0.1, 0.5, 0.9]):
                    left = 174 + j * 356
                    if part is None:
                        frame = original
                    else:
                        idx = first + round((last - first) * part)
                        frame = Image.fromarray(clip.read(idx))
                        draw.text(
                            (left + 169, top + 185),
                            f"{idx / fps:.2f} s",
                            anchor="ma",
                            fill="#38535a",
                            font=small,
                        )
                    crop = panel(frame, box)
                    sheet.paste(
                        crop,
                        (
                            left + (338 - crop.width) // 2,
                            top + (182 - crop.height) // 2,
                        ),
                    )
            yield sheet
        start = s["end"]


def export(root, film, output, font=None):
    need(output.suffix.lower() == ".pdf" and not output.exists(), "Choose a new PDF")
    images = pages(root, film, font)
    first = next(images, None)
    need(first is not None, "No actors")
    first.save(
        output, "PDF", save_all=True, append_images=images, quality=92, resolution=150
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project", type=Path)
    p.add_argument("film", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--font", type=Path, help="TTF with Vietnamese glyphs")
    args = p.parse_args()
    export(args.project, args.film, args.output, args.font)
