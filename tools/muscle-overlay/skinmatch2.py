# usage: skinmatch2.py A_dir B_dir out_frames_dir K   (A frames already SDR 8-bit)
import sys, glob, os, numpy as np, cv2
a,b,od,K=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4])
CHEEK=[50,101,118,117,123,187,205,36,280,330,347,346,352,411,425,266,151,9,108,337]
def stats(d,ids):
    F=np.load(d+'/track.npz')['F']; fs=sorted(glob.glob(d+'/frames/*.png')); px=[]
    for k in ids:
        lab=cv2.cvtColor(cv2.imread(fs[k]),cv2.COLOR_BGR2LAB).astype(np.float32)
        for i in CHEEK:
            x,y=F[k][i].astype(int); px.append(lab[max(y-5,0):y+5,max(x-5,0):x+5].reshape(-1,3))
    p=np.concatenate(px); return p.mean(0),p.std(0)
fa=sorted(glob.glob(a+'/frames/*.png')); nb=len(glob.glob(b+'/frames/*.png'))
ma,sa=stats(a,range(0,len(fa),15)); mb,sb=stats(b,range(60,min(nb,400),15))
print('A',ma.round(1),sa.round(1),'B',mb.round(1),sb.round(1))
os.makedirs(od,exist_ok=True)
for f in fa:
    lab=cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2LAB).astype(np.float32)
    lab=lab*(1-K)+((lab-ma)*(sb/sa)+mb)*K
    cv2.imwrite(os.path.join(od,os.path.basename(f)),cv2.cvtColor(np.clip(lab,0,255).astype(np.uint8),cv2.COLOR_LAB2BGR))
