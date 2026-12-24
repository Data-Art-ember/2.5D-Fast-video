import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from videoart.acting import reach3d, sleeve_seam

def test_rowing():
    for size in (22, 36, 54):
        a = np.zeros(3)
        for phase in np.linspace(0, 2*np.pi, 240):
            w = size*np.array([.21+.065*np.cos(phase), .1, .1*np.sin(phase)])
            e = reach3d(a, w, .18*size, .16*size, [0, 1, 0])
            np.testing.assert_allclose([np.linalg.norm(e),np.linalg.norm(w-e)],size*np.array([.18,.16]))
            roll = .9*np.sin(phase)
            seam = sleeve_seam(e,w,[0,0,1],roll,1.)
            offsets = seam - np.linspace(e,w,5)
            np.testing.assert_allclose(offsets @ offsets[0],np.cos(np.linspace(0,roll,5)))
            np.testing.assert_allclose(offsets @ (w-e),0,atol=1e-10)

def test_invalid_pose():
    with np.testing.assert_raises(ValueError):
        reach3d([0,0,0],[5,0,0],1,1,[0,1,0])
