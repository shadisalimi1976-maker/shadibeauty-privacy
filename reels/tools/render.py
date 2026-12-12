import sys, json, math, random, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, "/tmp/claude-0/s/617713573344/scratchpad")
from gfx import *

SC = "/tmp/claude-0/s/617713573344/scratchpad"
BASE = SC + "/edit/neck-lines-reel.mp4"
VO_END = 131.32
OUTRO = 7.0
TOTAL = VO_END + OUTRO
NF = int(round(TOTAL * FPS))
SFX = []  # (time, kind)

# ---------------- elements ----------------
class El:
    def __init__(s, t0, t1): s.t0, s.t1 = t0, t1
    def on(s, t): return s.t0 - 0.05 <= t <= s.t1 + 0.05

class Pill(El):
    def __init__(s, text, cx, cy, t0, t1, icon_kind=None, size=40, hl=None, anchor="c", tint=None, sfx="pop"):
        super().__init__(t0, t1); s.__dict__.update(text=text, cx=cx, cy=cy, ik=icon_kind, size=size, hl=hl, anchor=anchor, tint=tint)
        if sfx: SFX.append((t0, sfx))
    def draw(s, c, t):
        a = env(t, s.t0, s.t1, 0.3, 0.25)
        if a <= 0: return
        hl = s.hl is not None and s.hl[0] <= t < s.hl[1]
        im = pill_img(s.text, s.size, hl, s.ik, tint=s.tint)
        sc = 0.6 + 0.4 * back((t - s.t0) / 0.35)
        if hl: sc *= 1 + 0.12 * max(0, 1 - (t - s.hl[0]) / 0.25)
        dy = 30 * (1 - eo((t - s.t0) / 0.35))
        paste(c, im, s.cx, s.cy + dy, a, sc, anchor=s.anchor)

class PillRow(El):
    def __init__(s, items, cy, t1, size=38, gap=16, icons=None, cx=540):
        super().__init__(items[0][1], t1); s.items, s.cy, s.size, s.gap, s.icons, s.cx = items, cy, size, gap, icons or {}, cx
        for _, tt in items: SFX.append((tt, "pop"))
    def draw(s, c, t):
        a0 = env(t, s.t0, s.t1, 0.25, 0.3)
        if a0 <= 0: return
        cur = max([i for i, (_, tt) in enumerate(s.items) if tt <= t] or [-1])
        ims = [pill_img(txt, s.size, i == cur, s.icons.get(txt)) for i, (txt, _) in enumerate(s.items)]
        tw = sum(i.width for i in ims) + s.gap * (len(ims) - 1)
        x = s.cx + tw / 2  # RTL: first item on the right
        for i, ((txt, tt), im) in enumerate(zip(s.items, ims)):
            x -= im.width
            if t >= tt:
                k = (t - tt) / 0.35
                sc = (0.5 + 0.5 * back(k)) * (1.08 if i == cur else 1.0)
                paste(c, im, x + im.width / 2, s.cy + 25 * (1 - eo(k)), a0 * eo(k * 1.5), sc)
            x -= s.gap

class PillGrid(El):
    def __init__(s, rows, y0, t1, size=38, dy=96, icons=None):
        flat = [it for r in rows for it in r]
        super().__init__(flat[0][1], t1); s.rows, s.y0, s.size, s.dy, s.icons = rows, y0, size, dy, icons or {}
        s.flat = flat
        for _, tt in flat: SFX.append((tt, "pop"))
    def draw(s, c, t):
        a0 = env(t, s.t0, s.t1, 0.25, 0.3)
        if a0 <= 0: return
        cur = max([i for i, (_, tt) in enumerate(s.flat) if tt <= t] or [-1])
        k = 0
        for ri, row in enumerate(s.rows):
            ims = []
            for txt, tt in row:
                ims.append((pill_img(txt, s.size, k == cur, s.icons.get(txt)), tt, k == cur)); k += 1
            tw = sum(i[0].width for i in ims) + 16 * (len(ims) - 1)
            x = 540 + tw / 2
            for im, tt, iscur in ims:
                x -= im.width
                if t >= tt:
                    q = (t - tt) / 0.35
                    paste(c, im, x + im.width / 2, s.y0 + ri * s.dy + 25 * (1 - eo(q)), a0 * eo(q * 1.5), (0.5 + 0.5 * back(q)) * (1.08 if iscur else 1))
                x -= 16

class Title(El):
    def __init__(s, text, cx, cy, t0, t1, size=80, col=YEL, w="Black", glow=None, sfx="whoosh", box=True):
        super().__init__(t0, t1); s.__dict__.update(text=text, cx=cx, cy=cy, size=size, col=col, w=w, glow=glow or col, box=box)
        if sfx: SFX.append((t0, sfx))
    def draw(s, c, t):
        if not s.on(t): return
        im = text_img(s.text, s.size, s.w, s.col, glow=s.glow)
        ki = (t - s.t0) / 0.4; ko = (t - (s.t1 - 0.3)) / 0.3
        if ki < 1:
            a = eo(ki); sc = 1.35 - 0.35 * eo(ki); bl = 14 * (1 - eo(ki))
        elif ko > 0:
            a = 1 - ei(ko); sc = 1 + 0.4 * ei(ko); bl = 12 * ei(ko)
        else:
            a = 1; sc = 1 + 0.015 * math.sin((t - s.t0) * 3); bl = 0
        if s.box:
            bx = rrect(im.width - int(s.size * 0.4), int(s.size * 1.55), int(s.size * 0.4), (6, 12, 14, 200), outline=s.col + (200,), ow=3)
            paste(c, bx, s.cx, s.cy, a * 0.95, sc)
        paste(c, im, s.cx, s.cy, a, sc, bl)

