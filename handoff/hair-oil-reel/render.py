import sys, math, json, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

WD = '/tmp/claude-0/s/385073712510/scratchpad/v1'
SRC = '/root/.claude/uploads/bdf7db2a-b733-57e3-80e8-fc1de9221b26/00e8fa90-copy_54916B54-642C-46F0-8212-63190B54F72D.mp4'
W, H, FPS = 1080, 1920, 30
VDUR = 34.834
TOTAL = 37.0
NFR = int(TOTAL * FPS)

TURQ = (25, 227, 208)
YEL = (255, 212, 0)
WHITE = (255, 255, 255)
RED = (255, 70, 80)
GOLD = (236, 176, 40)
DARK = np.array([12, 16, 24], np.float32)

FONTDIR = WD + '/node_modules/vazirmatn/fonts/ttf/'


@functools.lru_cache(None)
def font(weight, size):
    return ImageFont.truetype(FONTDIR + f'Vazirmatn-{weight}.ttf', size)


def clamp(x, a=0., b=1.):
    return max(a, min(b, x))


def prog(t, t0, d):
    return clamp((t - t0) / d)


def eob(p):  # ease out back
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def eoc(p):
    return 1 - (1 - p) ** 3


@functools.lru_cache(None)
def text_img(txt, size, weight='Black', fill=WHITE, rtl=True):
    f = font(weight, size)
    kw = dict(direction='rtl', language='fa') if rtl else {}
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    w = int(d.textlength(txt, font=f, **kw)) + 24
    h = int(size * 1.7)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((12, int(size * 1.22)), txt, font=f, fill=fill + (255,), anchor='ls', **kw)
    return im


@functools.lru_cache(None)
def glow_text(txt, size, weight='Black', fill=WHITE, glow=TURQ, rad=12, rtl=True):
    t = text_img(txt, size, weight, fill, rtl)
    pad = rad * 3
    base = Image.new('RGBA', (t.width + 2 * pad, t.height + 2 * pad), (0, 0, 0, 0))
    g = Image.new('RGBA', t.size, glow + (0,))
    g.putalpha(t.getchannel('A'))
    gl = Image.new('RGBA', base.size, (0, 0, 0, 0))
    gl.paste(g, (pad, pad))
    gl = gl.filter(ImageFilter.GaussianBlur(rad))
    a = np.array(gl); a[..., 3] = np.clip(a[..., 3].astype(np.float32) * 1.6, 0, 255).astype(np.uint8)
    base = Image.alpha_composite(base, Image.fromarray(a))
    base.alpha_composite(t, (pad, pad))
    return base


def put(dst, im, cx, cy, scale=1.0, alpha=1.0, blur=0, anchor='c'):
    """composite PIL RGBA im onto dst centered at (cx,cy) (anchor c) or right-aligned (anchor r) or left (l)"""
    if alpha <= 0.01 or scale <= 0.01:
        return
    if abs(scale - 1) > 0.005:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if blur > 0.5:
        p = int(blur * 2)
        big = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0))
        big.paste(im, (p, p))
        im = big.filter(ImageFilter.GaussianBlur(blur))
    if alpha < 0.999:
        a = np.array(im); a[..., 3] = (a[..., 3] * alpha).astype(np.uint8); im = Image.fromarray(a)
    if anchor == 'c':
        x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    elif anchor == 'r':
        x, y = int(cx - im.width), int(cy - im.height / 2)
    else:
        x, y = int(cx), int(cy - im.height / 2)
    # clip
    sx0, sy0 = max(0, -x), max(0, -y)
    sx1, sy1 = min(im.width, dst.width - x), min(im.height, dst.height - y)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    if sx0 or sy0 or sx1 < im.width or sy1 < im.height:
        im = im.crop((sx0, sy0, sx1, sy1))
    dst.alpha_composite(im, (x + sx0, y + sy0))


def pop(t, t0, d=0.35):
    p = prog(t, t0, d)
    return (eob(p) if p > 0 else 0), clamp(p * 2.5)


# ---------- images ----------
@functools.lru_cache(None)
def card(name, w, h, rad=26, border=TURQ):
    im = Image.open(f'{WD}/img/{name}.png').convert('RGB')
    r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r + 1), int(im.height * r + 1)), Image.LANCZOS)
    l, tp = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((l, tp, l + w, tp + h)).convert('RGBA')
    m = Image.new('L', (w * 3, h * 3), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 3 - 1, h * 3 - 1), rad * 3, fill=255)
    m = m.resize((w, h), Image.LANCZOS)
    im.putalpha(m)
    pad = 24
    out = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 8, pad + w, pad + h + 8), rad, fill=(0, 0, 0, 150))
    out = Image.alpha_composite(out, sh.filter(ImageFilter.GaussianBlur(10)))
    out.alpha_composite(im, (pad, pad))
    if border:
        bl = Image.new('RGBA', ((w + 2 * pad) * 2, (h + 2 * pad) * 2), (0, 0, 0, 0))
        ImageDraw.Draw(bl).rounded_rectangle((pad * 2, pad * 2, (pad + w) * 2, (pad + h) * 2), rad * 2, outline=border + (230,), width=5)
        out.alpha_composite(bl.resize(out.size, Image.LANCZOS))
    return out


