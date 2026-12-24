"""Solve sag by matching sampled arc length between moving anchors."""
import numpy as np

def line(start,end,length,n=32):
    a,b=np.asarray(start,float),np.asarray(end,float)
    d=np.linalg.norm(b-a)
    if n<3 or length<d or d==0:
        raise ValueError("Check length, sample count and attachment points")
    u=np.linspace(0,1,n)[:,None]
    base=a+(b-a)*u
    down=np.array([a[1]-b[1],b[0]-a[0]])/d
    direction=down if down[1]>=0 else -down
    if length==d:return base
    lo,hi=0,length
    for _ in range(28):
        mid=(lo+hi)/2
        pts=base+4*u*(1-u)*mid*direction
        if np.linalg.norm(np.diff(pts,axis=0),axis=1).sum()<length:lo=mid
        else:hi=mid
    return pts