class Stamp(El):
    def __init__(s, text, cx, cy, t0, t1, size=56, rot=-4):
        super().__init__(t0, t1); s.__dict__.update(text=text, cx=cx, cy=cy, size=size, rot=rot)
        SFX.append((t0, "slam"))
    @functools.lru_cache(8)
    def img(s):
        tx = text_img(s.text, s.size, "Black", BLK, pad=0)
        im = rrect(tx.width + 60, tx.height + 40, 18, YEL + (255,))
        im.alpha_composite(tx, (30, 20))
        return im.rotate(s.rot, Image.BICUBIC, expand=True)
    def draw(s, c, t):
        a = env(t, s.t0, s.t1, 0.12, 0.25)
        if a <= 0: return
        k = (t - s.t0) / 0.22
        sc = 2.2 - 1.2 * eo(k)
        sh = (random.Random(int(t * 30)).uniform(-6, 6) if 0.2 < t - s.t0 < 0.4 else 0)
        paste(c, s.img(), s.cx + sh, s.cy + sh, a, sc)

class Panel(El):
    """glass panel with flip, rows = list of (time, label, value, kind) kind: row|check"""
    def __init__(s, cx, cy, w, h, t0, t1, rows, size=54, dir=1):
        super().__init__(t0, t1); s.__dict__.update(cx=cx, cy=cy, w=w, h=h, rows=rows, size=size, dir=dir)
        SFX.append((t0, "whoosh")); SFX.append((t1 - 0.35, "whoosh_s"))
        for r in rows:
            SFX.append((r[0], "pop"))
            if r[3] == "check": SFX.append((r[4], "ding"))
    def draw(s, c, t):
        if not s.on(t): return
        ki = (t - s.t0) / 0.55; ko = (t - (s.t1 - 0.4)) / 0.4
        if ki < 1: ang = s.dir * math.radians(78) * (1 - back(ki, 1.2)); a = eo(ki * 1.5)
        elif ko > 0: ang = -s.dir * math.radians(80) * ei(ko); a = 1 - ei(ko)
        else: ang = math.radians(4) * math.sin((t - s.t0) * 1.3); a = 1
        x, y = int(s.cx - s.w / 2), int(s.cy - s.h / 2)
        im = glass_bg(c, x, y, s.w, s.h)
        n = len(s.rows); rh = s.h / n
        for i, r in enumerate(s.rows):
            tt, lab, val = r[0], r[1], r[2]
            if t < tt: continue
            q = eo((t - tt) / 0.4)
            yc = rh * (i + 0.5)
            xr = s.w - 34
            if r[3] == "check":
                done = t >= r[4]
                ic = icon("check" if done else "x", int(s.size * 1.1), TURQ if done else (200, 200, 200))
                kk = 1 + 0.3 * max(0, 1 - (t - r[4]) / 0.25) if done else 1
                icr = ic.resize((int(ic.width * kk), int(ic.height * kk)))
                im.alpha_composite(with_alpha(icr, q), (int(xr - icr.width), int(yc - icr.height / 2)))
                xr -= ic.width + 22
            lt = text_img(lab, int(s.size * 0.8), "Bold", WHITE, pad=0)
            im.alpha_composite(with_alpha(lt, q), (int(xr - lt.width + 40 * (1 - q)), int(yc - lt.height / 2)))
            xr -= lt.width + 22
            if val:
                vt = text_img(val, s.size, "Black", YEL, pad=0)
                vq = eo((t - tt - 0.15) / 0.4)
                im.alpha_composite(with_alpha(vt, vq), (int(xr - vt.width + 40 * (1 - vq)), int(yc - vt.height / 2)))
        im = flip(im, ang)
        # shadow
        paste(c, im, s.cx, s.cy, a)

class GlowLine(El):
    def __init__(s, pts, t0, t1, dur=0.6, col=TURQ):
        super().__init__(t0, t1); s.pts, s.dur, s.col = pts, dur, col
        SFX.append((t0, "zap"))
    def draw(s, c, t):
        if not (s.t0 <= t <= s.t1): return
        p = (t - s.t0) / s.dur
        a = env(t, s.t0, s.t1, 0.05, 0.25)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        glow_line(lay, s.pts, p, s.col, 9)
        pulse = 0.75 + 0.25 * math.sin(t * 9)
        c.alpha_composite(with_alpha(lay, a * pulse))

class Ring(El):
    def __init__(s, cx, cy, rx, ry, t0, t1, col=YEL):
        super().__init__(t0, t1); s.__dict__.update(cx=cx, cy=cy, rx=rx, ry=ry, col=col)
        SFX.append((t0, "swish"))
    def draw(s, c, t):
        if not (s.t0 <= t <= s.t1): return
        ring(c, s.cx, s.cy, s.rx, s.ry, (t - s.t0) / 0.5, s.col, 7, env(t, s.t0, s.t1, 0.05, 0.25))

