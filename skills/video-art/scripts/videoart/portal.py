"""Aperture and foreground share exactly one perspective projection."""
import cv2 as cv
import numpy as np
from .camera import sample
from .light import exposure

def reveal(front, outside, opening, maps, *, visibility=1, stops=0, spill=.2):
    if front.shape[:2]!=opening.shape or maps[0].shape!=outside.shape[:2]:
        raise ValueError('Opening follows source, exterior follows output')
    a=np.clip(cv.remap(np.float32(opening),*maps,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)*visibility,0,1).astype('f')
    inside=sample(front,maps)
    if not np.any(a):return inside
    bg=exposure(outside,stops)
    result=cv.blendLinear(inside,bg,1-a,a)
    if not spill:return result
    h,w=a.shape
    glow=cv.resize(cv.GaussianBlur(cv.resize(a*(cv.cvtColor(bg,cv.COLOR_RGB2GRAY)/255),
          (max(1,w//8),max(1,h//8))),(0,0),max(.5,w/320)),(w,h))
    return np.uint8(result+(255-result)*(glow*(1-a)*np.clip(spill,0,1))[:,:,None])
