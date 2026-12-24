"""Layered precipitation. Pixels per second, deterministic seeking."""
import numpy as np

def fall(t,size,count,kind='rain',wind=0,seed=7):
    speed,sway={'rain':(650,0),'snow':(48,13),'dust':(-9,7)}[kind]
    w,h=size
    x,y,z,p=np.random.default_rng(seed).random((4,count))
    scale=.35+.65*z
    return np.column_stack(((x*w+wind*t*scale+sway*np.sin(t*(1+z)+6*p))%w,
                            (y*h+speed*t*scale)%h,scale))

def impacts(mask, duration, density, seed=0, lifetime=.65):
    """Prepare once. Per second per 1000 wet pixels. Age < 0 means approach."""
    if duration<=0 or density<0 or lifetime<=0:
        raise ValueError('Check timing and density')
    y,x=np.nonzero(mask)
    rng=np.random.default_rng(seed)
    count=round(len(x)*density*(duration+lifetime)/1000)
    j=rng.integers(0,len(x),count) if count else np.empty(0,int)
    times=np.sort(rng.uniform(-lifetime,duration,count))
    def frame(t, approach=.1):
        a,b=np.searchsorted(times,[t-lifetime,t+approach])
        use=j[a:b]
        return np.column_stack((x[use],y[use],t-times[a:b]))
    return frame
