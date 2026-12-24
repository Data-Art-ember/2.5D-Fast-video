"""Periodic hip and torso offsets from a single trimmed two-step cycle."""
import json
from pathlib import Path
import numpy as np

def walk_curve(path):
    data=json.loads(Path(path).read_text())
    samples=np.array(data['cycle'],float)[:,:2]
    if len(samples)<8 or not np.isfinite(samples).all():raise ValueError('Incomplete cycle')
    # Two harmonics of gait plus a small residual. Lock hip drop to contact.
    spec=np.fft.rfft(samples,axis=0)/len(samples)
    spec[0]=0
    spec[3]*=.25
    spec[4:]=0
    offset=-np.angle(spec[2,0])/2
    def sample(beat,height):
        theta=np.pi*beat+offset
        return 2*height*np.real(np.exp(1j*theta*np.arange(len(spec)))@spec)
    return sample

def reference(name, folder=None):
    """Load once. Timed tracks take seconds, riding takes cycles, load is static."""
    if name not in ('walk','ride','row','plant','load'):
        raise ValueError(name)
    root=Path(folder) if folder else Path(__file__).resolve().parents[2]/'assets/motion'
    path=root/(name+'.json')
    if name=='walk':
        return walk_curve(path)
    data=json.loads(path.read_text())
    if name=='load':
        points=np.asarray(list(data.values()),float)
        d=points[:,:2,:2].mean(1)-points[:,2:,:2].mean(1)
        slope=d[:,0]/-d[:,1]
        return float(np.median(slope)),float(np.ptp(slope))
    if name=='ride':
        coef=np.array([data[k] for k in ('lean','rise','ankle','nod')])
        def sample(cycle):
            a=2*np.pi*cycle
            return coef@[np.sin(a),np.cos(a),np.sin(2*a),np.cos(2*a)]
        return sample
    if name=='row':
        fps=data['fps']
        samples=np.column_stack((data['shoulder'],data['hand']))
    else:
        fps=15
        samples=np.asarray(data,float).transpose(1,0,2)
    def at(t):
        u=np.clip(t*fps,0,len(samples)-1)
        n=int(u)
        return samples[n]+(u-n)*(samples[min(n+1,len(samples)-1)]-samples[n])
    return at
