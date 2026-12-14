import sys, math, random, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageEnhance
sys.path.insert(0,"/tmp/claude-0/s/655685102650/scratchpad/prop")
from plan import *
Wd,Ht,FPS=1080,1920,30
EF=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf",109)
_ecache={}
def emo(ch):
    if ch in _ecache: return _ecache[ch]
    im=Image.new("RGBA",(170,170),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((85,85),ch,font=EF,embedded_color=True,anchor="mm"); im=im.crop(im.getbbox())
    im=im.resize((im.width*3,im.height*3),Image.LANCZOS); _ecache[ch]=im; return im
def tint(im,col,navy=False):
    a=im.split()[3]; g=ImageOps.grayscale(im.convert("RGB")); g=ImageOps.autocontrast(g,cutoff=2)
    g=g.point(lambda v:int(255*((v/255)**1.25)))
    dark=tuple(int(c*0.32) for c in col); light=tuple(int(c+(255-c)*0.70) for c in col)
    c=ImageOps.colorize(g,black=dark,white=light,mid=col).convert("RGBA"); c.putalpha(a); return c
_scache={}
def sprite(ch,pal,depth):
    k=(ch,pal,depth)
    if k in _scache: return _scache[k]
    col=P[pal][3]; s=tint(emo(ch),col)
    # soft shadow
    pad=60; base=Image.new("RGBA",(s.width+2*pad,s.height+2*pad),(0,0,0,0))
    sh=Image.new("RGBA",s.size,(0,0,0,0)); sh.putalpha(s.split()[3].point(lambda v:int(v*0.22)))
    base.alpha_composite(sh,(pad+14,pad+30)); base=base.filter(ImageFilter.GaussianBlur(16))
    base.alpha_composite(s,(pad,pad))
    if depth==1: base=base.filter(ImageFilter.GaussianBlur(3))
    if depth==2:
        base=base.filter(ImageFilter.GaussianBlur(9)); al=base.split()[3].point(lambda v:int(v*0.75)); base.putalpha(al)
    _scache[k]=base; return base
_bcache={}
def bg(pal):
    if pal in _bcache: return _bcache[pal]
    top,bot,tab,tc=P[pal]; im=Image.new("RGB",(Wd,Ht)); d=ImageDraw.Draw(im)
    for y in range(Ht):
        t=y/Ht; d.line([(0,y),(Wd,y)],fill=tuple(int(top[i]+(bot[i]-top[i])*t) for i in range(3)))
    # soft window light shape
    lay=Image.new("L",(Wd,Ht),0); ld=ImageDraw.Draw(lay); ld.polygon([(620,0),(1080,0),(1080,700),(760,1150)],fill=70)
    lay=lay.filter(ImageFilter.GaussianBlur(90))
    lightc=Image.new("RGB",(Wd,Ht),tuple(min(255,c+18) for c in top)); im=Image.composite(lightc,im,lay)
    # table / shelf
    d=ImageDraw.Draw(im); y0=1690
    d.rectangle([0,y0,Wd,Ht],fill=tab); d.rectangle([0,y0,Wd,y0+10],fill=tuple(min(255,c+22) for c in tab))
    sh=Image.new("L",(Wd,Ht),0); sd=ImageDraw.Draw(sh); sd.rectangle([0,y0+10,Wd,y0+70],fill=40); sh=sh.filter(ImageFilter.GaussianBlur(20))
    im=Image.composite(Image.new("RGB",(Wd,Ht),tuple(int(c*0.8) for c in tab)),im,sh)
    # decor props on table
    d=ImageDraw.Draw(im); pc=tuple(min(255,c+14) for c in tab); pc2=tuple(int(c*0.93) for c in tab)
    d.rounded_rectangle([90,1560,210,1692],18,fill=pc); d.rounded_rectangle([230,1610,300,1692],10,fill=pc2)
    d.ellipse([860,1600,960,1700],fill=pc); d.rounded_rectangle([960,1520,1010,1692],12,fill=pc2)
    v=Image.new("L",(Wd,Ht),0); vd=ImageDraw.Draw(v); vd.ellipse([-300,-200,Wd+300,Ht+200],fill=255); v=v.filter(ImageFilter.GaussianBlur(200))
    im=Image.composite(im,Image.new("RGB",(Wd,Ht),tuple(int(c*0.86) for c in bot)),v)
    _bcache[pal]=im; return im
SLOTS=[(290,700,1.0,0),(790,680,0.92,0),(540,900,1.2,0),(240,1030,0.78,1),(850,1000,0.88,0),(520,600,0.5,2),(660,1110,0.62,1),(930,830,0.48,2)]
def eob(x):  # ease out back
    c1=1.70158; c3=c1+1; x=min(max(x,0),1); return 1+c3*(x-1)**3+c1*(x-1)**2
def eio(x): x=min(max(x,0),1); return x*x*(3-2*x)
def paste(fr,spr,x,y,size,rot,alpha):
    if size<6 or alpha<=0.01: return
    w=int(spr.width*size/ (spr.width-120)); h=int(spr.height*w/spr.width)
    s=spr.resize((max(1,w),max(1,h)),Image.BILINEAR)
    if abs(rot)>0.3: s=s.rotate(rot,resample=Image.BILINEAR,expand=True)
    if alpha<1: s.putalpha(s.split()[3].point(lambda v:int(v*alpha)))
    fr.alpha_composite(s,(int(x-s.width/2),int(y-s.height/2)))
rnd=random.Random(7); PH=[(rnd.random(),rnd.random(),rnd.random()) for _ in range(20)]
def float_off(t,i):
    a,b,c=PH[i%20]; return 14*math.sin(2*math.pi*(0.33*t+a)), 9*math.sin(2*math.pi*(0.21*t+b)), 7*math.sin(2*math.pi*(0.18*t+c))
def scene_at(t):
    for k,s in enumerate(S):
        if s[1]<=t<s[2]: return k
    return len(S)-1
def draw_scene(fr,k,t):
    name,a,b,pal,objs=S[k]; u=t-a; D=b-a
    ex=eio((t-(b-0.3))/0.3) if t>b-0.3 and name!="final" else 0
    BASE=230
    if name=="cover":
        sx,sy,ro=float_off(t,0)
        for i,ch in enumerate(objs[1:]):
            x,y,sc,dp=SLOTS[[0,1,5,7,2][i]]; ox,oy,r=float_off(t,i+1)
            paste(fr,sprite(ch,pal,max(dp,1)),x+ox,y+oy+270,BASE*sc*0.7,r,0.85)
        paste(fr,sprite(objs[0],pal,0),540+sx,1110+sy,340*(1+0.03*math.sin(t*2)),ro*1.5+6*math.sin(t*1.3),1)
        return
    if name in("intro","outro"):
        items=INTRO if name=="intro" else OUTRO; pos=INTRO_POS if name=="intro" else OUTRO_POS
        if name=="outro":
            m=eio((t-f(58.6))/0.6)
            paste(fr,sprite("💡",pal,0),540,650+float_off(t,1)[1],280*(1-0.3*m),float_off(t,1)[2],1-m)
            paste(fr,sprite("📂",pal,0),540,650+float_off(t,1)[1],280*(0.7+0.3*m)*(1-ex*0.2),float_off(t,1)[2],m*(1-ex))
            emos=["🔍","⚖️","🤝"]
        else: emos=objs
        for i,(wt,en,ar) in enumerate(items):
            st=f(wt)-0.1; p=(t-st)/0.55
            if p<=0: continue
            x,y=pos[i]; ox,oy,r=float_off(t,i+3); e=eob(p)
            paste(fr,sprite(emos[i],pal,0),x+ox,y+oy,190*e*(1+0.1*ex),r,min(1,p*3)*(1-ex))
        return
    if name=="final":
        for i,ch in enumerate(objs):
            x,y,sc,dp=SLOTS[i]; ox,oy,r=float_off(t,i)
            paste(fr,sprite(ch,pal,2),x+ox,y+oy+80,BASE*sc*0.9,r,min(1,u/0.5)*0.32)
        return
    if name=="exec":
        for i,(x,y,s) in enumerate([(540,900,430),(250,640,200),(850,1200,240)]):
            e=eob(u/0.5); paste(fr,sprite("⚙️",pal,0 if i==0 else 1),x,y,s*e*(1+0.15*ex),(t*40*(1 if i!=1 else -1.6))%360,1-ex)
        return
    # faint depth decor at the edges
    kws=set(d[1] for d in KW[name])
    dec=[c for c in objs if c not in kws][:3]
    for i,(x,y) in enumerate([(70,1230),(1010,600),(1000,1250)][:len(dec)]):
        ox,oy,r=float_off(t,i+9); paste(fr,sprite(dec[i],pal,2),x+ox,y+oy,170,r,min(1,u/0.6)*0.55*(1-ex))
    TL=kw_timeline(name)
    # tray discs
    for d in TL:
        if t<d["t1"]: continue
        p=eio((t-d["t1"])/0.4); tx=tray_x(d["i"],d["n"])
        disc(fr,tx,TRAY_Y,int(78*p),0.55*(1-ex))
    for d in TL:
        if t<d["t0"]: continue
        sp=sprite(d["e"],pal,0); tx=tray_x(d["i"],d["n"]); ox,oy,r=float_off(t,d["i"])
        if t<d["t1"]:
            p=(t-d["t0"])/0.35; e=eob(p)
            disc(fr,POPC[0],POPC[1],int(165*eio(p*1.4)),0.6*(1-ex))
            paste(fr,sp,POPC[0]+ox*0.5,POPC[1]+90*(1-min(1,p))+oy*0.5,POPS*e,r*0.5+15*(1-min(1,p)),min(1,p*3)*(1-ex))
        else:
            q=eio((t-d["t1"])/0.4)
            if q<1: disc(fr,POPC[0],POPC[1],int(165*(1-q)),0.6*(1-q))
            x=POPC[0]+(tx-POPC[0])*q; y=POPC[1]+(TRAY_Y-POPC[1])*q-60*math.sin(math.pi*q)
            paste(fr,sp,x+ox*0.5,y+oy*0.5,POPS+(118-POPS)*q,r*0.5,1-ex)
_dcache={}
def disc(fr,x,y,rad,alpha):
    if rad<4 or alpha<=0.01: return
    k=(rad,)
    if k not in _dcache:
        m=Image.new("L",(rad*2+60,rad*2+60),0); ImageDraw.Draw(m).ellipse([30,30,30+2*rad,30+2*rad],fill=255)
        _dcache[k]=m.filter(ImageFilter.GaussianBlur(6))
    m=_dcache[k]; im=Image.new("RGBA",m.size,(255,255,255,0)); im.putalpha(m.point(lambda v:int(v*alpha)))
    fr.alpha_composite(im,(int(x-m.width/2),int(y-m.height/2)))
def frame(t):
    k=scene_at(t); name,a,b,pal,_=S[k]
    base=bg(pal)
    if k+1<len(S) and t>b-0.3:
        nb=bg(S[k+1][3]); base=Image.blend(base,nb,eio((t-(b-0.3))/0.3))
    fr=base.convert("RGBA"); draw_scene(fr,k,t)
    if k+1<len(S) and t>b-0.12: draw_scene(fr,k+1,max(t,S[k+1][1]))  # pre-roll
    return fr.convert("RGB")
if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="test":
        for t in [float(x) for x in sys.argv[2:]]: frame(t).resize((360,640)).save(f"/tmp/claude-0/s/655685102650/scratchpad/prop/t_{t}.jpg")
        sys.exit()
    out=sys.argv[1]; N=int(TOTAL*FPS)
    p=subprocess.Popen(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{Wd}x{Ht}","-r",str(FPS),"-i","-",
        "-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
    for n in range(N):
        p.stdin.write(frame(n/FPS).tobytes())
        if n%150==0: print(n,flush=True)
    p.stdin.close(); p.wait(); print("done")
