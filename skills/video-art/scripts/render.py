"""Render workflow 3 frame(t, poses), or legacy frame(t), to a fresh MP4."""

import json
from functools import lru_cache
import argparse, sys, subprocess, os
from pathlib import Path
from tempfile import TemporaryDirectory
from multiprocessing import get_context


def rgb_frame(image, *, share=False):
    """Use a view only for synchronous writes. Workers must return owned bytes."""
    if hasattr(image, "mode"):
        if image.mode != "RGB":
            raise ValueError("Expected PIL RGB")
        return image.size, image.tobytes()
    import numpy as np

    if (
        not isinstance(image, np.ndarray)
        or image.dtype != np.uint8
        or image.ndim != 3
        or image.shape[2] != 3
    ):
        raise ValueError("Expected H x W x 3 RGB uint8")
    h, w = image.shape[:2]
    return (w, h), memoryview(np.ascontiguousarray(image)).cast(
        "B"
    ) if share else image.tobytes()


@lru_cache(maxsize=1)
def cast(data):
    return json.loads(data)


def composed(t, poses):
    from scene import frame

    scene = frame(t, poses)
    if "VIDEOART_COMPOSITE" in os.environ:
        from composite_render import apply

        return apply(Path.cwd(), os.environ["VIDEOART_COMPOSITE"], t, scene)
    return scene


def scene_frame(t):
    from scene import frame

    if "VIDEOART_TRACKS" in os.environ:
        from pose_input import draw

        return draw(composed, t, cast(os.environ["VIDEOART_TRACKS"]))
    return frame(t)


