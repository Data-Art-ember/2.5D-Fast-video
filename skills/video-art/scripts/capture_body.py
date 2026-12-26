"""Offline solve once. Keep decoder time and fail on gaps rather than compress time."""

from pathlib import Path
from media_digest import digest
import argparse
import numpy as np
from videoart.body_motion import channels
from videoart.retarget import retarget, VERSION


def capture(video, model, crop, start, end, stride):
    import cv2 as cv
    import mediapipe as mp
    from mediapipe.tasks.python import vision as v

    cap = cv.VideoCapture(str(video))
    fps = cap.get(cv.CAP_PROP_FPS)
    l, r = crop
    if not (fps > 0 and 0 <= l < r <= 1 and 0 <= start < end and stride > 0):
        raise ValueError("Invalid video, crop or frame range")
    opt = v.PoseLandmarkerOptions(
        running_mode=v.RunningMode.VIDEO,
        min_pose_detection_confidence=0.3,
        base_options=mp.tasks.BaseOptions(model_asset_path=str(model)),
    )
    rows, times = [], []
    try:
        with v.PoseLandmarker.create_from_options(opt) as pose:
            for j in range(end):
                ok, f = cap.read()
                if not ok:
                    raise ValueError(
                        f"Missing frame {j}. Check --end against the source"
                    )
                if j < start or ((j - start) % stride and j != end - 1):
                    continue
                im = cv.cvtColor(
                    f[:, int(l * f.shape[1]) : int(r * f.shape[1])], cv.COLOR_BGR2RGB
                )
                res = pose.detect_for_video(
                    mp.Image(image_format=mp.ImageFormat.SRGB, data=im),
                    int(1000 * j / fps),
                )
                if not res.pose_world_landmarks:
                    raise ValueError(f"Missing pose at frame {j}. Recrop or trim")
                times.append(j / fps)
                rows.append(
                    [[p.x, p.y, p.z, p.visibility] for p in res.pose_world_landmarks[0]]
                )
    finally:
        cap.release()
    return np.asarray(rows), np.asarray(times)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for key in ("video", "model", "output"):
        p.add_argument(key, type=Path)
    p.add_argument("--crop", nargs=2, type=float, default=(0, 1))
    p.add_argument("--start", type=int, default=0)
    p.add_argument("--end", type=int, required=True)
    p.add_argument("--stride", type=int, default=2)
    p.add_argument("--arms-only", action="store_true")
    p.add_argument(
        "--trim", type=int, nargs=2, help="sample range after tracking, end exclusive"
    )
    a = p.parse_args()
    if a.output.exists() or a.output.is_symlink():
        p.error("Output already exists: " + str(a.output))
    pts, t = capture(a.video, a.model, a.crop, a.start, a.end, a.stride)
    if a.trim and not 0 <= a.trim[0] < a.trim[1] <= len(t):
        p.error("Invalid --trim sample range")
    sl = slice(*a.trim) if a.trim else slice(None)
    xyz = retarget(pts[sl], legs=not a.arms_only)
    with a.output.open("xb") as f:
        np.savez_compressed(
            f,
            source_sha256=digest(a.video),
            source_span=t[sl][[0, -1]],
            source_crop=a.crop,
            time=t[sl],
            xyz=xyz,
            solver=VERSION,
            world=pts[sl],
            signals=channels(xyz),
            legs=not a.arms_only,
        )
