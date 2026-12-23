"""Still water seen in perspective: wind ripples, rings and refraction."""
import cv2 as cv
import numpy as np

class Water:
    """size=(W,H). horizon: y where the water would vanish. shore: first water row.
    mask: 1 on open water, 0 on banks, islands and anything standing in it."""
    def __init__(self,size,horizon,shore,mask=None,*,focal=None):
        self.W,self.H=size; self.top=int(shore)
        if not horizon<shore<self.H: raise ValueError('Need horizon < shore < frame height')
        y,x=np.mgrid[self.top:self.H,:self.W].astype('f'); self.x,self.y=x,y; self.F=focal or .6*self.W; self.horizon=horizon
        self.dep=np.maximum(y-horizon,8); self.Z=self.F/self.dep; self.X=(x-self.W/2)/self.dep; self.open=np.ones_like(x)
        if mask is not None: self.open=np.clip(cv.distanceTransform(np.uint8(np.asarray(mask)>.5),cv.DIST_L2,5)[self.top:]/(.017*self.W),0,1)
        self.far=1/(1+(self.Z/9)**4); self.near=np.clip(self.dep/170*(1920/self.W),.25,1.4)
    def ripples(self,t,winds=(),calm=.62):
        """Slope of the small wind waves, stronger while a gust passes."""
        g=sum((s*np.exp(-.5*((t-.3-w.arrival(self.x[0]/self.W))/w.width)**2) for w,s in (q if isinstance(q,tuple) else (q,1.) for q in winds)),np.zeros(self.W,'f'))
        s=sum(a*np.cos(kx*self.X+kz*self.Z-om*t) for kx,kz,om,a in ((2.3,7.1,2.1,.34),(-3.9,11.3,2.8,.27),(6.2,15.7,3.5,.2),(9.5,-6.,3.1,.14),(1.3,3.4,1.4,.3))); return np.float32(s*(calm+.75*g)*self.far*self.open)
    def rings(self,t,drops,life=6.5):
        """drops: (x, y, touch time, strength) on screen. Returns slopes across and into the picture."""
        sx=np.zeros_like(self.Z); sz=np.zeros_like(self.Z)
        for x,y,when,power in drops:
            for late,k in ((0,1.),(.34,.5)):
                u=t-when-late
                if not 0<u<life: continue
                d=max(y-self.horizon,8); a,b=self.X-(x-self.W/2)/d,self.Z-self.F/d; r=np.sqrt(a*a+b*b)+1e-4; R=.36*u+.03; wide=.055+.075*u**.8
                s=k*power*1.25*np.exp(-u/2.1)*min(1,u/.09)/np.sqrt(1+r*5)*np.exp(-.5*((r-R*.8)/wide)**2)*np.clip((R+.05-r)/.05,0,1)*np.cos(2*np.pi*(r-R)/(.105+.018*u)); sx+=s*a/r; sz+=s*b/r
        return np.float32(sx*self.open),np.float32(sz*self.open)
    def draw(self,rgb,ripple=0,rings=(0,0),wake=0):
        """Bend and light the picture below the shore. All slopes are shaped like self.x."""
        sx,sz=rings; k=self.W/1920; zero=np.zeros_like(self.x); dx=zero+(ripple*3*self.near+sx*13)*k; dy=zero+(ripple*3.4*self.near+sz*17+wake*3.2)*k
        w=cv.remap(rgb,self.x+dx,np.minimum(self.y+dy,self.H-1),cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT_101).astype('f'); light=zero+ripple*3.2+np.clip(-sz*58-sx*16,-46,60)+wake*27
        w+=light[...,None]*np.float32([.94,1,1]); out=rgb.copy(); keep=self.open>0; out[self.top:][keep]=np.uint8(np.clip(w[keep]+.5,0,255)); return out