class Callout(El):
    def __init__(s, text, ax, ay, lx, ly, t0, t1):
        super().__init__(t0, t1); s.__dict__.update(text=text, ax=ax, ay=ay, lx=lx, ly=ly)
        SFX.append((t0, "pop"))
    def draw(s, c, t):
        a = env(t, s.t0, s.t1, 0.2, 0.25)
        if a <= 0: return
        k = eo((t - s.t0) / 0.45)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        ex, ey = s.ax + (s.lx - s.ax) * k, s.ay + (s.ly - s.ay) * k
        d.line([(s.ax, s.ay), (ex, ey)], fill=TURQ + (255,), width=4)
        r = 12 + 5 * math.sin(t * 8)
        d.ellipse((s.ax - r, s.ay - r, s.ax + r, s.ay + r), outline=TURQ + (255,), width=4)
        d.ellipse((s.ax - 6, s.ay - 6, s.ax + 6, s.ay + 6), fill=YEL + (255,))
        c.alpha_composite(with_alpha(lay, a))
        if k > 0.8:
            paste(c, pill_img(s.text, 40, True), s.lx, s.ly, a * eo((k - 0.8) / 0.2), 0.7 + 0.3 * back((k - 0.8) / 0.2))

class Gauge(El):
    def __init__(s, cx, cy, t0, t1, mode="down", tdown=None, label="خم گردن"):
        super().__init__(t0, t1); s.__dict__.update(cx=cx, cy=cy, mode=mode, tdown=tdown or t0, label=label)
    def draw(s, c, t):
        a = env(t, s.t0, s.t1, 0.3, 0.25)
        if a <= 0: return
        R = 95
        if s.mode == "down": ang = 40 * eo((t - s.tdown) / 0.6)
        else: ang = 20 + 20 * math.sin((t - s.t0) * 4.2)
        x, y = int(s.cx - 130), int(s.cy - 130)
        im = glass_bg(c, x, y, 260, 300, r=30)
        d = ImageDraw.Draw(im)
        ox, oy = 130, 135
        d.arc((ox - R, oy - R, ox + R, oy + R), 180, 270, fill=(120, 140, 140, 255), width=6)
        d.arc((ox - R, oy - R, ox + R, oy + R), 270 - 0, 270 + ang, fill=YEL + (255,), width=8)
        rad = math.radians(-90 + ang)
        d.line([(ox, oy), (ox + math.cos(rad) * R, oy + math.sin(rad) * R)], fill=TURQ + (255,), width=7)
        d.ellipse((ox - 10, oy - 10, ox + 10, oy + 10), fill=TURQ + (255,))
        lt = text_img(f"{s.label}", 34, "Bold", WHITE, pad=0)
        im.alpha_composite(lt, (int(130 - lt.width / 2), 235))
        paste(c, im, s.cx, s.cy + 20, a, 0.8 + 0.2 * back((t - s.t0) / 0.4))

class Weekdays(El):
    DAYS = ["شنبه", "یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه"]
    def __init__(s, cx, cy, t0, t1, ts):
        super().__init__(t0, t1); s.__dict__.update(cx=cx, cy=cy, ts=ts)
        for tt in ts: SFX.append((tt, "tick"))
    def draw(s, c, t):
        a = env(t, s.t0, s.t1, 0.3, 0.25)
        if a <= 0: return
        i = max([k for k, tt in enumerate(s.ts) if tt <= t] or [0])
        x, y = int(s.cx - 180), int(s.cy - 110)
        im = glass_bg(c, x, y, 360, 220, r=30)
        ic = icon("clock", 54, TURQ)
        im.alpha_composite(ic, (360 - 30 - 54, 22))
        st = text_img("هر روز، ساعت‌ها", 30, "Medium", WHITE, pad=0)
        im.alpha_composite(st, (360 - 30 - 54 - 14 - st.width, 30))
        k = (t - s.ts[i]) / 0.18
        dt = text_img(s.DAYS[i], 70, "Black", YEL, pad=0)
        sy = max(0.05, eo(k))
        dts = dt.resize((dt.width, max(1, int(dt.height * sy))))
        im.alpha_composite(dts, (int(180 - dts.width / 2), int(145 - dts.height / 2)))
        paste(c, im, s.cx, s.cy, a, 0.8 + 0.2 * back((t - s.t0) / 0.4))

class Calendar(El):
    D = ["ش", "ی", "د", "س", "چ", "پ", "ج"]
    def __init__(s, cx, cy, t0, t1, lights):
        super().__init__(t0, t1); s.__dict__.update(cx=cx, cy=cy, lights=lights)
        SFX.append((t0, "whoosh"))
        for _, tt in lights: SFX.append((tt, "ding"))
    def draw(s, c, t):
        a = env(t, s.t0, s.t1, 0.3, 0.3)
        if a <= 0: return
        w, h = 940, 230
        im = glass_bg(c, int(s.cx - w / 2), int(s.cy - h / 2), w, h)
        tt = text_img("برنامه‌ی رتینال برای گردن", 32, "Bold", TURQ, pad=0)
        im.alpha_composite(tt, (w - 34 - tt.width, 16))
        cw = 112; gap = 14; x0 = w - 34
        for i, dn in enumerate(s.D):
            x = x0 - (i + 1) * cw - i * gap
            lit = [lt for idx, lt in s.lights if idx == i and lt <= t]
            k = eo((t - lit[0]) / 0.3) if lit else 0
            col = tuple(int(30 + (YEL[j] - 30) * k) for j in range(3))
            cell = rrect(cw, 140, 18, col + (235,), outline=(TURQ if not lit else YEL) + (255,), ow=3)
            dt = text_img(dn, 40, "Black", BLK if k > 0.5 else WHITE, pad=0)
            cell.alpha_composite(dt, (int(cw / 2 - dt.width / 2), 14))
            if lit:
                mi = icon("moon", 46, BLK)
                sc = 0.4 + 0.6 * back((t - lit[0]) / 0.35)
                mi = mi.resize((max(1, int(46 * sc)), max(1, int(46 * sc))))
                cell.alpha_composite(mi, (int(cw / 2 - mi.width / 2), int(100 - mi.height / 2)))
            im.alpha_composite(cell, (int(x), 70))
        paste(c, im, s.cx, s.cy, a, 0.85 + 0.15 * back((t - s.t0) / 0.4))

