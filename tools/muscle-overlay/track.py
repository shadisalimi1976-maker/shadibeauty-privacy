import sys, glob, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
d=sys.argv[1]
files=sorted(glob.glob(d+'/frames/*.png'))
fl=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=d+'/face.task'),running_mode=vision.RunningMode.VIDEO,num_faces=1))
hl=vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(base_options=BaseOptions(model_asset_path=d+'/hand.task'),running_mode=vision.RunningMode.VIDEO,num_hands=2,min_hand_detection_confidence=0.3,min_tracking_confidence=0.3))
F=[];H=[]
for i,f in enumerate(files):
    im=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB); h,w=im.shape[:2]
    mi=mp.Image(image_format=mp.ImageFormat.SRGB,data=im); ts=int(i*1000/30)
    r=fl.detect_for_video(mi,ts)
    F.append(np.array([[p.x*w,p.y*h] for p in r.face_landmarks[0]]) if r.face_landmarks else np.full((478,2),np.nan))
    rh=hl.detect_for_video(mi,ts)
    hh=np.full((2,21,2),np.nan)
    for k,lm in enumerate(rh.hand_landmarks[:2]): hh[k]=[[p.x*w,p.y*h] for p in lm]
    H.append(hh)
F=np.array(F);H=np.array(H)
print('face missing',np.isnan(F[:,0,0]).sum(),'hand frames',(~np.isnan(H[:,0,0,0])).sum())
np.savez(d+'/track.npz',F=F,H=H)
