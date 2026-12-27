"""Example scene.py. Put your own approved 16:9 still at river.png. See pencil-hybrid.md."""
import cv2 as cv
import numpy as np

from videoart.hybrid import SideView
from videoart.summer.surfaces import prepare_paper_overlay, apply_paper_harmony

WIDTH, HEIGHT = 960, 540
back = cv.resize(cv.imread("river.png"), (WIDTH, HEIGHT), interpolation=cv.INTER_AREA)
paper = prepare_paper_overlay(WIDTH, HEIGHT)
actor = SideView("walk.npz", scale=.47)


def isolate(name, t, points):
    layer = np.full((288, 368, 3), [214, 234, 245], np.uint8)
    actor.paint(layer, t, points, (132, 262))
    return cv.cvtColor(layer, cv.COLOR_BGR2RGB)


def frame(t, poses):
    bgr = back.copy()
    if "walker" in poses:
        actor.paint(bgr, t, poses["walker"], (.28*WIDTH, .87*HEIGHT))
    return cv.cvtColor(apply_paper_harmony(bgr, paper), cv.COLOR_BGR2RGB)
