import sys, os, json, numpy as np, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
texf, facetask, dur, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
INLIP=[78,191,80,81,82,13,312,311,310,415,308,324,318,402,317,14,87,178,88,95]
OUTLIP=[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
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
        if name=='bucc': polys.append(mpoly(f[(132,361)[sd]]*0.7+f[(227,447)[sd]]*0.3,c,0.12,0.06,fw))
        if name=='dao': polys.append(mpoly(f[(150,379)[sd]],c,0.13,0.035,fw))
    for p in polys: cv2.fillPoly(M,[p],255,cv2.LINE_AA)
    if name=='oo':
        lip=f[OUTLIP]; cc=lip.mean(0); dd=(lip-cc)/np.linalg.norm(lip-cc,axis=1,keepdims=True)
        cv2.fillPoly(M,[(lip+dd*fw*0.06).astype(np.int32)],255,cv2.LINE_AA)
        cv2.fillPoly(M,[f[INLIP].astype(np.int32)],0,cv2.LINE_AA)
    return M
def sched_weight(t,e):
    r=e.get('r',0.25); fi=np.clip((t-e['s'])/r,0,1) if e['s']>0 else 1.0; fo=np.clip((e['e']-t)/r,0,1); return min(fi,fo)*e.get('w',1.0)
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

def motion(img,f,fw,t,act):
    """Make the mouth corner actually move in the pull direction of the active muscles."""
    Hh_,W_=img.shape[:2]; yy,xx=np.mgrid[0:Hh_,0:W_].astype(np.float32); DX=np.zeros_like(xx); DY=np.zeros_like(xx)
    def add(c,v,sig):
        g=np.exp(-((xx-c[0])**2+(yy-c[1])**2)/(2*sig**2)); DX[:]+=v[0]*g; DY[:]+=v[1]*g
    pts=[]
    for nm,wg in act:
        amp=wg*0.5*(1-np.cos(2*np.pi*t/1.5))
        if nm=='oo':
            cc=f[OUTLIP].mean(0)
            for q in f[[61,291,0,17]]: v=(cc-q)*0.10*amp; add(q,v,fw*0.07); pts.append((q,v,fw*0.07))
            continue
        if nm not in AXES: continue
        for sd in (0,1):
            c=f[(61,291)[sd]]; o=AXES[nm](f,sd); v=(o-c)/np.linalg.norm(o-c)*fw*0.06*amp
            add(c,v,fw*0.10); pts.append((c,v,fw*0.10))
    if not pts: return img,f
    img=cv2.remap(img.astype(np.float32),xx-DX,yy-DY,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    f=f.copy()
    for c,v,sig in pts: f=f+v*np.exp(-((f-c)**2).sum(1)/(2*sig**2))[:,None]
    return img,f
W,Hh,FPS=1080,1920,30
tex=cv2.imread(texf)
fl=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=facetask)))
r=fl.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(tex,cv2.COLOR_BGR2RGB)))
th,tw=tex.shape[:2]; TP=np.array([[p.x*tw,p.y*th] for p in r.face_landmarks[0]])[:468]
# replace light background with dark gray
hsv=cv2.cvtColor(tex,cv2.COLOR_BGR2HSV).astype(np.float32)
bgm=np.clip(((hsv[...,2]-215)/30)*np.clip((40-hsv[...,1])/30,0,1),0,1)
oval=np.zeros((th,tw),np.uint8); cv2.fillPoly(oval,[cv2.convexHull(TP.astype(np.int32))],255)
bgm=bgm*(1-cv2.GaussianBlur(oval,(0,0),8)/255.0)
bgm=cv2.GaussianBlur(bgm,(0,0),3)[...,None]
texd=tex.astype(np.float32)*(1-bgm)+np.array([40,38,36],np.float32)*bgm
fwT=np.linalg.norm(TP[234]-TP[454]); SIDE=int(os.environ.get('SIDE','1')); FADE=float(os.environ.get('FADE','0.35'))
yy,xx=np.mgrid[0:Hh,0:W]; vig=(1-0.55*np.clip(((xx-W/2)**2/(W*0.75)**2+(yy-Hh/2)**2/(Hh*0.7)**2),0,1))[...,None]
YEL=np.array([40,210,255],np.float32)
vw=cv2.VideoWriter(out,cv2.VideoWriter_fourcc(*'mp4v'),FPS,(W,Hh))
nf=int(round(dur*FPS))
for i in range(nf):
    t=i/FPS; s=max(W*1.1/fwT,Hh/th*1.01)*(1+0.12*t/dur); c=TP[13]
    tx=np.clip(W/2-s*c[0],W-s*tw,0); ty=np.clip(Hh*0.47-s*c[1],Hh-s*th,0)
    M=np.array([[s,0,tx],[0,s,ty]],np.float32)
    img=cv2.warpAffine(texd,M,(W,Hh),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(40,38,36))
    f=TP@M[:,:2].T+M[:,2]; fw=np.linalg.norm(f[234]-f[454])
    img=img*vig
    img,f=motion(img,f,fw,t,[(e['m'],sched_weight(t,e)) for e in SCHED if e['m'] in AXES or e['m']=='oo' if sched_weight(t,e)>0])
    lum=cv2.cvtColor(np.clip(img,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    labels=[]
    for e in SCHED:
        if e['m'] in ('star','star2'): continue
        wg=sched_weight(t,e)
        if wg<=0: continue
        if e['m'] in LABEL and e['m']!='mod':
            m=cv2.GaussianBlur(muscle_mask(e['m'],f,fw,img.shape),(0,0),fw*0.01)/255.0
            a=(m*wg*0.72*(0.55+0.6*lum))[...,None]
            img=img*(1-a)+YEL*a
            glow=cv2.GaussianBlur(m,(0,0),fw*0.03)[...,None]*wg*0.35
            img=255-(255-img)*(1-glow*YEL/255)
            sd=SIDE; anc=f[(61,291)[sd]]*0.5+f[{'zyg':(123,352),'lao':(205,425),'ris':(132,361),'bucc':(132,361),'oo':(0,0),'dao':(150,379)}[e['m']][sd]]*0.5
            if e['m']=='oo': anc=f[0]
            if e.get('lab',1): labels.append((LABEL[e['m']],anc,wg))
            img=flow(img,[e['m']],f,fw,t,wg)
    stw=[sched_weight(t,e) for e in SCHED if e['m'] in ('star','star2','mod')]
    sw=max(stw) if stw else 0
    if sw>0:
        sides=[0,1] if any(e['m']=='star2' for e in SCHED) else [SIDE]
        for sd in sides:
            c0=f[(61,291)[sd]]; c0=c0+(c0-f[(291,61)[sd]])/np.linalg.norm(c0-f[(291,61)[sd]])*fw*0.035
            tg=[f[(123,352)[sd]],f[(205,425)[sd]],f[(132,361)[sd]],f[(150,379)[sd]],f[(0,0)[sd]],f[(17,17)[sd]],f[(93,323)[sd]]]
            L=np.zeros_like(img); star(L,c0,fw,(255,245,215),t,tg,sw)
            al=np.clip(L.max(2,keepdims=True)/255,0,1)*0.9; img=img*(1-al)+L*al
            g=cv2.GaussianBlur(L,(0,0),fw*0.04)*0.9; img=255-(255-img)*(1-np.clip(g,0,255)/255)
            for e in SCHED:
                if e['m']=='mod' and sd==sides[0]:
                    wg=sched_weight(t,e)
                    if wg>0: labels.append((LABEL['mod'],c0,wg))
    fa=min(1,t/FADE,(dur-t)/FADE) if FADE>0 else 1
    for txt,anc,wg in labels: img=draw_label(img,txt,anc,fw,wg)
    img=img*max(fa,0)
    vw.write(np.clip(img,0,255).astype(np.uint8))
vw.release()
