import sys, json, math
sys.path.insert(0,"/tmp/claude-0/s/655685102650/scratchpad/prop")
from plan import *
R="/tmp/claude-0/s/655685102650/scratchpad/prop/"
W=json.load(open(R+"words.json"))
# repair "then moving to execution"
i=[k for k,w in enumerate(W) if w[0].lower().startswith("then")][0]
W[i:i+1]=[["Then",28.06,28.38],["moving",28.38,28.82],["to",28.82,29.06],["execution:",29.06,29.48]]
W=[[w,f(a),f(b)] for w,a,b in W]
def T(s): s=max(0,s); return f"0:{int(s//60):02d}:{s%60:05.2f}"
def bgr(c,k=0.78): c=[int(v*k) for v in c]; return f"&H00{c[2]:02X}{c[1]:02X}{c[0]:02X}&"
DARK="&H00262626&"; GREY="&H00555555&"
EV=[]
def ev(a,b,txt,style="G",layer=5): EV.append(f"Dialogue: {layer},{T(a)},{T(b)},{style},,0,0,0,,{txt}")
POP=r"\fscx60\fscy60\alpha&HFF&\t(0,200,\fscx104\fscy104\alpha&H00&)\t(200,300,\fscx100\fscy100)"
def acc(name): return bgr(P[[s for s in S if s[0]==name][0][3]][3])
# ---- COVER 0-2.5
A=acc("cover")
ev(0,2.45,f"{{\\an5\\pos(540,300)\\fnInter\\b1\\fs34\\fsp10\\c{A}\\fad(150,200)}}A CURATOR'S GUIDE","G",7)
ev(0,2.45,f"{{\\an5\\pos(540,420)\\fnInter\\b1\\fs60\\fsp3\\c{DARK}{POP}\\fad(0,200)}}HOW TO WRITE AN","G",7)
ev(0,2.45,f"{{\\an5\\pos(540,560)\\fnPlayfair Display\\b1\\fs118\\c{DARK}{POP}\\fad(0,200)}}EXHIBITION\\NPROPOSAL","G",7)
ev(0.15,2.45,f"{{\\an5\\pos(540,745)\\fnNoto Naskh Arabic\\b1\\fs84\\c{A}\\fad(250,200)}}كيف تكتب مقترح معرض؟","GA",7)
# ---- HOOK (intro)
a,b=2.5,S[1][2]
ev(a,b,f"{{\\an8\\pos(540,215)\\fnInter\\b1\\fs50\\c{DARK}\\fad(250,250)}}A strong exhibition proposal must be {{\\c{A}}}inspiring{{\\c{DARK}}}—and {{\\c{A}}}ready for decision-making.","H",7)
ev(a+0.2,b,f"{{\\an8\\pos(540,395)\\fnNoto Naskh Arabic\\b1\\fs60\\c{GREY}\\fad(250,250)}}مقترح المعرض القوي يجب أن يكون مُلهِمًا، وجاهزًا لاتخاذ القرار.","HA",7)
for k,(wt,en,ar) in enumerate(INTRO):
    x,y=INTRO_POS[k]; st=f(wt)-0.1
    ev(st+0.15,b,f"{{\\an5\\pos({x},{y+140})\\fnInter\\b1\\fs40\\fsp3\\c{DARK}{POP}\\fad(0,250)}}{en}","G",7)
    ev(st+0.25,b,f"{{\\an5\\pos({x},{y+192})\\fnNoto Naskh Arabic\\b1\\fs54\\c{A}\\fad(200,250)}}{ar}","GA",7)