def shot(i, fps):
    return rgb_frame(scene_frame(i / fps))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("project", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--audio", type=Path)
    p.add_argument("--fps", type=int, default=60)
    p.add_argument("--seconds", type=float, default=15)
    p.add_argument(
        "--workers",
        type=int,
        default=1,
        help="frames drawn in parallel; each worker loads the scene once",
    )
    p.add_argument(
        "--one-keyframe",
        action="store_true",
        help="avoid a visible pulse at keyframes on still, detailed pictures; slower to scrub",
    )
    p.add_argument("--stage", choices=["motion", "art", "final"], default="final")
    p.add_argument(
        "--legacy",
        action="store_true",
        help="Explicit compatibility path for pre-v3 scenes",
    )
    args = p.parse_args()
    args.project = args.project.resolve()
    os.environ.pop("VIDEOART_TRACKS", None)
    os.environ.pop("VIDEOART_COMPOSITE", None)
    report = None
    plan = {}
    key = None
    limit = {"motion": 480, "art": 720, "final": 0}[args.stage]
    if limit:
        args.fps = 24
        os.environ["VIDEOART_PREVIEW_HEIGHT"] = str(limit)
    else:
        os.environ.pop("VIDEOART_PREVIEW_HEIGHT", None)
    out = args.output.resolve()
    audio = args.audio.resolve() if args.audio else None
    count = round(args.fps * args.seconds)
    if (
        args.fps <= 0
        or count < 1
        or args.workers < 1
        or out.exists()
        or out.suffix.lower() != ".mp4"
    ):
        p.error("Require positive duration and fps and a new .mp4 path")
    if audio and not audio.is_file():
        p.error("Missing audio")
    plan_path = args.project / "MotionPlan.json"
    if plan_path.exists() or plan_path.is_symlink():
        subprocess.run(
            [
                sys.executable,
                Path(__file__).resolve().with_name("preflight.py"),
                args.project.resolve(),
            ],
            check=True,
        )
        plan = json.loads(plan_path.read_text())
        if (
            "timeline" in plan
            and abs(plan["timeline"]["duration"] - args.seconds) > 1e-6
        ):
            p.error("Match --seconds to timeline duration")
        if not limit and plan.get("fps", args.fps) != args.fps:
            p.error("Match final --fps to plan")
    elif (args.project / "Prompt.md").exists():
        print(
            "Warning: legacy project without MotionPlan.json, skipping plan checks",
            file=sys.stderr,
        )
    else:
        print(
            "Standalone scene without a skill plan: no art or actor checks",
            file=sys.stderr,
        )
    if plan.get("workflow") == 3:
        from review_gate import before, fingerprint

        key = before(args.project, plan, args.stage)
        if args.stage == "final" and plan["silent"] != (audio is None):
            p.error("Match final --audio to silent in MotionPlan.json")
        if audio and audio not in [
            (args.project / f).resolve() for f in plan.get("dependencies", [])
        ]:
            p.error("Add the actual audio mix to dependencies")
        os.environ["VIDEOART_TRACKS"] = json.dumps(plan["actors"])
        if plan.get("composite"):
            os.environ["VIDEOART_COMPOSITE"] = json.dumps({
                "composite": plan["composite"], "fps": plan["fps"],
                "timeline": {"shots": [{k: s[k] for k in ("id", "end")} for s in plan["timeline"]["shots"]]},
            })
    elif args.project not in [
        Path(__file__).resolve().parents[1] / "assets" / f for f in ("demo", "lake")
    ]:
        if not args.legacy or (args.project / "Inventory.md").exists():
            p.error(
                "New films require workflow 3. For an old project only use --legacy"
            )
    with TemporaryDirectory(dir=out.parent, prefix=".videoart-") as work:
        temp = Path(work) / "render.mp4"
        probes, effects = encode(args, audio, count, limit, temp, plan)
        if key and plan.get("composite") and args.stage == "final":
            from composite_check import audit

            report = audit(args.project, plan, temp)
        if key and fingerprint(args.project, json.loads(plan_path.read_text())) != key:
            raise ValueError("Inputs changed while rendering")
        # Publish only complete files. A concurrent output must never be replaced.
        os.link(temp, out)
    if key:
        from review_gate import record

        record(args.project, args.stage, out, key, probes, effects, report)


def encode(args, audio, count, limit, out, plan):
    os.chdir(args.project)
    sys.path.insert(0, os.getcwd())

    probes = {}
    effects = {}
    if "VIDEOART_TRACKS" in os.environ:
        from pose_input import probe
        from effect_probe import measure
        from techniques import decisions

        probes = probe(composed, cast(os.environ["VIDEOART_TRACKS"]), production=True)
        effects = measure(args.project, decisions(args.project, plan), scene_frame)
    (w, h), first = rgb_frame(scene_frame(0), share=True)
    if min(w, h) < 2 or w % 2 or h % 2:
        raise ValueError("Even dimensions required")
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-n",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-r",
        str(args.fps),
        "-i",
        "-",
    ]
    if audio:
        cmd += [
            "-i",
            str(audio),
            "-map",
            "0:v",
            "-map",
            "1:a:0",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
        ]
    if limit and h > limit:
        cmd += ["-vf", f"scale=-2:{limit}:flags=lanczos"]
    if audio:
        cmd += ["-af", "apad", "-t", str(count / args.fps)]
    cmd += [
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        *(["-g", str(count), "-sc_threshold", "0"] if args.one_keyframe else []),
        "-movflags",
        "+faststart",
        str(out),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:

        def write(shots):
            for i, (size, data) in enumerate(shots, 1):
                if size != (w, h):
                    raise ValueError(f"Invalid frame {i}")
                proc.stdin.write(data)

        proc.stdin.write(first)
        del first
        if args.workers == 1:
            write(
                rgb_frame(scene_frame(i / args.fps), share=True)
                for i in range(1, count)
            )
        else:
            with get_context("spawn").Pool(
                args.workers
            ) as pool:  # bounded blocks keep memory flat
                step = args.workers * 8
                write(
                    s
                    for a in range(1, count, step)
                    for s in pool.starmap(
                        shot,
                        [(i, args.fps) for i in range(a, min(a + step, count))],
                        chunksize=2,
                    )
                )
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Encoding failed")
    return probes, effects


if __name__ == "__main__":
    main()
