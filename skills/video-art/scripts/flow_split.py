"""Decode a downloaded grid once and keep its simultaneous, silent crops."""

from fractions import Fraction
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from flow_board import batch_dir, layout, prompt, read, rectangles, require, save
from media_digest import digest


def inspect(path):
    result = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_frames",
            "-show_entries",
            "stream=width,height,avg_frame_rate:stream_side_data=rotation:frame=best_effort_timestamp_time",
            "-of",
            "json",
            path,
        ]
    )
    info = json.loads(result)
    require(info.get("streams"), "No video in input")
    stream = info["streams"][0]
    require(
        not any(s.get("rotation") for s in stream.get("side_data_list", [])),
        "Normalize orientation before splitting",
    )
    fps = Fraction(stream["avg_frame_rate"])
    times = [float(x["best_effort_timestamp_time"]) for x in info["frames"]]
    require(
        fps > 0
        and len(times) > 1
        and all(
            abs((t - times[0]) * float(fps) - i) < 0.1 for i, t in enumerate(times)
        ),
        "Need a constant frame rate without gaps",
    )
    return stream["width"], stream["height"], fps, len(times)


def split(root, batch, video):
    folder = batch_dir(root, batch)
    out = folder / "cells"
    require(not out.exists(), "Cells already exist. Keep them and create a new batch.")
    board = read(folder / "layout.json")
    current = layout(
        root,
        read(root / "MotionPlan.json"),
        batch,
        board["width"],
        board["height"],
        board["seconds"],
        board["columns"],
    )
    if "start_sha256" in board:
        current["start_sha256"] = digest(folder / "start.png")
    require(
        board == current and (folder / "prompt.txt").read_text() == prompt(board),
        "Plan, image or prompt changed. Prepare a fresh batch.",
    )
    width, height, fps, frames = inspect(video)
    require(
        width * board["height"] == height * board["width"],
        "Wrong aspect ratio for grid",
    )
    require(abs(float(fps) * board["seconds"] - frames) <= 1.01, "Check grid duration")
    boxes = rectangles(width, height, board["columns"], board["rows"])
    receipt = dict(
        source_sha256=digest(video),
        layout_sha256=digest(folder / "layout.json"),
        width=width,
        height=height,
        fps=str(fps),
        frames=frames,
        cells=[],
    )
    review = {}
    with TemporaryDirectory(dir=folder) as tmp:
        work = Path(tmp) / "cells"
        work.mkdir()
        cmd = [
            "ffmpeg",
            "-hide_banner",
            "-v",
            "error",
            "-xerror",
            "-nostdin",
            "-n",
            "-i",
            str(video),
        ]
        for i, slot in enumerate(board["cells"], 1):
            l, t, r, b = boxes[i - 1]
            target = work / f"{i:02}.mp4"
            cmd.extend(
                [
                    "-map",
                    "0:v:0",
                    "-an",
                    "-sn",
                    "-dn",
                    "-map_metadata",
                    "-1",
                    "-vf",
                    f"crop={r - l}:{b - t}:{l}:{t},setsar=1",
                    "-fps_mode",
                    "passthrough",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    "-threads",
                    "1",
                    "-preset",
                    "fast",
                    "-crf",
                    "13",
                    "-movflags",
                    "+faststart",
                    str(target),
                ]
            )
            for name in slot["roles"]:
                review[name] = dict(cell=i, decision="pending", finding="")
        subprocess.run(cmd, check=True)
        for i in range(1, len(board["cells"]) + 1):
            path = work / f"{i:02}.mp4"
            l, t, r, b = boxes[i - 1]
            require(
                inspect(path) == (r - l, b - t, fps, frames),
                "Frame count, dimensions or clock changed",
            )
            receipt["cells"].append(dict(box=boxes[i - 1], sha256=digest(path)))
        require(
            receipt["source_sha256"] == digest(video), "Source changed while splitting"
        )
        save(work / "index.json", receipt)
        save(work / "review.json", review)
        work.rename(out)
    return out
