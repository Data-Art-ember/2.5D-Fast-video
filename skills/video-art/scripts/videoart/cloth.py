"""Pinned hanging fabric. Returns vertex positions, not an image filter."""
import numpy as np

def panel(top,height,time,wind,rows=14,delay=.32):
    anchors=np.asarray(top,float)
    if rows<2 or height<=0 or len(anchors)<2:
        raise ValueError("Need a top edge and a positive drop")
    out=[anchors]
    for v in np.linspace(0,1,rows)[1:]:
        t=time-delay*v
        angle=.65*v*wind(t)*(1+.18*np.sin(anchors[:,0]*.09-4*t+v*3))
        out.append(out[-1]+height/(rows-1)*np.stack((np.sin(angle),np.cos(angle)),axis=1))
    return np.array(out)