# ---- SECTIONS
num=0
for name,a,b,pal,_ in S:
    if name not in HEAD: continue
    num+=1; en,ar=HEAD[name]; A=bgr(P[pal][3])
    lines=math.ceil(len(en)*0.56*58/900)
    ev(a+0.05,b-0.05,f"{{\\an8\\pos(540,205)\\fnInter\\b1\\fs34\\fsp6\\c{A}\\fad(200,200)}}{num:02d} / 10","G",7)
    ev(a+0.1,b-0.05,f"{{\\an8\\pos(540,260)\\fnInter\\b1\\fs58\\c{DARK}{POP}\\fad(0,200)}}{en}","H",7)
    ev(a+0.2,b-0.05,f"{{\\an8\\pos(540,{260+lines*70+18})\\fnNoto Naskh Arabic\\b1\\fs64\\c{A}\\fad(250,200)}}{ar}","HA",7)
    # small numbered progress dots
    for d in range(10):
        on=d<num; ev(a+0.05,b-0.05,f"{{\\an5\\pos({405+d*30},160)\\p1\\1c{A if on else '&H00B0B0B0&'}\\1a{'&H00&' if on else '&H60&'}\\fad(200,200)}}m 0 0 b 5 0 9 4 9 9 b 9 14 5 18 0 18 b -5 18 -9 14 -9 9 b -9 4 -5 0 0 0{{\\p0}}","Box",7)
# ---- EXECUTION interstitial
a,b=S[6][1],S[6][2]
ev(a+0.1,b-0.05,f"{{\\an5\\pos(540,330)\\fnInter\\b1\\fs34\\fsp12\\c&H60B8DE&\\fad(200,200)}}THEN","G",7)
ev(a+0.15,b-0.05,f"{{\\an5\\pos(540,440)\\fnPlayfair Display\\b1\\fs120\\c&HFFFFFF&{POP}\\fad(0,200)}}EXECUTION","G",7)
ev(a+0.3,b-0.05,f"{{\\an5\\pos(540,580)\\fnNoto Naskh Arabic\\b1\\fs92\\c&H60B8DE&\\fad(250,200)}}التنفيذ","GA",7)
# ---- OUTRO labels
a,b=S[13][1],S[13][2]; A=acc("outro")
ev(a+0.1,b,f"{{\\an8\\pos(540,250)\\fnInter\\b1\\fs52\\c{DARK}\\fad(250,250)}}IDEA {{\\c{A}}}→{{\\c{DARK}}} PROJECT","H",7)
ev(a+0.25,b,f"{{\\an8\\pos(540,330)\\fnNoto Naskh Arabic\\b1\\fs62\\c{A}\\fad(250,250)}}من الفكرة إلى المشروع","HA",7)
for k,(wt,en,ar) in enumerate(OUTRO):
    x,y=OUTRO_POS[k]; st=f(wt)-0.1
    ev(st+0.15,b,f"{{\\an5\\pos({x},{y+120})\\fnInter\\b1\\fs36\\fsp2\\c{DARK}{POP}\\fad(0,250)}}{en}","G",7)
    ev(st+0.25,b,f"{{\\an5\\pos({x},{y+170})\\fnNoto Naskh Arabic\\b1\\fs52\\c{A}\\fad(200,250)}}{ar}","GA",7)
# ---- FINAL statement
a,b=S[14][1],TOTAL; A=acc("final")
ev(a,b,f"{{\\an5\\pos(540,700)\\fnPlayfair Display\\b1\\fs82\\c{DARK}\\fad(300,0)\\fscx92\\fscy92\\t(0,600,\\fscx100\\fscy100)}}A GREAT IDEA\\NBECOMES REAL\\NONLY WHEN IT HAS\\N{{\\c{A}}}A CLEAR PLAN.","G",8)
ev(a+0.25,b,"{\\an7\\pos(440,1000)\\p1\\1c"+A+"\\fad(300,0)}m 0 0 l 200 0 200 5 0 5{\\p0}","Box",8)
ev(a+0.35,b,f"{{\\an5\\pos(540,1120)\\fnNoto Naskh Arabic\\b1\\fs70\\c{GREY}\\q0\\fad(350,0)}}الفكرة العظيمة لا تصبح حقيقة\\Nإلا عندما تكون لها خطة واضحة.","HA",8)
# ---- progress bar
ev(0,TOTAL,f"{{\\an7\\pos(0,0)\\p1\\1c&H00303030&\\1a&H90&\\clip(0,0,0,20)\\t(0,{int(TOTAL*1000)},\\clip(0,0,1080,20))}}m 0 0 l 1080 0 1080 8 0 8{{\\p0}}","Box",9)
# ---- SUBTITLES karaoke
KEYS={"proposal","understand","title","summary","curatorial","idea","audience","experience","artists","artworks","reason","execution:","venue,","dates,","duration,","display","transportation,","insurance","security.","budget,","funding","uncertainties.","marketing","timeline,","responsibility","decision","risks","reduced.","project","support."}
def palAt(t):
    for s in S:
        if s[1]<=t<s[2]: return s[3]
    return "sand"
