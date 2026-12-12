import math, random, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FD = "/tmp/claude-0/s/617713573344/scratchpad/fonts/package/fonts/ttf/"
TURQ = (0, 214, 201); YEL = (255, 214, 0); WHITE = (255, 255, 255); BLK = (6, 8, 10); RED = (255, 84, 84)

@functools.lru_cache(None)
def font(size, w="Bold"):
    return ImageFont.truetype(FD + f"Vazirmatn-{w}.ttf", size)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def ei(x): x = clamp(x); return x ** 3
def back(x, s=1.7):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1
def env(t, t0, t1, fi=0.3, fo=0.25):
    if t < t0 or t > t1: return 0.0
    return min(eo((t - t0) / fi), 1 - ei((t - (t1 - fo)) / fo) if t > t1 - fo else 1.0)

@functools.lru_cache(4096)
def text_img(s, size, w="Bold", fill=WHITE, glow=None, pad=None):
    f = font(size, w)
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    bb = d.textbbox((0, 0), s, font=f, language="fa")
    p = pad if pad is not None else (int(size * 0.5) if glow else 6)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    im = Image.new("RGBA", (tw + 2 * p, th + 2 * p), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((p - bb[0], p - bb[1]), s, font=f, fill=fill + (255,), language="fa")
    if glow:
        g = Image.new("RGBA", im.size, glow + (0,))
        a = im.split()[3].filter(ImageFilter.GaussianBlur(size * 0.18))
        a = a.point(lambda v: min(255, int(v * 1.6)))
        g.putalpha(a)
        g.alpha_composite(im)
        im = g
    return im

def rrect(w, h, r, fill, outline=None, ow=3):
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * S - 1, h * S - 1), r * S, fill=fill,
                                         outline=outline, width=ow * S if outline else 0)
    return im.resize((w, h), Image.LANCZOS)

def with_alpha(im, a):
    if a >= 0.999: return im
    im = im.copy(); al = im.split()[3].point(lambda v: int(v * a)); im.putalpha(al); return im

def paste(canvas, im, cx, cy, a=1.0, sc=1.0, blur=0, anchor="c"):
    if a <= 0.01: return
    if abs(sc - 1) > 0.01:
        im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
    if blur > 0.5: im = im.filter(ImageFilter.GaussianBlur(blur))
    im = with_alpha(im, a)
    if anchor == "c": x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    elif anchor == "l": x, y = int(cx), int(cy - im.height / 2)
    else: x, y = int(cx - im.width), int(cy - im.height / 2)
    # clip
    sx, sy = max(0, -x), max(0, -y)
    ex, ey = min(im.width, W - x), min(im.height, H - y)
    if ex <= sx or ey <= sy: return
    canvas.alpha_composite(im.crop((sx, sy, ex, ey)), (x + sx, y + sy))

