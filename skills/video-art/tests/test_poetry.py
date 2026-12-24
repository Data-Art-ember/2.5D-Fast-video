import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from videoart import reference, impacts, through_mist
import numpy as np

class Poetry(unittest.TestCase):
    def test_tracks(self):
        for key,shape in [('plant',(2,3)),('row',(2,)),('ride',(4,))]:
            f=reference(key)
            for t in [.12,2.45]:
                a=f(t)
                self.assertEqual(a.shape,shape)
                self.assertTrue(np.isfinite(a).all())
                self.assertFalse(np.allclose(a,f(t+.13)))
                np.testing.assert_array_equal(a,f(t))
            if key=='ride':np.testing.assert_allclose(f(.3),f(1.3))
            else:np.testing.assert_array_equal(f(10),f(12))
        self.assertGreater(reference('load')[1],0)
        self.assertTrue(np.isfinite(reference('walk')(.1,64)).all())
    def test_contact(self):
        for h in [25,65]:
            m=np.zeros((h,80),bool)
            m[:,:32]=True
            f=impacts(m,7,15)
            a=f(.8)
            self.assertTrue(len(a)>0 and (a[:,0]<32).all())
            f(4)
            np.testing.assert_array_equal(a,f(.8))
            self.assertEqual(impacts(m,7,0)(2).shape,(0,3))
            x=np.full((h,80,3),22,np.uint8)
            for t,inside,outside in [(0,22,22),(.5,66,33),(1,44,44)]:
                r=through_mist(x,x*2,x*3,m,t)
                self.assertTrue((r[:,:32]==inside).all() and (r[:,32:]==outside).all())
