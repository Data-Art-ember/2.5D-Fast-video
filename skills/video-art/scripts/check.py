"""Decode video and check timing, size, audio and frame count."""
import argparse,json,subprocess
from fractions import Fraction
p=argparse.ArgumentParser()
p.add_argument('file')
p.add_argument('--seconds',type=float,default=15)
p.add_argument('--fps',type=int,default=60)
p.add_argument('--size',default='1920x1080')
p.add_argument('--silent',action='store_true')
a=p.parse_args()
streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',a.file]))['streams']
v=next(s for s in streams if s['codec_type']=='video')
sound=next((s for s in streams if s['codec_type']=='audio'),None)
actual=[f"{v['width']}x{v['height']}",str(Fraction(v['avg_frame_rate'])),int(v['nb_read_frames'])]
print(actual,'video',v['duration'],'audio',sound and sound.get('duration'))
if actual!=[a.size,str(a.fps),round(a.seconds*a.fps)] or abs(float(v['duration'])-a.seconds)>1/a.fps:
    raise SystemExit('Video contract mismatch')
if sound and a.silent:
    raise SystemExit('Unexpected audio in silent film')
if (not sound and not a.silent) or (sound and abs(float(sound['duration'])-a.seconds)>max(.05,1/a.fps)):
    raise SystemExit('Audio missing or duration mismatch')
subprocess.run(['ffmpeg','-v','error','-xerror','-i',a.file,'-f','null','-'],check=True)
# Rhythm: how much each frame differs from the last, against its neighbours. A spike is a flash or a jump.
import numpy as np
w,h=v['width']//4,v['height']//4
raw=subprocess.run(['ffmpeg','-v','error','-i',a.file,'-vf',f'scale={w}:{h}:flags=area,format=gray','-f','rawvideo','-'],check=True,capture_output=True).stdout
f=np.frombuffer(raw,np.uint8).reshape(-1,h,w)
d=np.array([np.abs(f[i+1].astype('i2')-f[i]).mean() for i in range(len(f)-1)])
if len(d)>12:
    r=d/np.maximum([np.median(d[max(0,i-6):i+7]) for i in range(len(d))],.02); bad=np.flatnonzero(r>1.8)+1
    print(f'rhythm: mean change {d.mean():.2f}, still frames {(d<.005).sum()}, largest step {r.max():.2f}x at {(r.argmax()+1)/a.fps:.2f}s'+(f' - look at {[round(b/a.fps,2) for b in bad[:8]]} s' if len(bad) else ''))
