"""A leaf that lets go, swings down, touches the water and floats."""
from math import cos, exp, pi, sin
import cv2 as cv
import numpy as np

u_=np.linspace(0,1,15); half=.23*np.sin(pi*u_**.82)**.9*(1-.25*u_)
def leaf(im,x,y,size,ax,ay,az,color,alpha=1.,curl=.09,fold=.42):
    """Paint one folded leaf into a float RGB image. Angles turn around three axes."""
    if alpha<=.01: return
    H,W=im.shape[:2]; ca,sa,cb,sb,cc,sc=cos(ax),sin(ax),cos(ay),sin(ay),cos(az),sin(az); R=np.array([[1,0,0],[0,ca,-sa],[0,sa,ca]])@np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]])@np.array([[cb,0,sb],[0,1,0],[-sb,0,cb]])
    n=int(size*1.5)+8; S=4; pad=np.zeros((2*n*S,2*n*S,3),'f'); m=np.zeros(pad.shape[:2],'f'); rib=np.stack([u_-.5,0*u_,curl*np.sin(pi*u_)],1); x0,y0=int(np.floor(x)),int(np.floor(y)); color=np.float32(color)
    at=lambda P:np.int32(np.round(((P@R.T)[:,:2]*size+n+[x-x0,y-y0])*S*16)); sides=[]
    for s in (-1,1):
        e=rib+np.stack([0*u_,s*half,fold*half],1); v=np.cross(rib[8]-rib[5],e[7]-rib[7])*s; v=R@(v/np.linalg.norm(v)); sides.append(((R@e[7])[2],np.vstack([rib,e[::-1]]),.74+.3*abs(v@np.array([-.35,-.65,.67]))+(.1 if v[2]*s>0 else 0)))
    for _,P,light in sorted(sides,key=lambda q:q[0]): q=at(P); cv.fillPoly(pad,[q],[float(c) for c in np.clip(color*light,0,255)],cv.LINE_AA,4); cv.fillPoly(m,[q],1.,cv.LINE_AA,4)
    q=at(np.vstack([[-.68,0,-.05],rib])); cv.polylines(pad,[q],False,[float(c) for c in color*.72],max(1,int(size*S*.022)),cv.LINE_AA,4); cv.polylines(m,[q],False,1.,max(1,int(size*S*.03)),cv.LINE_AA,4)
    c=cv.resize(pad*m[...,None],(2*n,2*n),interpolation=cv.INTER_AREA); a=cv.resize(m,(2*n,2*n),interpolation=cv.INTER_AREA)[...,None]*alpha
    X,Y=x0-n,y0-n; a0,b0,a1,b1=max(0,-X),max(0,-Y),min(2*n,W-X),min(2*n,H-Y)
    if a1>a0 and b1>b0: v=im[Y+b0:Y+b1,X+a0:X+a1]; v[:]=c[b0:b1,a0:a1]*alpha+v*(1-a[b0:b1,a0:a1])

class FallingLeaf:
    """start=(x,y,time) where it lets go, water: y of the touch. drop feeds Water.rings."""
    def __init__(self,start,water,size,winds=(),*,width=1920,color=(246,150,38),seed=8):
        self.x0,self.y0,self.t0=start; self.water,self.size,self.width,self.color=water,size,width,np.float32(color); self.winds=[w if isinstance(w,tuple) else (w,1.) for w in winds]; r=np.random.default_rng(seed)
        if water<=self.y0: raise ValueError('The leaf must start above the water')
        k=self.k=width/1920; self.v=r.uniform(118,150)*k; self.A=r.uniform(26,46)*k; self.f=r.uniform(.5,.72); self.ph=r.uniform(0,6.28); self.tip=r.choice([-1,1])*r.uniform(.5,1.9); self.spin=r.uniform(-.8,.8); self.g=r.uniform(0,6.28); self.turn=r.uniform(-.3,.3)
        a,b=self.t0,self.t0+60
        for _ in range(40): c=(a+b)/2; a,b=(c,b) if self.fall(c)[1]<water else (a,c)
        self.touch=b; self.x1=self.fall(b)[0]; self.drop=(self.x1,water,b,(size/(28*k))**1.5)
    def fall(self,t):
        u=t-self.t0; q=self.ph+2*pi*self.f*u; e=1-exp(-2.6*u); x=self.x0+self.A*e*(sin(q)-sin(self.ph))+9*self.k*u+sum(s*w.shift(t,self.x0/self.width,start=self.t0,boost=92*self.k) for w,s in self.winds)
        return x,self.y0+self.v*(u-(1-exp(-2.6*u))/2.6)+self.A*.17*e*(cos(2*q)-cos(2*self.ph)),.95+.62*cos(q)*e+self.tip*u,.55*sin(q+.6)*e,self.g+.42*cos(q)*e+self.spin*u
    def draw(self,rgb,t):
        if t<self.t0: return rgb
        im=rgb.astype('f'); flat=lambda a:round((a-1.17)/pi)*pi+1.17
        if t<self.touch: x,y,a,b,c=self.fall(t); k=min(max(1-(self.touch-t)/.42,0),1); k*=k*(3-2*k); leaf(im,x,y,self.size*(1+.22*min(1,(self.touch-t)/3)),a+(flat(self.fall(self.touch)[2])-a)*k,b*(1-.8*k),c,self.color,min(1,(t-self.t0)/.18),.09-.05*k,.42-.32*k)
        else:
            u=t-self.touch; _,_,a,b,c=self.fall(self.touch); a=flat(a)+.05*sin(5*u)*exp(-.7*u); c+=self.turn*(1-exp(-.5*u)); x=self.x1+self.k*5*u+sum(s*w.shift(t,self.x1/self.width,start=self.touch,boost=15*self.k) for w,s in self.winds); y=self.water+self.k*(.9*exp(-.8*u)*sin(9*u)+.5*sin(1.7*u+self.ph))
            leaf(im,x+1,y+3.2*self.k,self.size*1.02,a,.08,c,(58,88,72),.42,.04,.1); leaf(im,x,y,self.size,a,b*.2,c,self.color*.97,1.,.04,.1)
        return np.uint8(np.clip(im+.5,0,255))