def glass_bg(canvas, x, y, w, h, r=28, tint=(0, 40, 44), dark=0.55, border=TURQ):
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(W, x + w), min(H, y + h)
    reg = canvas.crop((x, y, x + w, y + h)).convert("RGB")
    small = reg.resize((max(1, w // 6), max(1, h // 6)), Image.BILINEAR).filter(ImageFilter.GaussianBlur(3))
    reg = small.resize((w, h), Image.BILINEAR)
    arr = np.asarray(reg).astype(np.float32)
    arr = arr * (1 - dark) + np.array(tint, np.float32) * dark
    # sheen
    yy, xx = np.mgrid[0:h, 0:w]
    sheen = np.clip(1 - np.abs((xx - yy * 0.6) - w * 0.25) / (w * 0.12), 0, 1) * 18
    arr = np.clip(arr + sheen[..., None], 0, 255).astype(np.uint8)
    im = Image.fromarray(arr).convert("RGBA")
    m = rrect(w, h, r, (255, 255, 255, 255)).split()[3]
    im.putalpha(m)
    bd = rrect(w, h, r, (0, 0, 0, 0), outline=border + (230,), ow=3)
    im.alpha_composite(bd)
    return im

def flip(im, ang, d=1700):
    """rotateY perspective; ang radians"""
    if abs(ang) < 0.01: return im
    w, h = im.size
    c = math.cos(ang); s = math.sin(ang)
    pts = []
    for (px, py) in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]:
        X = px * c; Z = px * s
        f = d / (d + Z)
        pts.append((X * f + w / 2, py * f + h / 2))
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    M = cv2.getPerspectiveTransform(src, np.float32(pts))
    arr = cv2.warpPerspective(np.asarray(im), M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    return Image.fromarray(arr)

# ---------- icons (drawn) ----------
@functools.lru_cache(None)
def icon(kind, size=56, col=TURQ):
    S = 4; n = size * S
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = col + (255,); lw = int(n * 0.09)
    if kind == "check":
        d.ellipse((0, 0, n - 1, n - 1), fill=c)
        d.line([(n * .27, n * .52), (n * .44, n * .69), (n * .74, n * .33)], fill=(10, 10, 10, 255), width=lw, joint="curve")
    elif kind == "x":
        d.ellipse((0, 0, n - 1, n - 1), outline=c, width=lw)
        d.line([(n * .32, n * .32), (n * .68, n * .68)], fill=c, width=lw)
        d.line([(n * .68, n * .32), (n * .32, n * .68)], fill=c, width=lw)
    elif kind == "moon":
        d.ellipse((n * .1, n * .1, n * .9, n * .9), fill=c)
        d.ellipse((n * .32, n * .02, n * 1.05, n * .75), fill=(0, 0, 0, 0))
    elif kind == "sun":
        d.ellipse((n * .3, n * .3, n * .7, n * .7), fill=c)
        for k in range(8):
            a = k * math.pi / 4
            d.line([(n / 2 + math.cos(a) * n * .32, n / 2 + math.sin(a) * n * .32),
                    (n / 2 + math.cos(a) * n * .47, n / 2 + math.sin(a) * n * .47)], fill=c, width=lw)
    elif kind == "drop":
        d.polygon([(n * .5, n * .05), (n * .2, n * .55), (n * .8, n * .55)], fill=c)
        d.ellipse((n * .2, n * .35, n * .8, n * .95), fill=c)
    elif kind == "comment":
        d.rounded_rectangle((n * .05, n * .1, n * .95, n * .72), n * .18, outline=c, width=lw)
        d.polygon([(n * .25, n * .7), (n * .45, n * .7), (n * .22, n * .95)], fill=c)
    elif kind == "heart":
        d.ellipse((n * .06, n * .12, n * .52, n * .58), fill=c); d.ellipse((n * .48, n * .12, n * .94, n * .58), fill=c)
        d.polygon([(n * .08, n * .42), (n * .92, n * .42), (n * .5, n * .92)], fill=c)
    elif kind == "save":
        d.polygon([(n * .22, n * .08), (n * .78, n * .08), (n * .78, n * .92), (n * .5, n * .7), (n * .22, n * .92)], outline=c, width=lw)
    elif kind == "share":
        d.polygon([(n * .06, n * .45), (n * .94, n * .08), (n * .6, n * .94), (n * .48, n * .56)], outline=c, width=lw)
    elif kind == "arrowdown":
        d.line([(n * .5, n * .05), (n * .5, n * .85)], fill=c, width=lw)
        d.polygon([(n * .2, n * .6), (n * .8, n * .6), (n * .5, n * .98)], fill=c)
    elif kind == "arrowup":
        d.line([(n * .5, n * .95), (n * .5, n * .15)], fill=c, width=lw)
        d.polygon([(n * .2, n * .4), (n * .8, n * .4), (n * .5, n * .02)], fill=c)
    elif kind == "clock":
        d.ellipse((n * .05, n * .05, n * .95, n * .95), outline=c, width=lw)
        d.line([(n * .5, n * .5), (n * .5, n * .22)], fill=c, width=lw); d.line([(n * .5, n * .5), (n * .72, n * .6)], fill=c, width=lw)
    elif kind == "warn":
        d.polygon([(n * .5, n * .05), (n * .97, n * .92), (n * .03, n * .92)], outline=c, width=lw)
        d.line([(n * .5, n * .35), (n * .5, n * .65)], fill=c, width=lw); d.ellipse((n * .45, n * .73, n * .55, n * .83), fill=c)
    elif kind == "loop":
        d.arc((n * .1, n * .1, n * .9, n * .9), 30, 330, fill=c, width=lw)
        d.polygon([(n * .78, n * .02), (n * .98, n * .3), (n * .66, n * .32)], fill=c)
    else:
        d.ellipse((n * .25, n * .25, n * .75, n * .75), fill=c)
    return im.resize((size, size), Image.LANCZOS)

@functools.lru_cache(2048)
def pill_img(text, size=40, hl=False, icon_kind=None, w="Bold", tint=None):
    tc = BLK if hl else WHITE
    t = text_img(text, size, w, tc, pad=0)
    ic = icon(icon_kind, int(size * 1.15), BLK if hl else (tint or TURQ)) if icon_kind else None
    padx, pady = int(size * .7), int(size * .45)
    iw = (ic.width + int(size * .35)) if ic else 0
    wdt = t.width + iw + 2 * padx; hgt = max(t.height, ic.height if ic else 0) + 2 * pady
    if hl:
        im = rrect(wdt, hgt, hgt // 2, YEL + (255,))
    else:
        im = rrect(wdt, hgt, hgt // 2, (8, 22, 26, 200), outline=(tint or TURQ) + (255,), ow=3)
    # RTL: icon on right
    x = padx
    im.alpha_composite(t, (x, (hgt - t.height) // 2))
    if ic: im.alpha_composite(ic, (x + t.width + int(size * .35), (hgt - ic.height) // 2))
    return im

def glow_line(canvas, pts, prog, col=TURQ, width=8):
    if prog <= 0 or len(pts) < 2: return
    L = [0]
    for i in range(1, len(pts)): L.append(L[-1] + math.dist(pts[i - 1], pts[i]))
    tot = L[-1] * clamp(prog)
    out = [pts[0]]
    for i in range(1, len(pts)):
        if L[i] <= tot: out.append(pts[i])
        else:
            r = (tot - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
            out.append((pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * r, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * r)); break
    xs = [p[0] for p in out]; ys = [p[1] for p in out]
    x0, y0 = int(min(xs)) - 40, int(min(ys)) - 40; x1, y1 = int(max(xs)) + 40, int(max(ys)) + 40
    lay = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sp = [(p[0] - x0, p[1] - y0) for p in out]
    d.line(sp, fill=col + (255,), width=width * 3, joint="curve")
    lay = lay.filter(ImageFilter.GaussianBlur(10))
    d = ImageDraw.Draw(lay); d.line(sp, fill=(255, 255, 255, 255), width=max(2, width // 2), joint="curve")
    d.line(sp, fill=col + (255,), width=max(2, width // 3), joint="curve")
    canvas.alpha_composite(lay, (x0, y0)) if x0 >= 0 and y0 >= 0 and x1 <= W and y1 <= H else paste(canvas, lay, x0, y0 + lay.height / 2, anchor="l")

def ring(canvas, cx, cy, rx, ry, prog, col=YEL, width=7, a=1.0):
    if prog <= 0: return
    pad = 40
    lay = Image.new("RGBA", (int(2 * rx + 2 * pad), int(2 * ry + 2 * pad)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    box = (pad, pad, pad + 2 * rx, pad + 2 * ry)
    d.arc(box, -90, -90 + 360 * clamp(prog), fill=col + (255,), width=width * 3)
    lay = lay.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(lay)
    d.arc(box, -90, -90 + 360 * clamp(prog), fill=col + (255,), width=width)
    paste(canvas, lay, cx, cy, a)
