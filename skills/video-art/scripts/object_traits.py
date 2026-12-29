"""Normalize structured tags. Text cues are proposals for older inventories, never approval."""

import re
import unicodedata

from story import complete, need, rows
from videoart.effects import PHYSIKA

MATERIAL = {
    "material",
    "terrain",
    "surface",
    "stone",
    "wood",
    "tiled",
    "bronze",
    "bridge",
    "courtyard",
    "balustrade",
    "tower",
}
CLOUD = {"cloud", "cloudfall", "atmosphere", "mist"}
WIND = {"wind", "grass", "reeds", "tree", "steam", *CLOUD}
SUGGEST = {
    "wind": WIND,
    "reeds": {"reeds", "grass"},
    "clouds": CLOUD,
    "steam": {"steam"},
    "matsynth": MATERIAL,
    "synth6k": CLOUD | {"tiled", "repeat"},
    **{tag: {tag} for tag in PHYSIKA},
}
TRAITS = set(PHYSIKA) | WIND | MATERIAL | {"fixed", "repeat", "edge", "walk", "other"}
# Candidate cues for mixed objects. Keep natural language judgements with the reviewer.
CUES = {
    "reeds": ("bông lau", "cỏ lau", "đồi lau", "reeds", "plumes"),
    "grass": ("cỏ", "grass"),
    "tree": ("cành", "branches", "branch"),
    "cloudfall": ("thác mây", "cloudfall", "cloud waterfall"),
    "cloud": ("mây", "sương", "clouds", "cloud", "mist"),
    "steam": ("hơi nóng", "hơi mảnh", "hơi cà phê", "hơi nước", "steam", "steaming"),
    "wind": ("gió", "wind"),
    "wood": ("gỗ", "wood", "wooden"),
    "stone": ("đá", "stone"),
    "cloth": ("cờ phướn", "cờ bay", "vải bay", "banner", "fluttering cloth"),
    "incense": ("khói nhang", "khói hương", "incense"),
    "flame": ("ngọn lửa", "lửa đèn", "flame", "candle flame"),
    "liquid": ("dòng nước", "nước chảy", "running water", "flowing water"),
    "edge": ("miệng cốc", "miệng ly", "cổ tay", "mép áo", "cup rim", "cuff", "wrist"),
}


def inventory(root, plan):
    additions = plan.get("object_traits", {})
    excluded = plan.get("exclude_traits", {})
    need(
        isinstance(additions, dict) and isinstance(excluded, dict),
        "Use ID maps for traits",
    )
    result = {}
    for key, shot, kind, box, detail in rows(root / "Inventory.md"):
        need(key not in result, "Duplicate object " + key)
        tags = {kind}
        if key in additions:
            extra = additions[key]
            need(
                isinstance(extra, list)
                and extra
                and all(isinstance(v, str) and v in TRAITS for v in extra),
                "Check object_traits for " + key,
            )
            tags.update(extra)
        hints = set()
        if kind in PHYSIKA or kind in {
            "detail",
            "terrain",
            "mountains",
            "cascade",
            "human",
            "other",
        }:
            words = unicodedata.normalize("NFC", detail.casefold())
            for tag, patterns in CUES.items():
                if kind == "human" and tag != "edge":
                    continue
                if any(
                    re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", words)
                    for p in patterns
                ):
                    hints.add(tag)
        removed = excluded.get(key, {})
        need(
            isinstance(removed, dict)
            and set(removed) <= hints - tags
            and all(complete(reason) for reason in removed.values()),
            "Only dismiss inferred traits with reasons for " + key,
        )
        tags.update(hints - removed.keys())
        if kind == "cascade" and "cloud" in tags:
            tags.add("cloudfall")
        result[key] = (shot, tags, list(map(float, box.split(","))))
    need(
        (additions.keys() | excluded.keys()) <= result.keys(),
        "Unknown ID in object_traits",
    )
    return result
