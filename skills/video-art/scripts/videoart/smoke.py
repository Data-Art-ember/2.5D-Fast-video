"""Smoke emitted continuously, advected from its birth time."""
from math import sin,cos,exp
import cv2 as cv
import numpy as np

def smoke(rgb,t,origin,gusts,*,height=120,lifetime=5.46,drift=4,boost=29,opacity=.59,
          color=(245,235,224),seed=104,visible=None):
    H,W=rgb.shape[:2]
    x0,y0=origin
    if min(height,lifetime)<=0 or not 0<=opacity<=1:raise ValueError('Invalid smoke settings')
    gusts=tuple(gusts)
    particles=[]
    rng=np.random.default_rng(seed)
    phase=rng.uniform(0,6.28)
    scale=height/120
    for age in np.arange(125)*lifetime/125:
        start=t-age
        wind=sum(g.shift(t,x0/W,start=start,boost=boost) for g in gusts)
        a=age*5.46/lifetime
        curl=sin(1.57*start+phase+.7*cos(.83*t))+.49*cos(3.5*start)
        x=x0+age*drift+wind*(1-exp(-a*1.7))+scale*min(a,1.5)*(3.4+a)*curl
        y=y0-scale*(a*23+min(1,a)*(1.7*sin(a*2)+1.8*cos(start*2.1)))
        r=max(.75,scale*(1.9+a*3.44+min(2,a)*1.5*sin(start*2)))
        k=int(2.5*r)+1
        l,b=max(0,int(x)-k),min(W,int(x)+k+1)
        u,v=max(0,int(y)-k),min(H,int(y)+k+1)
        if b<=l or v<=u:continue
        amp=.204*(1-age/lifetime)**1.45*(.84+.16*cos(start*3))
        particles.append((u,v,l,b,x,y,r,amp))
    out=rgb.copy()
    if not particles:
        return out
    # A 5x5 blur reads two pixels beyond each output. Leave room for
    # its full footprint plus one for reflected boundary pixels while preserving reflection at real image edges.
    top,bottom,left,right=zip(*(p[:4] for p in particles))
    y1,y2=max(0,min(top)-3),min(H,max(bottom)+3)
    x1,x2=max(0,min(left)-3),min(W,max(right)+3)
    region=np.s_[y1:y2,x1:x2]
    density=np.zeros((y2-y1,x2-x1),np.float32)
    for u,v,l,b,x,y,r,amp in particles:
        yy,xx=np.ogrid[u:v,l:b]
        density[u-y1:v-y1,l-x1:b-x1]+=amp*np.exp(-((xx-x)**2+(yy-y)**2)/r**2)
    alpha=cv.GaussianBlur(np.clip(density,0,1),(5,5),1.15)*opacity
    if visible is not None:alpha*=np.clip(np.broadcast_to(visible,(H,W))[region],0,1)
    patch=rgb[region]
    out[region]=np.clip(patch+(np.float32(color)-patch)*alpha[:,:,None],0,255)
    return out
