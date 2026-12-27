"""Verify decoded timing, levels and motion. Numerical checks cannot judge acting or style."""
import argparse
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
import numpy as np
import cv2


def probe(file,*args):
    raw=subprocess.check_output(["ffprobe","-v","error",*args,"-of","json",str(file)])
    return json.loads(raw)


def flash_fraction(before, middle, after, threshold=42):
    """Fraction of pixels brighter or darker than both neighbours by > threshold."""
    center = middle.astype(np.int16)
    left, right = center - before, center - after
    return float(np.mean(((left > threshold) & (right > threshold)) |
                         ((left < -threshold) & (right < -threshold))))


def inspect(file,count,fps,sound,cuts=()):
    info=probe(file,"-show_streams")["streams"]
    picture=next(s for s in info if s["codec_type"]=="video")
    audio=next((s for s in info if s["codec_type"]=="audio"),None)
    dt=1/fps
    # Presentation timestamps are in decoded order even when the codec reorders frames.
    ticks=probe(file,"-select_streams","v:0","-show_entries","frame=best_effort_timestamp_time")
    ts=np.array([float(f["best_effort_timestamp_time"]) for f in ticks["frames"]])
    errors=[]
    if len(ts)!=count:
        errors.append("frame count")
    if abs(float(Fraction(picture["avg_frame_rate"]))-fps)>.0001:
        errors.append("fps")
    deviation=np.max(np.abs(ts-np.arange(len(ts))*dt))
    if deviation>.0002:
        errors.append("timestamps")
    if abs(float(picture["duration"])-count*dt)>dt/2:
        errors.append("duration")
    if sound and audio is None:
        errors.append("missing sound")
    if audio and abs(float(audio["duration"])-count*dt)>.05:
        errors.append("audio length")
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(file),"-f","null","-"],check=True)
    cap=cv2.VideoCapture(str(file))
    prev=None
    lum=[]
    changes=[]
    older=last=None
    flashes=[]
    # A cut is the first zero-based frame of a new shot.
    skip={i for cut in cuts for i in (cut-1,cut)}
    while cap.isOpened():
        ok,img=cap.read()
        if not ok:
            break
        small=cv2.resize(img,(224,126),interpolation=cv2.INTER_AREA)
        gray=cv2.cvtColor(small,cv2.COLOR_BGR2GRAY)
        center=len(lum)-1
        if older is not None and center not in skip:
            fraction=flash_fraction(older,last,gray)
            if fraction:
                flashes.append(dict(frame=center,seconds=round(center/fps,5),
                                    fraction=round(fraction,6)))
        older,last=last,gray
        lum.append(float(gray.mean()))
        if prev is not None:
            changes.append(float(cv2.absdiff(small,prev).mean()))
        prev=small
    cap.release()
    if len(lum)!=count:
        errors.append("decode count")
    if not lum:
        raise ValueError("Empty video")
    holds=[i+1 for i,d in enumerate(changes) if d==0]
    abrupt=[(round((i+1)/fps,4),round(changes[i],2)) for i in np.argsort(changes)[::-1][:15]]
    report=dict(movie=file.name,frames=len(ts),decoded=len(lum),fps=fps,
                size=[picture["width"],picture["height"]],seconds=float(picture["duration"]),
                sound=audio and audio["codec_name"],audio_seconds=audio and float(audio["duration"]),
                worst_timestamp_error_ms=round(1000*float(deviation),5),
                mean_luma_range=[round(min(lum),2),round(max(lum),2)],
                equal_small_frames=holds[:40],equal_count=len(holds),largest_changes=abrupt,
                flash_candidates=sorted(flashes,key=lambda row:-row["fraction"])[:10],
                errors=errors)
    print(json.dumps(report,indent=2,default=float))
    return bool(errors)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("film",type=Path)
    parser.add_argument("--frames",type=int,required=True)
    parser.add_argument("--fps",type=float,default=48)
    parser.add_argument("--audio",action="store_true")
    parser.add_argument("--cuts",nargs="+",type=int,default=[],
                        help="First frame of each new shot, counted from zero")
    a=parser.parse_args()
    if any(not 0 < cut < a.frames for cut in a.cuts):
        parser.error("Cut frames must be inside the film after frame zero")
    sys.exit(inspect(a.film,a.frames,a.fps,a.audio,a.cuts))
