"""Extract one complete, trimmed walk cycle. No source images are saved."""
import cv2, mediapipe as mp, numpy as np, json, sys
from mediapipe.tasks.python import vision
def extract(src,model,out):
    options=vision.PoseLandmarkerOptions(running_mode=vision.RunningMode.VIDEO,min_pose_detection_confidence=.35,base_options=mp.tasks.BaseOptions(model_asset_path=model))
    vid=cv2.VideoCapture(src)
    frames=[]
    with vision.PoseLandmarker.create_from_options(options) as pose:
        while True:
            ok,bgr=vid.read()
            if not ok: break
            result=pose.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)),len(frames)*100)
            if not result.pose_landmarks:raise ValueError('Untracked frame '+str(len(frames)))
            frames.append([[p.x,p.y,p.visibility] for p in result.pose_landmarks[0]])
    a=np.array(frames)
    if len(a)<8 or a[:,[11,12,23,24],2].min()<.5: raise ValueError('Inspect tracking')
    shoulders=a[:,11:13,:2].mean(1)
    hips=a[:,23:25,:2].mean(1)
    curves=np.column_stack((hips[:,1],shoulders[:,0]-hips[:,0],shoulders[:,1]-hips[:,1]))
    curves-=curves.mean(0)
    data=dict(frames=len(a),landmarks=a.shape[1],min_confidence=round(a[:,[11,12,23,24],2].min(),3),channels=['hip_y','lean','compression'],cycle=curves.round(6).tolist())
    with open(out,'w') as f:json.dump(data,f)
    print(data)
if __name__=='__main__':extract(*sys.argv[1:])
