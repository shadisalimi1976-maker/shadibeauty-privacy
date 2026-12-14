import sys, os, math, random, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool

OUT = "/home/user/shadibeauty-privacy/outputs/videos"
SRC = "/home/user/shadibeauty-privacy/outputs"
FD = "/tmp/claude-0/s/311400425744/scratchpad/fonts"
TMP = "/tmp/claude-0/s/311400425744/scratchpad/vtmp"
W, H, FPS, DUR = 1080, 1920, 30, 16
CTA = "برای سفارش همین حالا دایرکت بده"

P = [
 ("senka-perfect-whip", "صورتت بعد از شستن کشیده و خشک میشه؟", "کف ابری و نرم، تمیزی بدون خشکی", "فوم شستشوی سنکا پرفکت ویپ"),
 ("caudalie-vinoclean", "مهم‌ترین مراقبت از منافذ باز چیه؟", "پاک‌کننده‌ای که آرایش رو واقعاً از تو منافذ بیاره بیرون؛ و کدلی با نامی که داره قطعاً می‌تونه یکی از بهترین‌ها باشه", "روغن پاک‌کننده کدلی وینوکلین"),
 ("haruharu-black-rice-toner", "پوستت تشنه و بی‌حاله؟", "آبرسانی لطیف، هر روز صبح و شب", "تونر برنج سیاه هاروهارو"),
 ("isov-tc-toner", "پوستت زود قرمز و تحریک میشه؟", "یه لایه آرامش بعد از هر شستشو", "تونر TC ایزوو"),
 ("lrp-anthelios-uvmune", "آفتاب هر روز داره به پوستت فشار میاره", "ضدآفتاب سبک برای محافظت هر روزه", "ضدآفتاب آنتلیوس UVMune لاروش‌پوزای"),
 ("isov-centella-tc-cream", "کسایی که کرم سنتلا TC ایزوو رو خریدن، همه یه حرف می‌زنن:", "«دیگه نمی‌تونیم کنارش بذاریم؛ تنها آبرسانیه که پوست جوش‌دار و ملتهب ما رو عمیق آبرسانی کرده»", "کرم سنتلا TC ایزوو"),
 ("isov-centella-tc-cream-clinical", "کسایی که کرم سنتلا TC ایزوو رو خریدن، همه یه حرف می‌زنن:", "«دیگه نمی‌تونیم کنارش بذاریم؛ تنها آبرسانیه که پوست جوش‌دار و ملتهب ما رو عمیق آبرسانی کرده»", "کرم سنتلا TC ایزوو"),
 ("goodal-vita-c-cream", "اگه نمی‌دونی خاصیت آنتی‌اکسیدانی داره، حتماً برو چک کن...", "ولی قبلش بدون که برای لک و خشکی پوست بی‌نظیره", "کرم ویتامین C گودال"),
 ("lrp-cicaplast-b5-spf50", "از خشکی پوست خسته شدی؟", "این ضدآفتاب رو بزن تا هم از آبرسانی عمیقش استفاده کنی و از خشکی راحت شی، هم پوستت با SPF50 در برابر آفتاب محافظت بشه", "سیکاپلاست B5 با SPF50 لاروش‌پوزای"),
 ("medicube-egf-nad-serum", "اگر دنبال سفتی پوست هستی...", "قطعاً این سرم با داشتن پپتاید، NAD و EGF کمک بسیار خوبی برای توئه", "سرم EGF NAD مدیکیوب"),
 ("derma-factory-niacin-tranexamic", "لک‌ها و ناهمرنگی پوست اذیتت می‌کنه؟", "قدم به قدم به سمت پوستی یکدست‌تر", "سرم نیاسینامید ترانگزامیک ۱۳٪ درما فکتوری"),
 ("anua-azelaic-10-hyaluron", "لکه‌های جوش هنوز رو پوستت مونده؟", "آزلائیک اسید یکی از بهترین انتخاب‌ها برای کم‌رنگ‌تر شدن لکه‌های جوشه", "سرم آزلائیک اسید ۱۰ آنوا"),
 ("purito-hydro-wave-deep-sea", "پوستت کشیده و تشنه‌ست؟", "با پپتاید مس (GHK-Cu)، یکی از معروف‌ترین پپتایدهای آبرسان", "سرم هیدرو ویو دیپ سی پیوریتو"),
 ("isov-complex-ac-bubble-cleanser", "جوش، منافذ باز و پوست چرب خسته‌ت کرده؟", "قدم اول، یه فوم شستشوی واقعی با سالیسیلیک اسیده که کمکت کنه از شر این مشکلات رها شی", "فوم شستشوی کمپلکس AC ایزوو"),
]

