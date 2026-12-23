"""Diffuse illumination, atmospheric scattering and camera response."""
import numpy as np
import cv2 as cv

def illuminate(rgb, beam, t, *, strength=1, drift=.035, seed=54, bounce=0, shade=0):
    h,w=rgb.shape[:2]
    rng=np.random.default_rng(seed)
    clouds=sum(cv.resize(rng.standard_normal((n,2*n),dtype='f'),(w,h),interpolation=cv.INTER_CUBIC)*k
               for n,k in [(4,.22),(11,.095),(29,.035)])
    y,x=np.mgrid[:h,:w].astype('f')
    cloud=cv.remap(clouds,x-drift*w*t,y,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
    shaft=np.clip(beam*strength*np.clip(.56+cloud,.04,1),0,1)
    a=rgb.astype('f')*(1-np.clip(np.asarray(shade),0,1)[...,None])
    tint=shaft[...,None]*np.float32([1,.988,.954])+np.asarray(bounce)[...,None]*np.float32([1,.55,.16])
    return np.uint8(np.clip(a+(255-a)*tint,0,255))

def exposure(rgb, stops):
    if not stops:return rgb.copy()
    gain=2.**stops
    L=(np.arange(256,dtype='f')/255)**2+.075*(max(0,stops)/6.5)**2
    lut=np.clip(255*np.sqrt(gain*L/(1+(gain-1)*L)),0,255)
    return cv.LUT(rgb,np.uint8(np.rint(lut)))
