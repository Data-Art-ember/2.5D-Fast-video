"""Local shot decisions. No network, publishing, model calls or credit usage."""

from pathlib import Path

import cv2 as cv
import numpy as np


def choice(
    *, clear, moving, kind="human", code_only=False, offline=False, has_take=False
):
    """Which performance to seek, not an instruction to upload anything."""
    if kind != "human" or moving is not True:
        return "code"
    if clear is not True or code_only:
        return "gnm_or_code"
    if has_take:
        return "isolated_take"
    return "gnm_or_code" if offline else "flow_cutout"


def is_pencil(plan):
    return any(key.startswith("pencil-") for key in plan.get("styles", {}))


def drawn_only(plan):
    return plan.get("code_only", False) or (
        is_pencil(plan) and plan.get("pencil_composite") is not True
    )


def isolated(actor):
    return (actor.get("driver") == "plate" and bool(actor.get("motion_file"))
            and actor.get("plate_layout") in ("packed", "matte"))


def route(actor, plan):
    if actor.get("driver") == "pencil":
        return "code"
    if isolated(actor) and not drawn_only(plan):
        # An attached take uses local pixels, including permitted non-human footage.
        # validate() still checks Flow eligibility, the matte and code-only restrictions.
        return "isolated_take"
    spec = actor.get("flow", actor)
    return choice(
        clear=spec.get("clear") is True and actor.get("clear", True) is True,
        moving=spec.get("moving") is True and actor.get("moving", True) is True,
        kind=actor["kind"],
        offline=plan.get("offline", False),
        code_only=drawn_only(plan),
        has_take=bool(actor.get("motion_file") or actor.get("has_take")),
    )


def eligible(actor):
    info = actor.get("flow", actor)
    return (
        isinstance(info, dict)
        and actor.get("kind") == "human"
        and info.get("clear") is True
        and info.get("moving") is True
        and actor.get("clear", True) is True
        and actor.get("moving", True) is True
    )


def validate(root, plan, actor):
    """Existing explicit legacy plates still play. New B shots require isolation."""
    if drawn_only(plan) and actor.get("driver") == "plate":
        raise ValueError("Code-only plans cannot include video pixels")
    if actor.get("driver") == "pencil":
        if (not is_pencil(plan) or "flow" in actor
                or actor.get("origin") == "flow" or actor.get("motion_file")):
            raise ValueError("Pencil joints need a pencil style and a local points track")
    if "flow" in actor or actor.get("origin") == "flow":
        if not eligible(actor):
            raise ValueError(
                "Flow requires a clearly visible moving person: " + actor["id"]
            )
    tracked = actor.get("driver", "track") in ("track", "hybrid", "pencil")
    if (plan.get("motion_policy") == "B" or actor.get("origin") == "flow") and actor[
        "kind"
    ] == "human":
        if not tracked and not eligible(actor):
            raise ValueError("Use GNM or code for static, small or unclear roles")
        if not tracked and actor.get("plate_layout") not in ("packed", "matte"):
            raise ValueError("B needs an isolated performance, not the full clip")
        if actor.get("flow") and tracked and actor.get("measure_only") is not True:
            raise ValueError("Declare measure_only for a requested Flow rig")
    layout = actor.get("plate_layout")
    if layout is None:
        return
    if tracked or layout not in ("packed", "matte"):
        raise ValueError("Invalid isolated plate layout")
    from .footage import footage

    clip = footage(root / actor["motion_file"])
    if layout == "matte":
        name = actor.get("matte_file", "")
        if (
            not name
            or Path(name).is_absolute()
            or not (root / name).resolve().is_relative_to(root.resolve())
        ):
            raise ValueError("Supply a project-local matte_file")
        mask = footage(root / name)
        if (
            mask.frames != clip.frames
            or abs(mask.fps - clip.fps) > 0.001
            or mask.read(0).shape != clip.read(0).shape
        ):
            raise ValueError("Matte size, duration or fps mismatch")
    visible = False
    for i in sorted({0, clip.frames // 2, clip.frames - 1}):
        image = clip.read(i)
        packed = image if layout == "packed" else isolate(image, mask.read(i))
        rgba = unpack(packed)
        alpha = rgba[:, :, 3]
        if np.min(alpha) > 8:
            raise ValueError("Check opaque matte: " + actor["id"])
        visible |= bool(np.max(alpha) >= 16)
    if not visible:
        raise ValueError("Check empty matte: " + actor["id"])


def isolate(rgb, matte):
    if matte.ndim == 3:
        matte = cv.cvtColor(matte, cv.COLOR_RGB2GRAY)
    if matte.shape != rgb.shape[:2] or matte.dtype != np.uint8 or rgb.dtype != np.uint8:
        raise ValueError("Expected matching 8-bit image and matte")
    a = cv.cvtColor(matte, cv.COLOR_GRAY2RGB)
    return np.hstack((cv.multiply(rgb, a, scale=1 / 255), a))


def unpack(packed):
    """Return premultiplied RGBA. Never multiply this RGB by alpha twice."""
    if packed.dtype != np.uint8 or packed.shape[1] % 2 or packed.shape[2:] != (3,):
        raise ValueError("Expected side-by-side color and alpha")
    rgb, a = np.split(packed, 2, axis=1)
    if np.max(cv.subtract(rgb, a)) > 5 or np.ptp(a, axis=2).max() > 5:
        raise ValueError("Unmasked background or wrong alpha channel")
    return np.dstack((rgb, a[:, :, 0]))
