"""Standalone Physika 0.4.2 presets. Units are metres, time is seconds."""

import physika as pk
from math import sin, cos


def build(k, fps=24):
    if k == "water":
        s = pk.Scene(fps=fps, substeps=3)
        domain = s.box("Tank", (3, 1.2, 2.6), position=(0, 0, 1.3))
        pool = s.box("Pool", (2.85, 1.05, 0.32), position=(0, 0, 0.2))
        tap = s.box("Tap", (0.26, 0.26, 0.21), position=(-0.9, 0, 2.3))
        s.liquid(
            domain,
            material="water",
            voxel=0.065,
            flows=[
                dict(source=pool, behavior="geometry"),
                dict(source=tap, behavior="inflow", velocity=(1.35, 0, -1.5)),
            ],
        )
        s.box("Floor", (5, 3, 0.2), position=(0, 0, -0.1), static=True)
        for j in [-1, 1]:
            s.box(
                "Side" + str(j),
                (0.2, 1.6, 2.8),
                position=(j * 1.6, 0, 1.35),
                static=True,
            )
            s.box(
                "End" + str(j),
                (3.5, 0.2, 2.8),
                position=(0, j * 0.7, 1.35),
                static=True,
            )
        s.box("Step", (0.48, 1, 0.8), position=(-0.32, 0, 0.4), static=True)
        return s
    s = pk.Scene(fps=fps)
    if k == "cloth":
        nx, ny = 10, 38
        pts = [
            (0.34 * i / nx, 0.022 * sin(i * 1.45), 1.6 - 1.54 * j / ny)
            for j in range(ny + 1)
            for i in range(nx + 1)
        ]
        tri = []
        for j in range(ny):
            for i in range(nx):
                a = j * (nx + 1) + i
                b = a + nx + 1
                tri.extend([(a, b, b + 1), (a, b + 1, a + 1)])

        def wind(t):
            return (
                1.65 + 0.85 * sin(2.1 * t) + 0.52 * cos(4.6 * t),
                0.95 * sin(3 * t + 0.33) + 0.4,
                0.16,
            )

        s.cloth(
            s.mesh("Silk", pts, tri),
            material="silk",
            pins=list(range(nx + 1)),
            wind=wind,
        )
    else:
        w = s.box("Wick", (0.01, 0.01, 0.01), static=True)
        if k == "lamp":
            s.fire(
                w,
                material="candle",
                voxel=0.005,
                wind_x=0.09,
                turbulence=0.31,
                amount=2.0,
            )
        else:
            s.fire(
                w,
                material="wood",
                voxel=0.048,
                wind_x=0.51,
                turbulence=0.72,
                amount=0.35,
            )
    return s
