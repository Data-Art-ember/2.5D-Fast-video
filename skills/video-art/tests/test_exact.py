import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from videoart.exact import bands,Rain

def test_edges():
    a=np.zeros((10,20));b=a.copy()
    assert bands(a)==slice(0,0)
    a[1,3]=.0001;b[8,5]=1
    assert bands(a,b)==slice(1,9)
    assert bands(a,b,padding=2)==slice(0,10)

def test_rain():
    rng=np.random.default_rng(5)
    mask=rng.random((81,144));p=rng.random((3400,2))*[144,81]
    v=rng.normal(size=p.shape)*300
    lengths=rng.random(len(p))*20
    r=Rain(mask.shape,p,v,lengths)
    for t in (1.25,0,2.99,1.25):
        ref=[]
        for (x,y),(u,w),h in zip(p,v,lengths):
            i=int((x+t*u)%144);j=int((y+t*w)%81)
            if mask[j,i]>.9:ref.append((i,j,int(h)))
        assert list(r.visible(t,mask))==ref
