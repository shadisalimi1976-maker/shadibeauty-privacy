#!/usr/bin/env python3
"""Documentary-style artist biography reel, 9:16, modelled on the Iran Doostan
Sohrab Sepehri video: title card, BIOGRAPHY card, life photos, ARTWORKS card,
framed works on a pastel wash, closing card. Every spoken line is shown as a
subtitle in a dark rounded pill.

usage: build-doc-reel.py ARTIST_DIR [--voice VOICE.mp3] [--out OUT.mp4]

ARTIST_DIR/doc.json:
{
  "first": "Sohrab", "last": "Sepehri", "fa": "سهراب سپهری", "years": "1928 – 1980",
  "portrait": "img/painted-portrait.jpg",     # title card picture
  "wash": "img/01.jpg",                       # artwork used (blurred) for the pastel wash
  "segments": [
    {"type": "title", "text": "..."},
    {"type": "section", "title": "BIOGRAPHY", "fa": "زندگی‌نامه"},
    {"type": "photo", "image": "doc/kashan.jpg", "text": "...", "move": "pan_lr|pan_rl|push|pull"},
    {"type": "art", "images": ["img/01.jpg", "img/02.jpg"], "text": "..."},
    {"type": "title", "closing": true}
  ]
}
Segment "dur" overrides the timing. With --voice, spoken segments are timed on the
voice pauses (one pause per spoken segment boundary); section cards add silence.
Artworks are never cropped or altered: they sit whole in a frame, camera moves only.
"""
import argparse, json, os, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance

W, H, FPS, XF = 1080, 1920, 30, 0.5
LEAD = 0.45   # voice starts this long after its picture starts
HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, "..", "fonts")
ORANGE = (234, 146, 38)
INK = (60, 52, 48)

def font(name, size):
    return ImageFont.truetype(os.path.join(F, name), size)

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    return r.stdout

def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s + 1), int(im.height * s + 1)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

