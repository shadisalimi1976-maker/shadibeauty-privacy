import numpy as np, cv2
INLIP_=[78,191,80,81,82,13,312,311,310,415,308,324,318,402,317,14,87,178,88,95]
def dentfix(img,f,fw,hm=None):
    """Hide dark/metal dental fillings inside the open mouth (inpaint grey-dark spots)."""
    gap=np.linalg.norm(f[13]-f[14])/fw
    if gap<0.04: return img
    im8=np.clip(img,0,255).astype(np.uint8)
    mm=np.zeros(im8.shape[:2],np.uint8); cv2.fillPoly(mm,[f[INLIP_].astype(np.int32)],255)
    mm=cv2.dilate(mm,np.ones((3,3),np.uint8),iterations=int(fw*0.01)+1)
    x,y,w,h=cv2.boundingRect(f[INLIP_].astype(np.int32)); p=int(fw*0.05)
    x0,y0=max(x-p,0),max(y-p,0); x1,y1=min(x+w+p,im8.shape[1]),min(y+h+p,im8.shape[0])
    cr=im8[y0:y1,x0:x1]; hsv=cv2.cvtColor(cr,cv2.COLOR_BGR2HSV).astype(np.float32)
    S,V=hsv[...,1],hsv[...,2]; Hh=hsv[...,0]
    lab=cv2.cvtColor(cr,cv2.COLOR_BGR2LAB).astype(np.float32); A=lab[...,1]-128
    metal=(A<16)&(S<120)&(V<195)         # grey / dark metal, not red tissue, not bright white teeth
    bad=(metal&(mm[y0:y1,x0:x1]>0)).astype(np.uint8)*255
    if hm is not None: bad[hm[y0:y1,x0:x1]>0.3]=0
    bad=cv2.morphologyEx(bad,cv2.MORPH_OPEN,np.ones((2,2),np.uint8))
    # only keep blobs that touch a darker grey core (real fillings), ignore thin tooth edges
    bad=cv2.dilate(bad,np.ones((3,3),np.uint8),iterations=max(2,int(fw*0.014)))
    bad=bad&mm[y0:y1,x0:x1]
    if bad.sum()==0: return img
    fix=cv2.inpaint(cr,bad,max(3,int(fw*0.02)),cv2.INPAINT_TELEA)
    fix=cv2.GaussianBlur(fix,(0,0),2.0)*0.85*(bad[...,None]/255.0)+cr*(1-bad[...,None]/255.0)
    out=img.copy(); out[y0:y1,x0:x1]=fix; return out