def font(sz, w=800): return ImageFont.truetype(f"{FD}/Vaz-{w}.ttf", sz)
def tw(d, s, f): b = d.textbbox((0, 0), s, font=f, direction="rtl", language="fa"); return b[2]-b[0], b
def wrap(d, s, f, maxw):
    words, lines, cur = s.split(" "), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if tw(d, t, f)[0] <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines

def panel(text, sz, fg, bg, accent=None, sub=None):
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    f = font(sz); lines = wrap(tmp, text, f, 900); lh = int(sz*1.5)
    sf = font(int(sz*0.78), 800)
    hh = lh*len(lines) + (int(sz*1.15) if sub else 0) + 50
    img = Image.new("RGBA", (W, hh+40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    widths = [tw(d, l, f)[0] for l in lines] + ([tw(d, sub, sf)[0]] if sub else [])
    pw = min(W-80, max(widths)+110); x0 = (W-pw)//2
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x0, 28, x0+pw, 28+hh), 44, fill=(0, 0, 0, 70))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d.rounded_rectangle((x0, 20, x0+pw, 20+hh), 44, fill=bg)
    if accent: d.rounded_rectangle((W//2-60, 34, W//2+60, 42), 4, fill=accent)
    y = 20 + 30
    for l in lines:
        w_, b = tw(d, l, f); d.text(((W-w_)//2 - b[0], y - b[1] + 4), l, font=f, fill=fg, direction="rtl", language="fa"); y += lh
    if sub:
        w_, b = tw(d, sub, sf); d.text(((W-w_)//2 - b[0], y - b[1] + 6), sub, font=sf, fill=accent or fg, direction="rtl", language="fa")
    return img

def ease(x): x = max(0, min(1, x)); return x*x*(3-2*x)

def audio(path, seed):
    sr = 44100; n = sr*DUR; rng = np.random.default_rng(seed); t = np.arange(n)/sr
    noise = rng.standard_normal(n)
    k = 400; amb = np.convolve(noise, np.ones(k)/k, mode="same")
    amb = amb/np.abs(amb).max()*0.10*(0.7+0.3*np.sin(2*np.pi*t/6))
    out = amb.copy()
    for st in rng.uniform(0.3, DUR-0.5, 42):  # soft bubble pops / drips
        i = int(st*sr); L = int(0.09*sr); tt = np.arange(L)/sr
        f0 = rng.uniform(500, 1100); s = np.sin(2*np.pi*(f0*tt + f0*6*tt*tt))*np.exp(-tt*45)*rng.uniform(0.05, 0.14)
        out[i:i+L] += s[:max(0, min(L, n-i))]
    def chime(at, base, g):
        i = int(at*sr); L = int(2.5*sr); tt = np.arange(L)/sr
        s = sum(np.sin(2*np.pi*base*m*tt)*a for m, a in [(1, 1), (2.01, .45), (3.02, .22), (4.1, .1)])*np.exp(-tt*2.2)*g
        out[i:i+L] += s[:max(0, min(L, n-i))]
    chime(0.15, 880, 0.10); chime(10.95, 660, 0.13); chime(11.1, 990, 0.08)
    fade = np.ones(n); fl = int(0.8*sr); fade[-fl:] = np.linspace(1, 0, fl); fade[:int(.05*sr)] = np.linspace(0, 1, int(.05*sr))
    out = out*fade; out = np.clip(out/np.abs(out).max()*0.8, -1, 1)
    st = np.stack([out, np.roll(out, 220)], 1); pcm = (st*32767).astype(np.int16)
    with wave.open(path, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())

def render(i):
    slug, hook, benefit, name = P[i]
    base = Image.open(f"{SRC}/{slug}-story-1080x1920.png").convert("RGB")
    big = base.resize((int(W*1.25), int(H*1.25)), Image.LANCZOS)
    A = panel(hook, 52 if len(hook) < 45 else 48, (25, 25, 25, 255), (255, 255, 255, 228), accent=(0, 168, 160, 255))
    bs = 52
    B = panel(benefit, bs, (25, 25, 25, 255), (255, 255, 255, 228), accent=(0, 168, 160, 255))
    while B.height > 270 and bs > 36:
        bs -= 3; B = panel(benefit, bs, (25, 25, 25, 255), (255, 255, 255, 228), accent=(0, 168, 160, 255))
    C = panel(name, 46, (255, 255, 255, 255), (12, 12, 12, 222), accent=(255, 212, 0, 255), sub=CTA)
    wm = Image.new("RGBA", (W, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(wm); wf = ImageFont.truetype(f"{FD}/Vaz-500.ttf", 34)
    d.text((W//2, 40), "@shadibeautyy", font=wf, fill=(255, 255, 255, 200), anchor="mm", stroke_width=2, stroke_fill=(0, 0, 0, 90))
    rng = random.Random(i); parts = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(2, 6), rng.uniform(25, 70), rng.uniform(0, 6.28)) for _ in range(45)]
    wav = f"{TMP}/{slug}.wav"; audio(wav, i)
    mp4 = f"{OUT}/{slug}-reel-fa.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", mp4], stdin=subprocess.PIPE)
    IW, IH = int(W*0.76), int(H*0.76); IX, IY = (W-IW)//2, 372
    bg = base.resize((W//8, H//8)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
    bg = Image.blend(bg, Image.new("RGB", (W, H), (255, 255, 255)), 0.25).convert("RGBA")
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(shadow).rounded_rectangle((IX, IY+14, IX+IW, IY+IH+14), 40, fill=(0, 0, 0, 90))
    bg.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(22)))
    mask = Image.new("L", (IW, IH), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, IW-1, IH-1), 40, fill=255)
    big = base.resize((int(IW*1.25), int(IH*1.25)), Image.LANCZOS)
    def top(img): return 100 + max(0, (262 - img.height)//2)
    beats = [(A, 0.2, 5.0, top(A)), (B, 5.3, 10.6, top(B)), (C, 11.0, DUR, top(C))]
    for fr in range(FPS*DUR):
        t = fr/FPS
        z = 1.0 + 0.12*ease(t/DUR)
        cx, cy = big.width/2, big.height/2 - 20*math.sin(t/DUR*math.pi)
        bw, bh = big.width/z/1.25, big.height/z/1.25
        inner = big.crop((int(cx-bw/2), int(cy-bh/2), int(cx+bw/2), int(cy+bh/2))).resize((IW, IH), Image.BILINEAR).convert("RGBA")
        if 10.9 < t < 11.6:
            a = int(70*math.sin((t-10.9)/0.7*math.pi)); inner.alpha_composite(Image.new("RGBA", (IW, IH), (255, 255, 255, a)))
        ov = Image.new("RGBA", (IW, IH), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        for (px, py, r, sp, ph) in parts:
            y = (py*IH/H - sp*t) % IH; x = px*IW/W + 12*math.sin(t*0.8+ph); al = int(110+90*math.sin(t*2+ph))
            od.ellipse((x-r, y-r, x+r, y+r), fill=(255, 255, 255, max(0, al)))
        inner.alpha_composite(ov); inner.alpha_composite(wm.crop(((W-IW)//2, 0, (W-IW)//2+IW, 80)), (0, IH-95))
        frame = bg.copy(); frame.paste(inner, (IX, IY), mask)
        for (img, s, e, y) in beats:
            if s <= t <= e:
                a = ease((t-s)/0.45) * (1 if e >= DUR else ease((e-t)/0.35))
                dy = int(30*(1-ease((t-s)/0.45)))
                if a > 0:
                    im = img if a >= 0.999 else img.copy()
                    if a < 0.999: im.putalpha(im.getchannel("A").point(lambda v: int(v*a)))
                    frame.alpha_composite(im, (0, y+dy))
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    return mp4

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
    idx = [int(a) for a in sys.argv[1:]] or list(range(len(P)))
    with Pool(min(len(idx), os.cpu_count() or 4)) as p:
        for r in p.imap_unordered(render, idx): print("done", r, flush=True)
