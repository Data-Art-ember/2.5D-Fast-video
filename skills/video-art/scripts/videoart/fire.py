"""Shared source for flame intensity, local bounce and drifting embers."""
import numpy as np

def intensity(t):
    return .74+.14*np.sin(8*t)+.08*np.sin(17.8*t+.6)+.04*np.sin(31*t)

def embers(t,origin,height,wind=0,count=42,seed=3):
    rng=np.random.default_rng(seed)
    phase,life,spread,speed=rng.random((4,count))
    life=.6+life*1.8
    age=(phase+t/life)%1
    x=origin[0]+height*(spread-.5)*(.05+age*.4)+wind*age*life
    y=origin[1]-height*age*(.55+.45*speed)
    alpha=np.sin(np.pi*age)**.7*(1-age)*intensity(t-life*age)
    return np.column_stack((x,y,alpha))

def glow(rgb,mask,t,color=(255,115,35)):
    return np.clip(rgb+np.asarray(mask)[...,None]*intensity(t)*np.asarray(color),0,255).astype('uint8')
