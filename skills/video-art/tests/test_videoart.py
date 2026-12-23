"""Run from the skill folder with python tests/test_videoart.py."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import numpy as np
from videoart import projection,sample,illuminate,exposure,reveal,swallows
for w,h in [(480,270),(270,480),(384,256)]:
    y,x=np.mgrid[:h,:w].astype('f')
    d=.4+.55*x/w
    rgb=np.full((h,w,3),75,np.uint8)
    sky=np.full_like(rgb,200)
    m=projection(d,(w,h))
    assert np.allclose(m[0],x) and np.allclose(m[1],y)
    b=projection(d,(w,h),span=.76,shift=(.03,-.02),forward=.15,pitch=.015)
    assert sample(rgb,b).shape==rgb.shape
    c=projection(d,(w,h),span=.76,shift=(.05,0))
    assert (c[0]-x*.76)[:,w-1].mean()>(c[0]-x*.76)[:,0].mean()
    mask=np.float32(x>w/2)
    out=reveal(rgb,sky,mask,b,spill=0)
    assert np.all(out[:,0]==75) and np.all(out[:,-1]==200)
    assert np.array_equal(reveal(rgb,sky,mask,b,visibility=0),rgb)
    assert np.array_equal(exposure(rgb,0),rgb) and exposure(rgb,3).mean()>75
    a=illuminate(rgb,mask,0)
    assert np.array_equal(a[:,0],rgb[:,0]) and not np.array_equal(a,illuminate(rgb,mask,2))
    for direction in [-1,1]:
        def birds(t):return swallows(sky,t,start=1,duration=3,count=8,direction=direction)
        test=birds(2.5)
        assert not np.array_equal(test,sky) and np.array_equal(birds(0),sky)
        assert np.array_equal(test,birds(2.5)) and not np.array_equal(test,birds(2.6))
    try:projection(d,(w,h),shift=(2,0))
    except ValueError:pass
    else:raise AssertionError('invalid path')
    print('OK',w,h)
