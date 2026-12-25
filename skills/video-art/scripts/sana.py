"""Generate a silent motion reference from a generic text description only."""

import json, subprocess, shutil, tempfile, hashlib
from pathlib import Path

SPACE = "Efficient-Large-Model/SANA-Video-2.5"


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def generate(prompt):
    from gradio_client import Client

    with tempfile.TemporaryDirectory() as tmp:
        client = Client(SPACE, download_files=tmp)
        result = client.predict(
            prompt, 5, 8, 42, False, "landscape", "tae", api_name="/generate"
        )
        video = result[0]
        if isinstance(video, dict):
            video = video["video"]
        yield video


def ensure(folder, actor):
    prompt = actor["sana_prompt"].strip()
    if len(prompt) < 20:
        raise ValueError("Specify action, viewpoint and limb visibility for SANA")
    key = hashlib.sha256((SPACE + prompt).encode()).hexdigest()
    dest = Path(folder) / ".sana" / key
    dest.mkdir(parents=True, exist_ok=True)
    video = dest / "reference.mp4"
    receipt = dest / "result.json"
    if (
        video.exists()
        and receipt.exists()
        and json.loads(receipt.read_text())["sha256"] == digest(video)
    ):
        return video
    try:
        for src in generate(prompt):
            temp = dest / "pending.mp4"
            subprocess.run(
                [
                    "ffmpeg",
                    "-v",
                    "error",
                    "-xerror",
                    "-y",
                    "-i",
                    src,
                    "-map",
                    "0:v:0",
                    "-an",
                    "-c:v",
                    "copy",
                    temp,
                ],
                check=True,
            )
            subprocess.run(
                ["ffmpeg", "-v", "error", "-xerror", "-i", temp, "-f", "null", "-"],
                check=True,
            )
            if temp.stat().st_size < 1024:
                raise ValueError("Empty SANA response")
            temp.replace(video)
            receipt.write_text(
                json.dumps(dict(space=SPACE, prompt=prompt, sha256=digest(video)))
            )
        return video
    except Exception as exc:
        (dest / "failure.txt").write_text(type(exc).__name__)
        raise RuntimeError(
            "SANA required. Check gradio_client, quota and Space availability. No fallback."
        ) from exc


def resolve(folder, plan):
    missing = []
    for actor in plan["actors"]:
        if not actor.get("sources") or actor.get("sana_prompt"):
            if not actor.get("sana_prompt"):
                raise ValueError(
                    "Agent must supply generic sana_prompt before requesting external motion"
                )
            path = ensure(folder, actor)
            if actor.get("reference_sha256") != digest(path) or not actor.get(
                "sources"
            ):
                missing.append(str(path))
            else:
                import numpy as np

                with np.load(
                    Path(folder) / actor["sources"][0], allow_pickle=False
                ) as track:
                    if str(track["source_sha256"]) != digest(path):
                        raise ValueError(
                            "Track was not extracted from the reviewed SANA clip"
                        )
    if missing:
        raise ValueError(
            "Inspect and extract motion, record reference_sha256: " + str(missing)
        )


if __name__ == "__main__":
    import sys

    root = Path(sys.argv[1])
    resolve(root, json.loads((root / "MotionPlan.json").read_text()))
