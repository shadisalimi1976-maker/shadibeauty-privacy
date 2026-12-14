import json, math
R="/tmp/claude-0/s/655685102650/scratchpad/reel/"
W=json.load(open(R+"words.json")); OFF=2.5
W[60][1]=26.62
def g(i): return W[i][1]+OFF
def ge(i): return W[i][2]+OFF
def T(s):
    s=max(0,s); h=int(s//3600); m=int(s%3600//60); return f"{h}:{m:02d}:{s%60:05.2f}"
GOLD="&H005FC8E8&"; WHITE="&H00FFFFFF&"
def circ(r):
    k=0.5523*r
    c=lambda x,y:f"{x+r:.1f} {y+r:.1f}"
    return f"m {c(0,-r)} b {c(k,-r)} {c(r,-k)} {c(r,0)} b {c(r,k)} {c(k,r)} {c(0,r)} b {c(-k,r)} {c(-r,k)} {c(-r,0)} b {c(-r,-k)} {c(-k,-r)} {c(0,-r)}"
def rrect(w,h,r):
    return (f"m {r} 0 l {w-r} 0 b {w} 0 {w} 0 {w} {r} l {w} {h-r} b {w} {h} {w} {h} {w-r} {h} "
            f"l {r} {h} b 0 {h} 0 {h} 0 {h-r} l 0 {r} b 0 0 0 0 {r} 0")
def line(x1,y1,x2,y2,th=3):
    dx,dy=x2-x1,y2-y1; L=math.hypot(dx,dy); nx,ny=-dy/L*th/2,dx/L*th/2
    return f"m {x1+nx:.1f} {y1+ny:.1f} l {x2+nx:.1f} {y2+ny:.1f} l {x2-nx:.1f} {y2-ny:.1f} l {x1-nx:.1f} {y1-ny:.1f}"
EV=[]
def ev(a,b,text,style="G",layer=5): EV.append(f"Dialogue: {layer},{T(a)},{T(b)},{style},,0,0,0,,{text}")
def shape(a,b,path,extra="",layer=4,pos=(0,0),an=7): ev(a,b,f"{{\\an{an}\\pos({pos[0]},{pos[1]})\\p1{extra}}}{path}{{\\p0}}","Box",layer)
POP=r"\fscx40\fscy40\alpha&HFF&\t(0,220,\fscx108\fscy108\alpha&H00&)\t(220,320,\fscx100\fscy100)"
def fadeall(a,b,txt,fi=200,fo=250): return f"{{\\fad({fi},{fo})}}"+txt

# ---------- COVER (0-2.45) ----------
def cover(a,b,out=250):
    shape(a,b,"m 0 0 l 1080 0 1080 1920 0 1920",f"\\1c&H000000&\\1a&H90&\\fad(0,{out})",3)
    ev(a,b,f"{{\\an5\\pos(540,540)\\fnInter\\b1\\fs30\\fsp9\\c{GOLD}\\fad(150,{out})}}ART · CONTEXT · EXPERIENCE","G",6)
    ev(a,b,f"{{\\an5\\pos(540,680)\\fnPlayfair Display\\b1\\fs112\\fsp4\\fad(100,{out})}}WHO IS A","G",6)
    ev(a,b,f"{{\\an5\\pos(540,850)\\fnPlayfair Display\\b1\\fs176\\c{GOLD}\\shad4\\4a&H50&\\fad(100,{out})\\t(0,1800,\\fscx104\\fscy104)}}CURATOR?","G",6)
    shape(a,b,"m 0 0 l 220 0 220 5 0 5",f"\\1c{GOLD}\\fad(300,{out})",6,(430,985))
    ev(a,b,f"{{\\an5\\pos(540,1110)\\fnAmiri\\b1\\fs138\\fad(250,{out})}}مَن هو القيّم الفني؟","GA",6)
    ev(a,b,f"{{\\an5\\pos(540,1290)\\fnInter\\fs34\\fsp3\\c&H00D9E2E8&\\fad(300,{out})}}The person behind every exhibition","G",6)
    ev(a,b,f"{{\\an5\\pos(540,1560)\\fnInter\\b1\\fs30\\fsp4\\c&H00D9E2E8&\\fad(300,{out})}}@artdxb1975","G",6)
cover(0,2.45)

# ---------- progress bar ----------
shape(2.45,34.7,"m 0 0 l 1080 0 1080 7 0 7",f"\\1c{GOLD}\\clip(0,0,0,20)\\t(0,{int((34.6-2.45)*1000)},\\clip(0,0,1080,20))",9,(0,0))

# ---------- CAPTIONS (karaoke) ----------
chunks=[(0,5,"القيّم الفني ليس مجرد"),(5,10,"الشخص الذي يختار الأعمال الفنية."),(10,16,"تعود الكلمة في أصلها إلى معنى الرعاية،"),
(16,23,"لكن الدور اليوم أوسع بكثير."),(23,29,"القيّم الفني يربط بين العمل الفني والفنان،"),(29,33,"والمكان والمؤسسة والجمهور."),
(33,40,"كل قرار: ما يدخل، وما يبقى خارجًا،"),(40,45,"وأين يوضع العمل،"),(45,50,"وكيف يُشرح،"),(50,56,"يصوغ قصة المعرض."),
(56,60,"التقييم الفني ليس زخرفة."),(60,67,"إنه ممارسة صناعة المعنى"),(67,69,"من خلال الاختيار،"),(69,72,"والسياق، والتجربة.")]
script=("A curator is not simply the person who chooses artworks. The word originally relates to care, but today the role is much broader. "
"A curator connects the artwork, artist, space, institution and audience. Every decision— what enters, what stays out, where a work is placed "
"and how it is explained— shapes the story of the exhibition. Curation is not decoration. It is the practice of creating meaning through selection, context and experience.").split()
assert len(script)==72,len(script)
KEY={1,15,22,25,34,52,59,66,68,69,71}
for ci,(a,b,ar) in enumerate(chunks):
    st=g(a)-0.08
    en=(g(chunks[ci+1][0])-0.08) if ci+1<len(chunks) else ge(71)+0.6
    if ci+1<len(chunks) and g(chunks[ci+1][0])-ge(b-1)>0.45: en=ge(b-1)+0.3
    parts=[]; cur=st
    for i in range(a,b):
        nxt=g(i+1) if i+1<b else ge(i)
        dur=max(1,int(round((nxt-cur)*100))); cur=nxt
        w=script[i].replace("—","—")
        col=f"\\1c{GOLD}" if i in KEY else ""
        parts.append(f"{{\\kf{dur}{col}}}{w}"+("{\\1c&HFFFFFF&}" if col else ""))
    ev(st,en,"{\\fad(90,90)\\fscx96\\fscy96\\t(0,140,\\fscx100\\fscy100)}"+" ".join(parts),"En",8)
    ev(st,en,"{\\fad(90,90)}"+ar,"Ar",8)

# ---------- INFOGRAPHICS ----------
def panel(a,b,x,y,w,h,alpha="&H58&",fo=250,layer=4):
    shape(a,b,rrect(w,h,28),f"\\1c&H101010&\\1a{alpha}\\bord2\\3c{GOLD}\\3a&HA0&\\fad(200,{fo})\\blur0.6",layer,(x,y))

# A: Latin root (care)
a,b=g(11)-0.1,g(16)-0.15
panel(a,b,170,430,740,420)
ev(a,b,f"{{\\an5\\pos(540,500)\\fnInter\\b1\\fs28\\fsp8\\c{GOLD}\\fad(200,250)}}THE WORD COMES FROM LATIN")
ev(a,b,f"{{\\an5\\pos(540,615)\\fnPlayfair Display\\i1\\fs120{POP}\\fad(0,250)}}cūrāre")
shape(a,b,"m 0 0 l 120 0 120 4 0 4",f"\\1c{GOLD}\\fad(400,250)",5,(480,690))
ev(g(15)-0.1,b,f"{{\\an5\\pos(540,745)\\fnInter\\b1\\fs50\\c{GOLD}{POP}\\fad(0,250)}}“to take care of”")
ev(g(15)-0.1,b,f"{{\\an5\\pos(540,815)\\fnNoto Naskh Arabic\\b1\\fs42\\fad(250,250)}}أي: يعتني ويرعى","GA")

# B: broader ripple rings
a,b=g(16)-0.1,g(23)-0.2
for k,d in enumerate([0,350,700]):
    shape(a,b,circ(120),f"\\1a&HFF&\\bord4\\3c{GOLD}\\3a&H30&\\fscx30\\fscy30\\t({d},{d+1600},\\fscx330\\fscy330\\3a&HFF&)",5,(540,720),5)
ev(a,b,f"{{\\an5\\pos(540,720)\\fnInter\\b1\\fs40\\fsp10{POP}\\fad(0,250)}}MUCH BROADER")
ev(a,b,f"{{\\an5\\pos(540,780)\\fnNoto Naskh Arabic\\b1\\fs40\\c{GOLD}\\fad(300,250)}}أوسع بكثير","GA")

# C: network
a,b=g(24)-0.15,g(33)-0.25
cx,cy=540,690; Rr=330
panel(a,b,40,300,1000,840,alpha="&H70&")
nodes=[("ARTWORK","العمل الفني",27),("ARTIST","الفنان",28),("SPACE","المكان",29),("INSTITUTION","المؤسسة",30),("AUDIENCE","الجمهور",32)]
for n,(en_,ar_,wi) in enumerate(nodes):
    ang=math.radians(-90+72*n); x=cx+Rr*math.cos(ang); y=cy+Rr*math.sin(ang)*0.95
    t0=g(wi)-0.05
    x1=cx+100*math.cos(ang); y1=cy+100*math.sin(ang)*0.95; x2=x-60*math.cos(ang); y2=y-60*math.sin(ang)*0.95
    shape(t0,b,line(x1,y1,x2,y2,3),f"\\1c{GOLD}\\1a&H40&\\alpha&HFF&\\t(0,250,\\alpha&H40&)\\fad(0,250)",5)
    shape(t0,b,circ(58),f"\\1c&H1A1A1A&\\bord3\\3c{GOLD}{POP}\\fad(0,250)",6,(int(x),int(y)),5)
    shape(t0,b,circ(10),f"\\1c{GOLD}{POP}\\fad(0,250)",7,(int(x),int(y)),5)
    ly=y+92 if math.sin(ang)>-0.5 else (y-165 if math.sin(ang)<-0.9 else y-125)
    ev(t0,b,f"{{\\an5\\pos({int(x)},{int(ly)})\\fnInter\\b1\\fs38\\fsp2{POP}\\fad(0,250)}}{en_}",layer=7)
    ev(t0,b,f"{{\\an5\\pos({int(x)},{int(ly+48)})\\fnNoto Naskh Arabic\\b1\\fs32\\c{GOLD}\\fad(250,250)}}{ar_}","GA",7)
shape(a+0.1,b,circ(100),f"\\1c{GOLD}\\1a&H10&{POP}\\fad(0,250)",6,(cx,cy),5)
ev(a+0.1,b,f"{{\\an5\\pos({cx},{cy-14})\\fnInter\\b1\\fs34\\c&H101010&{POP}\\fad(0,250)}}CURATOR",layer=7)
ev(a+0.1,b,f"{{\\an5\\pos({cx},{cy+30})\\fnNoto Naskh Arabic\\b1\\fs34\\c&H101010&\\fad(250,250)}}القيّم","GA",7)

# D: enters / stays out
a,b=g(33)-0.1,g(40)-0.2
panel(a,b,140,470,800,420)
ev(a,b,f"{{\\an5\\pos(540,540)\\fnInter\\b1\\fs30\\fsp8\\c{GOLD}\\fad(200,250)}}EVERY DECISION")
for (t0,y,sym,en_,ar_,fill) in [(g(35),660,"✓","WHAT ENTERS","ما يدخل",True),(g(37),800,"✕","WHAT STAYS OUT","ما يبقى خارجًا",False)]:
    shape(t0-0.05,b,circ(42),(f"\\1c{GOLD}" if fill else "\\1a&HFF&\\bord3\\3c&HB0B0B0&")+POP+"\\fad(0,250)",6,(250,y),5)
    ev(t0-0.05,b,f"{{\\an5\\pos(250,{y})\\fnDejaVu Sans\\b1\\fs46\\c{'&H101010&' if fill else '&HD0D0D0&'}{POP}\\fad(0,250)}}{sym}",layer=7)
    ev(t0-0.05,b,f"{{\\an4\\pos(320,{y-18})\\fnInter\\b1\\fs46\\c{'&HFFFFFF&' if fill else '&HB8B8B8&'}{POP}\\fad(0,250)}}{en_}",layer=7)
    ev(t0-0.05,b,f"{{\\an4\\pos(320,{y+32})\\fnNoto Naskh Arabic\\b1\\fs36\\c{GOLD}\\fad(250,250)}}{ar_}","GA",7)

# E: placement reticle
a,b=g(40)-0.1,g(45)-0.1
for dx,dy,sx,sy in [(-1,-1,1,1),(1,-1,-1,1),(-1,1,1,-1),(1,1,-1,-1)]:
    x0,y0=540+dx*170,720+dy*170
    path=f"m 0 0 l {60*sx} 0 l {60*sx} {6*sy} l {6*sx} {6*sy} l {6*sx} {60*sy} l 0 {60*sy}"
    shape(a,b,path,f"\\1c{GOLD}\\alpha&HFF&\\t(0,250,\\alpha&H00&)\\fad(0,200)",6,(x0,y0))
shape(a,b,line(540,600,540,840,2),"\\1c&HFFFFFF&\\1a&H50&\\fad(250,200)",5)
shape(a,b,line(420,720,660,720,2),"\\1c&HFFFFFF&\\1a&H50&\\fad(250,200)",5)
shape(a,b,circ(14),f"\\1c{GOLD}{POP}\\fad(0,200)",6,(540,720),5)
ev(a,b,f"{{\\an5\\pos(540,965)\\fnInter\\b1\\fs40\\fsp10{POP}\\fad(0,200)}}PLACEMENT",layer=7)
ev(a,b,f"{{\\an5\\pos(540,1020)\\fnNoto Naskh Arabic\\b1\\fs38\\c{GOLD}\\fad(250,200)}}الموضع","GA",7)

# F: interpretation label card
a,b=g(45)-0.05,g(50)-0.25
panel(a,b,240,470,600,360,alpha="&H40&")
shape(a,b,rrect(150,110,10),f"\\1c&HF2F2F2&{POP}\\fad(0,250)",6,(300,540))
for k,wid in enumerate([110,90,120,70]):
    shape(a+0.15*k,b,f"m 0 0 l {wid} 0 {wid} 8 0 8",f"\\1c&H555555&\\alpha&HFF&\\t(0,200,\\alpha&H00&)\\fad(0,250)",7,(320,558+k*20))
ev(a,b,f"{{\\an4\\pos(480,575)\\fnInter\\b1\\fs40{POP}\\fad(0,250)}}HOW IT IS",layer=7)
ev(a,b,f"{{\\an4\\pos(480,625)\\fnInter\\b1\\fs40\\c{GOLD}{POP}\\fad(0,250)}}EXPLAINED",layer=7)
ev(a+0.2,b,f"{{\\an5\\pos(540,745)\\fnNoto Naskh Arabic\\b1\\fs40\\fad(250,250)}}وكيف يُقدَّم ويُشرح","GA",7)

# G: story timeline
a,b=g(50)-0.1,g(56)-0.2
panel(a,b,60,520,960,420,alpha="&H58&")
ev(a,b,f"{{\\an5\\pos(540,590)\\fnInter\\b1\\fs30\\fsp8\\c{GOLD}\\fad(200,250)}}THE STORY OF THE EXHIBITION")
xs=[180,400,620,880]; yy=740
dur=(ge(55)-a)*1000
shape(a,b,line(xs[0],yy,xs[-1],yy,4),f"\\1c{GOLD}\\clip({xs[0]},0,{xs[0]},1920)\\t(0,{int(dur)},\\clip({xs[0]},0,{xs[-1]},1920))\\fad(0,250)",5)
labels=[("ENTER","يدخل"),("PLACE","يوضع"),("EXPLAIN","يُشرح"),("STORY","القصة")]
for k,(e_,a_) in enumerate(labels):
    t0=a+dur/1000*(xs[k]-xs[0])/(xs[-1]-xs[0])
    big=k==3
    shape(t0,b,circ(30 if big else 20),f"\\1c{GOLD if big else '&HFFFFFF&'}{POP}\\fad(0,250)",6,(xs[k],yy),5)
    ev(t0,b,f"{{\\an5\\pos({xs[k]},{yy+70})\\fnInter\\b1\\fs{40 if big else 32}\\c{GOLD if big else WHITE}{POP}\\fad(0,250)}}{e_}",layer=7)
    ev(t0,b,f"{{\\an5\\pos({xs[k]},{yy+125})\\fnNoto Naskh Arabic\\b1\\fs32\\fad(250,250)}}{a_}","GA",7)

# H: curation ≠ decoration
a,b=g(56)-0.1,g(60)-0.1
shape(a,b,"m 0 0 l 1080 0 1080 1920 0 1920","\\1c&H000000&\\1a&H90&\\fad(200,200)",3)
ev(a,b,f"{{\\an5\\pos(540,560)\\fnPlayfair Display\\b1\\fs128{POP}\\fad(0,200)}}CURATION")
ev(g(58)-0.1,b,f"{{\\an5\\pos(540,700)\\fnDejaVu Sans\\b1\\fs150\\c{GOLD}{POP}\\fad(0,200)}}≠",layer=6)
ev(g(59)-0.1,b,f"{{\\an5\\pos(540,840)\\fnPlayfair Display\\b1\\fs112\\c&HC8C8C8&{POP}\\fad(0,200)}}DECORATION",layer=6)
shape(g(59)+0.25,b,"m 0 0 l 760 0 760 10 0 10",f"\\1c{GOLD}\\clip(200,0,200,1920)\\t(0,300,\\clip(200,0,880,1920))\\fad(0,200)",7,(160,838))

# I: three pillars
a,b=g(60)-0.1,ge(71)+0.7
ev(g(65)-0.1,b,f"{{\\an5\\pos(540,330)\\fnInter\\b1\\fs34\\fsp8\\c{GOLD}{POP}\\fad(0,300)}}CREATING MEANING",layer=7)
ev(g(65)-0.1,b,f"{{\\an5\\pos(540,385)\\fnNoto Naskh Arabic\\b1\\fs36\\fad(250,300)}}صناعة المعنى","GA",7)
for k,(wi,e_,a_) in enumerate([(68,"SELECTION","الاختيار"),(69,"CONTEXT","السياق"),(71,"EXPERIENCE","التجربة")]):
    t0=g(wi)-0.1; y=470+k*200
    shape(t0,b,rrect(820,170,24),f"\\1c&H101010&\\1a&H48&\\bord2\\3c{GOLD}\\3a&H60&\\alpha&HFF&\\t(0,250,\\alpha&H00&\\1a&H48&\\3a&H60&)\\fad(0,300)",5,(130,y))
    ev(t0,b,f"{{\\an4\\pos(175,{y+85})\\fnPlayfair Display\\b1\\fs84\\c{GOLD}{POP}\\fad(0,300)}}0{k+1}",layer=7)
    ev(t0,b,f"{{\\an4\\pos(330,{y+62})\\fnInter\\b1\\fs58{POP}\\fad(0,300)}}{e_}",layer=7)
    ev(t0,b,f"{{\\an4\\pos(330,{y+122})\\fnNoto Naskh Arabic\\b1\\fs40\\c&H00D9E2E8&\\fad(250,300)}}{a_}","GA",7)

# ---------- END CARD ----------
E=39.25
shape(34.85,E,"m 0 0 l 1080 0 1080 1920 0 1920","\\1c&H000000&\\1a&H58&\\fad(500,0)",3)
for k,(w_,a_) in enumerate([("Art.","الفن."),("Context.","السياق."),("Experience.","التجربة.")]):
    t0=35.1+0.45*k; y=640+k*190
    ev(t0,E,f"{{\\an5\\pos(540,{y})\\fnPlayfair Display\\b1\\fs118{POP}}}{w_}",layer=7)
    ev(t0+0.1,E,f"{{\\an5\\pos(540,{y+82})\\fnAmiri\\b1\\fs84\\c{GOLD}\\fad(250,0)}}{a_}","GA",7)
shape(36.6,E,"m 0 0 l 220 0 220 5 0 5",f"\\1c{GOLD}\\fad(300,0)",7,(430,1250))
ev(36.8,E,f"{{\\an5\\pos(540,1320)\\fnInter\\b1\\fs36\\fsp4\\c&H00D9E2E8&\\fad(300,0)}}@artdxb1975",layer=7)

HEAD=r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: En,Inter,68,&H00FFFFFF,&H70FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,0,3,2,80,80,445,1
Style: Ar,Noto Naskh Arabic,74,&H00E2EBF0,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,0,2,2,80,80,335,-1
Style: Box,Inter,10,&H00000000,&H00000000,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: G,Inter,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,1,0,0,0,100,100,0,0,1,0,2,5,0,0,0,1
Style: GA,Noto Naskh Arabic,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,1,0,0,0,100,100,0,0,1,0,2,5,0,0,0,-1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
import re as _re
def _big(l):
    if ",GA," in l and "fs138" not in l:
        l=_re.sub(r"\\fs(\d+)",lambda m:"\\fs%d"%int(int(m.group(1))*1.45),l)
    return l
EV=[_big(l) for l in EV]
open(R+"subs3.ass","w").write(HEAD+"\n".join(EV)+"\n")
# cover-only file for the still
EV=[]; cover(0,10,0)
open(R+"cover.ass","w").write(HEAD+"\n".join(EV)+"\n")
print("events ok")
