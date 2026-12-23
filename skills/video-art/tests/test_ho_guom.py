"""Branches, leaves, water and boat from the Hoàn Kiếm film. Synthetic pictures only."""
from pathlib import Path
import sys,tempfile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import cv2 as cv,numpy as np
from airflow import Wind
from videoart import Branches,FallingLeaf,Rowboat,Water
def tree(w,h,up=False):
    a=np.zeros((h,w,4),np.uint8); a[...,:3]=(60,45,35); r=np.random.default_rng(3)
    def grow(x,y,ang,L,th):
        if L<14: return
        q=(x+L*np.sin(ang),y+L*np.cos(ang)); cv.line(a,(int(x),int(y)),(int(q[0]),int(q[1])),(60,45,35,255),max(1,int(th)),cv.LINE_AA)
        for d in (-.45,.4): grow(*q,ang+d*r.uniform(.6,1.4),L*r.uniform(.62,.82),th*.62)
    for x in (.3,.7): grow(w*x,0,r.uniform(-.2,.2),h*.26,9)
    return a[::-1].copy() if up else a
for (w,h),up in (((640,400),False),((400,640),True)):
    wind=Wind(peak=1.2,width=.5,crossing=.4,center=.5); art=tree(w,h,up); bg=np.full((h,w,3),220,np.uint8); edges=('bottom',) if up else ('top',)
    with tempfile.TemporaryDirectory() as d:
        b=Branches(art,[wind],3,edges=edges,cache=d+'/b.npz'); c=Branches(art,[wind],3,edges=edges,cache=d+'/b.npz'); assert np.array_equal(b.draw(bg,1.5),c.draw(bg,1.5))
    P0,P1=b.pose(.2)[0],b.pose(1.5)[0]; root=(b.z.imag>h-8) if up else (b.z.imag<6); far=abs(P1-b.z)
    assert b.segments>20 and far[root].max()<1.5 and far.max()>3, (b.segments,far[root].max(),far.max())
    thick=b.freq[np.argsort(-b.r)[:3]].mean(); assert thick<np.median(b.freq)
    still=Branches(art,[],1,edges=edges,sway=0,flutter=0); same=still.draw(bg,.5); flat=np.uint8(bg*(1-art[...,3:]/255.)+art[...,:3]*(art[...,3:]/255.)+.5); assert abs(same.astype(int)-flat)[8:-8,8:-8].mean()<.6
    i=b.attach([[w*.5,h*.4]]); q,th=b.carry([[w*.5,h*.4]],i,b.pose(1.5)); assert q.shape==(1,2)
    gust=[(wind,.8)]; mask=np.ones((h,w)); mask[:,:20]=0; water=Water((w,h),h*.45,h*.55,mask); grad=np.dstack([np.tile(np.linspace(0,255,h)[:,None],(1,w))]*3).astype(np.uint8)
    leafs=[FallingLeaf((w*.4,h*.2,.1),h*.8,16,gust,width=w,seed=s) for s in (1,2)]; assert all(abs(l.fall(l.touch)[1]-l.water)<.01 for l in leafs) and leafs[0].touch!=leafs[1].touch
    l=leafs[0]; assert np.array_equal(l.draw(bg,0),bg) and not np.array_equal(l.draw(bg,l.touch+.5),bg); drops=[l.drop]; assert not np.any(water.rings(l.touch-.1,drops)[1]) and np.any(water.rings(l.touch+1,drops)[1])
    out=water.draw(grad,water.ripples(1,gust),water.rings(l.touch+1,drops)); assert np.array_equal(out[:water.top],grad[:water.top]) and np.array_equal(out[:,:20],grad[:,:20]) and not np.array_equal(out,grad)
    for way in (1,-1):
        boat=Rowboat(h*.7,14,w*.5,26,direction=way); assert way*(boat.x(2)-boat.x(1))>0 and all(boat.pose(boat.catch(k)+.3)[3][1]<0<boat.pose(boat.release(k)+.5)[3][1] for k in (1,2))
        t=boat.catch(1)+.8; v=boat.wake(t,water.x,water.y); behind=way*(water.x-boat.x(t))<-40; ahead=way*(water.x-boat.x(t))>60; assert abs(v[behind]).mean()>3*abs(v[ahead]).mean(); f=boat.draw(water.draw(boat.reflect(bg,t),0,wake=v),t); assert np.array_equal(f,boat.draw(water.draw(boat.reflect(bg,t),0,wake=v),t)) and not np.array_equal(f,bg)
    print('OK',w,h,b.segments,'segments')
