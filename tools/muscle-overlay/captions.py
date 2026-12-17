# Burn timed Persian key-point cards onto a finished reel.
# usage: captions.py in.mp4 cues.json out.mp4
import sys, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, cuef, out = sys.argv[1:4]
CUES=json.load(open(cuef)); FB='fnt/package/fonts/ttf/Vazirmatn-Black.ttf'; FBo='fnt/package/fonts/ttf/Vazirmatn-Bold.ttf'
W,H,FPS=1080,1920,30; TOP=int(H*0.12); PAD=34; GAP=14; MAXW=int(W*0.86)
STY={'y':(FB,78,(255,222,60)),'w':(FBo,60,(255,255,255))}
def line_img(txt,st):
    fp,s,col=STY[st]
    while True:
        f=ImageFont.truetype(fp,s,layout_engine=ImageFont.Layout.RAQM)
        d=ImageDraw.Draw(Image.new('RGBA',(10,10))); bb=d.textbbox((0,0),txt,font=f,direction='rtl',language='fa')
        if bb[2]-bb[0]<=MAXW or s<36: break
        s-=4
    w,h=bb[2]-bb[0]+20,bb[3]-bb[1]+20
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((10-bb[0],10-bb[1]),txt,font=f,fill=col+(255,),direction='rtl',language='fa',stroke_width=3,stroke_fill=(20,15,10,255))
    if st=='y':
        g=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(g).text((10-bb[0],10-bb[1]),txt,font=f,fill=(255,170,0,150),direction='rtl',language='fa')
        g=g.filter(ImageFilter.GaussianBlur(9)); g.alpha_composite(im); im=g
    return im
for c in CUES: c['imgs']=[line_img(l[1],l[2]) for l in c['lines']]
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def card(t,c):
    vis=[(l,im) for l,im in zip(c['lines'],c['imgs']) if t>=l[0]]
    if not vis: return None,0
    fo=ease((c['e']-t)/0.25); fi=ease((t-c['s'])/0.25)
    bw=max(im.width for _,im in vis)+PAD*2; bh=sum(im.height for _,im in vis)+GAP*(len(vis)-1)+PAD*2
    cv=Image.new('RGBA',(W,bh+40),(0,0,0,0)); d=ImageDraw.Draw(cv)
    x0=(W-bw)//2; d.rounded_rectangle([x0,20,x0+bw,20+bh],radius=34,fill=(18,14,12,165),outline=(255,222,60,200),width=3)
    y=20+PAD
    for (l,im) in vis:
        a=ease((t-l[0])/0.3); dy=int((1-a)*18)
        if a<1: im=im.copy(); im.putalpha(Image.fromarray((np.array(im)[...,3]*a).astype(np.uint8)))
        cv.alpha_composite(im,((W-im.width)//2,y+dy)); y+=im.height+GAP
    return cv, min(fo,fi)
dec=subprocess.Popen(['ffmpeg','-loglevel','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-crf','18','-preset','medium','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',out],stdin=subprocess.PIPE)
i=0
while True:
    buf=dec.stdout.read(W*H*3)
    if len(buf)<W*H*3: break
    t=i/FPS; fr=np.frombuffer(buf,np.uint8).reshape(H,W,3)
    act=[c for c in CUES if c['s']<=t<c['e']]
    if act:
        cv,al=card(t,act[0])
        if cv is not None and al>0:
            a=np.array(cv).astype(np.float32); y0=TOP-20; h=min(a.shape[0],H-y0)
            reg=fr[y0:y0+h].astype(np.float32); m=a[:h,:,3:4]/255*al
            fr=fr.copy(); fr[y0:y0+h]=(reg*(1-m)+a[:h,:,:3]*m).astype(np.uint8)
    enc.stdin.write(fr.tobytes()); i+=1
enc.stdin.close(); enc.wait(); print('frames',i)
