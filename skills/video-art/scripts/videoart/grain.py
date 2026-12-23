"""Seeded stem dynamics with anchored roots and delayed seed heads."""
import cv2 as cv
import numpy as np

class Grain:
    def __init__(self, roots, lengths, width, gusts, seconds, *, seed=32, breeze=.045, gain=.25):
        self.roots=np.array(roots,dtype='f')
        if self.roots.ndim!=2 or self.roots.shape[1]!=2 or not len(self.roots) or width<=0 or seconds<=0:
            raise ValueError('Supply pixel roots, positive width and duration')
        x,y=self.roots.T
        self.L=np.broadcast_to(np.asarray(lengths,dtype='f'),x.shape).copy()
        if not np.isfinite(self.roots).all() or not np.all(self.L>0):raise ValueError('Invalid stem geometry')
        rng=np.random.default_rng(seed)
        def rand():return rng.random(len(x),dtype='f')
        self.side=np.where(rand()>.5,1,-1).astype('f')
        self.base=rand()*.52-.26
        self.phase=rand()*6.28
        self.lag=.37*rand()+.16*np.sin(72*x/width+94*y/width)
        self.seconds=seconds
        omega=(3.8+3.6*rand())*(1.12-.27*self.L/self.L.max())
        damping=.38+.37*rand()
        flex=.52+.54*rand()+.24*self.L/self.L.max()
        gusts=tuple(gusts)
        self.angles=np.empty((int(np.ceil(seconds*60))+1,len(x)),dtype='f')
        v=np.zeros_like(x)
        angle=v.copy()
        for k in range(-180,len(self.angles)):
            t=k/60
            flow=.55*np.sin(1.72*t-25*x/width+31*y/width)+.45*np.cos(3*t+self.phase)
            force=sum(g.direction*np.exp(-.5*((t-g.arrival(x/width)-self.lag)/g.width)**2) for g in gusts)
            target=flex*((breeze+gain*force)*(1+.21*flow)+abs(breeze)*(.58*np.sin(self.phase+t*omega*.73)+.36*flow))
            v+=(omega**2*(target-angle)-2*damping*omega*v)/60
            angle+=v/60
            if k>=0:self.angles[k]=angle
    def geometry(self,t):
        if not 0<=t<=self.seconds:raise ValueError('Time outside simulation')
        def at(s):
            u=max(0,s)*60
            i=int(u)
            return self.angles[i]*(1-u+i)+self.angles[min(i+1,len(self.angles)-1)]*(u-i)
        bend=at(t)
        lag=at(t-.13)
        x,y=self.roots.T
        q=np.linspace(0,1,9,dtype='f')
        L=self.L[:,None]
        a=x[:,None]+L*(self.base[:,None]*q+bend[:,None]*q*q)
        b=y[:,None]-L*(q-.09*q**4-.37*(self.base+bend)[:,None]**2*q**3)
        ex=a[:,8:]+L*(self.side*.18+.15*lag-.19*(bend-lag))[:,None]*(q-.29*q*q)
        ey=b[:,8:]+L*(.23*q*q-.092*q+.085*(bend-lag)[:,None]*q)
        return np.stack([a,b],2),np.stack([ex,ey],2)
    def draw(self,rgb,t,*,stem=(185,149,22),ear=(248,195,45),opacity=.75):
        buf=rgb.copy()
        for lines,color,thickness in zip(self.geometry(t),(stem,ear),(1,2)):
            cv.polylines(buf,np.int32(np.rint(lines*8)),False,color,thickness,cv.LINE_AA,3)
        return cv.addWeighted(buf,opacity,rgb,1-opacity,0)
