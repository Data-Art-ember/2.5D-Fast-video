"""A lake at dawn, painted entirely in code. Try: python scripts/render.py assets/lake lake.mp4 --seconds 8"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'scripts'))
import cv2 as cv,numpy as np
from airflow import Wind
from videoart import Branches,FallingLeaf,Rowboat,Water,swallows
W,H,SECONDS=1280,720,8; SHORE=430
rng=np.random.default_rng(12); wind=[(Wind(peak=1.2,width=.8,crossing=1.2),.5),(Wind(peak=4.6,width=1.,crossing=1.4),1.)]
def ramp(*stops): y=np.linspace(0,1,H); return np.stack([np.interp(y,[s[0] for s in stops],[s[1][c] for s in stops]) for c in range(3)],-1)[:,None].repeat(W,1)
def plate():
    """Hazy sky, three ridges and their reflection."""
    im=np.float32(ramp((0,(244,222,196)),(.35,(250,234,212)),(.6,(238,226,214)),(1,(206,214,214)))); x=np.arange(W)
    im+=70*np.exp(-((np.mgrid[:H,:W][1]-880)**2+(np.mgrid[:H,:W][0]-240)**2)/2/60**2)[...,None]*np.float32([.35,.25,.1])
    for base,high,c in ((372,70,(196,200,204)),(398,54,(160,176,182)),(416,34,(118,146,150))):
        ridge=base-high*sum(np.sin(x/W*6.28*f+p)/f for f,p in zip((1.3,2.7,5.1,11),rng.uniform(0,6.28,4)))*.5; m=np.zeros((H,W),np.uint8); cv.fillPoly(m,[np.int32(np.r_[np.c_[x,ridge],[[W,SHORE],[0,SHORE]]])],255,cv.LINE_AA); m=m[...,None]/255.; im=im*(1-m)+np.float32(c)*m
    n=H-SHORE; up=im[SHORE-n:SHORE][::-1]; im[SHORE:]=cv.GaussianBlur(up,(0,0),2)*.86+np.float32([20,26,26]); return np.uint8(np.clip(im,0,255))
def tree():
    """Bare branches hanging from the top edge."""
    k=3; a=np.zeros((H*k,W*k,4),np.uint8); a[...,:3]=(58,44,36); tips=[]
    def grow(x,y,ang,L,th):
        n=5; pts=[(x,y)]
        for _ in range(n): ang+=rng.uniform(-.13,.13)-ang*.05; x+=L/n*np.sin(ang); y+=L/n*np.cos(ang); pts.append((x,y))
        for i in range(n): cv.line(a,*[tuple(int(v*k) for v in q) for q in pts[i:i+2]],(58,44,36,255),max(2,int(th*k*(1-.06*i))),cv.LINE_AA)
        if L<24: tips.append((x,y)); return
        for d in (-1,1): grow(x,y,ang+d*rng.uniform(.18,.62),L*rng.uniform(.62,.86),max(.8,th*.66))
    for x,s,th in ((90,.25,11),(330,-.1,7),(1010,.15,8),(1230,-.3,12)): grow(x,-6,s,rng.uniform(95,125),th)
    return cv.resize(a,(W,H),interpolation=cv.INTER_AREA),np.array(tips)
BG=plate(); ART,TIPS=tree(); wood=Branches(ART,wind,SECONDS)
keep=(TIPS[:,1]>10)&(TIPS[:,0]>5)&(TIPS[:,0]<W-5); TIPS=TIPS[keep][rng.permutation(keep.sum())[:170]]; HOLD=wood.attach(TIPS); look=rng.uniform(0,6.28,(len(TIPS),3)); tint=rng.uniform(.8,1.1,len(TIPS))
water=Water((W,H),SHORE-14,SHORE); boat=Rowboat(478,23,250,42)
from videoart.leaves import leaf
falling=[FallingLeaf((x,y,t),d,19,wind,width=W,seed=i) for i,(t,x,y,d) in enumerate([(.4,1080,260,610),(1.1,240,300,560),(2.6,930,240,655),(3.3,420,280,600),(4.4,1180,300,575)])]
def frame(t):
    im=swallows(BG,t,start=1,duration=7,count=11,height=.26,scale=.8); im=boat.reflect(im,t)
    im=water.draw(im,water.ripples(t,wind),water.rings(t,[f.drop for f in falling]),boat.wake(t,water.x,water.y)); im=boat.draw(im,t)
    pose=wood.pose(t); im=wood.draw(im,t,pose); at,turn=wood.carry(TIPS,HOLD,pose); f=im.astype('f')
    for (x,y),r,(a,b,c),k in zip(at,turn,look,tint): leaf(f,x,y,17,a+r+.12*np.sin(7*t+b),.5*np.sin(b+2*t),c,np.float32([232,140,40])*k)
    im=np.uint8(np.clip(f+.5,0,255))
    for l in falling: im=l.draw(im,t)
    return im
