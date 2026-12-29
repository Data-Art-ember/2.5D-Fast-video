from test_flow_grid import person, batch
from flow_key import generate
from flow_solo import key
from flow_split import inspect, split
from PIL import Image
import numpy as np
import subprocess
import pytest


@pytest.mark.parametrize("screen", ["green", "blue"])
def test_solo(tmp_path, screen):
    im = Image.new("RGBA", (80, 100))
    im.paste((185, 43, 26, 255), (20, 10, 60, 90))
    im.save(tmp_path / "red.png")
    a = person(1)
    a["flow"].update(screen=screen, frame="red.png")
    with pytest.raises(ValueError, match="dedicated"):
        second = person(2)
        second["flow"]["frame"] = "red.png"
        batch(tmp_path, [a, second])
    folder = batch(tmp_path, [a])
    start = folder / "start.png"
    rgb = np.asarray(Image.open(start))
    mask = key(rgb, screen)
    assert 67 <= np.any(mask, axis=1).sum() <= 71
    assert screen in (folder / "prompt.txt").read_text()
    src = tmp_path / "take.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-loop",
            "1",
            "-framerate",
            "24",
            "-i",
            start,
            "-t",
            "1",
            "-pix_fmt",
            "yuv420p",
            src,
        ],
        check=True,
    )
    split(tmp_path, "walk", src)
    out = tmp_path / "mask.mkv"
    assert not generate(folder / "cells/01.mp4", out, screen)
    assert inspect(out) == inspect(src)