class Arrow(El):
    def __init__(s, x, y0, y1, t0, t1, col=YEL):
        super().__init__(t0, t1); s.__dict__.update(x=x, y0=y0, y1=y1, col=col)
        SFX.append((t0, "swish"))
    def draw(s, c, t):
        a = env(t, s.t0, s.t1, 0.1, 0.25)
        if a <= 0: return
        k = eo((t - s.t0) / 0.6)
        ye = s.y0 + (s.y1 - s.y0) * k
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        glow_line(lay, [(s.x, s.y0), (s.x, ye)], 1, s.col, 9)
        d = ImageDraw.Draw(lay)
        d.polygon([(s.x - 26, ye - 30), (s.x + 26, ye - 30), (s.x, ye + 14)], fill=s.col + (255,))
        c.alpha_composite(with_alpha(lay, a))

class Dashed(El):
    def __init__(s, x0, x1, y, t0, t1):
        super().__init__(t0, t1); s.__dict__.update(x0=x0, x1=x1, y=y)
        SFX.append((t0, "swish"))
    def draw(s, c, t):
        a = env(t, s.t0, s.t1, 0.1, 0.25)
        if a <= 0: return
        k = eo((t - s.t0) / 0.5)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        xe = s.x0 + (s.x1 - s.x0) * k
        x = s.x0
        while x < xe:
            d.line([(x, s.y), (min(x + 28, xe), s.y)], fill=YEL + (255,), width=7); x += 46
        c.alpha_composite(with_alpha(lay, a))

