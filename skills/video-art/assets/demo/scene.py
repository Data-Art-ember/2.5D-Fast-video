"""Procedural integration fixture. Replace synthetic plates with project layers."""
import numpy as np
from PIL import Image
from videoart import projection, illuminate, reveal, swallows

w,h=640,360
y,x=np.mgrid[:h,:w].astype('f')
x/=w
y/=h
radius=((x-.5)**2+(.65*(y-.5))**2)**.5
depth=.55+.4*np.clip(radius*2,0,1)
opening=np.clip((.258-radius+.01*np.sin(35*x))*150,0,1)
front=np.uint8((.72+.2*np.sin(x*40+y*8))[...,None]*[86,76,66])
sky=np.uint8((1-y[...,None])*[103,162,213]+y[...,None]*[255,235,196])
sky[y>.71+.06*np.sin(16*x)]=[63,113,112]

def frame(t):
    p=np.clip(t/2,0.,1.)
    p=float(p*p*(3-2*p))
    maps=projection(depth,(w,h),span=.92,forward=.90*p,shift=(.03*np.sin(np.pi*p),-.03*p))
    lit=illuminate(front,np.exp(-((radius-.27)/.05)**2),t,strength=.55)
    far=swallows(sky,t,start=1.4,duration=2.5,count=12,height=.41)
    return Image.fromarray(reveal(lit,far,opening,maps,stops=3*(1-p)))
