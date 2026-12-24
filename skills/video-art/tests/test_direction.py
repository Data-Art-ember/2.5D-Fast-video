import unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import numpy as np
from videoart import acting,cloth,fire,painterly,quadruped,rope,sequence,weather

class Direction(unittest.TestCase):
    def test_grip(self):
        for angle in np.linspace(-1,1,48):
            grip,tip=acting.tool([10,0],angle,[3,12])
            elbow=acting.reach([0,0],grip,8,7)
            np.testing.assert_allclose([np.linalg.norm(elbow),np.linalg.norm(grip-elbow),np.linalg.norm(tip-grip)],[8,7,9])
        with self.assertRaises(ValueError):acting.reach([0,0],[50,0],8,7)
    def test_support(self):
        last={}
        for t in np.linspace(0,4,241):
            _,feet=quadruped.walk(t,[0,10],32,45,6)
            fixed={k:x for k,(x,y) in feet.items() if y==10}
            self.assertGreaterEqual(len(fixed),2)
            for k in last.keys()&fixed.keys():self.assertAlmostEqual(last[k],fixed[k])
            last=fixed
    def test_drape(self):
        edge=[[0,5],[6,5],[12,5]]
        a=cloth.panel(edge,26,1,np.sin)
        np.testing.assert_allclose(a[0],edge)
        np.testing.assert_allclose(np.linalg.norm(np.diff(a,axis=0),axis=2),2)
        self.assertGreater(a[-1,0,0],0)
    def test_line(self):
        for x in range(3,22):
            p=rope.line([0,0],[x,4],22)
            np.testing.assert_allclose(p[[0,-1]],[[0,0],[x,4]])
            self.assertAlmostEqual(np.linalg.norm(np.diff(p,axis=0),axis=1).sum(),22,5)
    def test_fire(self):
        rgb=np.zeros((2,2,3),np.uint8)
        out=fire.glow(rgb,np.eye(2),.3)
        self.assertTrue(out[0,0,0]>out[0,0,2]>0 and not out[1,0].any())
        a=fire.embers(.1,[0,0],50)
        self.assertTrue(np.all((a[:,2]>=0)&(a[:,2]<=1)))
    def test_weather(self):
        for kind in ('rain','snow','dust'):
            def sample(t):return weather.fall(t,(320,180),99,kind)
            a=sample(1)
            self.assertFalse(np.array_equal(a,sample(2)))
            np.testing.assert_array_equal(a,sample(1))
    def test_grade(self):
        rgb=np.full((4,4,3),80,np.uint8)
        a=painterly.match(rgb,np.eye(4),rgb+80)
        self.assertTrue(a[0,0,0]>80)
        np.testing.assert_array_equal(a[0,1],rgb[0,1])
    def test_cut(self):
        shots=[180]*5+[168]
        for f in range(1008):
            mix=sequence.tracks(f,shots,12)
            self.assertAlmostEqual(sum(w for _,_,w in mix),1)
            self.assertTrue(all(0<=j<shots[i] for i,j,_ in mix))
        with self.assertRaises(IndexError):sequence.tracks(1008,shots,12)
if __name__=='__main__':unittest.main()
