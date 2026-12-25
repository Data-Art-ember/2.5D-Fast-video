import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from videoart import back_panel,hem_offsets

def test_drape():
    q=np.zeros((7,6,3))
    q[:,:,1]=[.86,.46,.08]*2
    q[:,:3,0]=-.1
    q[:,3:,0]=.1
    q[:,2,2]=np.linspace(0,-.32,7)
    for fps,size in [(24,1),(30,.8)]:
        kw=dict(fps=fps,scale=size,legs=tuple(range(6)))
        a=back_panel(q*size,**kw)
        assert np.isfinite(a).all() and np.max(abs(a[:,0]))<1e-5
        assert not np.allclose(a[0],a[-1])
        assert np.array_equal(a[::-1],back_panel(q*size,**kw)[::-1])
        assert not back_panel(q*size,enabled=False,**kw).any()
        y,x=np.mgrid[-1:2:9j,-30:30:8j]
        d=hem_offsets(a[-1],x,y,center=0,half_widths=(9,16))
        assert np.isfinite(d).all() and np.max(abs(np.array(d)[:,-1]))<1e-4
