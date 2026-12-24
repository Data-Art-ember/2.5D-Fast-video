"""Return shot index, local frame and blend weight. Frames are zero based."""
def tracks(frame,lengths,overlap=0):
    if not lengths or overlap<0 or min(lengths)<=0 or min(lengths)<2*overlap:
        raise ValueError("Check shot durations and overlap")
    start=0
    active=[]
    for i,n in enumerate(lengths):
        if start<=frame<start+n:active.append((i,frame-start))
        start+=n-overlap
    if not active:raise IndexError(frame)
    if len(active)==1:return [(*active[0],1.)]
    u=(active[1][1]+1)/(overlap+1)
    w=u*u*(3-2*u)
    return [(*active[0],1-w),(*active[1],w)]

def through_mist(before, after, fog, mask, u):
    """Replace a local overlap with two fades via a soft neutral sky. Mask HxW."""
    import numpy as np
    v=np.clip(u,0,1)
    a=np.clip(mask,0,1)[...,None]
    direct=before*(1-v)+after*v
    k=abs(2*v-1)
    via=(before if v<.5 else after)*k+fog*(1-k)
    return (direct*(1-a)+via*a).astype(before.dtype)
