import sys, glob, numpy as np, cv2
from scipy.ndimage import gaussian_filter1d
d=sys.argv[1]; out=sys.argv[2]; only=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
files=sorted(glob.glob(d+'/frames/*.png'))
T=np.load(d+'/track.npz'); F=gaussian_filter1d(T['F'],1.2,axis=0); H=T['H']; N=len(files)
def bez(p0,p1,p2,n=28):
    t=np.linspace(0,1,n)[:,None]; return (1-t)**2*p0+2*(1-t)*t*p1+t**2*p2
def perp(v): v=v/(np.linalg.norm(v)+1e-6); return np.array([-v[1],v[0]])
def muscle(L,G,o,ins,wo,wi,fw,col,bulge=0.0,nf=34,seed=0):
    col=np.array(col,np.float32); v=ins-o; ln=np.linalg.norm(v); n=perp(v)
    r=np.random.default_rng(seed); curves=[]
    for k in range(nf):
        a=k/(nf-1)-0.5
        p0=o+n*a*wo*fw; p2=ins+n*a*wi*fw; p1=(p0+p2)/2+n*ln*bulge*(1-4*a*a)
        curves.append(bez(p0,p1,p2))
    poly=np.vstack([curves[0],curves[-1][::-1]]).astype(np.int32)
    cv2.fillPoly(L,[poly],tuple(float(x) for x in col*0.6),cv2.LINE_AA); cv2.fillPoly(G,[poly],255,cv2.LINE_AA)
    sp=max(wo,wi)*fw/nf
    for k,pts in enumerate(curves):
        a=k/(nf-1); sh=(0.55+0.6*np.sin(np.pi*a))*(0.85+0.3*r.random())
        cv2.polylines(L,[pts.astype(np.int32)],False,tuple(float(x) for x in np.clip(col*sh,0,255)),max(2,int(sp*1.3)),cv2.LINE_AA)
    for k in range(0,nf,3):  # fine fibre highlights
        a=k/(nf-1); sh=1.15+0.25*np.sin(np.pi*a)
        cv2.polylines(L,[curves[k].astype(np.int32)],False,tuple(float(x) for x in np.clip(col*sh+20,0,255)),1,cv2.LINE_AA)
    cv2.polylines(L,[poly],True,tuple(float(x) for x in col*0.4),max(1,int(fw*0.003)),cv2.LINE_AA)
def ring(L,G,pts,c,o1,o2,fw,col,nr=16):
    col=np.array(col,np.float32)
    def off(o):
        d=pts-c; d=d/np.linalg.norm(d,axis=1,keepdims=True); return (pts+d*o*fw)
    outer=off(o2).astype(np.int32); inner=off(o1).astype(np.int32)
    tmp=np.zeros(G.shape,np.uint8); cv2.fillPoly(tmp,[outer],255,cv2.LINE_AA); cv2.fillPoly(tmp,[inner],0,cv2.LINE_AA)
    G[:]=np.maximum(G,tmp); L[tmp>0]=col*0.6
    for k in range(nr):
        a=k/(nr-1); sh=0.55+0.6*np.sin(np.pi*a)
        cv2.polylines(L,[off(o1+(o2-o1)*a).astype(np.int32)],True,tuple(float(x) for x in col*sh),max(2,int((o2-o1)*fw/nr*1.4)),cv2.LINE_AA)
    cv2.polylines(L,[outer],True,tuple(float(x) for x in col*0.4),2,cv2.LINE_AA)
