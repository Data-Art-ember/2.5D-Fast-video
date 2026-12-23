"""Fixed focal length inverse projection from an estimated inverse depth map."""
import cv2 as cv
import numpy as np

def projection(depth, size, *, shift=(0,0), forward=0, pitch=0, focal=1, span=1):
    d=np.asarray(depth,dtype='f')
    h,w=d.shape
    W,H=size
    if min(W,H,h,w)<2 or min(focal,span)<=0 or not np.isfinite(d).all() or d.min()<0 or forward*d.max()>=1:
        raise ValueError('Check resolution, lens and depth. Camera would cross a surface.')
    y,x=np.mgrid[:H,:W].astype('f')
    x=(x-(W-1)/2)*span*w/W
    y=(y-(H-1)/2)*span*w/W
    f=w*focal
    c,s=np.cos(pitch),np.sin(pitch)
    denom=c+y*s/f
    if denom.min()<=0: raise ValueError('Pitch too steep')
    a,b=x/denom,(y*c-f*s)/denom
    z=1.
    for _ in range(7):
        mx=np.float32((w-1)/2+a+(shift[0]*w-forward*a)*z)
        my=np.float32((h-1)/2+b+(shift[1]*h-forward*b)*z)
        z=.45*z+.55*cv.remap(d,mx,my,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    if not np.isfinite(mx+my).all() or mx.min()<-.5 or my.min()<-.5 or mx.max()>w-.5 or my.max()>h-.5:
        raise ValueError('Outside source. Reduce span or supply more background.')
    return mx,my

def sample(image,maps):
    return cv.remap(image,*maps,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