# ---------- glass panel ----------
@functools.lru_cache(None)
def panel_static(w, h, rad=34):
    m = Image.new('L', (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), rad * 2, fill=255)
    mask = np.array(m.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255
    b = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle((2, 2, w * 2 - 3, h * 2 - 3), rad * 2, outline=TURQ + (255,), width=6)
    border = b.resize((w, h), Image.LANCZOS)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return mask, border, (xx + yy * 0.6)


def panel_base(blur_rgb, x, y, w, h, t):
    mask, border, diag = panel_static(w, h)
    crop = np.zeros((h, w, 3), np.float32)
    y0, y1, x0, x1 = max(0, y), min(H, y + h), max(0, x), min(W, x + w)
    crop[y0 - y:y1 - y, x0 - x:x1 - x] = blur_rgb[y0:y1, x0:x1]
    base = crop * 0.30 + DARK * 0.70
    pos = ((t * 420) % (w * 2.2)) - w * 0.4
    sheen = np.exp(-((diag - pos) / 70) ** 2)[..., None] * 38
    base = np.clip(base + sheen, 0, 255)
    rgba = np.dstack([base, mask * 232]).astype(np.uint8)
    im = Image.fromarray(rgba, 'RGBA')
    im.alpha_composite(border)
    return im


def warp_panel(im, ang, scale):
    a = math.radians(ang)
    w, h = im.size
    P = 90
    arr = np.zeros((h + 2 * P, w + 2 * P, 4), np.uint8)
    arr[P:P + h, P:P + w] = np.array(im)
    cx, cy = P + w / 2, P + h / 2
    d = 1700.
    src = np.float32([[P, P], [P + w, P], [P + w, P + h], [P, P + h]])
    dst = []
    for (px, py) in src:
        X = px - cx
        z = X * math.sin(a)
        k = d / (d + z) * scale
        dst.append([cx + X * math.cos(a) * k, cy + (py - cy) * k])
    M = cv2.getPerspectiveTransform(src, np.float32(dst))
    out = cv2.warpPerspective(arr, M, (w + 2 * P, h + 2 * P), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    return Image.fromarray(out, 'RGBA'), P


# ---------- drawing helpers on panel ----------
def np_layer(w, h):
    return np.zeros((h, w, 4), np.uint8)


def check_icon(size, color=TURQ, prog_=1.0):
    s = size * 3
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=color + (255,))
    pts = [(s * .26, s * .52), (s * .43, s * .69), (s * .75, s * .33)]
    if prog_ > 0:
        d.line(pts, fill=(10, 20, 25, 255), width=int(s * .1), joint='curve')
    return im.resize((size, size), Image.LANCZOS)


def cross_icon(size, color=RED):
    s = size * 3
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=color + (255,))
    w = int(s * .1)
    d.line([(s * .3, s * .3), (s * .7, s * .7)], fill=WHITE + (255,), width=w)
    d.line([(s * .7, s * .3), (s * .3, s * .7)], fill=WHITE + (255,), width=w)
    return im.resize((size, size), Image.LANCZOS)


def shield_icon(size):
    s = size * 3
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(s * .5, s * .04), (s * .92, s * .2), (s * .86, s * .62), (s * .5, s * .96), (s * .14, s * .62), (s * .08, s * .2)]
    d.polygon(pts, fill=GOLD + (255,))
    pts2 = [(s * .5, s * .14), (s * .82, s * .26), (s * .77, s * .6), (s * .5, s * .85), (s * .23, s * .6), (s * .18, s * .26)]
    d.polygon(pts2, fill=(255, 226, 120, 255))
    d.line([(s * .32, s * .5), (s * .45, s * .63), (s * .7, s * .36)], fill=(90, 60, 10, 255), width=int(s * .07))
    return im.resize((size, size), Image.LANCZOS)


def drop(layer, x, y, r, a=255):
    cv2.circle(layer, (int(x), int(y)), int(r), GOLD + (a,), -1, cv2.LINE_AA)
    cv2.ellipse(layer, (int(x), int(y - r * 0.6)), (int(r * .55), int(r * .9)), 0, 0, 360, GOLD + (a,), -1, cv2.LINE_AA)
    cv2.circle(layer, (int(x - r * .35), int(y - r * .3)), max(1, int(r * .28)), (255, 250, 220, a), -1, cv2.LINE_AA)


