"""Projected foot contacts and turn anticipation for a project-specific rig."""
import numpy as np
from math import pi,sin,cos,atan2

class Walk:
    def __init__(self, waypoints, *, stride=.14, stance=1.12):
        # Each waypoint gives pixel x, y and projected body height.
        pts=np.array(waypoints,float)
        if pts.ndim!=2 or pts.shape[1]!=3 or len(pts)<2 or not np.isfinite(pts).all():
            raise ValueError('Provide at least two (x,y,height) waypoints')
        ds=np.linalg.norm(np.diff(pts[:,:2],axis=0),axis=1)
        if np.any(ds<=0) or np.any(pts[:,2]<=0) or stride<=0 or not 1<=stance<2:
            raise ValueError('Invalid path or gait')
        self.pts=pts
        self.beats=np.r_[0,np.cumsum(ds/(stride*(pts[1:,2]+pts[:-1,2])*.5))]
        self.stance=stance
    def point(self,b):
        return np.array([np.interp(b,self.beats,c) for c in self.pts.T])
    def heading(self,b):
        dx,dy,_=self.point(b+.92)-self.point(b-.92)
        return atan2(dx,-dy)
    def pose(self,beat):
        b=float(np.clip(beat,0,self.beats[-1]))
        x,y,h=self.point(b)
        theta=self.heading(b)
        lateral=np.array([cos(theta),sin(theta)])
        forward=np.array([sin(theta),-cos(theta)])
        center=np.array([x,y])-.014*h*sin(pi*b-.14)*lateral
        center[1]+=.006*h*cos(2*pi*b+.34)
        result=dict(center=center,height=h,heading=theta,shoulder=self.heading(b+.36),load=self.heading(b-.17))
        for side,name in [(-1,'left'),(1,'right')]:
            offset=int(side==1)
            hold=2*((b+offset)//2)-offset
            u=max(0,(b-hold-self.stance)/(2-self.stance))
            w=u*u*(3-2*u)
            def contact(step):
                s=float(np.clip(step+self.stance/2,0,self.beats[-1]))
                a=self.heading(s)
                px,py,size=self.point(s)
                return np.array([px,py])+side*.033*size*np.array([cos(a),sin(a)])
            lift=sin(pi*u)**1.35*(1+.23*cos(pi*u))
            foot=(1-w)*contact(hold)+w*contact(hold+2)
            foot+=h*lift*(side*.012*lateral-[0,.046])
            knee=center+[0,-.255*h]+side*.033*h*lateral+.053*h*lift*forward
            result[name]=dict(foot=foot,knee=knee,planted=u==0)
        return result