for (oa,ob,en,ar) in SUBS:
    a,b=f(oa),f(ob); toks=en.split()
    ws=[w for w in W if a-0.05<=w[1]<b-0.05]
    if len(ws)!=len(toks):
        span0=ws[0][1] if ws else a; span1=ws[-1][2] if ws else b
        L=sum(len(x) for x in toks); c=span0; ws=[]
        for x in toks: d=(span1-span0)*len(x)/L; ws.append([x,c,c+d]); c+=d
    st=a-0.05; en_=b-0.02
    if palAt(a)=="navy": dk="&H00FFFFFF&"; dim="&H00808080&"
    else: dk=DARK; dim="&H00A8A8A8&"
    A=bgr(P[palAt(a+0.2)][3])
    parts=[]; cur=st
    for j,x in enumerate(toks):
        nxt=ws[j+1][1] if j+1<len(toks) else ws[j][2]
        dur=max(1,int(round((nxt-cur)*100))); cur=nxt
        col=f"\\1c{A}" if x.lower() in KEYS else f"\\1c{dk}"
        parts.append(f"{{\\kf{dur}{col}\\2c{dim}\\2a&H00&}}{x}")
    ev(st,en_,"{\\an2\\pos(540,1425)\\fad(80,80)}"+" ".join(parts),"En",8)
    arc="&H00E6E6E6&" if palAt(a)=="navy" else GREY
    ev(st,en_,f"{{\\an2\\pos(540,1592)\\fad(80,80)\\1c{arc}}}{ar}","Ar",9)
# ---- v2 keyword labels under the popped object
for name in KW:
    pal=[s for s in S if s[0]==name][0][3]; A=bgr(P[pal][3])
    for d in kw_timeline(name):
        a,b=d["t0"]+0.08,d["t1"]+0.12
        ev(a,b,f"{{\\an5\\pos(540,1188)\\fnInter\\b1\\fs46\\fsp3\\c{DARK}{POP}\\fad(0,120)}}{d['en']}","G",7)
        ev(a+0.06,b,f"{{\\an5\\pos(540,1252)\\fnNoto Naskh Arabic\\b1\\fs66\\c{A}\\fad(150,120)}}{d['ar']}","GA",7)

HEAD_=r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: En,Inter,60,&H00262626,&HA0262626,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,2,80,80,495,1
Style: Ar,Noto Naskh Arabic,70,&H00555555,&H00555555,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,2,80,80,330,-1
Style: Box,Inter,10,&H00000000,&H00000000,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: G,Inter,40,&H00262626,&H00262626,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,5,60,60,0,1
Style: GA,Noto Naskh Arabic,40,&H00262626,&H00262626,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,5,60,60,0,-1
Style: H,Inter,58,&H00262626,&H00262626,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,8,90,90,0,1
Style: HA,Noto Naskh Arabic,54,&H00262626,&H00262626,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,0,0,8,90,90,0,-1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(R+"subs.ass","w").write(HEAD_+"\n".join(EV)+"\n")
print(len(EV))