def shaft(layer, x0, x1, yc, th=60):
    cv2.rectangle(layer, (x0, yc - th // 2), (x1, yc + th // 2), (118, 76, 44, 255), -1, cv2.LINE_AA)
    cv2.line(layer, (x0, yc - th // 2 + 10), (x1, yc - th // 2 + 10), (160, 110, 70, 255), 4, cv2.LINE_AA)
    cv2.line(layer, (x0, yc + 6), (x1, yc + 6), (95, 60, 34, 255), 10, cv2.LINE_AA)


def scales(layer, x0, x1, yc, th, theta):
    L, T = 46, 9
    for x in range(x0 + 6, x1 - 30, 36):
        for side in (-1, 1):
            by = yc + side * th // 2
            dx, dy = math.cos(theta), side * math.sin(theta)
            nx, ny = 0, -side * T
            p0 = (x, by)
            p1 = (x + L * dx, by + L * dy)
            poly = np.array([p0, p1, (p1[0] + nx, p1[1] + ny), (p0[0] + nx, p0[1] + ny)], np.int32)
            cv2.fillConvexPoly(layer, poly, (178, 122, 74, 255), cv2.LINE_AA)
            cv2.polylines(layer, [poly], True, (80, 50, 28, 255), 2, cv2.LINE_AA)


def to_pil(layer):
    return Image.fromarray(layer, 'RGBA')


# ---------- caption data ----------
words = json.load(open(WD + '/words.json'))
SKIP = {'ااا', 'چیز--'}
FIX = {'کوتیکولا': 'کوتیکول‌ها', 'بر-برس': 'برس'}
KEY = {'حموم', 'روغنتون', 'روغن', 'کوتیکول‌ها', 'عمق', 'سشوار', 'خشک', 'سیخ', 'لایه', 'محافظت', 'حرارت', 'برس', 'حتما', 'چرا؟'}
cw = []
for w_ in words:
    txt = w_['text']
    if txt in SKIP:
        continue
    end_sent = txt.endswith('.') or txt.endswith('؟') or txt.endswith('،')
    txt = FIX.get(txt, txt).rstrip('.،')
    if txt == 'برس':
        pass
    cw.append(dict(t=txt, s=w_['start'], e=w_['end'], end=end_sent))
chunks, cur = [], []
for w_ in cw:
    cur.append(w_)
    if w_['end'] or len(cur) == 4:
        chunks.append(cur); cur = []
if cur:
    chunks.append(cur)
for i, c in enumerate(chunks):
    c0, c1 = c[0]['s'] - 0.05, c[-1]['e'] + 0.12
    chunks[i] = dict(w=c, a=c0, b=c1)
for i in range(len(chunks) - 1):
    if chunks[i + 1]['a'] - chunks[i]['b'] < 0.35:
        chunks[i]['b'] = chunks[i + 1]['a']


def draw_caption(ov, t):
    for c in chunks:
        if c['a'] <= t < c['b']:
            break
    else:
        return
    imgs = []
    for w_ in c['w']:
        active = w_['s'] - 0.03 <= t < w_['e'] + 0.08
        col = YEL if active else (TURQ if w_['t'] in KEY else WHITE)
        imgs.append(text_img(w_['t'], 54, 'ExtraBold', col))
    gap = 4
    tw = sum(i.width for i in imgs) + gap * (len(imgs) - 1)
    bw, bh = tw + 50, 104
    s, a = pop(t, c['a'], 0.22)
    s = 0.9 + 0.1 * s
    box = Image.new('RGBA', (bw * 2, bh * 2), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle((0, 0, bw * 2 - 1, bh * 2 - 1), 44, fill=(8, 10, 14, 215), outline=TURQ + (255,), width=4)
    box = box.resize((bw, bh), Image.LANCZOS)
    xr = bw - 25
    for im in imgs:
        box.alpha_composite(im, (xr - im.width, int(bh / 2 - im.height / 2 + 2)))
        xr -= im.width + gap
    put(ov, box, W / 2, 1752, s, a)


# ---------- product live tile frames ----------
def load_tile_frames():
    cap = cv2.VideoCapture(SRC)
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(4.4 * FPS))
    fr = []
    for i in range(int(2.0 * FPS)):
        ok, f = cap.read()
        if not ok:
            break
        f = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)[0:980, 40:500]
        fr.append(cv2.resize(f, (180, 384), interpolation=cv2.INTER_AREA))
    return fr


TILE = None


def live_tile(t):
    global TILE
    if TILE is None:
        TILE = load_tile_frames()
    i = int(((t - 34.0) * FPS)) % len(TILE)
    f = TILE[i]
    im = Image.fromarray(f).convert('RGBA')
    w, h = im.size
    m = Image.new('L', (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 48, fill=255)
    im.putalpha(m.resize((w, h), Image.LANCZOS))
    b = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle((2, 2, w * 2 - 3, h * 2 - 3), 48, outline=YEL + (255,), width=6)
    im.alpha_composite(b.resize((w, h), Image.LANCZOS))
    return im


# ---------- panel scene contents ----------
PX, PY, PW, PH = 60, 1236, 960, 430


def header(pim, txt, t, t0, y=52, col=WHITE, size=50, xr=None):
    s, a = pop(t, t0, 0.3)
    if a <= 0:
        return
    put(pim, text_img(txt, size, 'Black', col), (xr or pim.width - 34), y + (1 - eoc(prog(t, t0, 0.3))) * 20, 1, a, anchor='r')


def scene0(pim, t):  # towel
    s, a = pop(t, 1.35, 0.4)
    put(pim, card('towel', 330, 340), 205, 222, s, a)
    header(pim, 'تازه از حموم اومدی؟', t, 1.5, 95, WHITE, 50)
    header(pim, 'حوله رو باز کردی', t, 2.24, 185, TURQ, 54)
    header(pim, 'و موها هنوز نم دارن...', t, 2.6, 270, (220, 225, 230), 40)
    # tiny droplets falling on card
    lay = np_layer(pim.width, pim.height)
    for i in range(6):
        ph = ((t * 0.9 + i * 0.37) % 1.0)
        drop(lay, 80 + i * 50, 70 + ph * 300, 6, int(200 * (1 - ph)))
    pim.alpha_composite(to_pil(lay))


def scene2(pim, t):  # cuticle mechanism
    header(pim, 'کوتیکول‌های مو بازه', t, 6.9, 52, WHITE, 50)
    s, a = pop(t, 7.3, 0.4)
    put(pim, card('oil', 250, 300), 790, 260, s, a)
    lay = np_layer(600, 340)
    theta = math.radians(4 + 30 * eoc(prog(t, 7.25, 0.7)))
    yc = 190
    shaft(lay, 20, 580, yc)
    # golden core fill
    core = prog(t, 9.3, 1.3)
    if core > 0:
        xe = int(20 + 560 * eoc(core))
        cv2.rectangle(lay, (20, yc - 12), (xe, yc + 12), GOLD + (255,), -1, cv2.LINE_AA)
    scales(lay, 20, 580, yc, 60, theta)
    for i in range(7):
        st = 8.5 + 0.16 * i
        p = (t - st)
        if p < 0:
            continue
        x = 60 + i * 74
        if p < 0.55:
            y = 20 + (yc - 50 - 20) * eoc(p / 0.55)
            drop(lay, x, y, 12)
        elif p < 1.1:
            q = (p - 0.55) / 0.55
            y = yc - 50 + 50 * eoc(q)
            drop(lay, x, y, 12 * (1 - 0.6 * q), int(255 * (1 - q)))
    pl = to_pil(lay)
    if core > 0:
        g = pl.filter(ImageFilter.GaussianBlur(6))
        pim.alpha_composite(g, (20, 80))
    pim.alpha_composite(pl, (20, 80))
    if t > 7.5:
        s2, a2 = pop(t, 7.5, 0.3)
        put(pim, text_img('باز', 34, 'Bold', YEL), 120, 120, s2, a2)
    if t > 10.24:
        s3, a3 = pop(t, 10.24, 0.35)
        put(pim, glow_text('روغن ← عمق مو', 44, 'Black', YEL, GOLD, 8), 330, 395, s3, a3)


def scene3(pim, t):  # ends only
    header(pim, 'فقط سرشاخه‌ها', t, 10.84, 52, WHITE, 52)
    lay = np_layer(900, 260)
    # wavy lock: root at right (x 880) to ends at left (x 40)
    for k in range(7):
        pts = []
        for x in range(40, 880, 8):
            y = 130 + (k - 3) * 9 * (0.6 + 0.6 * (880 - x) / 840) + 10 * math.sin(x / 55 + k + t * 1.5)
            pts.append((x, y))
        cv2.polylines(lay, [np.array(pts, np.int32)], False, (120 + k * 6, 78 + k * 4, 44, 255), 5, cv2.LINE_AA)
    pl = to_pil(lay)
    p_end = prog(t, 10.84, 0.4)
    if p_end > 0:
        hl = Image.new('RGBA', pim.size, (0, 0, 0, 0))
        ImageDraw.Draw(hl).rounded_rectangle((30, 90, 360, 370), 30, fill=TURQ + (int(70 * p_end),), outline=TURQ + (int(255 * p_end),), width=4)
        pim.alpha_composite(hl.filter(ImageFilter.GaussianBlur(1)))
    p_top = prog(t, 11.96, 0.4)
    if p_top > 0:
        hl = Image.new('RGBA', pim.size, (0, 0, 0, 0))
        ImageDraw.Draw(hl).rounded_rectangle((560, 90, 930, 370), 30, fill=RED + (int(60 * p_top),), outline=RED + (int(255 * p_top),), width=4)
        pim.alpha_composite(hl)
    pim.alpha_composite(pl, (30, 100))
    lay2 = np_layer(pim.width, pim.height)
    for i in range(5):
        st = 11.1 + 0.12 * i
        if t > st:
            q = clamp((t - st) / 0.45)
            drop(lay2, 70 + i * 55, 100 + 110 * eoc(q) + (i % 2) * 30, 11)
    pim.alpha_composite(to_pil(lay2))
    if p_end > 0:
        s, a = pop(t, 11.0, 0.35)
        put(pim, check_icon(58), 195, 335, s, a)
        put(pim, text_img('سرشاخه', 36, 'Bold', TURQ), 195, 395, s, a)
    if p_top > 0:
        s, a = pop(t, 12.1, 0.35)
        put(pim, cross_icon(58), 745, 335, s, a)
        put(pim, text_img('بالای مو لازم نیست', 34, 'Bold', RED), 745, 395, s, a)


def scene4(pim, t):  # dryer
    header(pim, 'حرارت سشوار، سرشاخه‌ها رو خشک می‌کنه', t, 14.8, 52, WHITE, 40)
    s, a = pop(t, 16.24, 0.4)
    put(pim, card('dryer', 420, 300), 250, 255, s, a)
    if a > 0 and t > 16.4:
        lay = np_layer(420, 300)
        for k in range(4):
            pts = [(x, 100 + k * 30 + 9 * math.sin(x / 22 - t * 9 + k)) for x in range(180, 420, 6)]
            cv2.polylines(lay, [np.array(pts, np.int32)], False, (255, 140 + k * 20, 40, 170), 4, cv2.LINE_AA)
        pim.alpha_composite(to_pil(lay).filter(ImageFilter.GaussianBlur(1)), (40, 105))
    s, a = pop(t, 17.0, 0.4)
    put(pim, card('frizz', 420, 300, border=YEL), 710, 255, s, a)
    if t > 17.0:
        s2, a2 = pop(t, 17.0, 0.3)
        put(pim, glow_text('خشک', 46, 'Black', WHITE, RED, 8), 600, 150, s2, a2)
    if t > 18.08:
        s3, a3 = pop(t, 18.08, 0.35)
        pill = Image.new('RGBA', (300, 84), (0, 0, 0, 0))
        ImageDraw.Draw(pill).rounded_rectangle((0, 0, 299, 83), 42, fill=YEL + (255,))
        tx = text_img('سیخ سیخ!', 44, 'Black', (15, 15, 15))
        pill.alpha_composite(tx, (150 - tx.width // 2, 42 - tx.height // 2))
        put(pim, pill, 760, 370, s3, a3)


def scene5(pim, t):  # protection layer
    header(pim, 'روغن = یه لایه محافظ', t, 19.98, 52, WHITE, 50)
    lay = np_layer(600, 330)
    yc = 210
    # heat arrows from top
    if t > 25.4:
        for k in range(5):
            ph = ((t - 25.4) * 1.1 + k * 0.21) % 1.0
            x = 70 + k * 110
            if ph < 0.6:
                y0 = 10 + 130 * (ph / 0.6)
                pts = [(x + 8 * math.sin(yy / 9 + k), yy) for yy in range(int(max(10, y0 - 70)), int(y0), 4)]
            else:
                y0 = 140 - 130 * ((ph - 0.6) / 0.4)
                pts = [(x + 30 * (ph - 0.6) / 0.4 + 8 * math.sin(yy / 9 + k), yy) for yy in range(int(y0), int(y0 + 60), 4)]
            if len(pts) > 1:
                cv2.polylines(lay, [np.array(pts, np.int32)], False, (255, 90 + k * 25, 40, 230), 6, cv2.LINE_AA)
    pc = prog(t, 20.0, 1.4)
    glow_p = 0.5 + 0.5 * math.sin((t - 22.9) * 7) if 22.9 < t < 24.0 else 0
    if pc > 0:
        xe = int(20 + 560 * eoc(pc))
        cv2.rectangle(lay, (20, yc - 48), (xe, yc + 48), GOLD + (int(150 + 90 * glow_p),), -1, cv2.LINE_AA)
    shaft(lay, 30, 570, yc, 56)
    pl = to_pil(lay)
    if pc > 0:
        pim.alpha_composite(pl.filter(ImageFilter.GaussianBlur(8 + 6 * glow_p)), (20, 80))
    pim.alpha_composite(pl, (20, 80))
    if t > 22.9:
        s, a = pop(t, 22.9, 0.3)
        put(pim, text_img('لایه روغن', 34, 'Bold', YEL), 320, 395, s, a)
    # right column: frizz crossed, then shield
    if 21.18 < t < 24.1:
        s, a = pop(t, 21.18, 0.35)
        a *= clamp((24.1 - t) / 0.25)
        put(pim, card('frizz', 250, 250, border=RED), 790, 245, s, a)
        put(pim, cross_icon(70), 870, 340, s, a)
    if t > 24.2:
        s, a = pop(t, 24.2, 0.4)
        put(pim, shield_icon(170), 790, 215, s, a)
        put(pim, text_img('محافظ', 40, 'Black', GOLD), 790, 325, s, a)
    if t > 25.74:
        s, a = pop(t, 25.74, 0.35)
        put(pim, text_img('در برابر حرارت', 34, 'Bold', (255, 150, 80)), 790, 385, s, a)


def scene6(pim, t):  # checklist
    header(pim, 'ترتیب درست', t, 27.3, 52, YEL, 50)
    rows = [('حوله رو باز کن', 27.3, 27.8), ('روغن روی سرشاخه‌ها', 28.3, 28.75), ('بعد برس و سشوار', 29.9, 31.3)]
    for i, (txt, ta, tc) in enumerate(rows):
        if t < ta:
            continue
        y = 150 + i * 96
        p = eoc(prog(t, ta, 0.35))
        x_off = (1 - p) * 60
        active = ta <= t < (rows[i + 1][1] if i < 2 else 99)
        bar = Image.new('RGBA', (880, 80), (0, 0, 0, 0))
        ImageDraw.Draw(bar).rounded_rectangle((0, 0, 879, 79), 22, fill=(255, 255, 255, 40 if active else 18), outline=(TURQ if active else (90, 100, 110)) + (255,), width=3)
        tx = text_img(txt, 40, 'Bold', WHITE)
        bar.alpha_composite(tx, (880 - 100 - tx.width, 40 - tx.height // 2))
        if t >= tc:
            s, a = pop(t, tc, 0.3)
            ic = check_icon(56).resize((max(1, int(56 * s)), max(1, int(56 * s))))
            bar.alpha_composite(ic, (850 - 28 - ic.width // 2 - 12 + 28 - 28, 40 - ic.height // 2)) if s > 0.05 else None
        else:
            # loading ring
            ring = np_layer(60, 60)
            ang = (t * 400) % 360
            cv2.ellipse(ring, (30, 30), (22, 22), 0, ang, ang + 260, TURQ + (255,), 5, cv2.LINE_AA)
            bar.alpha_composite(to_pil(ring), (822 - 30 + 0, 10))
        put(pim, bar, 480 + x_off, y + 40, 1, p)


def scene7(pim, t):  # brush
    s, a = pop(t, 32.1, 0.4)
    put(pim, card('brush', 380, 330), 230, 240, s, a)
    header(pim, 'روغن قبل از برس', t, 32.28, 130, WHITE, 46)
    header(pim, 'راحت برس می‌خوره', t, 32.84, 230, YEL, 54)


def scene8(pim, t):  # CTA
    put(pim, live_tile(t), 140, 215, *pop(t, 34.1, 0.4))
    header(pim, 'سرم جوجوبای سیلاس کی', t, 34.25, 70, WHITE, 46, xr=pim.width - 34)
    header(pim, 'از پیج سفارش بده', t, 34.5, 150, YEL, 52, xr=pim.width - 34)
    # search bar
    s, a = pop(t, 34.9, 0.35)
    bw, bh = 600, 92
    bar = Image.new('RGBA', (bw * 2, bh * 2), (0, 0, 0, 0))
    ImageDraw.Draw(bar).rounded_rectangle((0, 0, bw * 2 - 1, bh * 2 - 1), bh, fill=(255, 255, 255, 255))
    ImageDraw.Draw(bar).ellipse((12, 12, bh * 2 - 12, bh * 2 - 12), fill=TURQ + (255,))
    bar = bar.resize((bw, bh), Image.LANCZOS)
    arrow = text_img('➤', 34, 'Black', (10, 20, 25), rtl=False) if False else None
    lay = np_layer(bh, bh)
    cv2.fillConvexPoly(lay, np.array([(30, 30), (66, 46), (30, 62), (38, 46)], np.int32), (10, 25, 30, 255), cv2.LINE_AA)
    bar.alpha_composite(to_pil(lay), (0, 0))
    full = 'سرم جوجوبا'
    n = int(clamp((t - 35.15) / 0.6) * len(full) + 0.999) if t > 35.15 else 0
    typed = full[:n]
    if typed.strip():
        tx = text_img(typed, 44, 'Bold', (20, 20, 20))
        bar.alpha_composite(tx, (bw - 40 - tx.width, bh // 2 - tx.height // 2))
    if int(t * 2.5) % 2 == 0:
        ImageDraw.Draw(bar).rectangle((bw - 40 - (tx.width if typed.strip() else 0) - 6, 26, bw - 40 - (tx.width if typed.strip() else 0) - 3, bh - 26), fill=(20, 20, 20, 255))
    put(pim, bar, 610, 262, s, a)
    if t > 35.9:
        s2, a2 = pop(t, 35.9, 0.35)
        pill = Image.new('RGBA', (420, 80), (0, 0, 0, 0))
        ImageDraw.Draw(pill).rounded_rectangle((0, 0, 419, 79), 40, fill=YEL + (255,))
        tx2 = text_img('بفرست دایرکت', 42, 'Black', (15, 15, 15))
        pill.alpha_composite(tx2, (210 - tx2.width // 2, 40 - tx2.height // 2))
        put(pim, pill, 610, 370, s2, a2)


PANELS = [
    dict(t0=1.2, t1=3.45, fn=scene0, d=1),
    dict(t0=6.8, t1=10.8, fn=scene2, d=-1),
    dict(t0=10.8, t1=13.55, fn=scene3, d=1),
    dict(t0=14.6, t1=19.15, fn=scene4, d=-1),
    dict(t0=19.3, t1=27.2, fn=scene5, d=1),
    dict(t0=27.2, t1=31.95, fn=scene6, d=-1),
    dict(t0=32.0, t1=34.0, fn=scene7, d=1),
    dict(t0=34.0, t1=99, fn=scene8, d=-1),
]


def panel_state(t, P):
    ein, eout = 0.5, 0.35
    if t < P['t0'] or t > P['t1']:
        return None
    pin = prog(t, P['t0'], ein)
    pout = prog(t, P['t1'] - eout, eout)
    ang = P['d'] * 78 * (1 - eob(pin)) - P['d'] * 78 * (pout ** 2)
    ang += 2.5 * math.sin(t * 1.6)
    sc = 0.9 + 0.1 * eoc(pin) - 0.08 * pout
    al = clamp(pin * 3) * (1 - pout)
    return ang, sc, al


# ---------- top elements ----------
def pill(txt, num=None):
    tx = text_img(txt, 42, 'Bold', WHITE)
    w = tx.width + (110 if num else 50)
    h = 86
    im = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), h, fill=(8, 12, 18, 200), outline=TURQ + (255,), width=5)
    im = im.resize((w, h), Image.LANCZOS)
    if num:
        c = Image.new('RGBA', (130, 130), (0, 0, 0, 0))
        ImageDraw.Draw(c).ellipse((0, 0, 129, 129), fill=YEL + (255,))
        c = c.resize((64, 64), Image.LANCZOS)
        im.alpha_composite(c, (w - 75, 11))
        n = text_img(num, 40, 'Black', (15, 15, 15))
        im.alpha_composite(n, (w - 43 - n.width // 2, 41 - n.height // 2))
        im.alpha_composite(tx, (w - 90 - tx.width, h // 2 - tx.height // 2))
    else:
        im.alpha_composite(tx, (w // 2 - tx.width // 2, h // 2 - tx.height // 2))
    return im


def big_title(ov, txt, t, t0, t1, y, size, col, glow, weight='Black'):
    if t < t0 or t > t1:
        return
    p = prog(t, t0, 0.3)
    q = prog(t, t1 - 0.3, 0.3)
    sc = 1.18 - 0.18 * eob(p) + 0.25 * q
    bl = 18 * (1 - eoc(p)) + 16 * q
    al = clamp(p * 2) * (1 - q)
    put(ov, glow_text(txt, size, weight, col, glow, 14), W / 2, y + 6 * math.sin(t * 2), sc, al, bl)


def top_pill(ov, txt, num, t, t0, t1, y=150):
    if t < t0 or t > t1:
        return
    p = eoc(prog(t, t0, 0.35))
    q = prog(t, t1 - 0.25, 0.25)
    put(ov, pill(txt, num), W / 2, y - 40 * (1 - p) + 4 * math.sin(t * 2.2), 1, p * (1 - q))


def draw_top(ov, t):
    big_title(ov, 'بعد از حموم', t, 0.1, 3.5, 175, 104, YEL, (255, 120, 0))
    if 1.6 < t < 3.5:
        p = eoc(prog(t, 1.6, 0.35)); q = prog(t, 3.2, 0.3)
        put(ov, text_img('قبل از سشوار و برس', 46, 'Bold', WHITE), W / 2, 300 + 20 * (1 - p), 1, p * (1 - q))
    big_title(ov, 'چرا؟', t, 6.06, 6.95, 1420, 150, YEL, TURQ)
    top_pill(ov, 'دلیل اول', '۱', t, 6.95, 13.5)
    top_pill(ov, 'دلیل دوم', '۲', t, 14.26, 19.1)
    top_pill(ov, 'وقتی روغن می‌زنی', None, t, 19.66, 27.15)
    top_pill(ov, 'حتماً', None, t, 27.26, 31.9)
    # progress bar
    pb = Image.new('RGBA', (W, 30), (0, 0, 0, 0))
    d = ImageDraw.Draw(pb)
    d.rounded_rectangle((60, 10, 1020, 18), 4, fill=(255, 255, 255, 70))
    d.rounded_rectangle((60, 10, 60 + int(960 * min(1, t / TOTAL)), 18), 4, fill=TURQ + (255,))
    ov.alpha_composite(pb, (0, 34))
    # watermark bottom-left
    wm = text_img('@shadibeautyy', 34, 'Bold', WHITE, rtl=False)
    put(ov, wm, 40, 1868, 1, 0.85, anchor='l')


# ---------- product zoom ----------
ZK = [(4.15, 1.0, .5, .5), (4.7, 1.35, .30, .42), (5.35, 1.38, .32, .42), (5.8, 1.12, .5, .45), (6.45, 1.12, .5, .45), (6.95, 1.0, .5, .5)]


def zoom_at(t):
    if t <= ZK[0][0] or t >= ZK[-1][0]:
        return None
    for a, b in zip(ZK, ZK[1:]):
        if a[0] <= t <= b[0]:
            p = (t - a[0]) / (b[0] - a[0])
            p = p * p * (3 - 2 * p)
            return tuple(a[i] + (b[i] - a[i]) * p for i in (1, 2, 3))


def apply_zoom(frame, t):
    z = zoom_at(t)
    if not z or z[0] < 1.001:
        return frame
    s, cx, cy = z
    cw, ch = W / s, H / s
    x0 = min(max(cx * W - cw / 2, 0), W - cw)
    y0 = min(max(cy * H - ch / 2, 0), H - ch)
    M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
    return cv2.warpAffine(frame, M, (W, H), flags=cv2.INTER_CUBIC)


@functools.lru_cache(None)
def product_card():
    im = Image.open(WD + '/img/bloome.jpg').convert('RGB')
    im = im.crop((300, 110, 620, 840)).resize((240, 548), Image.LANCZOS)
    w, h = 270, 600
    c = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    m = Image.new('L', (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), 56, fill=255)
    bg = Image.new('RGBA', (w, h), (255, 255, 255, 255))
    bg.paste(im, (15, 10))
    bg.putalpha(m.resize((w, h), Image.LANCZOS))
    pad = 30
    out = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    g = Image.new('RGBA', out.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).rounded_rectangle((pad - 6, pad - 6, pad + w + 6, pad + h + 6), 34, fill=TURQ + (200,))
    out = Image.alpha_composite(out, g.filter(ImageFilter.GaussianBlur(12)))
    out.alpha_composite(bg, (pad, pad))
    b = Image.new('RGBA', (out.width * 2, out.height * 2), (0, 0, 0, 0))
    ImageDraw.Draw(b).rounded_rectangle((pad * 2, pad * 2, (pad + w) * 2, (pad + h) * 2), 56, outline=TURQ + (255,), width=6)
    out.alpha_composite(b.resize(out.size, Image.LANCZOS))
    return out


def draw_product(ov, t):
    t0, t1 = 4.1, 7.6
    if t < t0 or t > t1:
        return
    s, a = pop(t, t0, 0.45)
    q = prog(t, t1 - 0.3, 0.3)
    put(ov, product_card(), 210, 470 + 5 * math.sin(t * 2), s * (1 - 0.2 * q), a * (1 - q))
    for i, (txt, sz, wt, col, rtl) in enumerate([('Silas K', 40, 'Black', YEL, False), ('BLOOME', 34, 'Bold', WHITE, False), ('سرم مو با روغن جوجوبا', 30, 'Bold', WHITE, True)]):
        s2, a2 = pop(t, t0 + 0.35 + i * 0.15, 0.3)
        tx = glow_text(txt, sz, wt, col, (0, 0, 0), 8, rtl)
        put(ov, tx, 210, 820 + i * 52, s2, a2 * (1 - q))


# ---------- main ----------
def render(chunk, nchunks):
    f0 = NFR * chunk // nchunks
    f1 = NFR * (chunk + 1) // nchunks
    cap = cv2.VideoCapture(SRC)
    nsrc = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    start_src = min(f0, nsrc - 1)
    cap.set(cv2.CAP_PROP_POS_FRAMES, start_src)
    out = f'{WD}/chunk{chunk}.mp4'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                           '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
    last = None
    for fi in range(f0, f1):
        t = fi / FPS
        if fi < nsrc:
            ok, fr = cap.read()
            if ok:
                last = cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB), (W, H), interpolation=cv2.INTER_LANCZOS4)
        frame = apply_zoom(last, t)
        if t > VDUR - 0.05:  # end hold: slow zoom on last frame
            z = 1 + 0.02 * (t - VDUR)
            M = cv2.getRotationMatrix2D((W / 2, H * 0.4), 0, z)
            frame = cv2.warpAffine(last, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        blur = None
        for P in PANELS:
            st = panel_state(t, P)
            if not st:
                continue
            ang, sc, al = st
            if blur is None:
                sm = cv2.resize(frame, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
                sm = cv2.GaussianBlur(sm, (0, 0), 5)
                blur = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)
            pim = panel_base(blur, PX, PY, PW, PH, t)
            P['fn'](pim, t)
            if al < 0.999:
                a = np.array(pim); a[..., 3] = (a[..., 3] * al).astype(np.uint8); pim = Image.fromarray(a)
            wim, pad = warp_panel(pim, ang, sc)
            put(ov, wim, PX + PW / 2, PY + PH / 2)
        draw_top(ov, t)
        draw_product(ov, t)
        draw_caption(ov, t)
        o = np.asarray(ov, dtype=np.float32)
        a = o[..., 3:4] / 255
        comp = frame.astype(np.float32) * (1 - a) + o[..., :3] * a
        ff.stdin.write(comp.astype(np.uint8).tobytes())
        if fi % 60 == 0:
            print(chunk, fi, flush=True)
    ff.stdin.close(); ff.wait()


if __name__ == '__main__':
    if sys.argv[1] == 'still':
        # render stills at given times
        for ts in sys.argv[2:]:
            t = float(ts)
            cap = cv2.VideoCapture(SRC)
            cap.set(cv2.CAP_PROP_POS_MSEC, min(t, VDUR - 0.1) * 1000)
            ok, fr = cap.read()
            frame = apply_zoom(cv2.resize(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB), (W, H), interpolation=cv2.INTER_LANCZOS4), t)
            ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            sm = cv2.GaussianBlur(cv2.resize(frame, (W // 4, H // 4)), (0, 0), 5)
            blur = cv2.resize(sm, (W, H)).astype(np.float32)
            for P in PANELS:
                st = panel_state(t, P)
                if not st:
                    continue
                ang, sc, al = st
                pim = panel_base(blur, PX, PY, PW, PH, t)
                P['fn'](pim, t)
                if al < 0.999:
                    a = np.array(pim); a[..., 3] = (a[..., 3] * al).astype(np.uint8); pim = Image.fromarray(a)
                wim, pad = warp_panel(pim, ang, sc)
                put(ov, wim, PX + PW / 2, PY + PH / 2)
            draw_top(ov, t)
            draw_product(ov, t)
            draw_caption(ov, t)
            o = np.asarray(ov, dtype=np.float32); a = o[..., 3:4] / 255
            comp = frame.astype(np.float32) * (1 - a) + o[..., :3] * a
            Image.fromarray(comp.astype(np.uint8)).resize((540, 960)).save(f'{WD}/still_{t}.jpg')
    else:
        render(int(sys.argv[1]), int(sys.argv[2]))