class CommentBox(El):
    def __init__(s, cx, cy, t0, t1, ttype, word="گردن"):
        super().__init__(t0, t1); s.__dict__.update(cx=cx, cy=cy, ttype=ttype, word=word)
        SFX.append((t0, "whoosh"))
        for k in range(4): SFX.append((ttype + k * 0.14, "key"))
        SFX.append((ttype + 0.9, "ding"))
    def draw(s, c, t):
        a = env(t, s.t0, s.t1, 0.3, 0.25)
        if a <= 0: return
        w, h = 900, 132
        im = glass_bg(c, int(s.cx - w / 2), int(s.cy - h / 2), w, h, r=66, border=YEL)
        ic = icon("comment", 62, YEL)
        im.alpha_composite(ic, (w - 40 - 62, 35))
        n = int(clamp((t - s.ttype) / 0.56) * len(s.word))
        if n == 0 and t < s.ttype:
            ph = text_img("کامنت بنویس…", 40, "Medium", (150, 160, 160), pad=0)
            im.alpha_composite(ph, (w - 130 - ph.width, int(h / 2 - ph.height / 2)))
            xc = w - 124
        else:
            tx = text_img("«" + s.word[:max(1, n)] + "»", 56, "Black", WHITE, pad=0)
            im.alpha_composite(tx, (w - 130 - tx.width, int(h / 2 - tx.height / 2)))
            xc = w - 136 - tx.width
        if int(t * 2.5) % 2 == 0:
            ImageDraw.Draw(im).line([(xc, 38), (xc, h - 38)], fill=YEL + (255,), width=4)
        # send button
        sb = rrect(150, 84, 42, (TURQ if t < s.ttype + 0.9 else YEL) + (255,))
        st = text_img("ارسال", 34, "Black", BLK, pad=0); sb.alpha_composite(st, (75 - st.width // 2, 42 - st.height // 2))
        k = 1 + 0.15 * max(0, 1 - abs(t - s.ttype - 0.9) / 0.2)
        sb = sb.resize((int(150 * k), int(84 * k)))
        im.alpha_composite(sb, (int(24 + 75 - sb.width / 2), int(h / 2 - sb.height / 2)))
        paste(c, im, s.cx, s.cy, a, 0.8 + 0.2 * back((t - s.t0) / 0.4))

class BigActions(El):
    def __init__(s, cy, t0, t1):
        super().__init__(t0, t1); s.cy = cy
        for k in range(3): SFX.append((t0 + k * 0.18, "pop"))
    def draw(s, c, t):
        a = env(t, s.t0, s.t1, 0.2, 0.25)
        if a <= 0: return
        items = [("heart", "لایک"), ("save", "ذخیره"), ("share", "ارسال برای دوستت")]
        xs = [800, 560, 250]
        for k, ((ik, lab), x) in enumerate(zip(items, xs)):
            tt = s.t0 + k * 0.18
            if t < tt: continue
            q = (t - tt) / 0.4
            im = pill_img(lab, 38, k == int((t - s.t0) / 0.7) % 3, ik)
            paste(c, im, x, s.cy + 20 * (1 - eo(q)), a * eo(q * 1.5), 0.5 + 0.5 * back(q))

# ---------------- persistent layers ----------------
def _top():
    a = text_img("مشاوره و فروش محصولات اصل در امارات", 34, "Bold", WHITE, pad=0)
    b = text_img("Consultation & sale of original products in the UAE", 20, "Medium", (225, 230, 255), pad=0)
    w = max(a.width, b.width) + 64; h = a.height + b.height + 28
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    S = 3; g = Image.new("RGBA", (w * S, h * S)); gd = ImageDraw.Draw(g)
    for x in range(w * S):
        f = x / (w * S); col = (int(58 + 40 * f), int(110 - 20 * f), int(240 - 10 * f), 235)
        gd.line([(x, 0), (x, h * S)], fill=col)
    m = Image.new("L", (w * S, h * S), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * S - 1, h * S - 1), 18 * S, fill=255)
    g.putalpha(m); im = g.resize((w, h), Image.LANCZOS)
    im.alpha_composite(a, ((w - a.width) // 2, 10)); im.alpha_composite(b, ((w - b.width) // 2, 16 + a.height))
    return im
TOP = _top()
def persistent(c, t):
    # progress bar
    d = ImageDraw.Draw(c)
    n = 24; gw = (W - 80 - (n - 1) * 6) / n
    p = clamp(t / VO_END)
    for i in range(n):
        x = 40 + i * (gw + 6)
        f = clamp(p * n - i)
        d.rounded_rectangle((x, 18, x + gw, 26), 4, fill=(255, 255, 255, 70))
        if f > 0: d.rounded_rectangle((x, 18, x + gw * f, 26), 4, fill=TURQ + (255,))
    # top banner
    paste(c, TOP, 540, 88, 1.0)
    sh = (t * 0.35) % 1.0
    # like/save/share mini bar
    k = 1 + 0.04 * math.sin(t * 3)
    paste(c, MINIBAR, 40, 1525, 0.92, k, anchor="l")
    paste(c, WM, 40, 1600, 0.85, anchor="l")

def _minibar():
    ics = [icon("heart", 40, YEL), icon("save", 40, WHITE), icon("share", 40, WHITE)]
    im = rrect(220, 64, 32, (8, 22, 26, 190), outline=TURQ + (200,), ow=2)
    for i, ic in enumerate(ics): im.alpha_composite(ic, (22 + i * 66, 12))
    return im
MINIBAR = _minibar()
def _wm():
    tx = text_img("@shadibeautyy", 36, "Bold", WHITE, pad=0)
    im = Image.new("RGBA", (tx.width + 30, tx.height + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); d.ellipse((0, im.height / 2 - 8, 16, im.height / 2 + 8), fill=TURQ + (255,))
    im.alpha_composite(tx, (28, 5)); return im
WM = _wm()

# ---------------- captions ----------------
WORDS = json.load(open(SC + "/words.json"))
NOCAP = {31, 32}
CHUNKS = []
segs = {}
for i, w in enumerate(WORDS): segs.setdefault(w["seg"], []).append(i)
for sg, idx in segs.items():
    if sg in NOCAP: continue
    k = 0
    while k < len(idx):
        r = len(idx) - k; n = 4 if r != 5 else 3
        CHUNKS.append(idx[k:k + n]); k += n
for j, ch in enumerate(CHUNKS):
    st = WORDS[ch[0]]["s"] - 0.05
    en = WORDS[ch[-1]]["e"] + 0.3
    if j + 1 < len(CHUNKS): en = min(en, WORDS[CHUNKS[j + 1][0]]["s"] - 0.05) if WORDS[CHUNKS[j + 1][0]]["s"] - en < 0.35 else en
    CHUNKS[j] = (ch, st, en)
KEY = {"خط", "گردن", "گردنش", "کلاژن", "پاره", "مقصر", "عمیق‌تر", "استند", "دکلته", "ترقوه", "ضدآفتاب", "رتینالی", "سنتلا،", "سرامید", "لیزر.", "پیشگیری", "«گردن»", "کامنت", "محو", "نازک‌تر", "فراموش", "یک", "دو"}

@functools.lru_cache(512)
def cap_img(ci, hi):
    ch = CHUNKS[ci][0]
    f = font(54, "Bold")
    ims = []
    for k, wi in enumerate(ch):
        txt = WORDS[wi]["w"]
        col = YEL if k == hi else (TURQ if txt in KEY else WHITE)
        ims.append(text_img(txt, 54 if k != hi else 58, "Black" if k == hi else "Bold", col, pad=0))
    gap = 16
    tw = sum(i.width for i in ims) + gap * (len(ims) - 1)
    hh = 108
    box = rrect(tw + 64, hh, 26, (6, 12, 14, 205), outline=TURQ + (160,), ow=2)
    x = tw + 32
    for im in ims:
        x -= im.width
        box.alpha_composite(im, (int(x), int(hh / 2 - im.height / 2)))
        x -= gap
    return box

def captions(c, t):
    for ci, (ch, st, en) in enumerate(CHUNKS):
        if st <= t < en:
            hi = 0
            for k, wi in enumerate(ch):
                if WORDS[wi]["s"] - 0.03 <= t: hi = k
            im = cap_img(ci, hi)
            q = (t - st) / 0.18
            paste(c, im, 540, 1425 + 12 * (1 - eo(q)), eo(q * 1.3), 0.92 + 0.08 * eo(q))
            return

# ---------------- timeline ----------------
NECK = [(170, 1005), (360, 1028), (540, 1038), (720, 1028), (910, 1000)]
E = [
    Title("این خط از کجا آمد؟", 540, 1235, 0.05, 2.9, 74),
    GlowLine(NECK, 1.1, 2.9),
    Gauge(870, 360, 3.0, 6.8, "down", 5.16),
    Pill("سر پایین", 870, 590, 5.16, 6.8, "arrowdown", 38),
    Weekdays(860, 290, 7.4, 11.05, [7.58 + 0.45 * k for k in range(7)]),
    PillRow([("موبایل", 11.48), ("لپ‌تاپ", 12.40), ("کتاب", 13.50), ("روزنامه", 14.70)], 1235, 15.4, 38),
    Pill("سر بالا", 540, 1250, 17.40, 19.1, "arrowup", 40),
    Ring(600, 1005, 240, 75, 19.24, 21.2),
    Stamp("محو نشد", 540, 1245, 20.38, 21.2, 60),
    Title("چرا؟", 540, 235, 21.3, 22.95, 150, box=False),
    Panel(540, 1195, 960, 240, 22.2, 27.0, [(22.96, "پوست گردن:", "نازک‌تر از صورت", "row"), (25.58, "چربی طبیعی:", "کمتر", "row")], 56),
    Gauge(870, 360, 27.15, 30.15, "osc"),
    Pill("بارها و بارها", 870, 590, 28.16, 30.15, "loop", 38),
    Callout("رشته‌های کلاژن", 520, 1320, 330, 330, 31.14, 35.25),
    Callout("فاصله", 800, 960, 790, 470, 32.64, 35.25),
    Callout("پاره شدن", 380, 1050, 360, 640, 34.40, 35.25),
    Pill("جای خالی", 540, 1240, 35.9, 38.7, None, 42),
    GlowLine(NECK, 36.3, 39.4, 0.7, YEL),
    Pill("پوست فرو می‌رود", 540, 1240, 38.76, 39.45, "arrowdown", 42),
    Panel(540, 1225, 960, 170, 39.6, 42.95, [(40.4, "خم‌کردن گردن", "تنها مقصر نیست", "row")], 58, -1),
    PillGrid([[("آفتاب", 43.02), ("خشکی", 44.26), ("افزایش سن", 45.06), ("تغییر وزن", 46.34)],
              [("آلودگی", 47.58), ("سیگار", 48.54), ("ژنتیک", 49.82)]], 190, 52.4, 38, 96, {"آفتاب": "sun", "خشکی": "drop"}),
    Pill("از همین امروز", 540, 1060, 53.82, 56.7, None, 38),
    Stamp("عادت را بشکن", 540, 1215, 52.6, 56.7, 80, 0),
    Panel(540, 1150, 980, 360, 56.85, 66.0, [(56.95, "لپ‌تاپ:", "با استند، جلوی چشم", "check", 58.28),
                                            (60.68, "موبایل:", "بالا، نه پایین", "check", 62.30),
                                            (63.50, "کتاب و روزنامه:", "روی پایه", "check", 65.24)], 50),
    Dashed(250, 830, 975, 67.8, 69.2),
    Pill("روی چانه تمام نکن", 540, 1240, 67.8, 69.2, "x", 38),
    Pill("شوینده", 30, 700, 69.26, 74.5, None, 36, anchor="l"),
    Pill("تونر", 30, 800, 70.54, 74.5, None, 36, anchor="l"),
    Pill("مرطوب‌کننده", 30, 900, 71.10, 74.5, None, 36, anchor="l"),
    Arrow(930, 640, 1180, 72.36, 74.5),
    Pill("تا گردن و دکلته", 1050, 1260, 72.36, 74.5, None, 38, hl=(72.36, 74.5), anchor="r"),
    Pill("ضدآفتاب", 860, 700, 75.48, 77.55, "sun", 40),
    Stamp("SPF 30+", 860, 520, 76.08, 77.55, 64, 3),
    Arrow(930, 600, 1180, 78.38, 79.8),
    Pill("تا استخوان ترقوه", 1050, 1260, 78.38, 79.8, None, 38, hl=(78.38, 79.8), anchor="r"),
    Ring(500, 1320, 290, 100, 79.86, 84.0),
    Stamp("بیشتر از همه فراموش می‌شود", 540, 1250, 84.12, 85.05, 44),
    Pill("اگر پوستت حساس نیست", 300, 420, 86.38, 87.7, "warn", 36),
    Pill("رتینال", 40, 640, 87.9, 94.3, None, 40, hl=(87.9, 89.0), anchor="l"),
    Calendar(540, 1215, 90.58, 98.6, [(0, 91.58), (3, 97.26)]),
    Pill("مقدار کم", 1040, 640, 92.64, 94.3, "drop", 38, anchor="r"),
    Pill("وقتی پوستت عادت کرد", 320, 420, 95.38, 98.6, None, 36),
    Pill("مرطوب‌کننده‌ی روز", 30, 300, 99.8, 103.8, None, 38, anchor="l"),
    Pill("سنتلا", 30, 420, 100.80, 103.8, "dot", 40, hl=(100.8, 101.4), anchor="l"),
    Pill("هیالورونیک اسید", 30, 530, 101.42, 103.8, "drop", 40, hl=(101.42, 103.08), anchor="l"),
    Pill("سرامید", 30, 640, 103.08, 103.8, "dot", 40, hl=(103.08, 103.8), anchor="l"),
    Pill("آب کافی", 40, 1060, 105.18, 109.55, "drop", 42, hl=(105.18, 107.4), anchor="l"),
    Pill("خشک", 40, 860, 107.52, 109.55, None, 42, hl=(107.52, 109.55), anchor="l"),
    Pill("خط سطحی", 40, 860, 109.9, 113.05, None, 42, anchor="l"),
    Pill("خط عمیق", 40, 1060, 110.44, 113.05, None, 42, hl=(110.44, 113.05), anchor="l"),
    PillRow([("میکرونیدلینگ", 114.94), ("RF", 116.16), ("لیزر", 117.06)], 300, 118.25, 42),
    Pill("سر پایین", 250, 1180, 118.9, 121.3, "x", 36),
    Pill("سر بالا", 860, 880, 119.6, 121.3, "check", 38, hl=(119.6, 121.3)),
    Title("گردنت هم بخشی از صورت توست", 540, 1250, 121.4, 123.8, 56, WHITE, "Black", TURQ),
    Title("مراقبت را نصفه رها نکن", 540, 1250, 123.86, 126.1, 72, YEL),
    BigActions(980, 126.3, 128.9),
    CommentBox(540, 1180, 126.3, 131.25, 129.14),
]

# ---------------- base effects ----------------
CUTS = [2.94, 6.84, 11.12, 12.57, 14.02, 15.48, 21.28, 27.10, 30.22, 35.32, 39.50, 43.02, 44.04, 45.05, 46.07, 47.08, 48.10,
        49.12, 52.48, 60.68, 63.50, 66.10, 74.62, 77.62, 85.08, 87.76, 94.40, 98.68, 103.90, 109.64, 113.14, 114.87, 116.60,
        118.32, 121.34, 126.16, 127.88, 129.60]
GLITCH = [21.28, 39.50, 52.48, 109.64, 126.16]
PUNCH = [(0.0, 2.94, 1.0, 1.08, 540, 1000), (19.2, 21.28, 1.0, 1.10, 600, 1000), (83.0, 85.08, 1.0, 1.08, 500, 1320),
         (121.34, 126.16, 1.0, 1.06, 540, 700), (35.32, 39.5, 1.0, 1.07, 540, 1020)]
for c_ in CUTS:
    if c_ not in GLITCH: SFX.append((c_ - 0.08, "whoosh_s"))
for g in GLITCH: SFX.append((g - 0.05, "glitch"))

def base_fx(fr, t):
    for (a, b, s0, s1, cx, cy) in PUNCH:
        if a <= t < b:
            s = s0 + (s1 - s0) * eo((t - a) / (b - a))
            M = np.float32([[s, 0, cx * (1 - s)], [0, s, cy * (1 - s)]])
            fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    near = min(CUTS, key=lambda c_: abs(c_ - t))
    dt = t - near
    if abs(dt) < 0.17 and near not in GLITCH:
        st = 1 - abs(dt) / 0.17
        acc = fr.astype(np.float32); n = 6
        for k in range(1, n):
            s = 1 + 0.16 * st * k / n
            M = np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H / 2 * (1 - s)]])
            acc += cv2.warpAffine(fr, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        fr = np.clip(acc / n + 45 * st, 0, 255).astype(np.uint8)
    for g in GLITCH:
        if -0.13 < t - g < 0.13:
            st = 1 - abs(t - g) / 0.13
            rnd = random.Random(int(t * 1000))
            sh = int(26 * st)
            out = fr.copy()
            out[:, :, 0] = np.roll(fr[:, :, 0], sh, axis=1)
            out[:, :, 2] = np.roll(fr[:, :, 2], -sh, axis=1)
            for _ in range(int(8 * st) + 2):
                y = rnd.randrange(0, H - 80); h = rnd.randrange(20, 90)
                out[y:y + h] = np.roll(out[y:y + h], rnd.randrange(-90, 90), axis=1)
            fr = out
    return fr

# ---------------- outro (Shadi Beauty skin course card, from her recording) ----------------
from PIL import ImageFont
PF = ImageFont.truetype(SC + "/fonts/pf/package/400Regular_Italic/PlayfairDisplay_400Regular_Italic.ttf", 58)
EPI, DER, DERL, HYP, HYPC = (255, 224, 232), (255, 161, 203), (238, 110, 165), (255, 212, 132), (232, 160, 60)
L0, L1 = 142, 945
Y_E, Y_D, Y_H, Y_B = 820, 896, 1107, 1290

def _wave(x, y, amp, ph, per=260):
    return y + amp * math.sin((x - L0) / per * 2 * math.pi + ph)

@functools.lru_cache(None)
def eng_img():
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    bb = d.textbbox((0, 0), "Get to know your own skin", font=PF)
    im = Image.new("RGBA", (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10 - bb[0], 10 - bb[1]), "Get to know your own skin", font=PF, fill=(255, 255, 255, 255))
    return im

@functools.lru_cache(None)
def course_pill():
    a = text_img("دوره‌ی آموزشی پوست شادی بیوتی · به‌زودی", 40, "Black", BLK, pad=0)
    b = text_img("Shadi Beauty skin course · coming soon", 24, "Medium", (40, 40, 40), pad=0)
    w = max(a.width, b.width) + 90; h = a.height + b.height + 40
    im = rrect(w, h, h // 2, (255, 205, 40, 255))
    im.alpha_composite(a, ((w - a.width) // 2, 14)); im.alpha_composite(b, ((w - b.width) // 2, 22 + a.height))
    return im

def skin_layers(u):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    xs = np.linspace(L0, L1, 60)
    ph = u * 1.2
    def band(t_in, ytop_fn, ybot_fn, col):
        k = eo((u - t_in) / 0.55)
        if k <= 0: return None
        dx = -(1 - k) * 900
        top = [(x + dx, ytop_fn(x)) for x in xs]; bot = [(x + dx, ybot_fn(x)) for x in xs[::-1]]
        d.polygon(top + bot, fill=col + (int(255 * k),))
        return dx
    dxe = band(1.0, lambda x: _wave(x, Y_E, 10, ph), lambda x: _wave(x, Y_D, 6, ph + 1), EPI)
    dxd = band(1.35, lambda x: _wave(x, Y_D, 6, ph + 1), lambda x: _wave(x, Y_H, 8, ph + 2), DER)
    if dxd is not None:
        for r in range(6):
            yy = Y_D + 30 + r * 32
            d.line([(x + dxd, _wave(x, yy, 9, ph * 1.3 + r, 200)) for x in xs], fill=DERL + (230,), width=4)
    dxh = band(1.7, lambda x: _wave(x, Y_H, 8, ph + 2), lambda x: _wave(x, Y_B, 9, ph + 3), HYP)
    if dxh is not None:
        n = 0
        for row, (yc, off) in enumerate([(Y_H + 50, 0), (Y_H + 125, 31)]):
            for i in range(13):
                cx = L0 + 30 + off + i * 62
                if cx + 27 > L1 + 4: continue
                q = (u - 2.0 - n * 0.03) / 0.3; n += 1
                if q <= 0: continue
                r = 27 * (0.3 + 0.7 * back(q))
                d.ellipse((cx - r, yc - r, cx + r, yc + r), outline=HYPC + (255,), width=5)
    c = lay
    for (t_l, txt, y) in [(2.5, "Epidermis · اپیدرم", (Y_E + Y_D) / 2), (2.65, "Dermis · درم", (Y_D + Y_H) / 2), (2.8, "Hypodermis · هیپودرم", (Y_H + Y_B) / 2)]:
        if u >= t_l:
            paste(c, text_img(txt, 34, "Bold", WHITE, glow=(150, 60, 100)), 540, y, eo((u - t_l) / 0.4))
    return c

def outro(c, t):
    u = t - VO_END
    # blue gradient background with soft vignette
    yy = np.linspace(0, 1, H)[:, None]
    top = np.array([52, 150, 255], np.float32); bot = np.array([28, 76, 184], np.float32)
    g = top * (1 - yy) + bot * yy
    arr = np.repeat(g[:, None, :], W, axis=1).reshape(H, W, 3)
    k = eo(u / 0.45)
    base = np.asarray(c.convert("RGB")).astype(np.float32)
    arr = base * (1 - k) + arr * k
    c.paste(Image.fromarray(arr.astype(np.uint8)).convert("RGBA"))
    # title
    ti = text_img("پوستت رو بشناس", 104, "Black", WHITE, glow=(30, 70, 200))
    q = (u - 0.25) / 0.5
    if q > 0: paste(c, ti, 540, 508 + 40 * (1 - eo(q)), eo(q), 0.85 + 0.15 * back(q))
    q = (u - 0.7) / 0.6
    if q > 0: paste(c, eng_img(), 540, 640, eo(q), 1.0, 8 * (1 - eo(q)))
    c.alpha_composite(skin_layers(u))
    q = (u - 3.2) / 0.45
    if q > 0:
        pl = course_pill()
        pulse = 1 + 0.025 * math.sin((u - 3.2) * 4)
        paste(c, pl, 540, 1442, eo(q * 1.5), (0.4 + 0.6 * back(q)) * pulse)
SFX += [(VO_END + 0.05, "whoosh"), (VO_END + 0.25, "swish"), (VO_END + 1.0, "whoosh_s"), (VO_END + 1.35, "whoosh_s"),
        (VO_END + 1.7, "whoosh_s"), (VO_END + 2.0, "pop"), (VO_END + 2.4, "pop"), (VO_END + 3.2, "slam"), (VO_END + 3.5, "ding")]

# ---------------- render ----------------
def render_frame(fr, t):
    if t < VO_END:
        fr = base_fx(fr, t)
    c = Image.fromarray(fr).convert("RGBA")
    if t < VO_END:
        for e in E:
            if e.on(t): e.draw(c, t)
        captions(c, t)
    else:
        outro(c, t)
    persistent(c, t)
    return np.asarray(c.convert("RGB"))

def run(f0, f1, out):
    ss = f0 / FPS
    nb = max(0, min(f1, int(round(VO_END * FPS))) - f0)
    dec = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{ss:.4f}", "-i", BASE, "-frames:v", str(nb),
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE) if nb > 0 else None
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out],
                           stdin=subprocess.PIPE)
    last = None
    outbg = None
    for f in range(f0, f1):
        t = f / FPS
        if t < VO_END and dec is not None:
            buf = dec.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                fr = last.copy()
            else:
                fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy(); last = fr
        else:
            if outbg is None:
                lastf = subprocess.run(["ffmpeg", "-loglevel", "error", "-sseof", "-0.1", "-i", BASE, "-frames:v", "1",
                                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
                b = np.frombuffer(lastf[:W * H * 3], np.uint8).reshape(H, W, 3)
                b = cv2.GaussianBlur(b, (0, 0), 28).astype(np.float32)
                tint = np.array([0, 30, 34], np.float32)
                outbg = np.clip(b * 0.35 + tint * 0.65, 0, 255).astype(np.uint8)
            u = t - VO_END
            s = 1 + 0.04 * u / OUTRO
            M = np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H / 2 * (1 - s)]])
            fr = cv2.warpAffine(outbg, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        enc.stdin.write(render_frame(fr, t).tobytes())
    enc.stdin.close(); enc.wait()
    if dec: dec.wait()

if __name__ == "__main__":
    if sys.argv[1] == "frames":
        for ts in sys.argv[2:]:
            t = float(ts)
            raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", ts, "-i", BASE, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            fr = np.frombuffer(raw[:W * H * 3], np.uint8).reshape(H, W, 3).copy() if t < VO_END else np.zeros((H, W, 3), np.uint8)
            Image.fromarray(render_frame(fr, t)).resize((360, 640)).save(f"{SC}/prev/f_{ts}.png")
    elif sys.argv[1] == "sfx":
        json.dump(sorted(SFX), open(SC + "/sfx.json", "w"))
    else:
        run(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
