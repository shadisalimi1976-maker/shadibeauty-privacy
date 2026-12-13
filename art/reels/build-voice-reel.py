#!/usr/bin/env python3
"""Build a voice reel: full-screen slow pans over real artwork photos, soft dissolves,
shot lengths cut to the speaker's pauses. Usage: build-voice-reel.py CONFIG.json OUT_DIR
Writes OUT_DIR/video.mp4 (silent picture); subtitles and audio are added by ffmpeg after."""
import json, subprocess, sys
from PIL import Image

cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
W, H, FPS, XF = 1080, 1920, 30, cfg.get("dissolve", 0.5)
imgs = {k: Image.open(v).convert("RGB") for k, v in cfg["images"].items()}
UP = 4  # work on a 4x copy so sub-pixel pans stay smooth
big = {k: im.resize((im.width * UP, im.height * UP), Image.LANCZOS) for k, im in imgs.items()}

def ease(t): return t * t * (3 - 2 * t)
BOX = {k: cfg.get("content", {}).get(k, [0, 0, im.width, im.height]) for k, im in imgs.items()}
def rect(img, cx, cy, w):  # keep every frame inside the painted area (no paper edges)
    l, t, r, b = BOX[img]; w = min(w, r - l, (b - t) * 9 / 16); h = w * 16 / 9
    x0 = min(max(cx - w / 2, l), r - w); y0 = min(max(cy - h / 2, t), b - h)
    return (x0, y0, w)
def frame(shot, t):
    a = rect(shot["img"], *shot["from"]); b = rect(shot["img"], *shot["to"])
    hold = shot.get("hold", 0); dur = shot["end"] - shot["start"] + XF
    p = ease(min(max(t / max(dur - hold, 0.01), 0), 1))
    x, y, w = (a[i] + (b[i] - a[i]) * p for i in range(3)); h = w * 16 / 9
    box = tuple(v * UP for v in (x, y, x + w, y + h))
    return big[shot["img"]].resize((W, H), Image.LANCZOS, box=box)

shots = cfg["shots"]; total = cfg["duration"]
def local(i, t):  # each shot's clock starts when it begins to fade in
    return t - (shots[i]["start"] - XF if i else 0)
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                       "-pix_fmt", "yuv420p", f"{out}/video.mp4"], stdin=subprocess.PIPE)
for n in range(int(total * FPS)):
    t = n / FPS
    i = max(k for k, s in enumerate(shots) if s["start"] <= t)
    f = frame(shots[i], local(i, t))
    if i + 1 < len(shots) and t > shots[i + 1]["start"] - XF:  # soft dissolve into the next shot
        a = (t - (shots[i + 1]["start"] - XF)) / XF
        f = Image.blend(f, frame(shots[i + 1], local(i + 1, t)), a)
    ff.stdin.write(f.tobytes())
ff.stdin.close(); ff.wait()
