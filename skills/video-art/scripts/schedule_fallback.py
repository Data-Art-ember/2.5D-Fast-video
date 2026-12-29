"""Offline fallback. Retain the quality order and the same hard limits."""

from collections import defaultdict
from itertools import product
from math import prod


def greedy(spec, selected=None):
    """No solver needed for simple plans. Validate even when dependencies are absent."""
    groups = defaultdict(list)

    def rank(opt):
        ratings = opt.get("quality", {}).values()
        return (
            -min(ratings, default=0),
            -sum(ratings),
            opt["credits"],
            opt["time"],
            opt["mb"],
        )

    for i, j in enumerate(spec["jobs"]):
        candidates = [
            x
            for x, o in enumerate(j["options"])
            if o["time"] <= spec["deadline"]
            and o["mb"] <= spec["mb"]
            and o["credits"] <= spec["credits"]
            and o.get("disk_mb", 0) <= spec.get("disk_mb", 0)
        ]
        best = min(
            candidates or range(len(j["options"])), key=lambda x: rank(j["options"][x])
        )
        if selected is not None:
            best = selected[i]
        groups[j["group"]].append((i, best, j["options"][best]["time"]))
    loads = [0] * spec["workers"]
    picks = []
    for group in sorted(groups.values(), key=lambda rows: -sum(r[2] for r in rows)):
        w = loads.index(min(loads))
        for i, j, t in group:
            loads[w] += t
            picks.append([i, j, w])
    return dict(status="HEURISTIC", picks=sorted(picks))


def fallback(spec, receipt):
    jobs = spec["jobs"]
    limits = [range(len(j["options"])) for j in jobs]
    # Bound the search on machines without CP-SAT. Never claim optimality.
    if prod(map(len, limits)) * len(jobs) > 2048:
        return receipt(spec, greedy(spec))
    best = None
    for selected in product(*limits):
        try:
            item = receipt(spec, greedy(spec, selected))
        except ValueError:
            continue
        q = item.get("quality", {})
        rank = (
            -q.get("floor", 0),
            -q.get("sum_min", 0),
            -q.get("total", 0),
            item["credits"],
            max(item["loads"]),
        )
        if best is None or rank < best[0]:
            best = rank, item
    if best is None:
        raise ValueError(
            "No safe schedule from fallback. Check budget or enable OR-Tools."
        )
    return best[1]
