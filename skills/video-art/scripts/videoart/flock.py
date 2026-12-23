"""A leader trajectory with individual banking, depth and wing articulation."""
from math import exp,tanh, sin,cos,pi,atan2
import cv2 as cv
import numpy as np
from random import Random
def swallows(rgb,t,*,start,duration,count=24,seed=380,height=.32,scale=1,
              direction=1,shutter=.0024,turns=((.12,.098,.123),(.355,.118,-.142),(.593,.09,.091),(.89,.165,-.121))):
    """Duration covers the flock. Turns are (time fraction, width, vertical amplitude)."""
    if duration<=0 or count<1 or direction not in (-1,1) or scale<=0 or shutter<0:
        raise ValueError('Invalid flock settings')
    if t<start-shutter or t>start+duration+shutter:return rgb.copy()
    rng=Random(seed)
    group=[(0,0,56,0,5.5)]
    for i in range(1,count):
        group.append((i*1104/max(1,count-1)+rng.uniform(-15,15),rng.uniform(-162,177),
                      rng.uniform(21,46),rng.uniform(0,6),rng.uniform(4.3,6.6)))
    acc=np.zeros_like(rgb,dtype='f')
    for dt,weight in ([(-.5,.1),(-.25,.16),(0,.48),(.25,.16),(.5,.1)] if shutter else [(0,1)]):
        shot=rgb.copy()
        time=t-start+dt*shutter
        _draw(shot,time,duration,group,height,scale,direction,turns)
        acc+=shot*weight
    return np.uint8(np.rint(acc))

def _draw(im,time,duration,group,height,scale,direction,turns):
    H,W=im.shape[:2]
    for gap,offset,r,phase,freq in sorted(group,key=lambda z:z[2]):
        u=time*4/duration-gap*.00018
        def path(q):
            drift=phase+q*1.84
            x=875*q-160-gap*.85+48*sin(2.3*q+phase)+33*sin(3.9*q)+16*q*cos(phase)
            y=1280*height+offset*(.84+.19*sin(drift))+64*sin(drift)+26*sin(3.3*q+phase)
            for center,width,delta in turns:
                y+=1280*delta*exp(-((q/4-center)/width)**2)
            return x*W/1920,y*H/1280
        x,y=path(u)
        r*=scale*min(W/1920,H/1280)
        if x< -2*r or x>W+2*r:continue
        x0,y0=path(u-.07)
        x1,y1=path(u+.07)
        theta=atan2(y1-y0,x1-x0)
        bank=.72*tanh((2*y-y1-y0)*.29)+.26*sin(3*u+phase)
        r*=.88+.17*sin(u*1.9+phase)
        pulse=sin(u*4.9+phase)+.58*sin(u*7.1+phase*3)
        amp=.5+.5*tanh(2.2*(pulse-.28-.55*abs(bank)+.42*sin(theta)))
        stroke=2*pi*freq*time+phase+.79*sin(4.5*u+phase)
        y+=amp*r*.064*sin(stroke-.8)
        ca,sa=cos(theta),sin(theta)
        def point(a,b):
            px=x+r*(a*ca-b*sa)
            return (int(16*(px if direction==1 else W-1-px)),int(16*(y+r*(a*sa+b*ca))))
        def draw(points,col):
            cv.fillPoly(im,[np.array([point(a,b) for a,b in points],np.int32)],col,cv.LINE_AA,4)

        for side in (-1,1):
            def wing(q):
                angle=.13+amp*.91*sin(stroke-.89*q*q+.16*cos(stroke))+side*bank
                return .14-(.41+.28*amp*cos(stroke-.5))*q*q+side*.22*cos(angle)*q,-q*sin(angle)+side*.48*q*cos(angle)-.17*sin(pi*q)
            edges=[wing(i/10) for i in range(11)]
            draw(edges+[(a-.31*(1-(i/10)**1.5),b+.03) for i,(a,b) in reversed(list(enumerate(edges)))],(32,40,49) if side==1 else (57,63,70))
        draw([(.4,0),(.28,-.04),(.19,-.11),(-.08,-.09),(-.33,-.052),(-.8,-.21),(-.46,0),(-.79,.19),(-.32,.046),(-.03,.11),(.19,.09),(.27,.035)],(28,34,41))
        draw([(.15,.06),(-.21,.048),(.01,.105)],(158,150,136))
