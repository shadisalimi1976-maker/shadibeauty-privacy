#!/usr/bin/env python3
"""Opening/closing title card in the style of the Iran Doostan Sepehri video, 9:16.
Pale watercolour wash (made from the artist's own work, washed out), the artist photo
with soft edges, first name large in orange script, surname small above, Persian name in calligraphy.
usage: title_card.py BG_IMAGE PORTRAIT "First" "Last" "نام فارسی" OUT.png
"""
import sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageChops
W, H = 1080, 1920
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
ORANGE = (236, 150, 40)

def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

def main(bg, portrait, first, last, fa, out):
    b = cover(Image.open(bg).convert("RGB"), W, H).filter(ImageFilter.GaussianBlur(18))
    b = ImageEnhance.Color(b).enhance(0.55)
    # wash it towards a warm pastel paper, like a watercolour
    paper = Image.new("RGB", (W, H), (250, 238, 222))
    grad = Image.linear_gradient("L").resize((W, H)).rotate(35, expand=False)
    tint = Image.composite(Image.new("RGB", (W, H), (205, 222, 245)), Image.new("RGB", (W, H), (248, 205, 190)), grad)
    b = Image.blend(Image.blend(b, paper, 0.72), tint, 0.25)
    # portrait with soft feathered edges
    p = Image.open(portrait).convert("RGB")
    pw = 760
    p = p.resize((pw, int(p.height * pw / p.width)), Image.LANCZOS)
    if p.height > 1000:
        p = p.crop((0, 0, pw, 1000))
    m = Image.new("L", p.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((40, 40, p.width - 40, p.height - 40), 60, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(38))
    px, py = (W - p.width) // 2, 300
    b.paste(p, (px, py), m)
    d = ImageDraw.Draw(b)
    fs = ImageFont.truetype(os.path.join(F, "GreatVibes-Regular.ttf"), 190)
    fl = ImageFont.truetype(os.path.join(F, "GreatVibes-Regular.ttf"), 110)
    fa_font = ImageFont.truetype(os.path.join(F, "ArefRuqaa-Regular.ttf"), 150)
    y0 = py + p.height - 60
    def centered(text, font, y, fill, **kw):
        bb = d.textbbox((0, 0), text, font=font, **kw)
        d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], y), text, font=font, fill=fill, **kw)
        return bb[3] - bb[1]
    for dx, dy in ((3, 3),):
        pass
    centered(last, fl, y0, ORANGE + (255,))
    centered(first, fs, y0 + 95, ORANGE)
    centered(fa, fa_font, y0 + 330, (214, 120, 25), direction="rtl", language="fa", features=["-kern"] if False else None)
    b.save(out)

if __name__ == "__main__":
    main(*sys.argv[1:7])
