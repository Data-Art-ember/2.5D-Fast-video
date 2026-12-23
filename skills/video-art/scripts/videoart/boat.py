"""A small distant boat, rowed standing up. Every pose is a function of time."""
from math import acos, atan2, cos, exp, pi, sin, sqrt
import cv2 as cv
import numpy as np

HULL=4.4                                                             # metres, bow to stern
class Rowboat:
    """waterline: y of the hull on the water. scale: pixels per metre at that distance
    (measure something of known size nearby). start: x of the middle at t=0. speed: px/s.
    tilt: how open the water plane looks. haze: (rgb, amount) of the air in between."""
    def __init__(self,waterline,scale,start,speed,*,direction=1,period=2.6,drive=.46,phase=.12,tilt=.082,haze=((142,172,172),.2)):
        if scale<=0 or speed<0 or direction not in (-1,1) or period<=0 or not 0<drive<1: raise ValueError('Invalid boat parameters')
        self.y,self.s,self.x0,self.speed,self.dir,self.period,self.drive,self.phase,self.tilt=float(waterline),scale,start,speed,direction,period,drive,phase,tilt; self.haze=np.float32(haze[0]),haze[1]; self.hw,self.up,self.down=int(3.5*scale)+2,int(2.25*scale)+1,int(.5*scale)+1
    def catch(self,k): """Time the blade enters the water on stroke k."""; return (k-self.phase)*self.period
    def release(self,k): return self.catch(k)+self.drive*self.period
    def x(self,t):
        """Glides faster during the drive and slows during the recovery."""
        w=2*pi/self.period; p=2*pi*(self.phase-self.drive*.62); return self.x0+self.dir*(self.speed*t+self.speed*.2/w*(sin(w*t+p)-sin(p)))
    def pose(self,t):
        """Metres, x forward, y up, z to the viewer: phase, reach, lock, blade, hands."""
        p=(t/self.period+self.phase)%1; lock=np.array([-1.02,.66,.42])
        if p<self.drive: q=p/self.drive; s=.5-.5*cos(pi*q); h=.02-.2*min(1,min(q,1-q)/.13)
        else: q=(p-self.drive)/(1-self.drive); s=1-q*q*(3-2*q); h=.02+.3*max(0,sin(pi*q))**.8
        dx=.86-1.62*s; dy=h-lock[1]; d=np.array([dx,dy,sqrt(max(.05,1.62**2-dx*dx-dy*dy))]); return p,s,lock,lock+d,lock-d*.62
    def blade(self,t): m=self.pose(t)[3]; return self.x(t)+self.dir*m[0]*self.s,self.y+m[2]*self.s*self.tilt
    def sprite(self,t):
        """Premultiplied RGBA float, origin at (hw, up)."""
        S=6; size=(2*self.hw*S,(self.up+self.down)*S); C=np.zeros((size[1],size[0],3),'f'); M=np.zeros((size[1],size[0]),'f'); _,s,lock,tip,hand=self.pose(t); w=2*pi*t/self.period; roll=.012*sin(w+.6)+.006*sin(1.1*t); heave=.018*sin(w-.5)
        def P(q,z=0.): x,y=q[0],q[1]+heave; return [(self.hw+(x*cos(roll)-y*sin(roll))*self.s)*S,(self.up-(x*sin(roll)+y*cos(roll))*self.s+z*self.s*self.tilt)*S]
        def fill(q,c): q=np.int32(np.round(np.array(q)*16)); cv.fillPoly(C,[q],[float(v) for v in c],cv.LINE_AA,4); cv.fillPoly(M,[q],1.,cv.LINE_AA,4)
        def shape(ps,c,z=0.): fill([P(a,z) for a in ps],c)
        def limb(a,b,wa,wb,c,za=0.,zb=0.):
            A,B=np.array(P(a,za)),np.array(P(b,zb)); d=B-A; n=np.array([-d[1],d[0]])/(np.hypot(*d)+1e-6); wa*=self.s*S/2; wb*=self.s*S/2; fill([A+n*wa,B+n*wb,B-n*wb,A-n*wa],c)
            for K,r in ((A,wa),(B,wb)): o=(int(K[0]*16),int(K[1]*16)); cv.circle(C,o,int(r*16),[float(v) for v in c],-1,cv.LINE_AA,4); cv.circle(M,o,int(r*16),1.,-1,cv.LINE_AA,4)
        def joint(A,B,l,bend): d=B-A; r=min(np.hypot(*d),2*l-1e-3); a=atan2(d[1],d[0])+bend*acos(np.clip(r/(2*l),-1,1)); return A+l*np.array([cos(a),sin(a)])
        xs=np.linspace(-2.2,2.2,41); rim=lambda x:.31+.30*abs(x/2.2)**2.7+.07*(x/2.2)**3; keel=lambda x:float(np.where(abs(x)<1.72,-.12,-.12+(abs(x)-1.72)/.48*.5))
        shape([(x,rim(x)+.055*(1-(x/2.2)**2)) for x in xs]+[(x,rim(x)-.1) for x in xs[::-1]],(62,66,58))
        for x in (-.35,.75): limb((x-.06,rim(x)+.01),(x+.1,rim(x)+.045),.07,.07,(124,112,92))
        hip=np.array([-1.66+.17*s,.98-.03*sin(pi*s)]); lean=.10+.34*s; neck=hip+.47*np.array([sin(lean),cos(lean)]); head=neck+.17*np.array([sin(lean*.7),cos(lean*.7)]); coat,sleeve,legs,skin=(104,72,66),(84,56,52),(44,42,44),(178,142,112)
        for foot,z,c in ((np.array([-1.40,.2]),-.12,(38,36,38)),(np.array([-1.86,.2]),.12,legs)): g=joint(hip,foot,.41,1); limb(hip,g,.17,.14,c,z,z); limb(g,foot,.14,.09,c,z,z); limb(foot,foot+[.12,0],.06,.05,skin,z,z)
        h=hand[:2]; e=joint(neck,h+[-.03,.02],.30,-1); limb(neck,e,.11,.09,sleeve); limb(e,h,.08,.06,sleeve); n=np.array([cos(lean),-sin(lean)])
        shape([hip-n*.13,hip+n*.13,neck+n*.15,neck+n*.05+[0,.05],neck-n*.10+[0,.04],neck-n*.15],coat); limb(neck,head,.08,.08,skin); limb(head+[0,.03],head+[.01,.05],.17,.17,skin)
        shape([(x,rim(x)) for x in xs]+[(x,keel(x)) for x in xs[::-1]],(90,74,52)); shape([(x,rim(x)) for x in xs]+[(x,rim(x)-.055) for x in xs[::-1]],(154,136,104)); low=[x for x in xs if abs(x)<1.95]; shape([(x,max(.02,keel(x))+.07) for x in low]+[(x,keel(x)) for x in low[::-1]],(62,52,38))
        limb(lock[:2]-[0,.32],lock[:2]+[0,.05],.05,.05,(92,80,60)); b=tip[:2]; q=lambda a:h+(b-h)*a; limb(q(-.05),q(.74),.042,.05,(160,134,98),hand[2],tip[2]*.7); limb(q(.72),q(1.),.07,.13,(138,114,82),tip[2]*.7,tip[2])
        e=joint(neck+n*.05,h,.31,-1); limb(neck+n*.05-[0,.03],e,.12,.09,coat); limb(e,h,.085,.06,coat); limb(h,h,.075,.075,skin); N=head+[.015,.085]; a=-.10-.12*s; f=np.array([cos(a),sin(a)]); v=np.array([-f[1],f[0]])
        shape([N-f*.27,N+f*.27,N+f*.05+v*.185,N+v*.2,N-f*.05+v*.185],(216,206,176)); shape([N-f*.27,N+f*.02,N+v*.2,N-f*.05+v*.185],(186,172,142)); shape([N-f*.27,N+f*.27,N+f*.2-v*.03,N-f*.2-v*.03],(134,120,96))
        z=(2*self.hw,self.up+self.down); M=np.clip(M,0,1); out=np.dstack([cv.resize(C*M[...,None],z,interpolation=cv.INTER_AREA),cv.resize(M,z,interpolation=cv.INTER_AREA)]); return out if self.dir>0 else out[:,::-1].copy()
    def _paste(self,rgb,sp,t,y):
        x=self.x(t)-self.hw; f=x-np.floor(x); x=int(np.floor(x)); sp=cv.warpAffine(sp,np.float32([[1,0,f],[0,1,0]]),(sp.shape[1],sp.shape[0])); H,W=rgb.shape[:2]; h,w=sp.shape[:2]; a,b,c,d=max(0,-x),min(w,W-x),max(0,-y),min(h,H-y); out=rgb.copy()
        if b>a and d>c: v=out[y+c:y+d,x+a:x+b]; s=sp[c:d,a:b]; v[:]=np.uint8(np.clip(s[...,:3]+v*(1-s[...,3:])+.5,0,255))
        return out
    def reflect(self,rgb,t):
        """Mirror image. Add it before the water is bent."""
        k=self.s/28.5; r=cv.GaussianBlur(self.sprite(t)[:self.up+2][::-1],(0,0),sigmaX=.8*k,sigmaY=1.3*k); a=r[...,3]*np.linspace(.74,.30,len(r))[:,None]; c=r[...,:3]/np.maximum(r[...,3:],1e-3)*.8+np.float32([52,82,72])*.35; return self._paste(rgb,np.float32(np.dstack([c*a[...,None],a])),t,int(self.y)-1)
    def draw(self,rgb,t):
        """Boat and rower, cut at the waterline. Add after the water."""
        sp=self.sprite(t); col,amt=self.haze; sp[...,:3]=sp[...,:3]*(1-amt)+col*amt*sp[...,3:]; k=self.s/28.5; row=np.arange(len(sp)); m=np.ones(sp.shape[:2],'f'); a,b=int(self.hw-2*self.s),int(self.hw+2*self.s); m[:,a:b]=np.clip((self.up+1.2-row)/1.6,0,1)[:,None]; m*=np.clip((self.up+4.5*k-row)/3,0,1)[:,None]; return self._paste(rgb,np.float32(sp*m[...,None]),t,int(self.y)-self.up)
    def wake(self,t,x,y):
        """Vertical slope of rings at the oar, the V behind the hull and the shimmer along it."""
        k=self.s/28.5; s=np.zeros_like(x); reach=(y>self.y-34*k)&(y<self.y+66*k); rows=np.flatnonzero(reach.any(1))
        if not len(rows): return s
        a,b=rows[0],rows[-1]+1; X,Y=x[a:b],y[a:b]; o=s[a:b]
        for n in range(int((t-4.2)/self.period)-1,int(t/self.period)+2):
            for when,m in ((self.catch(n)+.05,1.),(self.release(n),.75)):
                u=t-when
                if not 0<u<4.2: continue
                cx,cy=self.blade(when); r=np.sqrt((X-cx)**2+((Y-cy)/.115)**2)/k+1e-3; R=30*u+3
                o+=m*1.75*exp(-u/1.5)*min(1,u/.07)/np.sqrt(1+r/60)*np.exp(-.5*((r-R*.72)/(5+9*u))**2)*np.clip((R+6-r)/6,0,1)*np.cos(2*pi*(r-R)/(15+4*u))+m*1.2*exp(-u/.28)*np.exp(-.5*(((X-cx)/7/k)**2+((Y-cy)/1.6/k)**2))
        q=(X-self.x(t))*self.dir/k; dy=(Y-self.y-1)/k; go=min(1,self.speed/(1.8*self.s)) if self.speed else 0
        for edge,am in ((1.75*28.5,1.),(-1.7*28.5,.8)):
            d=np.maximum(edge-q,0); fade=np.clip(d/14,0,1)*np.exp(-d/330)
            for sd,open_ in ((1,.047),(-1,.034)): e=dy-sd*(1.6+open_*d); g=1.35+.0075*d; o+=go*am*1.35*fade*np.exp(-.5*(e/g)**2)*np.cos(e/g*1.9+.5)*(.72+.28*np.cos(2*pi*(q+e*7)/37))
        d=np.maximum(-1.7*28.5-q,0); o+=go*.34*np.clip(d/10,0,1)*np.exp(-d/150)*np.exp(-.5*(dy/(1.5+.026*d))**2)*np.cos(2*pi*(d/23+t*.25)); o+=.55*np.exp(-.5*(dy/1.3)**2)*np.clip((60-abs(q))/12,0,1)*(.6+.4*np.sin(q*.31+5*t)); return s
