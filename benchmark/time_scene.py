"""Time any project with a scene.py that has frame(t). Draws and saves PNG files, as the Blender test does.
python time_scene.py PROJECT [frames]"""
import os,sys,time,tempfile
import numpy as np,cv2 as cv
n=int(sys.argv[2]) if len(sys.argv)>2 else 20
os.chdir(sys.argv[1]); sys.path.insert(0,os.getcwd())
from scene import frame
frame(.1)
with tempfile.TemporaryDirectory() as d:
    s=time.time()
    for i in range(n): a=np.asarray(frame(1+i*.3)); cv.imwrite(f'{d}/f.png',cv.cvtColor(a[:,:,:3],cv.COLOR_RGB2BGR))
    print('RESULT %d x %d, %.3f s per frame'%(a.shape[1],a.shape[0],(time.time()-s)/n))
