"""Plan one simultaneous split-screen take. Nothing here contacts a service."""

import json
import math
from pathlib import Path
import re

from PIL import Image, ImageOps
from media_digest import digest


def require(condition, message):
    if not condition:
        raise ValueError(message)


def local(root, name):
    path = Path(name)
    require(
        not path.is_absolute()
        and (root / path).resolve().is_relative_to(root.resolve()),
        "Expected a project-local path",
    )
    return root / path


def batch_dir(root, batch):
    require(
        isinstance(batch, str)
        and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}", batch),
        "Invalid batch name",
    )
    return local(root, "Flow/" + batch)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def request(root, actor):
    from videoart.casting import eligible

    require(
        eligible(actor),
        "Only clearly visible moving people can use Flow: " + actor["id"],
    )
    if "driver" not in actor:
        actor.update(driver="plate", plate_layout="matte")
    spec = actor["flow"]
    require(
        actor.get("driver") in ("plate", "track", "hybrid"),
        "Choose a driver for " + actor["id"],
    )
    require(
        type(spec.get("cell")) is int and spec["cell"] >= 1,
        "Use a positive cell number",
    )
    prompt = spec.get("prompt")
    require(
        isinstance(prompt, str)
        and len(prompt.strip()) >= 12
        and len(prompt.splitlines()) == 1,
        "Describe one visible performance on one line",
    )
    result = dict(prompt=prompt.strip())
    if "frame" in spec:
        result.update(
            frame=spec["frame"], frame_sha256=digest(local(root, spec["frame"]))
        )
    if "screen" in spec:
        from flow_solo import COLORS

        require(
            spec["screen"] in COLORS and "frame" in spec and actor["driver"] == "plate",
            "V10 needs green or blue, an RGBA frame and plate",
        )
        result["screen"] = spec["screen"]
    return result


def collect(root, plan, batch, seconds):
    from videoart.casting import drawn_only

    require(plan.get("workflow") == 3, "Use Workflow 3")
    cells, ids = {}, set()
    inventory = None
    if (root / "Inventory.md").is_file():
        from story import rows

        inventory = {key: kind for key, _, kind, *_ in rows(root / "Inventory.md")}
    for actor in plan["actors"]:
        flow = actor.get("flow", {})
        require(isinstance(flow, dict), "Expected a Flow assignment")
        if flow.get("batch") != batch:
            continue
        name = actor["id"]
        require(name not in ids and name, "Duplicate or empty actor ID")
        require(
            inventory is None or inventory.get(name) == "human",
            "Only human motion IDs in the current inventory: " + name,
        )
        ids.add(name)
        require(
            not plan.get("offline") and not drawn_only(plan),
            "Use a local performance in offline or code-only mode",
        )
        if plan.get("motion_policy") == "B" and actor.get("driver", "plate") != "plate":
            require(
                actor.get("measure_only") is True, "Declare measure_only for Flow rig"
            )
        info = request(root, actor)
        cell = flow["cell"]
        if actor["driver"] == "plate":
            rate = actor.get("rate", 1)
            require(
                0 < (actor["end"] - actor["start"]) * rate <= seconds + 1e-8,
                "Plate too short for "
                + name
                + ". Split the action or plan a longer take.",
            )
        slot = cells.setdefault(cell, dict(request=info, roles={}))
        require(
            slot["request"] == info, "A shared cell needs the same prompt and frame"
        )
        slot["roles"][name] = actor["driver"]
    require(
        cells and sorted(cells) == list(range(1, len(cells) + 1)),
        "Select a batch with consecutive cells starting at 1",
    )
    slots = [cells[i] for i in sorted(cells)]
    require(
        len({"frame" in s["request"] for s in slots}) == 1,
        "Supply all start frames or none",
    )
    if any("screen" in s["request"] for s in slots):
        require(
            len(slots) == 1 and len(ids) == 1,
            "Use one dedicated V10 batch per performance",
        )
    return slots


