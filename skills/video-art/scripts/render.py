"""Render a project-local scene.py frame(t) to a fresh MP4."""
import argparse, sys, subprocess, os
from pathlib import Path
from tempfile import TemporaryDirectory
from multiprocessing import get_context

def rgb_frame(image, *, share=False):
    """Use a view only for synchronous writes. Workers must return owned bytes."""
    if hasattr(image, 'mode'):
        if image.mode != 'RGB':
            raise ValueError("Expected PIL RGB")
        return image.size, image.tobytes()
    import numpy as np
    if not isinstance(image,np.ndarray) or image.dtype!=np.uint8 or image.ndim!=3 or image.shape[2]!=3:
        raise ValueError("Expected H x W x 3 RGB uint8")
    h,w=image.shape[:2]
    return (w,h), memoryview(np.ascontiguousarray(image)).cast('B') if share else image.tobytes()

def shot(i,fps):
    from scene import frame
    return rgb_frame(frame(i/fps))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('project',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--audio',type=Path)
    p.add_argument('--fps',type=int,default=60)
    p.add_argument('--seconds',type=float,default=15)
    p.add_argument('--workers',type=int,default=1,help='frames drawn in parallel; each worker loads the scene once')
    p.add_argument('--one-keyframe',action='store_true',help='avoid a visible pulse at keyframes on still, detailed pictures; slower to scrub')
    p.add_argument('--stage', choices=['motion','art','final'],default='final')
    args=p.parse_args()
    limit={'motion':480,'art':720,'final':0}[args.stage]
    if limit:
        args.fps=24
        os.environ['VIDEOART_PREVIEW_HEIGHT']=str(limit)
    else:
        os.environ.pop('VIDEOART_PREVIEW_HEIGHT',None)
    out=args.output.resolve()
    audio=args.audio.resolve() if args.audio else None
    count=round(args.fps*args.seconds)
    if args.fps<=0 or count<1 or args.workers<1 or out.exists() or out.suffix.lower()!='.mp4':
        p.error('Require positive duration and fps and a new .mp4 path')
    if audio and not audio.is_file(): p.error('Missing audio')
    plan_path=args.project/'MotionPlan.json'
    if plan_path.exists() or plan_path.is_symlink():
        subprocess.run([sys.executable,Path(__file__).resolve().with_name('preflight.py'),
                        args.project.resolve()],check=True)
        import json
        plan=json.loads(plan_path.read_text())
        if 'timeline' in plan and abs(plan['timeline']['duration']-args.seconds)>1e-6:
            p.error('Match --seconds to timeline duration')
        if not limit and plan.get('fps',args.fps)!=args.fps:
            p.error('Match final --fps to plan')
    elif (args.project/'Prompt.md').exists():
        print('Warning: legacy project without MotionPlan.json, skipping plan checks',file=sys.stderr)
    else:
        print('Standalone scene without a skill plan: no art or actor checks',file=sys.stderr)
    with TemporaryDirectory(dir=out.parent,prefix='.videoart-') as work:
        temp=Path(work)/'render.mp4'
        encode(args,audio,count,limit,temp)
        # Publish only complete files. A concurrent output must never be replaced.
        os.link(temp,out)

def encode(args,audio,count,limit,out):
    os.chdir(args.project)
    sys.path.insert(0,os.getcwd())
    from scene import frame
    (w,h),first=rgb_frame(frame(0),share=True)
    if min(w,h)<2 or w%2 or h%2: raise ValueError("Even dimensions required")
    cmd=['ffmpeg','-nostdin','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(args.fps),'-i','-']
    if audio: cmd+=['-i',str(audio),'-map','0:v','-map','1:a:0','-c:a','aac','-b:a','192k']
    if limit and h>limit:
        cmd+=['-vf',f'scale=-2:{limit}:flags=lanczos']
    if audio:
        cmd+=['-af','apad','-t',str(count/args.fps)]
    cmd+=['-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',*(['-g',str(count),'-sc_threshold','0'] if args.one_keyframe else []),'-movflags','+faststart',str(out)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        def write(shots):
            for i,(size,data) in enumerate(shots,1):
                if size!=(w,h): raise ValueError(f'Invalid frame {i}')
                proc.stdin.write(data)
        proc.stdin.write(first)
        del first
        if args.workers==1: write(rgb_frame(frame(i/args.fps),share=True) for i in range(1,count))
        else:
            with get_context('spawn').Pool(args.workers) as pool:       # bounded blocks keep memory flat
                step=args.workers*8
                write(s for a in range(1,count,step) for s in pool.starmap(shot,[(i,args.fps) for i in range(a,min(a+step,count))],chunksize=2))
        proc.stdin.close()
        if proc.wait(): raise RuntimeError("Encoding failed")
if __name__=='__main__': main()
