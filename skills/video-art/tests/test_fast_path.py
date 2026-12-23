"""Output, crop safety and deterministic smoke against a padded full frame."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from videoart.region import active_region
from videoart import smoke
from render import rgb_frame
from PIL import Image
import numpy as np

m=np.zeros((23,41),bool)
assert active_region(m,padding=0) is None
m[7,39]=True
assert active_region(m,padding=3,align=4)==(slice(4,12),slice(36,41))
m[0,0]=True
assert active_region(m,padding=1)==(slice(0,9),slice(0,41))
a=np.random.default_rng(412).integers(0,256,(240,320,3),dtype=np.uint8)
for frame in [a,a[:,::-1],a[:,::2]]:
    size,b=rgb_frame(Image.fromarray(frame))
    assert rgb_frame(frame)==(size,b)
    assert bytes(rgb_frame(frame,share=True)[1])==b
for bad in (a[:,:,0],a.astype('f'),Image.new('L',(32,32))):
    try:rgb_frame(bad)
    except ValueError:pass
    else:raise AssertionError('accepted non-RGB frame')
bg=a.copy()
for x,y in [(160,180),(0,0),(319,239),(-800,200)]:
    im=smoke(a,2,(x,y),[],height=60)
    assert np.array_equal(bg,a) and not np.shares_memory(a,im)
    assert np.array_equal(im,smoke(a,2,(x,y),[],height=60,visible=np.ones(a.shape[:2])))
    if x==160:
        assert np.any(im!=bg) and np.array_equal(im[:,:40],bg[:,:40])
        patch=smoke(a[:,50:270],2,(x-50,y),[],height=60)
        assert np.array_equal(im[:,50:270],patch)
    if x<0:assert np.array_equal(im,a)
print('RGB, region and smoke OK')

# Control pixel at the reflected edge of a previously too-tight blur box.
from airflow import Wind
narrow=np.random.default_rng(42).integers(0,256,(120,90,3),'u1')
ref=smoke(narrow,12.5,(45,60),[Wind()],visible=narrow[:,:,0]/255.)
assert np.array_equal(narrow[26,24],ref[26,24])