def rectangles(w, h, cols, rows):
    # All edges are even for 4:2:0, including when 1280 is divided into thirds.
    def ticks(length, n):
        return [2 * round(i * length / (2 * n)) for i in range(n + 1)]

    xs, ys = ticks(w, cols), ticks(h, rows)
    margin = max(2, 2 * round(min(w, h) / 360)) if cols * rows > 1 else 0
    require(
        w % 2 == h % 2 == 0
        and w // cols >= 2 * margin + 16
        and h // rows >= 2 * margin + 16,
        "Invalid grid size",
    )
    return [
        [l + margin, t + margin, r - margin, b - margin]
        for t, b in zip(ys, ys[1:])
        for l, r in zip(xs, xs[1:])
    ]


def layout(root, plan, batch, width, height, seconds, columns=None):
    require(type(seconds) is int and seconds > 0, "Expected a positive duration")
    cells = collect(root, plan, batch, seconds)
    n = len(cells)
    if columns is None:
        across = 4 if n == 8 else math.ceil(math.sqrt(n))
        columns = across if width >= height else math.ceil(n / across)
    require(1 <= columns <= n, "Invalid column count")
    rows = math.ceil(n / columns)
    boxes = rectangles(width, height, columns, rows)
    for index, slot in enumerate(cells):
        slot["box"] = boxes[index]
    return dict(
        batch=batch,
        width=width,
        height=height,
        seconds=seconds,
        columns=columns,
        rows=rows,
        cells=cells,
    )


def prompt(board):
    cols, rows, cells = board["columns"], board["rows"], board["cells"]
    text = [
        f"One continuous {board['seconds']}-second video. Fixed camera, natural real-time motion."
    ]
    req = cells[0]["request"]
    if "screen" in req:
        text.extend(
            [
                f"Uniform seamless chroma {req['screen']} from first to last frame. No floor, shadows, scenery, camera movement, cuts, text or music.",
                "Preserve the full subject, identity, clothing, lighting, scale and artwork style. Keep feet, fingers, hair, fabric and props fully inside with generous margins.",
                req["prompt"],
            ]
        )
        return " ".join(text)
    if len(cells) > 1:
        text.append(
            f"Static split screen, {cols} equal columns and {rows} equal rows from the first frame to the last. "
            "All panels play simultaneously. Keep the thin dark separators perfectly still. "
            "No cuts, zoom, panel changes, crossing borders or synchronized gestures."
        )
    if "frame" in cells[0]["request"]:
        text.append(
            "Preserve the start frame's composition, people, wardrobe, light and backgrounds."
        )
    text.append(
        "Keep each person, visible limbs, props and contact shadows inside their own frame. No labels, dialogue or music."
    )
    for i in range(cols * rows):
        action = (
            cells[i]["request"]["prompt"]
            if i < len(cells)
            else "Empty dark panel. Keep still."
        )
        pos = f"Row {i // cols + 1}, column {i % cols + 1}. " if len(cells) > 1 else ""
        text.append(pos + action)
    return "\n".join(text) + "\n"


def prepare(root, batch, width, height, seconds, columns=None):
    out = batch_dir(root, batch)
    board = layout(
        root, read(root / "MotionPlan.json"), batch, width, height, seconds, columns
    )
    start = None
    if "frame" in board["cells"][0]["request"]:
        start = Image.new("RGB", (width, height), (24, 24, 24))
        for slot in board["cells"]:
            l, t, r, b = slot["box"]
            with Image.open(local(root, slot["request"]["frame"])) as im:
                if "screen" in slot["request"]:
                    from flow_solo import start as solo

                    start = solo(
                        ImageOps.exif_transpose(im),
                        (width, height),
                        slot["request"]["screen"],
                    )
                    break
                sample = ImageOps.contain(
                    ImageOps.exif_transpose(im).convert("RGB"),
                    (r - l, b - t),
                    Image.Resampling.LANCZOS,
                )
            start.paste(
                sample, ((l + r - sample.width) // 2, (t + b - sample.height) // 2)
            )
    out.mkdir(parents=True, exist_ok=False)
    if start:
        start.save(out / "start.png")
        board["start_sha256"] = digest(out / "start.png")
    (out / "prompt.txt").write_text(prompt(board), encoding="utf-8")
    save(out / "layout.json", board)
    return out