def wash(src, w=W, h=H, angle=35):
    """pale watercolour-like background washed out of the artist's own work"""
    b = cover(Image.open(src).convert("RGB"), w, h).filter(ImageFilter.GaussianBlur(26))
    b = ImageEnhance.Color(b).enhance(0.6)
    paper = Image.new("RGB", (w, h), (250, 240, 226))
    g = Image.linear_gradient("L").resize((2 * h, 2 * h)).rotate(angle)
    g = g.crop((h - w // 2, h // 2, h - w // 2 + w, h // 2 + h)).filter(ImageFilter.GaussianBlur(60))
    tint = Image.composite(Image.new("RGB", (w, h), (206, 224, 246)),
                           Image.new("RGB", (w, h), (249, 208, 192)), g)
    return Image.blend(Image.blend(b, paper, 0.7), tint, 0.28)

def soft_paste(base, im, xy, feather=40, radius=50):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((feather, feather, im.width - feather, im.height - feather), radius, fill=255)
    base.paste(im, xy, m.filter(ImageFilter.GaussianBlur(feather * 0.9)))

def centered(d, text, f, y, fill, **kw):
    bb = d.textbbox((0, 0), text, font=f, **kw)
    d.text(((W - (bb[2] - bb[0])) // 2 - bb[0], y - bb[1]), text, font=f, fill=fill, **kw)
    return bb[3] - bb[1]

# ---------- cards ----------
def title_card(cfg, base_dir, out):
    b = wash(os.path.join(base_dir, cfg["wash"]))
    d = ImageDraw.Draw(b)
    centered(d, cfg["last"], font("GreatVibes-Regular.ttf", 110), 130, ORANGE)
    centered(d, cfg["first"], font("GreatVibes-Regular.ttf", 210), 250, ORANGE)
    p = Image.open(os.path.join(base_dir, cfg["portrait"])).convert("RGB")
    pw = 1000
    p = p.resize((pw, int(p.height * pw / p.width)), Image.LANCZOS)
    if p.height > 700:
        p = cover(p, pw, 700)
    soft_paste(b, p, ((W - pw) // 2, 520), feather=46, radius=80)
    y = 520 + p.height + 10
    fa = font("NotoNastaliqUrdu-VF.ttf", 120)
    centered(d, cfg["fa"], fa, y, (212, 116, 24), direction="rtl", language="fa")
    centered(d, cfg.get("years", ""), font("PlayfairDisplay-VF.ttf", 46), y + 215, INK)
    b.save(out, quality=95)

def section_card(cfg, base_dir, seg, out):
    b = wash(os.path.join(base_dir, seg.get("wash", cfg["wash"])), angle=-30)
    b = Image.blend(b, Image.new("RGB", (W, H), (250, 242, 232)), 0.35)
    d = ImageDraw.Draw(b)
    f = font("PlayfairDisplay-VF.ttf", 92)
    t = " ".join(seg["title"])               # letter-spaced capitals
    centered(d, t, f, 820, INK)
    d.line((W // 2 - 150, 965, W // 2 + 150, 965), fill=ORANGE, width=4)
    if seg.get("fa"):
        centered(d, seg["fa"], font("NotoNastaliqUrdu-VF.ttf", 80), 1010, (212, 116, 24),
                 direction="rtl", language="fa")
    b.save(out, quality=95)

def framed(im, maxw, maxh):
    """artwork whole, white mat, thin dark frame, soft shadow"""
    s = min(maxw / im.width, maxh / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    mat, fr = 22, 10
    out = Image.new("RGB", (im.width + 2 * (mat + fr), im.height + 2 * (mat + fr)), (38, 32, 28))
    out.paste(Image.new("RGB", (im.width + 2 * mat, im.height + 2 * mat), (250, 248, 243)), (fr, fr))
    out.paste(im, (fr + mat, fr + mat))
    return out

def shadowed(base, im, xy):
    sh = Image.new("L", (im.width + 80, im.height + 80), 0)
    ImageDraw.Draw(sh).rectangle((40, 40, im.width + 40, im.height + 40), fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    base.paste(Image.new("RGB", sh.size, (70, 55, 45)), (xy[0] - 30, xy[1] - 22), sh)
    base.paste(im, xy)

def art_card(cfg, base_dir, seg, out):
    ims = [Image.open(os.path.join(base_dir, p)).convert("RGB") for p in seg["images"]]
    b = wash(os.path.join(base_dir, seg["images"][0]))
    top, bottom = 150, H - 480        # keep the subtitle zone free
    if len(ims) == 1:
        f = framed(ims[0], 900, bottom - top)
        shadowed(b, f, ((W - f.width) // 2, top + (bottom - top - f.height) // 2))
    else:
        gap = 70
        each = (bottom - top - gap) // 2
        fs = [framed(i, 860, each) for i in ims[:2]]
        tot = fs[0].height + fs[1].height + gap
        y = top + (bottom - top - tot) // 2
        for f in fs:
            shadowed(b, f, ((W - f.width) // 2, y))
            y += f.height + gap
    b.save(out, quality=95)

def photo_card(cfg, base_dir, seg, out):
    """a photo that does not suit 9:16, shown whole with soft edges on the pastel wash"""
    b = wash(os.path.join(base_dir, cfg["wash"]))
    p = Image.open(os.path.join(base_dir, seg["image"])).convert("RGB")
    s = min(1020 / p.width, 1300 / p.height)
    p = p.resize((int(p.width * s), int(p.height * s)), Image.LANCZOS)
    soft_paste(b, p, ((W - p.width) // 2, 160 + (1340 - p.height) // 2), feather=30, radius=40)
    b.save(out, quality=95)

def subtitle_png(text, out):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if not text:
        img.save(out); return
    d = ImageDraw.Draw(img)
    f = font("Vazirmatn-VF.ttf", 44)
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=f) > 860 and cur:
            lines.append(cur); cur = w_
        else:
            cur = t
    lines.append(cur)
    lh = 62
    tw = max(d.textlength(l, font=f) for l in lines)
    bw, bh = int(tw + 70), lh * len(lines) + 34
    x0, y0 = (W - bw) // 2, H - 250 - bh
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 30, fill=(20, 18, 18, 175))
    for i, l in enumerate(lines):
        lw = d.textlength(l, font=f)
        d.text(((W - lw) / 2, y0 + 14 + i * lh), l, font=f, fill=(255, 255, 255, 255))
    img.save(out)

# ---------- motion ----------
def clip(still, sub, dur, move, out):
    z0, z1 = {"push": (1.0, 1.08), "pull": (1.08, 1.0)}.get(move, (1.0, 1.06))
    im = Image.open(still)
    if move in ("pan_lr", "pan_rl") and im.width / im.height > W / H * 1.05:
        # full-bleed wide photo, slow sideways travel over the middle of the picture
        sh = int(H * 1.04)
        sw = int(im.width * sh / im.height)
        travel = min(sw - W, 420)
        a = (sw - W) / 2 - travel / 2
        x = f"{a}+{travel}*t/{dur}" if move == "pan_lr" else f"{a + travel}-{travel}*t/{dur}"
        vf = f"scale={sw}:{sh},crop={W}:{H}:x='{x}':y='(ih-{H})/2'"
    else:
        z = f"({z0}+({z1}-{z0})*t/{dur})"
        vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
              f"scale=w='2*trunc({W}*{z}/2)':h='2*trunc({H}*{z}/2)':eval=frame,"
              f"crop={W}:{H}:x='(iw-{W})/2':y='(ih-{H})/2'")
    run(["ffmpeg", "-y", "-loop", "1", "-t", f"{dur:.3f}", "-i", still, "-i", sub,
         "-filter_complex", f"[0:v]{vf},setsar=1[v];[v][1:v]overlay=0:0,fps={FPS},format=yuv420p",
         "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "19", out])

def est(text):
    return max(2.6, len(text.split()) / 2.5 + 0.7) if text else 2.2

def voice_gaps(voice, n):
    """start/end of the n-1 longest pauses in the voice track"""
    log = subprocess.run(["ffmpeg", "-i", voice, "-af", "silencedetect=noise=-35dB:d=0.5", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    gaps = sorted(zip(st, en), key=lambda g: g[0] - g[1])[: n - 1]
    return sorted(gaps)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir"); ap.add_argument("--voice"); ap.add_argument("--out")
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(a.dir, "doc.json")))
    segs = cfg["segments"]
    tmp = tempfile.mkdtemp()
    # timing
    durs = [s.get("dur") or est(s.get("text", "")) for s in segs]
    lines = {}   # per-segment voice files: the segment lasts as long as its line
    for i, s in enumerate(segs):
        if s.get("audio"):
            path = os.path.join(a.dir, s["audio"])
            ln = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))
            lines[i] = path
            durs[i] = ln + LEAD + 0.75 + XF / 2
    if a.voice:
        spoken = [i for i, s in enumerate(segs) if s.get("text")]
        total = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.voice]))
        gaps = voice_gaps(a.voice, len(spoken))
        cuts = [0.0] + [(g0 + g1) / 2 for g0, g1 in gaps] + [total + 0.6]
        for k, i in enumerate(spoken):
            durs[i] = cuts[k + 1] - cuts[k] + XF
    clips = []
    for i, s in enumerate(segs):
        still = os.path.join(tmp, f"s{i:02d}.jpg")
        t = s["type"]
        if t == "title":
            title_card(cfg, a.dir, still); move = "push" if not s.get("closing") else "pull"
        elif t == "section":
            section_card(cfg, a.dir, s, still); move = "push"
        elif t == "art":
            art_card(cfg, a.dir, s, still); move = s.get("move", "push")
        elif s.get("fit") == "card":
            photo_card(cfg, a.dir, s, still); move = s.get("move", "push")
        else:
            still = os.path.join(a.dir, s["image"]); move = s.get("move", "push")
        sub = os.path.join(tmp, f"t{i:02d}.png")
        subtitle_png(s.get("text", ""), sub)
        c = os.path.join(tmp, f"c{i:02d}.mp4")
        clip(still, sub, durs[i], move, c)
        clips.append(c)
        print(f"{i:2d} {t:7s} {durs[i]:5.2f}s {s.get('text', s.get('title', ''))[:60]}")
    # dissolve chain
    inputs, fc, prev, off = [], [], "0:v", 0.0
    for c in clips:
        inputs += ["-i", c]
    for i in range(1, len(clips)):
        off += durs[i - 1] - XF
        lab = f"x{i}"
        fc.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[{lab}]")
        prev = lab
    total = off + durs[-1]
    out = a.out or os.path.join(a.dir, "..", "..", os.path.basename(os.path.normpath(a.dir)) + "-doc.mp4")
    cmd = ["ffmpeg", "-y"] + inputs
    maps = ["-map", f"[{prev}]"]
    if lines:
        starts, acc = [], 0.0
        for i in range(len(segs)):
            starts.append(acc); acc += durs[i] - XF
        parts = []
        for k, (i, path) in enumerate(sorted(lines.items())):
            cmd += ["-i", path]
            ms = int((starts[i] + LEAD) * 1000)
            fc.append(f"[{len(clips) + k}:a]aresample=48000,adelay={ms}|{ms}[a{k}]")
            parts.append(f"[a{k}]")
        fc.append("".join(parts) + f"amix=inputs={len(parts)}:normalize=0,apad,atrim=end={total:.3f}[aout]")
        maps += ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k"]
    elif a.voice:
        # voice starts with the first spoken segment; section cards add their own silence
        # by delaying the following voice parts (cut the voice at the pause midpoints)
        cmd += ["-i", a.voice]
        vi = len(clips)
        spoken = [i for i, s in enumerate(segs) if s.get("text")]
        starts, acc = [], 0.0
        for i in range(len(segs)):
            starts.append(acc); acc += durs[i] - XF
        gaps = voice_gaps(a.voice, len(spoken))
        vcuts = [0.0] + [(g0 + g1) / 2 for g0, g1 in gaps] + [None]
        parts = []
        for k, i in enumerate(spoken):
            end = f":end={vcuts[k + 1]:.3f}" if vcuts[k + 1] is not None else ""
            ms = int((starts[i] + 0.25) * 1000)
            fc.append(f"[{vi}:a]atrim=start={vcuts[k]:.3f}{end},asetpts=PTS-STARTPTS,adelay={ms}|{ms}[a{k}]")
            parts.append(f"[a{k}]")
        fc.append("".join(parts) + f"amix=inputs={len(parts)}:normalize=0,apad,atrim=end={total:.3f}[aout]")
        maps += ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-filter_complex", ";".join(fc)] + maps + ["-c:v", "libx264", "-preset", "medium", "-crf", "21",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    run(cmd)
    print(f"-> {out}  {total:.1f}s")

if __name__ == "__main__":
    main()
