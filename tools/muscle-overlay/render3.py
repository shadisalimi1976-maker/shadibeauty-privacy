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
    fw=np.linalg.norm(F[:,234]-F[:,454],axis=1); dist=np.full((N,2),9e9)
    for s,ci in enumerate((61,291)):
        for h in range(2):
            for tip in (4,8,12):
                dd=np.linalg.norm(H[:,h,tip]-F[:,ci],axis=1)/fw; dist[:,s]=np.fmin(dist[:,s],np.nan_to_num(dd,nan=9e9))
    on=gaussian_filter1d((dist<0.22).astype(float),4,axis=0); return np.clip(on*1.6,0,1)
LP=lipphase(); SA=np.argmax(gaussian_filter1d(LP,15,axis=0),axis=1); ONSET=[int(np.argmax(LP[:,s]>0.05)) for s in (0,1)]
def handmask(i,shape,fw):
    m=np.zeros(shape[:2],np.uint8)
    bones=[(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),(5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),(15,16),(13,17),(17,18),(18,19),(19,20),(0,17)]
    for h in range(2):
        p=H[i,h]
        if np.isnan(p[0,0]): continue
        for a,b in bones: cv2.line(m,tuple(p[a].astype(int)),tuple(p[b].astype(int)),255,int(fw*0.12))
        cv2.fillPoly(m,[cv2.convexHull(p[[0,1,2,5,9,13,17]].astype(np.int32))],255)
    return cv2.GaussianBlur(m,(0,0),fw*0.015)/255.0
def star(L,c,fw,col,t,targets):
    r=fw*0.08
    for k in range(20):
        ang=k*np.pi/10+0.25*np.sin(t*2+k); ln=r*(0.5+0.6*abs(np.sin(k*1.7+t*3)))
        cv2.line(L,tuple(c.astype(int)),tuple((c+np.array([np.cos(ang),np.sin(ang)])*ln).astype(int)),col,max(2,int(fw*0.005)),cv2.LINE_AA)
    for tg in targets:
        cv2.line(L,tuple(c.astype(int)),tuple((c+(tg-c)*0.55).astype(int)),col,max(2,int(fw*0.007)),cv2.LINE_AA)
    cv2.circle(L,tuple(c.astype(int)),int(fw*0.03),col,-1,cv2.LINE_AA); cv2.circle(L,tuple(c.astype(int)),int(fw*0.015),(255,255,255),-1,cv2.LINE_AA)
SIDES=dict(corner=(61,291),other=(291,61),zyg=(123,352),lao=(205,425),ris=(132,361),dao=(150,379))
vw=None
for i in (only if only else range(N)):
    img=cv2.imread(files[i]).astype(np.float32); f=F[i][:468]; t=i/30
    fw=np.linalg.norm(f[234]-f[454]); lp=LP[i].max(); sa=SA[i]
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
    a_in=min(1,t/0.7)
    # keep her real light & shadow: modulate texture by skin luminance
    lum=cv2.cvtColor(np.clip(img,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
    lum=cv2.GaussianBlur(lum,(0,0),fw*0.02); med=np.median(lum[m>0])
    Wl=np.clip(W*(0.55+0.45*lum/med)[...,None],0,255)
    hsv=cv2.cvtColor(np.clip(W,0,255).astype(np.uint8),cv2.COLOR_BGR2HSV)
    satw=cv2.GaussianBlur(np.clip(hsv[...,1].astype(np.float32)/110.0,0,1),(0,0),2)
    alpha=(A*0.85*a_in*(1-0.25*lp)*(0.35+0.65*satw))[...,None]
    img=img*(1-alpha)+Wl*alpha
    if lp>0.01:
        g=lambda k:f[SIDES[k][sa]]; cnr=g('corner')+(g('corner')-g('other'))*0.035
        k=np.clip((i-ONSET[sa])/30.0,0,1)
        col=np.array([60,170,255])*(1-k)+np.array([255,215,80])*k
        yy,xx=np.mgrid[0:img.shape[0],0:img.shape[1]]
        rad=np.exp(-((xx-cnr[0])**2+(yy-cnr[1])**2)/(2*(fw*0.13)**2))*(1-hm)*A*lp
        img=img+rad[...,None]*col*0.45
        SL=np.zeros_like(img); star(SL,cnr,fw,tuple(float(x) for x in col),t,[g('zyg'),g('lao'),g('ris'),g('dao')])
        img+=(SL*0.9+cv2.GaussianBlur(SL,(0,0),fw*0.025)*2.0)*lp*(0.85+0.15*np.sin(t*8))
    img=np.clip(img,0,255).astype(np.uint8)
    if only: cv2.imwrite(out.replace('.png',f'_{i}.png'),img); continue
    if vw is None: vw=cv2.VideoWriter(out,cv2.VideoWriter_fourcc(*'mp4v'),30,(img.shape[1],img.shape[0]))
    vw.write(img)
if vw: vw.release()
