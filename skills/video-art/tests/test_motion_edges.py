import sys
from pathlib import Path
import numpy as np
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from videoart import acting, painterly
from videoart.exact import Rain


def test_wrap_both_axes():
    mask=np.ones((1080,1920),np.uint8)
    rain=Rain(mask.shape,[[0,0],[8,6]],[[-1e-16,-1e-16],[-17.3,87.6]],[1,2])
    for n in range(4800):
        drops=list(rain.visible(n/24,mask))
        assert len(drops)==2
        assert all(0<=x<1920 and 0<=y<1080 for x,y,_ in drops)


def test_locked_grade():
    rgb=np.full((2,4,3),42,np.uint8)
    rgb[:,2:]=210
    neutral=np.ones((2,4),np.uint8)*255
    pose=neutral.copy()
    pose[:,2:]=0
    grade=painterly.fit(rgb,neutral,rgb+15)
    np.testing.assert_array_equal(grade(rgb,neutral)[:,:2],grade(rgb,pose)[:,:2])
    np.testing.assert_array_equal(grade(rgb,pose)[:,2:],rgb[:,2:])


def test_extended_arm():
    axis=np.array([.6,.8,0])
    np.testing.assert_allclose(acting.reach3d(np.zeros(3),axis*3,2,1,axis),axis*2)
    with pytest.raises(ValueError):
        acting.reach3d(np.zeros(3),axis*2,2,1,axis)
    with pytest.raises(ValueError):
        acting.reach3d(np.zeros(3),axis*4,2,1,axis)
