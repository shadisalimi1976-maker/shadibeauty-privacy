import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, out, l1, l2 = sys.argv[1:5]
FB='fnt/package/fonts/ttf/Vazirmatn-Black.ttf'
W,H=1080,1920
im=Image.open(src).convert('RGB').resize((W,H),Image.LANCZOS)
# soft dark gradient at the top so text reads
g=np.zeros((H,W),np.float32); y=np.arange(H)[:,None]
g[:]=np.clip(1-(y-150)/600,0,1)*0.55; g[y[:,0]<150]=0.55
arr=np.array(im).astype(np.float32)*(1-g[...,None]); im=Image.fromarray(arr.astype(np.uint8))
def line(txt,size,yc,fill,glow):
    f=ImageFont.truetype(FB,size,layout_engine=ImageFont.Layout.RAQM)
    d=ImageDraw.Draw(im); bb=d.textbbox((0,0),txt,font=f,direction='rtl',language='fa')
    w=bb[2]-bb[0]; x=(W-w)//2-bb[0]; y=yc-(bb[3]+bb[1])//2
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
    ld.text((x,y),txt,font=f,fill=glow+(200,),direction='rtl',language='fa')
    lay=lay.filter(ImageFilter.GaussianBlur(size*0.18)); im.paste(lay,(0,0),lay)
    d=ImageDraw.Draw(im)
    d.text((x,y),txt,font=f,fill=fill,direction='rtl',language='fa',stroke_width=max(3,size//22),stroke_fill=(25,20,15))
    return w
for s in (120,110,100,92,84):
    if ImageDraw.Draw(im).textlength(l2,font=ImageFont.truetype(FB,s,layout_engine=ImageFont.Layout.RAQM))<W*0.9: break
line(l1,int(s*0.85),360,(255,255,255),(0,0,0))
line(l2,s,510,(255,222,70),(255,170,0))
im.save(out,quality=95)
