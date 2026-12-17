import sys, glob, numpy as np, cv2, mediapipe as mp
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import Delaunay
from mediapipe.tasks.python import vision, BaseOptions
d=sys.argv[1]; texf=sys.argv[2]; out=sys.argv[3]; only=[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None
files=sorted(glob.glob(d+'/frames/*.png'))
T=np.load(d+'/track.npz'); F=gaussian_filter1d(T['F'],1.0,axis=0); H=T['H']; N=len(files)
tex=cv2.imread(texf)
fl=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=d+'/face.task')))
r=fl.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(tex,cv2.COLOR_BGR2RGB)))
th,tw=tex.shape[:2]; TP=np.array([[p.x*tw,p.y*th] for p in r.face_landmarks[0]])[:468]
TRI=Delaunay(TP).simplices
OVAL=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
LEYE=[33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7]; REYE=[263,466,388,387,386,385,384,398,362,382,381,380,374,373,390,249]
INLIP=[78,191,80,81,82,13,312,311,310,415,308,324,318,402,317,14,87,178,88,95]
OUTLIP=[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
def warp(f,shape):
    outI=np.zeros(shape,np.float32)
    for t in TRI:
        s=TP[t].astype(np.float32); dd=f[t].astype(np.float32)
        x,y,w,h=cv2.boundingRect(dd)
        if w<=0 or h<=0: continue
        x0,y0=max(x,0),max(y,0); x1,y1=min(x+w+1,shape[1]),min(y+h+1,shape[0])
        if x1<=x0 or y1<=y0: continue
        M=cv2.getAffineTransform(s,dd-np.array([x0,y0],np.float32))
        patch=cv2.warpAffine(tex,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillConvexPoly(m,(dd-[x0,y0]).astype(np.int32),255,cv2.LINE_AA)
        mm=(m/255.0)[...,None]; reg=outI[y0:y1,x0:x1]
        reg[:]=reg*(1-mm)+patch*mm
    return outI
def lipphase():
    from scipy.ndimage import maximum_filter1d, minimum_filter1d
    fw=np.linalg.norm(F[:,234]-F[:,454],axis=1); dist=np.full((N,2),9e9)
    for s_,ci in enumerate((61,291)):
        for h in range(2):
            dd=np.nanmin(np.linalg.norm(H[:,h,:,:]-F[:,ci][:,None,:],axis=2),axis=1)/fw if True else 0
            dist[:,s_]=np.fmin(dist[:,s_],np.nan_to_num(dd,nan=9e9))
    on=(dist<0.30).astype(float)
    gap=np.linalg.norm(F[:,13]-F[:,14],axis=1)/fw
    first=np.argmax(on.max(1)>0) if on.max()>0 else N
    side=int(np.argmax(on.sum(0)))
    mouth=((gap>0.07)&(np.arange(N)>=first)).astype(float)
    on[:,side]=np.maximum(on[:,side],mouth)
    on=minimum_filter1d(maximum_filter1d(on,45,axis=0),45,axis=0)   # fill short tracking gaps
    on=gaussian_filter1d(on,4,axis=0); return np.clip(on*1.6,0,1)
LP=lipphase(); SA=np.argmax(gaussian_filter1d(LP,15,axis=0)+np.array([0,1e-6]),axis=1)
for k in range(1,N):
    if LP[k].max()<0.05 or abs(LP[k,0]-LP[k,1])<0.05: SA[k]=SA[k-1]; ONSET=[int(np.argmax(LP[:,s]>0.05)) for s in (0,1)]
def handmask(i,shape,fw):
    m=np.zeros(shape[:2],np.uint8)
    bones=[(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),(5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),(15,16),(13,17),(17,18),(18,19),(19,20),(0,17)]
    for h in range(2):
        p=H[i,h]
        if np.isnan(p[0,0]): continue
        for a,b in bones: cv2.line(m,tuple(p[a].astype(int)),tuple(p[b].astype(int)),255,int(fw*0.12))
        cv2.fillPoly(m,[cv2.convexHull(p[[0,1,2,5,9,13,17]].astype(np.int32))],255)
    return cv2.GaussianBlur(m,(0,0),fw*0.015)/255.0
RNG=np.random.default_rng(7)
FIL=[]  # filament set: (target_index or -1, angle jitter, length, curvature, thickness)
for k in range(46):
    tgt=k%7 if k<35 else -1
    FIL.append((tgt,RNG.normal(0,0.22),RNG.uniform(0.35,1.0),RNG.normal(0,0.35),RNG.uniform(0.6,1.3)))
DOTS=RNG.normal(0,1,(14,2))
def star(L,c,fw,col,t,targets,grow):
    R=fw*0.21*grow*(0.9+0.1*np.sin(t*5)); col=np.array(col,np.float32); edge=np.array([235,190,110],np.float32); white=np.array([255,250,240],np.float32)
    for tg,jit,ln,cur,thk in FIL:
        if tg>=0 and tg<len(targets): base=np.arctan2(*(targets[tg]-c)[::-1])
        else: base=jit*14
        ang=base+jit*0.8+0.12*np.sin(t*2.5+ln*10)+0.04*np.sin(t*7+cur*5)
        L_=R*ln*(0.92+0.08*np.sin(t*4+cur*7))
        d=np.array([np.cos(ang),np.sin(ang)]); n=np.array([-d[1],d[0]])
        pts=[c+d*L_*u+n*cur*L_*0.6*np.sin(np.pi*u*0.9) for u in np.linspace(0,1,16)]
        for j in range(15):
            u=j/15; w=max(1,int(fw*0.0075*thk*(1-u)**0.8)+1)
            cc=(col*(1-u)+edge*u)*(1-0.35*u)
            cv2.line(L,tuple(np.int32(pts[j])),tuple(np.int32(pts[j+1])),tuple(float(x) for x in cc),w,cv2.LINE_AA)
    for dd in DOTS:   # bead-like core
        p=c+dd*fw*0.015*grow; r=max(3,int(fw*0.010))
        cv2.circle(L,tuple(np.int32(p)),r,(240,205,140),-1,cv2.LINE_AA)
        cv2.circle(L,tuple(np.int32(p-[r*0.25,r*0.25])),max(2,int(r*0.6)),tuple(float(x) for x in white*0.9),-1,cv2.LINE_AA)
LOCAL=([205,207,187,192,214,210,135,169,170,140,50,123],[425,427,411,416,434,430,364,394,395,369,280,352])
gap_all=np.linalg.norm(F[:,13]-F[:,14],axis=1)/np.linalg.norm(F[:,234]-F[:,454],axis=1)
cand=[k for k in range(N) if LP[k].max()<0.02] or list(range(N))
REF=min(cand,key=lambda k:gap_all[k])
fr=F[REF][:468]; fwr=np.linalg.norm(fr[234]-fr[454])
MODREF=[fr[61]+(fr[61]-fr[291])/np.linalg.norm(fr[61]-fr[291])*fwr*0.035, fr[291]+(fr[291]-fr[61])/np.linalg.norm(fr[291]-fr[61])*fwr*0.035]
MOD=np.zeros((N,2,2))
for k in range(N):
    for sd in (0,1):
        Mk,_=cv2.estimateAffine2D(fr[LOCAL[sd]].astype(np.float32),F[k][LOCAL[sd]].astype(np.float32))
        MOD[k,sd]=Mk[:,:2]@MODREF[sd]+Mk[:,2]
MOD=gaussian_filter1d(MOD,3.0,axis=0)
SIDES=dict(corner=(61,291),other=(291,61),zyg=(123,352),lao=(205,425),ris=(132,361),dao=(150,379),llsI=(39,269),bucc=(93,323),dli=(84,314),ulip=(40,270),llip=(91,321))
import json, os
from PIL import Image, ImageDraw, ImageFont
SCHED=json.loads(os.environ.get('SCHED','[]'))   # [{"m":"zyg","s":1.0,"e":2.5}, ...]
FONT_PATH='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
LABEL=dict(oo='ORBICULARIS ORIS',bucc='BUCCINATOR',zyg='ZYGOMATICUS MAJOR',lao='LEVATOR ANGULI ORIS',ris='RISORIUS',dao='DEPRESSOR ANGULI ORIS',mod='MODIOLUS')
def mpoly(o,ins,wo,wi,fw,bulge=0.0,n=24):
    v=ins-o; ln=np.linalg.norm(v)+1e-6; nr=np.array([-v[1],v[0]])/ln
    u=np.linspace(0,1,n)[:,None]
    mid=o*(1-u)+ins*u+nr*ln*bulge*np.sin(np.pi*u)
    w=(wo*(1-u)+wi*u)*fw/2
    return np.vstack([mid+nr*w,(mid-nr*w)[::-1]]).astype(np.int32)
def muscle_mask(name,f,fw,shape):
    M=np.zeros(shape[:2],np.uint8); polys=[]
    for sd in (0,1):
        c=f[(61,291)[sd]]; o=None
        if name=='zyg': polys.append(mpoly(f[(123,352)[sd]]*0.6+f[(116,345)[sd]]*0.4,c,0.075,0.03,fw,0.04*(1 if sd else -1)))
        if name=='lao': polys.append(mpoly(f[(205,425)[sd]]*0.45+f[(50,280)[sd]]*0.55,c,0.055,0.028,fw))
        if name=='ris': polys.append(mpoly(f[(132,361)[sd]]*0.75+f[(177,401)[sd]]*0.25,c,0.09,0.03,fw))
        if name=='bucc': polys.append(mpoly(f[(132,361)[sd]]*0.7+f[(227,447)[sd]]*0.3,c,0.17,0.09,fw))
        if name=='dao': polys.append(mpoly(f[(150,379)[sd]],c,0.13,0.035,fw))
    for p in polys: cv2.fillPoly(M,[p],255,cv2.LINE_AA)
    if name=='oo':
        lip=f[OUTLIP]; cc=lip.mean(0); dd=(lip-cc)/np.linalg.norm(lip-cc,axis=1,keepdims=True)
        cv2.fillPoly(M,[(lip+dd*fw*0.06).astype(np.int32)],255,cv2.LINE_AA)
        cv2.fillPoly(M,[f[INLIP].astype(np.int32)],0,cv2.LINE_AA)
    return M
def sched_weight(t,e):
    r=e.get('r',0.25); fi=np.clip((t-e['s'])/r,0,1) if e['s']>0 else 1.0; fo=np.clip((e['e']-t)/r,0,1); return min(fi,fo)*e.get('w',1.0)
CTRL=('base','star','star2','all','lines','lift','sag')
HAS_BASE=any(e['m']=='base' for e in SCHED); HAS_STAR=any(e['m'] in ('star','star2') for e in SCHED)
RNG_=os.environ.get('RANGE'); RA,RB=(float(x) for x in RNG_.split(',')) if RNG_ else (0,1e9)
def draw_label(img,text,anchor,fw,wgt):
    H_,W_=img.shape[:2]; fs=int(max(fw*0.05,W_*0.042)); font=ImageFont.truetype(FONT_PATH,fs)
    pil=Image.new('RGBA',(W_,H_),(0,0,0,0)); dr=ImageDraw.Draw(pil)
    tw=dr.textlength(text,font=font)
    lx=int(np.clip(anchor[0]-tw*0.5,20,W_-tw-20)); ly=int(np.clip(anchor[1]-max(fw*0.22,W_*0.16),20,H_-fs-20))
    a=int(255*wgt)
    dr.line([(lx+tw*0.5,ly+fs*1.15),(anchor[0],anchor[1])],fill=(255,225,90,a),width=max(2,int(W_*0.003)))
    r=max(4,int(fw*0.008)); dr.ellipse([anchor[0]-r,anchor[1]-r,anchor[0]+r,anchor[1]+r],outline=(255,225,90,a),width=2)
    for ox,oy in [(-2,0),(2,0),(0,-2),(0,2),(2,2)]: dr.text((lx+ox,ly+oy),text,font=font,fill=(60,40,0,int(a*0.55)))
    dr.text((lx,ly),text,font=font,fill=(255,224,70,a))
    arr=np.array(pil).astype(np.float32); al=arr[...,3:4]/255.0
    rgb=arr[...,:3][...,::-1]
    glow=cv2.GaussianBlur(arr[...,:3][...,::-1]*al,(0,0),fs*0.25)*0.5
    out=img*(1-al)+rgb*al
    return 255-(255-out)*(1-np.clip(glow,0,255)/255.0)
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

def sag(img,f,fw,w,hm):
    """Make the lower face look saggy: corners, cheeks and jowls drift down, marionette shadow deepens."""
    Hh_,W_=img.shape[:2]; yy,xx=np.mgrid[0:Hh_,0:W_].astype(np.float32); DX=np.zeros_like(xx); DY=np.zeros_like(xx); pts=[]
    for sd in (0,1):
        out_=np.sign(f[(61,291)[sd]][0]-f[1][0])
        for idx,dy,dx,sg in [((61,291),0.055,0.012,0.08),((205,425),0.045,0.0,0.10),((172,397),0.06,0.01,0.10),((136,365),0.05,0.0,0.09),((214,434),0.05,0.0,0.08)]:
            c=f[idx[sd]]; v=np.array([dx*out_,dy])*fw*w; g=np.exp(-((xx-c[0])**2+(yy-c[1])**2)/(2*(sg*fw)**2))
            DX+=v[0]*g; DY+=v[1]*g; pts.append((c,v,sg*fw))
    if hm is not None:
        hp=np.clip(cv2.GaussianBlur((hm>0.05).astype(np.float32),(0,0),fw*0.035)*2.2,0,1); DX*=(1-hp); DY*=(1-hp)
    img=cv2.remap(img.astype(np.float32),xx-DX,yy-DY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    f=f.copy()
    for c,v,sg in pts: f=f+v*np.exp(-((f-c)**2).sum(1)/(2*sg**2))[:,None]
    # marionette-line shadow from the mouth corner down toward the jaw
    sh=np.zeros((Hh_,W_),np.float32)
    for sd in (0,1):
        a=f[(61,291)[sd]]; b=f[(176,400)[sd]]*0.6+f[(61,291)[sd]]*0.4+np.array([0,fw*0.06])
        cv2.line(sh,tuple(np.int32(a)),tuple(np.int32(b)),1.0,max(2,int(fw*0.02)),cv2.LINE_AA)
    sh=cv2.GaussianBlur(sh,(0,0),fw*0.015)*w*0.35
    if hm is not None: sh*=(1-hm)
    return img*(1-sh[...,None]), f

AXES=dict(zyg=lambda f,sd:(f[(123,352)[sd]]*0.6+f[(116,345)[sd]]*0.4),
          lao=lambda f,sd:(f[(205,425)[sd]]*0.45+f[(50,280)[sd]]*0.55),
          ris=lambda f,sd:(f[(132,361)[sd]]*0.75+f[(177,401)[sd]]*0.25),
          bucc=lambda f,sd:(f[(132,361)[sd]]*0.7+f[(227,447)[sd]]*0.3),
          dao=lambda f,sd:f[(150,379)[sd]])
def flow(img,names,f,fw,t,w,hm=None):
    """Animated pulses + chevrons showing the pull direction of each muscle (corner -> origin)."""
    L=np.zeros(img.shape[:2],np.float32)
    for nm in names:
        if nm=='oo':
            lip=f[OUTLIP]; cc=lip.mean(0)
            for k in range(3):
                u=(t*0.7+k/3)%1; sc=1.35-0.35*u; a=np.sin(np.pi*u)
                cv2.polylines(L,[(cc+(lip-cc)*sc).astype(np.int32)],True,float(a),max(2,int(fw*0.012)),cv2.LINE_AA)
            continue
        for sd in (0,1):
            c=f[(61,291)[sd]]; o=AXES[nm](f,sd); v=o-c; ln=np.linalg.norm(v)+1e-6; d=v/ln; n=np.array([-d[1],d[0]])
            for k in range(3):
                u=(t*0.8+k/3)%1; p=c+v*(0.15+0.8*u); a=np.sin(np.pi*u)**0.8
                for j in range(10):   # comet: bright head, fading tail behind it
                    q=p-d*fw*0.11*j/10; r_=max(2,int(fw*0.022*(1-j/12)))
                    cv2.circle(L,tuple(np.int32(q)),r_,float(a*(1-j/10)**1.5),-1,cv2.LINE_AA)
    if hm is not None: L*=(1-hm)
    L=np.clip(L*w,0,1); glow=cv2.GaussianBlur(L,(0,0),fw*0.02)
    col=np.array([150,240,255],np.float32)
    img=img*(1-0.85*L[...,None])+np.array([225,255,255],np.float32)*0.85*L[...,None]
    return 255-(255-img)*(1-np.clip(glow*1.2,0,1)[...,None]*col/255)
ULIP=[61,185,40,39,37,0,267,269,270,409,291]; LLIP=[61,146,91,181,84,17,314,405,321,375,291]
LRNG=np.random.default_rng(11)
ULINES=[(u,LRNG.uniform(0.35,0.75),LRNG.normal(0,0.012)) for u in np.linspace(0.18,0.82,12)]
LLINES=[(u,LRNG.uniform(0.4,0.8),LRNG.normal(0,0.01)) for u in np.linspace(0.3,0.7,6)]
def along(pts,u):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; x=u*d[-1]
    k=min(np.searchsorted(d,x)-1,len(pts)-2); k=max(k,0); a=(x-d[k])/(d[k+1]-d[k]+1e-6)
    return pts[k]*(1-a)+pts[k+1]*a
def lip_lines(img,f,fw,wgt,grow,hm):
    L=np.zeros_like(img); up=(f[2]-f[0]); nose_gap=np.linalg.norm(f[2]-f[0])
    upn=up/np.linalg.norm(up)
    for u,ln,j in ULINES:
        p=along(f[ULIP],u)+upn*nose_gap*0.06; q=p+upn*nose_gap*ln*0.9*grow+np.array([upn[1],-upn[0]])*j*fw
        cv2.line(L,tuple(np.int32(p)),tuple(np.int32(q)),(235,245,255),max(2,int(img.shape[1]*0.0028)),cv2.LINE_AA)
    for u,ln,j in LLINES:
        p=along(f[LLIP],u)-upn*fw*0.008; q=p-upn*fw*0.09*ln*grow+np.array([upn[1],-upn[0]])*j*fw
        cv2.line(L,tuple(np.int32(p)),tuple(np.int32(q)),(235,245,255),max(2,int(img.shape[1]*0.0028)),cv2.LINE_AA)
    m=(cv2.GaussianBlur(L.max(2),(0,0),1.0)/255.0*wgt*(1-hm))[...,None]
    img=img*(1-0.85*m)+L*0.85*m
    glow=cv2.GaussianBlur(L,(0,0),fw*0.012)*np.array([0.6,0.85,1.0])*1.2*wgt
    return 255-(255-img)*(1-np.clip(glow,0,255)/255.0)
vw=None
for i in (only if only else [k for k in range(N) if RA<=k/30<RB]):
    img=cv2.imread(files[i]).astype(np.float32); f=F[i][:468]; t=i/30
    fw=np.linalg.norm(f[234]-f[454]); lp=LP[i].max(); sa=SA[i]; both=False; st0=None
    img=dentfix(img,f,fw,handmask(i,img.shape,fw))
    sw_=max([sched_weight(t,e) for e in SCHED if e['m']=='sag']+[0])
    if sw_>0: img,f=sag(img,f,fw,sw_,handmask(i,img.shape,fw))
    if HAS_STAR:
        act=[(sched_weight(t,e),e) for e in SCHED if e['m'] in ('star','star2')]
        lp=max([w for w,_ in act]+[0]); both=any(w>0 and e['m']=='star2' for w,e in act)
        st0=min([e['s'] for w,e in act if w>0]+[t])
    W=warp(f,img.shape)
    m=np.zeros(img.shape[:2],np.uint8); cv2.fillPoly(m,[f[OVAL].astype(np.int32)],255,cv2.LINE_AA)
    m=cv2.erode(m,np.ones((5,5),np.uint8),iterations=int(fw*0.004)+1)
    for E in (LEYE,REYE):
        e=f[E]; c=e.mean(0); cv2.fillPoly(m,[(c+(e-c)*1.12).astype(np.int32)],0,cv2.LINE_AA)
    cv2.fillPoly(m,[f[INLIP].astype(np.int32)],0,cv2.LINE_AA)
    lipm=np.zeros_like(m); cv2.fillPoly(lipm,[f[OUTLIP].astype(np.int32)],255,cv2.LINE_AA)
    A=cv2.GaussianBlur(m,(0,0),fw*0.02)/255.0
    A=A*(1-0.75*cv2.GaussianBlur(lipm,(0,0),fw*0.01)/255.0)   # keep her own lips mostly visible
    hm=handmask(i,img.shape,fw); A=A*(1-hm)
    a_in=max([sched_weight(t,e) for e in SCHED if e['m']=='base']+[0]) if HAS_BASE else min(1,t/0.7)
    # --- pale, see-through muscle style (like the sample close-up) ---
    lum=cv2.cvtColor(np.clip(img,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
    lum=cv2.GaussianBlur(lum,(0,0),fw*0.02); med=np.median(lum[m>0]); shade=(0.6+0.4*lum/med)[...,None]
    hsv=cv2.cvtColor(np.clip(W,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32)
    sat=hsv[...,1]/255.0; val=hsv[...,2]/255.0
    fib=np.clip((val-0.35)/0.6,0,1)[...,None]                        # fibre light/dark detail
    DARK=np.array([55,75,170],np.float32); LIGHT=np.array([150,175,238],np.float32)
    peach=np.clip(img*(0.72+0.5*fib)*np.array([0.80,0.86,1.06],np.float32),0,255)   # keep her own skin tone, add warm fibre texture
    musc=cv2.GaussianBlur(np.clip((sat-0.25)/0.35,0,1),(0,0),1.5)    # where there is muscle
    tend=cv2.GaussianBlur(np.clip((0.35-sat)/0.25,0,1)*np.clip((val-0.6)/0.3,0,1),(0,0),1.5)  # white seams
    # local focus around the modiolus during the lip part
    yy,xx=np.mgrid[0:img.shape[0],0:img.shape[1]]
    g=lambda k:f[SIDES[k][sa]]; cnr=MOD[i,sa]
    near=np.exp(-((xx-cnr[0])**2+(yy-cnr[1])**2)/(2*(fw*0.22)**2))
    focus=(1-lp)*0.9+lp*(0.3+0.8*near)
    var=0.6+0.4*fib[...,0]                                          # uneven opacity: some parts lighter, some stronger
    alpha=np.clip(A*a_in*focus*musc*var*0.75,0,0.7)
    img=img*(1-alpha[...,None])+peach*alpha[...,None]
    wt=A*a_in*tend*(0.15+0.85*lp*near)
    WHITE=np.array([255,248,235],np.float32)
    img=img*(1-0.4*wt[...,None])+WHITE*0.4*wt[...,None]
    img+=cv2.GaussianBlur(wt,(0,0),fw*0.006)[...,None]*np.array([90,80,60],np.float32)
    for sa in ([0,1] if both else [sa]):
      if lp<=0.01: break
      g=lambda k:f[SIDES[k][sa]]; cnr=MOD[i,sa]
      if True:
        grow=np.clip((t-st0)/0.4,0.15,1) if st0 is not None else np.clip((i-ONSET[sa])/12.0,0.15,1)
        CY=(255,245,215)   # blue-white
        # white glow where the fibres join
        rad=np.exp(-((xx-cnr[0])**2+(yy-cnr[1])**2)/(2*(fw*0.06)**2))*lp*grow
        img+=rad[...,None]*np.array([70,60,45],np.float32)
        tg=[g('zyg'),g('lao'),g('ris'),g('dao'),g('bucc'),g('ulip'),g('llip')]
        SL=np.zeros_like(img); star(SL,cnr,fw,CY,t,tg,grow)
        # same junction seen from inside the mouth (only when the mouth is open)
        gap=np.linalg.norm(f[13]-f[14])/fw
        if gap>0.07:
            il=f[INLIP]; ctr=il.mean(0); ip=il[np.argmin(np.linalg.norm(il-cnr,axis=1))]; ip=ip+(ctr-ip)*0.22
            SI=np.zeros_like(img); star(SI,ip,fw*0.7,CY,t+0.7,[ip+(ip-ctr),ip+np.array([0,-fw]),ip+np.array([0,fw]),ctr],grow)
            SL=np.maximum(SL,SI*np.clip((gap-0.07)/0.05,0,1))
        gl=np.maximum(SL,cv2.GaussianBlur(SL,(0,0),fw*0.012)*0.9)+cv2.GaussianBlur(SL,(0,0),fw*0.04)*0.35
        sm=np.clip(SL.max(2)/200.0,0,0.85); sm=cv2.GaussianBlur(sm,(0,0),1.2)*lp
        img=img*(1-sm[...,None])+SL*sm[...,None]
        glow=(cv2.GaussianBlur(SL,(0,0),fw*0.008)*0.6+cv2.GaussianBlur(SL,(0,0),fw*0.035)*0.9)*np.array([1.0,0.85,0.55],np.float32)*lp*(0.9+0.1*np.sin(t*6))
        img=255-(255-img)*(1-np.clip(glow,0,255)/255.0)
    for e in SCHED:
        wgt=sched_weight(t,e)
        if wgt<=0 or e['m'] in ('mod','base','star','star2','sag'): continue
        if e['m']=='all':
            names=['oo','bucc','zyg','lao','ris']
        if e['m']=='lift':
            names=['zyg','lao']
        if e['m']=='lines':
            img=lip_lines(img,f,fw,wgt,np.clip((t-e['s'])/0.7,0,1),hm); continue
        NM=names if e['m'] in ('all','lift') else [e['m']]
        M=np.max([muscle_mask(nm,f,fw,img.shape) for nm in NM],axis=0)
        Mf=cv2.GaussianBlur(M,(0,0),fw*0.005)/255.0*wgt*(1-hm)
        YEL=np.array([40,210,255],np.float32)
        il=cv2.cvtColor(np.clip(img,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
        il=(il/np.median(il[M>0]) if (M>0).any() else il/128)[...,None]
        yc=np.clip(YEL*(0.3+0.55*fib)*(0.35+0.65*il),0,255)
        img=img*(1-0.72*Mf[...,None])+yc*0.72*Mf[...,None]
        img+=cv2.GaussianBlur(Mf,(0,0),fw*0.02)[...,None]*np.array([10,70,90],np.float32)
        if e['m']!='all': img=flow(img,NM,f,fw,t,wgt,hm)
    for e in SCHED:
        wgt=sched_weight(t,e)
        if wgt<=0 or e['m'] in CTRL: continue
        if e['m']=='mod': anc=MOD[i,SA[i]]
        else:
            M=muscle_mask(e['m'],f,fw,img.shape); half=M.copy(); half[:,:int(f[1][0])]=0
            ys,xs=np.nonzero(half>128); anc=np.array([xs.mean(),ys.mean()]) if len(xs) else f[291]
        img=draw_label(np.clip(img,0,255),LABEL[e['m']],anc,fw,wgt)
    img=np.clip(img,0,255).astype(np.uint8)
    if only: cv2.imwrite(out.replace('.png',f'_{i}.png'),img); continue
    if vw is None: vw=cv2.VideoWriter(out,cv2.VideoWriter_fourcc(*'mp4v'),30,(img.shape[1],img.shape[0]))
    vw.write(img)
if vw: vw.release()
