"""Bake a local probe without retaining the raw simulation."""

import argparse
import shutil
import tempfile
from pathlib import Path
import numpy as np
from physika_scene import build
from physika_export import extract


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("preset", choices=["cloth", "lamp", "incense", "water"])
    cli.add_argument("output", type=Path)
    cli.add_argument("--frames", type=int, default=12)
    cli.add_argument(
        "--fps", type=int, default=24, help="Use delivery fps, especially for water"
    )
    a = cli.parse_args()
    p, k, n = a.output, a.preset, a.frames
    if (
        not 1 <= a.fps <= 120
        or not 4 <= n <= max(192, 8 * a.fps)
        or p.suffix != ".npz"
        or p.exists()
    ):
        cli.error("Use 1–120 fps, 4 to max(192, 8*fps) frames and a new .npz path")
    p.parent.mkdir(parents=True, exist_ok=True)
    if (
        shutil.disk_usage(p.parent).free
        < (512 + n * (1 if k == "cloth" else 48)) * 2**20
    ):
        cli.error("Insufficient temporary space. Reduce --frames.")
    with tempfile.TemporaryDirectory(dir=p.parent) as d:
        take = build(k, fps=a.fps).bake(str(Path(d) / "probe.vsim"), frames=n)
        report = take.inspect().get("report") or {}
        print(k, report.get("warnings", []))
        if report.get("ok") is False or report.get("gas_skipped"):
            raise RuntimeError(str(report))
        data = extract(take, k, n)
        if not data or not all(np.isfinite(x).all() for x in data.values()):
            raise ValueError("Missing or invalid simulation")
        if k == "water":
            frames = {key.split("_")[0] for key in data if key.startswith("v")}
            if (
                len(frames) < 2
                or len(
                    {
                        v.reshape(-1)[:64].tobytes()
                        for key, v in data.items()
                        if key.startswith("v")
                    }
                )
                < 2
            ):
                raise ValueError("Check water motion")
        else:
            field = next(iter(data.values()))
            if np.array_equal(field.min(0), field.max(0)):
                raise ValueError("Static output. Check backend and duration.")
        tmp = Path(d) / "output.npz"
        np.savez_compressed(tmp, preset=k, fps=a.fps, frames=n, **data)
        p.hardlink_to(tmp)
        print(p, p.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
