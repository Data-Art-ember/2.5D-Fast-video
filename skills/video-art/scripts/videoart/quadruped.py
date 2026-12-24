"""Side view four-beat walk on level ground. Phase measured in strides."""
import numpy as np

def walk(cycle,origin,stride,length,lift,stance=.64):
    if not .5<stance<1 or min(stride,length,lift)<=0:
        raise ValueError("Expected a walking gait and positive dimensions")
    x,y=origin
    feet={}
    for name,phase in zip(('hindL','frontL','hindR','frontR'),(0,.22,.5,.72)):
        step=np.floor(cycle-phase)+phase
        u=np.clip((cycle-step-stance)/(1-stance),0,1)
        offset=length*(.5 if name.startswith('front') else -.5)
        feet[name]=(x+offset+stride*(step+.5*stance+u*u*(3-2*u)),y-lift*np.sin(np.pi*u)**2)
    return (x+cycle*stride,y),feet
