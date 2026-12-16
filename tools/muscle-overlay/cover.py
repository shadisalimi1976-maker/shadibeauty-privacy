# usage: cover.py src.png out.jpg 'text|color|maxsize' ...   color: y=yellow w=white
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, out = sys.argv[1:3]; LINES=[a.split('|') for a in sys.argv[3:]]
FB='fnt/package/fonts/ttf/Vazirmatn-Black.ttf'
W,H=1080,1920; COL=dict(y=((255,222,60),(255,160,0)),w=((255,255,255),(0,0,0)))
im=Image.open(src).convert('RGB').resize((W,H),Image.LANCZOS)
y=np.arange(H)[:,None].astype(np.float32); g=np.clip(1-(y-560)/420,0,1)*0.62
im=Image.fromarray((np.array(im)*(1-g[...,None])).astype(np.uint8))
def font(s): return ImageFont.truetype(FB,s,layout_engine=ImageFont.Layout.RAQM)
d=ImageDraw.Draw(im); yc=215
for txt,c,mx in LINES:
    s=int(mx)
    while d.textlength(txt,font=font(s),direction='rtl',language='fa')>W*0.92: s-=4
    f=font(s); bb=d.textbbox((0,0),txt,font=f,direction='rtl',language='fa')
    x=(W-(bb[2]-bb[0]))//2-bb[0]; yy=yc-bb[1]
    fill,glow=COL[c]
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(lay).text((x,yy),txt,font=f,fill=glow+(210,),direction='rtl',language='fa',stroke_width=s//12)
    lay=lay.filter(ImageFilter.GaussianBlur(s*0.16)); im.paste(lay,(0,0),lay); d=ImageDraw.Draw(im)
    d.text((x,yy),txt,font=f,fill=fill,direction='rtl',language='fa',stroke_width=max(4,s//18),stroke_fill=(20,15,10))
    yc+=(bb[3]-bb[1])+int(s*0.22)
im.save(out,quality=95)
