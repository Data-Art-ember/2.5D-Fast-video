"""Prepare fixed geometry once per shot. No frame reuse or temporal resampling."""
import numpy as np
from .region import active_region


def bands(*masks, padding=0):
    """Full-width rows covering the union. Include all motion and filter support."""
    if not masks or any(m.shape != masks[0].shape for m in masks):
        raise ValueError("Supply matching masks")
    region = active_region(np.logical_or.reduce(masks), padding=padding)
    return region[0] if region else slice(0, 0)


class Rain:
    """Stable particle order. Velocities in pixels/sec. Visibility uses drop heads."""
    def __init__(self, shape, xy, velocity, length):
        self.h, self.w = shape[:2]
        points = np.asarray(xy, float)
        speeds = np.asarray(velocity, float)
        lengths = np.asarray(length, float)
        if (min(self.h,self.w) <= 0 or points.ndim != 2 or points.shape[1]!=2
                or speeds.shape!=points.shape or lengths.shape!=(len(points),)
                or not all(np.isfinite(a).all() for a in (points,speeds,lengths))
                or np.any(lengths<0)):
            raise ValueError("Expected finite Nx2 points and speeds, N nonnegative lengths")
        self.x,self.y=points.T.copy()
        self.vx,self.vy=speeds.T.copy()
        self.length=lengths.astype(int)

    def visible(self,t,mask,threshold=.9):
        if mask.shape!=(self.h,self.w):
            raise ValueError("Wrong mask dimensions")
        x=((self.x+t*self.vx)%self.w).astype(int)%self.w
        y=((self.y+t*self.vy)%self.h).astype(int)%self.h
        for k in np.flatnonzero(mask[y,x]>threshold):
            yield int(x[k]),int(y[k]),int(self.length[k])
