"""Turn a flat cut-out of branches into a jointed tree that sways in the wind.

The alpha layer is thinned to a skeleton, split at every fork and rooted at the
chosen frame edges. Each segment is a damped oscillator of its own: heavy limbs
are slow, thin twigs are quick. Rotations accumulate from root to tip and every
pixel follows the segment it belongs to. Needs scipy and scikit-image.
"""
import hashlib, heapq, os
import cv2 as cv
import numpy as np
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from scipy.spatial import cKDTree

SAVED = ('z','pe','u','bd','TH0','TH','S0','SG','SG0','px','py','near','loose','freq')

class Branches:
    """rgba: uint8, straight alpha, frame-sized. winds: Wind objects or (Wind, strength).

    edges: frame sides where wood enters the picture, main side first.
    sway bends limbs, flutter turns twigs, own (0-1) is the share of motion that
    belongs to each branch alone. cache: .npz path, rebuilt when inputs change.
    """
    def __init__(self, rgba, winds, seconds, *, edges=('top','left','right'), seed=17, sway=1., flutter=1., own=.55, warmup=5., cache=None):
        self.rgba=np.ascontiguousarray(rgba); self.H,self.W=self.rgba.shape[:2]; self.warmup=warmup; self.seconds=seconds; self.hz=60
        if self.rgba.ndim!=3 or self.rgba.shape[2]!=4 or seconds<=0 or not edges: raise ValueError('Supply an RGBA cut-out, a duration and at least one root edge')
        winds=[w if isinstance(w,tuple) else (w,1.) for w in winds]
        key=hashlib.sha1(self.rgba.tobytes()+repr((winds,seconds,edges,seed,sway,flutter,own,warmup)).encode()).hexdigest()
        if cache and os.path.exists(cache):
            with np.load(cache) as d:
                if str(d['key'])==key:
                    for k in SAVED: setattr(self,k,d[k])
                    return self._ready()
        self._skeleton(edges); self._simulate(winds,seed,sway,flutter,own); self._close_gaps(); self._own_pixels()
        if cache: np.savez(cache,key=key,**{k:getattr(self,k) for k in SAVED})
        self._ready()

    # ---- picture -> rooted tree -------------------------------------------------
    def _skeleton(self, edges):
        from skimage.morphology import skeletonize
        A=self.rgba[...,3]; H,W=self.H,self.W; k=self.k=max(W,H)/1974; m=A>120
        R=cv.distanceTransform(m.astype('uint8'),cv.DIST_L2,5); sk=skeletonize(m); eight=np.ones((3,3),int)
        if not sk.any(): raise ValueError('No branches found in the alpha channel')
        forks=nd.binary_dilation(sk&(nd.convolve(sk.astype(int),eight,mode='constant')-1>=3),np.ones((5,5))); jl,_=nd.label(forks,eight); el,_=nd.label(sk&~forks,eight)
        E=[]
        for i,s in enumerate(nd.find_objects(el),1):
            P=np.argwhere(el[s]==i)+[s[0].start,s[1].start]; left=set(map(tuple,P))
            near=lambda p:[(p[0]+a,p[1]+b) for a in (-1,0,1) for b in (-1,0,1) if (a or b) and (p[0]+a,p[1]+b) in left]
            p=next((q for q in sorted(left) if len(near(q))<=1),min(left)); o=[p]; left.discard(p)
            while (q:=near(o[-1])): q=min(q,key=lambda c:abs(c[0]-o[-1][0])+abs(c[1]-o[-1][1])); o.append(q); left.discard(q)
            o=np.array(o); z=o[:,1]+1j*o[:,0]
            if len(z)>6: f=lambda v:nd.gaussian_filter1d(v,2,mode='nearest')[1:-1]; z=np.r_[z[0],f(z.real)+1j*f(z.imag),z[-1]]
            fork=lambda q:[int(n) for n in np.unique(jl[max(q[0]-2,0):q[0]+3,max(q[1]-2,0):q[1]+3]) if n] or [0]
            a,b=fork(o[0]),fork(o[-1]); two=[(x,y) for x in a for y in b if x!=y and x and y]      # a very short piece must still join two different forks
            j=two[0] if two else (a[-1],b[-1] if len(o)>2 or a[-1]==0 else 0)
            E.append(dict(z=z,r=max(.8,float(np.median(R[o[:,0],o[:,1]]))),j=j,L=len(o)))
        self.E,self.forks=E,{}; n=len(E)
        for i,e in enumerate(E):
            for end in (0,1):
                if e['j'][end]: self.forks.setdefault(e['j'][end],[]).append((i,end))
        side=dict(top=lambda p:p.imag<5,bottom=lambda p:p.imag>H-6,left=lambda p:p.real<5,right=lambda p:p.real>W-6)
        heap=[]; parent=[-2]*n; self.start=start=[0]*n; order=[]
        for i,e in enumerate(E):
            for end in (0,1):
                rank=next((q for q,s in enumerate(edges) if side[s](e['z'][-end])),None)
                if rank is not None: heapq.heappush(heap,(170*k*min(rank,1),i,end,-1))
        if not heap: raise ValueError('No branch touches the chosen edges')
        while heap:                                                     # cheapest path to a root: straight on, never thin into thick
            c,i,end,b=heapq.heappop(heap)
            if parent[i]!=-2: continue
            parent[i]=b; start[i]=end; order.append(i); e=E[i]; c+=e['L']*(1+2*k/e['r']); o=1-end
            if e['j'][o]:
                h=self._heading(i,o,True)
                for f,ef in self.forks[e['j'][o]]:
                    if parent[f]==-2:
                        q=E[f]['r']/e['r']; heapq.heappush(heap,(c+k*(55*(1-(np.conj(h)*self._heading(f,ef,False)).real)+(600 if q>1.6 and E[f]['r']>2*k else 50 if q>1.45 else 0)),f,ef,i))
        PZ,PE,U,B,C=[],[],[],{},{}
        def add(i,at): z=E[i]['z'] if start[i]==0 else E[i]['z'][::-1]; B[i]=len(PZ); C[i]=at; PZ.extend(z); PE.extend([len(B)-1]*len(z)); U.extend((np.arange(len(z))+1)/len(z))
        for i in order: add(i,-1 if parent[i]<0 else B[parent[i]]+E[parent[i]]['L']-1)
        rest=[i for i in range(n) if parent[i]==-2]
        for _ in range(12):                                             # pieces cut off by leaves hang on the nearest wood
            if not rest: break
            tree=cKDTree(np.c_[np.real(PZ),np.imag(PZ)]); found={}
            for i in rest:
                z=E[i]['z'][[0,-1]]; d,at=tree.query(np.c_[z.real,z.imag]); end=int(d[1]<d[0])
                if d[end]<16*k: found[i]=(end,int(at[end]))
            if not found: break
            for i,(end,at) in found.items(): start[i]=end; add(i,at)
            rest=[i for i in rest if i not in found]
        self.ids=list(B); self.rest=rest; self.z=np.array(PZ); self.pe=np.array(PE); self.u=np.float32(U); self.bd=np.array([B[i] for i in self.ids]); self.at=np.array([C[i] for i in self.ids])
        self.L=np.array([E[i]['L'] for i in self.ids],float); self.r=np.array([E[i]['r'] for i in self.ids]); self.pa=np.where(self.at>=0,self.pe[self.at],-1)

    def _heading(self,i,end,out):
        z=self.E[i]['z']; z=z if end==0 else z[::-1]; q=z[min(len(z)-1,9)]-z[0]; q=q/(abs(q)+1e-6); return -q if out else q

    # ---- one oscillator per segment ----------------------------------------------
    def _simulate(self,winds,seed,sway,flutter,own):
        z,bd,at,pa,u=self.z,self.bd,self.at,self.pa,self.u; m=len(self.ids); L,r=self.L/self.k,self.r/self.k; load=L*(r/1.2)
        for e in range(m-1,-1,-1):
            if pa[e]>=0: load[pa[e]]+=load[e]
        g=np.random.default_rng(seed); hz=240; keep=hz//self.hz; N=int((self.seconds+self.warmup+.6)*hz)
        f=np.clip(2.5*(r/1.2)**.55*((load+20)/40)**-.56,.26,2.1)*g.uniform(.78,1.28,m); damp=g.uniform(.13,.26,m); self.freq=f
        bend=sway*.00098*np.minimum(L,170)/r**1.45*g.uniform(.4,1.75,m)
        turn=flutter*.17*np.exp(-load/190)*np.clip((L-7)/22,0,1)*np.minimum(1,(1.7/r)**2)*g.uniform(.5,1.5,m)      # stubs on a trunk do not turn alone
        self.tip=tip=z[bd+self.L.astype(int)-1]; d=tip-z[bd]; d=d/(abs(d)+1e-6); mid=(tip+z[bd])/2; x,y=mid.real/self.k,mid.imag/self.k
        waves=[(g.uniform(-1,1)/g.uniform(110,520),g.uniform(-1,1)/g.uniform(110,400),g.uniform(.18,1.5),g.uniform(0,6.28),g.uniform(0,6.28)) for _ in range(14)]
        fr=g.uniform(.15,1.35,(m,3)); fp=g.uniform(0,6.28,(m,3)); late=g.uniform(-.45,.55,m); w=2*np.pi*f; q=np.zeros(m); v=q*0; B=np.zeros((-(-N//keep),m),'f')
        for i in range(N):
            t=i/hz-self.warmup; G=q*0; S=q*0
            for o,s in winds: a=s*np.exp(-.5*((t-late-.0003*y-o.arrival(mid.real/self.W))/o.width)**2); G=G+a; S=S+o.direction*a
            P=[6.28*(a*x+b*y-.9*c*t)+p for a,b,c,p,_ in waves]; n1=sum(np.sin(p) for p in P)/3.7; n2=sum(np.sin(p+c[4]) for p,c in zip(P,waves))/3.7
            alone=np.sin(6.283*fr*t+fp).sum(1)/1.7; Fx=.12+S*(.85+.55*n1)+.3*n1; Fy=(.1+.55*G)*n2
            F=bend*(d.real*Fy*1.3-d.imag*Fx)+turn*(.16+.95*G)*(own*alone+(1-own)*n2-.35*d.imag*S)
            v+=(w*w*(F-q)-2*damp*w*v)/hz; q=q+v/hz
            if i%keep==0: B[i//keep]=q
        self.dz=dz=np.diff(z,prepend=z[0]); TH0,TH,S0=np.zeros_like(B),np.zeros_like(B),np.zeros(B.shape,'complex64')
        for e in range(m):
            p=at[e]
            if p>=0:
                h=pa[e]; TH0[:,e]=TH0[:,h]*(1-u[p])+TH[:,h]*u[p]; S0[:,e]=S0[:,h]+self._along(TH0,TH,h,p)+np.exp(1j*TH0[:,e])*(z[bd[e]]-z[p])
            else: S0[:,e]=z[bd[e]]
            TH[:,e]=TH0[:,e]+B[:,e]
        self.TH0,self.TH,self.S0=TH0,TH,S0

    def _along(self,TH0,TH,h,p):
        k=np.arange(self.bd[h]+1,p+1); return (np.exp(1j*(TH0[:,h,None]*(1-self.u[k])+TH[:,h,None]*self.u[k]))*self.dz[k]).sum(1) if len(k) else 0

    # ---- crossings that look like one limb must not pull apart ---------------------
    def _close_gaps(self):
        E,ids,pa,bd,z=self.E,self.ids,self.pa,self.bd,self.z; m=len(ids); no={i:e for e,i in enumerate(ids)}
        END=np.stack([self.S0[:,e]+self._along(self.TH0,self.TH,e,bd[e]+int(self.L[e])-1) for e in range(m)],1); rhs=np.zeros((m,len(END)),complex); I,J,V=[],[],[]
        def spring(a,b,k):
            for x,y,v in ((a,a,k),(b,b,k),(a,b,-k),(b,a,-k)):
                if x>=0 and y>=0: I.append(x); J.append(y); V.append(v)
        stiff=np.maximum(self.r,.8)**2.2/np.maximum(self.L,4)
        for e in range(m): spring(e,int(pa[e]),stiff[e]); I.append(e); J.append(e); V.append(1e-5)
        for e,i in enumerate(ids):
            o=1-self.start[i]; fork=E[i]['j'][o]; mates=[(f,k) for f,k in self.forks.get(fork,()) if f!=i and f in no] if fork else []
            if not mates: continue
            h=self._heading(i,o,True); line=lambda q:(np.conj(h)*self._heading(q[0],q[1],False)).real; f,kf=max(mates,key=line); b=no[f]; thin=min(E[i]['r'],E[f]['r'])/self.k
            if line((f,kf))<(.5 if thin>1.8 else .72) or pa[b]==e or pa[e]==b or (thin<1.35 and any(pa[no[q]]==e for q,_ in mates)): continue
            to,shift=(int(pa[b]),self.S0[:,b]-z[bd[b]]) if kf==self.start[f] else (b,END[:,b]-self.tip[b])
            if to==e: continue
            gap=END[:,e]-self.tip[e]-shift; spring(e,to,6.); rhs[e]-=6*gap
            if to>=0: rhs[to]+=6*gap
        lu=splu(coo_matrix((V,(I,J)),(m,m)).tocsc()); self.SG=(lu.solve(rhs.real.copy())+1j*lu.solve(rhs.imag.copy())).T.astype('complex64'); self.SG0=np.zeros_like(self.SG)
        for e in range(m):
            p=self.at[e]
            if p>=0: self.SG0[:,e]=self.SG0[:,pa[e]]*(1-self.u[p])+self.SG[:,pa[e]]*self.u[p]

    # ---- which segment carries each pixel ------------------------------------------
    def _own_pixels(self):
        A,z,H,W,k=self.rgba[...,3],self.z,self.H,self.W,self.k; eight=np.ones((3,3)); y,x=np.nonzero(A>3); n=min(12,len(z))
        d,i=cKDTree(np.c_[z.real,z.imag]).query(np.c_[x,y],k=n,workers=-1); d,i=d.reshape(len(x),n),i.reshape(len(x),n)
        r=cv.distanceTransform((A>60).astype('uint8'),cv.DIST_L2,5)[np.clip(z.imag.astype(int),0,H-1),np.clip(z.real.astype(int),0,W-1)]; best=np.argmin(d**2-1.15*r[i]**2,1); near=i[np.arange(len(x)),best]; close=d[:,0]
        keep=close<34*k
        if self.rest: q=np.concatenate([self.E[e]['z'] for e in self.rest]); keep&=close<=cKDTree(np.c_[q.real,q.imag]).query(np.c_[x,y],workers=-1)[0]+.01
        solid=np.zeros((H,W),bool); solid[y[keep],x[keep]]=A[y[keep],x[keep]]>25; lab,c=nd.label(solid,eight); ok=np.zeros(c+1,bool); q=keep&(close<1.6); ok[lab[y[q],x[q]]]=True; ok&=nd.sum(solid,lab,range(c+1))>=14*k*k; ok[0]=False
        keep&=nd.binary_dilation(ok[lab],eight)[y,x]; self.loose=A>25; self.loose[y[keep],x[keep]]=False; y,x,near=y[keep],x[keep],near[keep]
        own=np.full((H,W),-1); own[y,x]=near
        for _ in range(3):                                              # a stray pixel joins the majority around it
            nb=np.stack([own[np.clip(y+a,0,H-1),np.clip(x+b,0,W-1)] for a in range(-2,3) for b in range(-2,3)],1); s=np.where(nb>=0,self.pe[nb],-1); cur=s[:,12]
            votes=(s[:,:,None]==s[:,None,:]).sum(2)*(s>=0); top=votes.argmax(1); row=np.arange(len(y)); move=(s[row,top]!=cur)&((s==cur[:,None]).sum(1)<=6); own[y[move],x[move]]=nb[row,top][move]
        self.px,self.py,self.near=np.int32(x),np.int32(y),np.int32(own[y,x])

    def _ready(self):
        self.dz=np.diff(self.z,prepend=self.z[0]); c=self.rgba[self.py,self.px].astype('f'); c[:,:3]*=c[:,3:]/255; self.color=c.T.copy(); self.offset=np.complex64(self.px+1j*self.py-self.z[self.near]); self.tree=cKDTree(np.c_[self.z.real,self.z.imag])

    @property
    def segments(self): return len(self.bd)
    def pose(self,t):
        """Position (x+iy) and turn in radians of every skeleton point at time t."""
        if not 0<=t<=self.seconds: raise ValueError('Time outside simulation')
        q=(t+self.warmup)*self.hz; i=min(int(q),len(self.TH)-2); f=q-i; at=lambda a:a[i]*(1-f)+a[i+1]*f; pe,u=self.pe,self.u
        th=at(self.TH0)[pe]*(1-u)+at(self.TH)[pe]*u; c=np.cumsum((np.exp(1j*th)*self.dz).astype(complex)); return at(self.S0)[pe]+c-c[self.bd][pe]+at(self.SG0)[pe]*(1-u)+at(self.SG)[pe]*u,th
    def attach(self,points): """Skeleton index that carries each (x, y), for leaves or fruit."""; return self.tree.query(np.asarray(points,float))[1]
    def carry(self,points,index,pose):
        """Where attached points are now, and their turn."""
        P,th=pose; p=np.asarray(points,float); q=P[index]+np.exp(1j*th[index])*(p[...,0]+1j*p[...,1]-self.z[index]); return np.stack([q.real,q.imag],-1),th[index]
    def draw(self,rgb,t,pose=None):
        P,th=pose or self.pose(t); H,W=self.H,self.W; q=P[self.near]+np.exp(1j*th[self.near])*self.offset; x,y=q.real,q.imag; i,j=np.floor(x).astype(int),np.floor(y).astype(int); ok=(i>=0)&(i<W-1)&(j>=0)&(j<H-1)
        i,j,fx,fy=i[ok],j[ok],np.float32(x-np.floor(x))[ok],np.float32(y-np.floor(y))[ok]; m=self.color[:,ok]; o=j*W+i; S=np.zeros((4,H*W),'f')
        for d,w in ((0,(1-fx)*(1-fy)),(1,fx*(1-fy)),(W,(1-fx)*fy),(W+1,fx*fy)):
            for c in range(4): S[c]+=np.bincount(o+d,m[c]*w,H*W).astype('f')
        S=S.reshape(4,H,W); a=S[3]; flat=np.minimum(a,255); seam=np.maximum(cv.morphologyEx(flat,cv.MORPH_CLOSE,cv.getStructuringElement(cv.MORPH_ELLIPSE,(3,3)))-flat,0)*.9; b=cv.blur(a,(5,5))+1
        for c in range(3): S[c]+=cv.blur(S[c],(5,5))/b*seam
        a+=seam; s=1/np.maximum(a/255,1); A=np.clip(a/255,0,1); out=np.stack([S[c]*s for c in range(3)],-1)+rgb*(1-A[...,None]); return np.uint8(np.clip(out+.5,0,255))
