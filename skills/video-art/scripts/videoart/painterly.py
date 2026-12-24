"""Match a foreground to a reference swatch in Lab. Preserve alpha separately."""
import cv2 as cv
import numpy as np

def match(rgb,alpha,swatch,strength=.4):
    mask=np.asarray(alpha)>.5
    if not mask.any() or not 0<=strength<=1:
        raise ValueError("Check mask and strength")
    lab=cv.cvtColor(rgb,cv.COLOR_RGB2LAB).astype(float)
    ref=cv.cvtColor(swatch,cv.COLOR_RGB2LAB).reshape(-1,3)
    src=lab[mask]
    gain=np.clip(ref.std(0)/np.maximum(src.std(0),1),.75,1.25)
    target=(lab-src.mean(0))*gain+ref.mean(0)
    out=cv.cvtColor(np.clip(lab+strength*(target-lab),0,255).round().astype('uint8'),cv.COLOR_LAB2RGB)
    return np.where((np.asarray(alpha)>0)[...,None],out,rgb) if strength else rgb.copy()