LIPS=[61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
EYES=([33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7],[263,466,388,387,386,385,384,398,362,382,381,380,374,373,390,249])
RED=(50,62,190); BLUE=(170,110,80); GREEN=(85,145,75); PURP=(125,95,165); DEEP=(40,50,150)
sides=dict(corner=(61,291),other=(291,61),zyg=(123,352),zmin=(116,345),llsO=(118,347),llsI=(39,269),lao=(205,425),
  ris=(132,361),bucc=(93,323),massO=(227,447),massI=(172,397),dao=(150,379),dliO=(176,400),dliI=(84,314),
  brow=([70,63,105,66,107],[300,293,334,296,336]),hair=([54,103,67,109,10],[284,332,297,338,10]))
def lipphase():
    fw=np.linalg.norm(F[:,234]-F[:,454],axis=1); dist=np.full((N,2),9e9)
    for s,ci in enumerate((61,291)):
        for h in range(2):
            for tip in (4,8,12):
                dd=np.linalg.norm(H[:,h,tip]-F[:,ci],axis=1)/fw; dist[:,s]=np.fmin(dist[:,s],np.nan_to_num(dd,nan=9e9))
    on=gaussian_filter1d((dist<0.22).astype(float),4,axis=0); return np.clip(on*1.6,0,1)
LP=lipphase(); SA=np.argmax(gaussian_filter1d(LP,15,axis=0),axis=1)
ONSET=[int(np.argmax(LP[:,s]>0.05)) for s in (0,1)]
def handmask(i,shape,fw):
    m=np.zeros(shape[:2],np.uint8)
    bones=[(0,1),(1,2),(2,3),(3,4),(0,5),(5,6),(6,7),(7,8),(5,9),(9,10),(10,11),(11,12),(9,13),(13,14),(14,15),(15,16),(13,17),(17,18),(18,19),(19,20),(0,17)]
    for h in range(2):
        p=H[i,h]
        if np.isnan(p[0,0]): continue
        for a,b in bones: cv2.line(m,tuple(p[a].astype(int)),tuple(p[b].astype(int)),255,int(fw*0.12))
        cv2.fillPoly(m,[cv2.convexHull(p[[0,1,2,5,9,13,17]].astype(np.int32))],255)
    return cv2.GaussianBlur(m,(0,0),fw*0.02)/255.0
def star(L,c,fw,col,t,targets):
    r=fw*0.075
    for k in range(20):
        ang=k*np.pi/10+0.25*np.sin(t*2+k); ln=r*(0.5+0.6*abs(np.sin(k*1.7+t*3)))
        cv2.line(L,tuple(c.astype(int)),tuple((c+np.array([np.cos(ang),np.sin(ang)])*ln).astype(int)),col,max(2,int(fw*0.005)),cv2.LINE_AA)
    for tg in targets:
        cv2.line(L,tuple(c.astype(int)),tuple((c+(tg-c)*0.5).astype(int)),col,max(2,int(fw*0.007)),cv2.LINE_AA)
    cv2.circle(L,tuple(c.astype(int)),int(fw*0.03),col,-1,cv2.LINE_AA); cv2.circle(L,tuple(c.astype(int)),int(fw*0.016),(255,255,255),-1,cv2.LINE_AA)
vw=None
for i in (only if only else range(N)):
    img=cv2.imread(files[i]).astype(np.float32); f=F[i]; t=i/30
    fw=np.linalg.norm(f[234]-f[454]); lp=LP[i].max(); sa=SA[i]
    L=np.zeros_like(img); G=np.zeros(img.shape[:2],np.uint8); Lh=np.zeros_like(img); Gh=np.zeros_like(G)
    # deep / background layer
    for s in (0,1):
        g=lambda k:f[sides[k][s]]; cnr=g('corner')+(g('corner')-g('other'))*0.03
        muscle(L,G,g('massO')*0.6+g('zmin')*0.4,g('massI')*0.7+g('dao')*0.3,0.17,0.16,fw,DEEP,seed=1)
        muscle(L,G,g('bucc'),cnr,0.16,0.07,fw,DEEP,seed=2)
        b=np.array([f[k] for k in sides['brow'][s]]); hr=np.array([f[k] for k in sides['hair'][s]]); hr=hr+(hr-b)*0.12
        for k in range(len(b)-1):
            o=(b[k]+b[k+1])/2; ins=(hr[k]+hr[k+1])/2; w=np.linalg.norm(b[k]-b[k+1])/fw*1.15
            muscle(L,G,o,ins,w,w*1.05,fw,RED,nf=14,seed=10+k)
    for E in EYES:
        e=np.array([f[k] for k in E]); ring(L,G,e,e.mean(0),0.02,0.11,fw,RED)
    lip=np.array([f[k] for k in LIPS]); ring(L,G,lip,lip.mean(0),0.0,0.07,fw,RED)
    for s in (0,1):
        g=lambda k:f[sides[k][s]]; cnr=g('corner')+(g('corner')-g('other'))*0.03
        hi=(s==sa and lp>0.05); TL,TG=(Lh,Gh) if hi else (L,G)
        muscle(L,G,g('dliO'),g('dliI'),0.09,0.07,fw,RED,seed=3)
        muscle(L,G,g('llsO'),g('llsI'),0.09,0.06,fw,RED,bulge=0.03,seed=4)
        muscle(TL,TG,g('dao'),cnr,0.13,0.035,fw,GREEN,seed=5)
        muscle(TL,TG,g('ris'),cnr,0.10,0.03,fw,PURP,seed=6)
        muscle(TL,TG,g('lao'),cnr,0.06,0.03,fw,BLUE,seed=7)
        muscle(TL,TG,g('zyg'),cnr,0.08,0.03,fw,RED,bulge=-0.03 if s==0 else 0.03,seed=8)
    a_in=min(1,t/0.6); hm=handmask(i,img.shape,fw)
    lum=cv2.cvtColor(np.clip(img,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
    def comp(img,L,G,alpha):
        med=np.median(lum[G>0]) if (G>0).any() else 128
        col=np.clip(L*(0.6+0.4*lum/med)[...,None],0,255)
        A=cv2.GaussianBlur(G,(0,0),1.5)/255.0*alpha*(1-hm)
        return img*(1-A[...,None])+col*A[...,None]
    img=comp(img,L,G,0.62*a_in*(1-0.5*lp))
    if lp>0.01:
        img=comp(img,np.clip(Lh*1.3+np.array([0,30,50]),0,255),Gh,0.8*a_in)
        img+=cv2.GaussianBlur(Lh,(0,0),fw*0.02)*0.35*lp*(1-hm)[...,None]
        k=np.clip((i-ONSET[sa])/30.0,0,1)
        col=tuple(float(x) for x in np.array([60,170,255])*(1-k)+np.array([255,215,80])*k)
        g=lambda kk:f[sides[kk][sa]]; cnr=g('corner')+(g('corner')-g('other'))*0.03
        SL=np.zeros_like(img); star(SL,cnr,fw,col,t,[g('zyg'),g('lao'),g('ris'),g('dao')])
        img+=(SL*0.9+cv2.GaussianBlur(SL,(0,0),fw*0.025)*2.2)*lp*(0.85+0.15*np.sin(t*8))
    img=np.clip(img,0,255).astype(np.uint8)
    if only: cv2.imwrite(out.replace('.png',f'_{i}.png'),img); continue
    if vw is None: vw=cv2.VideoWriter(out,cv2.VideoWriter_fourcc(*'mp4v'),30,(img.shape[1],img.shape[0]))
    vw.write(img)
if vw: vw.release()
