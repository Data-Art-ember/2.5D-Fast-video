"""Back panel, metres, positive Z away from camera."""
import numpy as np
import cv2 as cv

def back_panel(bones, *, fps=24, legs=(56,57,58,60,61,62), scale=1.,
               pixels_per_m=66., length_m=.79, widths=(.29,.67),
               projection=((1,0,.17),(0,-1,-.24)), enabled=True, z_toward_camera=False):
    """Return T x 14 x 15 x 2 pixel offsets relative to hip motion.
    Standing rear view. Metres, Y up, Z away. legs = hip/knee/ankle twice.
    scale is actor height relative to a 1.7 m adult. Length and widths
    are pattern dimensions at scale 1. Supply a unitless camera matrix.
    """
    bones=np.asarray(bones,float)
    cam=np.asarray(projection,float)
    if bones.ndim!=3 or bones.shape[2]!=3 or not len(bones) or len(legs)!=6 or min(legs)<0 or max(legs)>=bones.shape[1]:
        raise ValueError("Expected frames, joints, xyz and two leg triples")
    bones=bones[:,legs]/scale if scale>0 else bones
    if z_toward_camera:
        bones = bones * [1, 1, -1]
    params=np.array([fps,scale,pixels_per_m,length_m,*widths])
    if len(widths)!=2 or not np.isfinite(params).all() or min(params)<=0 or cam.shape!=(2,3) or not np.isfinite(cam).all():
        raise ValueError("Invalid camera or garment")
    if not np.isfinite(bones).all() or np.any(np.diff(bones[:,:,1].reshape(-1,2,3),axis=2)>=-1e-5):
        raise ValueError("Expected standing pose with descending hip, knee, ankle")
    if not enabled:
        return np.zeros((len(bones),14,15,2),'f')
    steps=int(np.ceil(96/fps))
    dt=1/(steps*fps)
    r,u=np.mgrid[0:1:14j,-1:1:15j]
    rest=np.stack([u*(.5*widths[0]+.5*(widths[1]-widths[0])*r),.91-length_m*r,-.115-.038*r+.012*np.cos(12*u)],2)
    ids=np.arange(r.size).reshape(r.shape)
    edges=[]
    for dy,dx,k in [(1,0,1),(0,1,1),(1,1,.52),(1,-1,.52),(2,0,.42),(0,2,.36)]:
        a=ids[:14-dy,max(0,-dx):15-max(0,dx)].ravel()
        edges.extend(zip(a,a+15*dy+dx,[k]*len(a)))
    a,b,k=np.array(edges).T
    a,b=a.astype(int),b.astype(int)
    norm=lambda d: np.sqrt((d*d).sum(1))+1e-10
    base=rest.reshape(-1,3)
    length=norm(base[b]-base[a])
    p=base.copy()
    vel=p*0
    frames=[]
    prev=bones[0]
    for pose in bones:
        for sub in range(steps):
            q=prev+(pose-prev)*((sub+1)/steps)
            hip=q[[0,3]].mean(0)
            anchor=np.array([hip[0],hip[1]-.86,hip[2]-.02])
            old=p.copy()
            p+=vel*.974**(96*dt)+((base+anchor-p)*24+[0,-9.81,0])*dt**2
            for _ in range(9):
                p[:15]=base[:15]+anchor
                d=p[b]-p[a]
                diff=d*(.16*k*(1-length/norm(d)))[:,None]
                for i in range(3):
                    p[:,i]+=np.bincount(a,diff[:,i],len(p))-np.bincount(b,diff[:,i],len(p))
                # Sliding contact with two tapered leg profiles.
                for j in (0,3):
                    h,l,f=q[j:j+3]
                    t=np.clip((h[1]-p[:,1])/(h[1]-l[1]),0,1)
                    s=np.clip((l[1]-p[:,1])/(l[1]-f[1]),0,1)
                    leg=h+t[:,None]*(l-h)+s[:,None]*(f-l)
                    rad=.115-.035*t-.018*s
                    push=leg[:,2]-rad+.95*(p[:,0]-leg[:,0])**2/rad
                    p[:,2]-=.32*np.maximum(0,p[:,2]-push)
                p[:,1]=np.maximum(p[:,1],.055)
            p[:15]=base[:15]+anchor
            vel=p-old
        prev=pose
        x,y,z=(p-base-anchor).reshape(rest.shape).transpose(2,0,1)
        frames.append((np.stack([x,y,z],2)@cam.T)*pixels_per_m*scale)
    return np.array(frames,'f')

def hem_offsets(grid,u,height,*,center,half_widths,top=.53,span=.46):
    """Sample on matching 2D maps of source X and height above feet / actor height."""
    if span<=0 or min(half_widths)<=0 or np.shape(grid)!=(14,15,2):
        raise ValueError("Invalid panel or UV mapping")
    r=np.clip((top-height)/span,0,1)
    col=np.clip((u-center)/(half_widths[0]*(1-r)+half_widths[1]*r),-1,1)
    delta=cv.remap(grid,np.float32(7+7*col),np.float32(13*r),cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    return delta[:,:,0],delta[:,:,1]
