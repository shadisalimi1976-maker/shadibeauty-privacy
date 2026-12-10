#!/usr/bin/env python3
"""Build one biography reel for @artdxb1975 with Shadi's edit rules (10 Dec 2026).

- Every image fills the whole 9:16 frame. No small framed picture, no blurred background.
- Each image gets one slow move that travels across the whole work
  (wide work: pan left to right, tall work: pan top to bottom, square-ish: slow push-in).
- Soft dissolves between shots.
- Shot length follows Shadi's recorded voice: one shot per spoken line.
  With --voice, the line breaks are found from the pauses in her recording.
  Without it, each shot is timed from the word count of its line (a timing guide for recording).
- Only on-screen text: name + years on the portrait shot.

usage:
  python3 build-bio-reel.py MANIFEST.json OUT.mp4 [--voice voice.m4a] [--music music.mp3]

Manifest:
{
  "name": "Hossein Zenderoudi", "years": "b. 1937", "name_shot": 2,
  "shots": [
    {"image": "img/01.jpg", "line": "Letters that stopped being words.", "move": "auto"},
    ...
  ]
}
Optional "label": shorter on-screen name; "label_box": true puts a soft dark band behind it (light works).
Optional "durations": [2.3, 3.6, ...] fixes each shot length by hand.
move: auto | pan_lr | pan_rl | pan_tb | pan_bt | push | pull
"""
import json, os, re, subprocess, sys, tempfile

W, H, FPS, XF = 1080, 1920, 30, 0.6
FONT = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
FONTI = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"


def run(cmd):
    subprocess.run(cmd, check=True)


def probe_size(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height", "-of", "csv=p=0", path],
                         capture_output=True, text=True, check=True).stdout.strip()
    w, h = out.split(",")[:2]
    return int(w), int(h)


def duration(path):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", path], capture_output=True, text=True,
                                check=True).stdout.strip())


def estimate_durations(lines):
    # about 2.6 spoken words a second, plus a breath between lines
    return [max(2.4, len(l.split()) / 3.0 + 0.5) for l in lines]


def voice_durations(voice, n):
    """Split the recording at its n-1 longest pauses."""
    total = duration(voice)
    log = subprocess.run(["ffmpeg", "-i", voice, "-af", "silencedetect=n=-38dB:d=0.25", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    gaps = [(e - s, (s + e) / 2) for s, e in zip(starts, ends) if 0.3 < s and e < total - 0.3]
    if len(gaps) < n - 1:
        sys.exit(f"Found only {len(gaps)} pauses in the voice, need {n - 1}. Leave a short breath between lines.")
    cuts = sorted(m for _, m in sorted(gaps, reverse=True)[:n - 1])
    bounds = [0.0] + cuts + [total + 0.8]
    return [bounds[i + 1] - bounds[i] for i in range(n)]


def shot_clip(img, dur, move, out, label=None, box=False):
    iw, ih = probe_size(img)
    # work at 2x and scale down at the end: smooth sub-pixel motion
    SW, SH = W * 2, H * 2
    ar, far = iw / ih, W / H
    if move == "auto":
        move = "pan_lr" if ar > far * 1.25 else "pan_tb" if ar < far * 0.8 else "push"
    if move in ("pan_lr", "pan_rl", "pan_tb", "pan_bt"):
        if ar >= far:  # cover by height
            sc = f"scale=-2:{SH}"
        else:
            sc = f"scale={SW}:-2"
        p = f"(t/{dur:.3f})"
        ease = f"(0.5-0.5*cos(PI*{p}))"
        x = {"pan_lr": f"(iw-{SW})*{ease}", "pan_rl": f"(iw-{SW})*(1-{ease})"}.get(move, f"(iw-{SW})/2")
        y = {"pan_tb": f"(ih-{SH})*{ease}", "pan_bt": f"(ih-{SH})*(1-{ease})"}.get(move, f"(ih-{SH})/2")
        vf = f"{sc},crop={SW}:{SH}:x='{x}':y='{y}'"
    else:
        # push/pull: cover the frame, then zoom 1.00 -> 1.10 (or back) about the centre
        sc = f"scale={SW}:{SH}:force_original_aspect_ratio=increase,crop={SW}:{SH}"
        z = f"(1+0.10*(t/{dur:.3f}))" if move == "push" else f"(1.10-0.10*(t/{dur:.3f}))"
        vf = (f"{sc},scale=w='{SW}*{z}':h='{SH}*{z}':eval=frame,"
              f"crop={SW}:{SH}:x='(iw-{SW})/2':y='(ih-{SH})/2'")
    vf += f",scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=yuv420p"
    if label:
        name, years = label
        if box:  # light artwork: a soft dark band so the white name stays readable
            vf += ",drawbox=x=0:y=ih*0.77:w=iw:h=ih*0.115:color=black@0.38:t=fill"
        vf += (f",drawtext=fontfile={FONT}:text='{name}':fontcolor=0xF3EEE4:fontsize=74:"
               f"x=(w-tw)/2:y=h*0.80:alpha='min(1,max(0,(t-0.4)/0.6))':"
               f"shadowcolor=black@0.75:shadowx=2:shadowy=2,"
               f"drawtext=fontfile={FONTI}:text='{years}':fontcolor=0xC9A96E:fontsize=46:"
               f"x=(w-tw)/2:y=h*0.80+92:alpha='min(1,max(0,(t-0.6)/0.6))':"
               f"shadowcolor=black@0.75:shadowx=2:shadowy=2")
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.3f}",
         "-i", img, "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "17", out])


def main():
    args = sys.argv[1:]
    voice = music = None
    if "--voice" in args:
        i = args.index("--voice"); voice = args[i + 1]; del args[i:i + 2]
    if "--music" in args:
        i = args.index("--music"); music = args[i + 1]; del args[i:i + 2]
    manifest, out = args
    m = json.load(open(manifest))
    base = os.path.dirname(os.path.abspath(manifest))
    if not voice and m.get("voice"):
        voice = os.path.join(os.path.dirname(os.path.abspath(__file__)), m["voice"])
    shots = m["shots"]
    lines = [s["line"] for s in shots]
    if m.get("durations"):  # fixed shot lengths, e.g. from a voice track already mixed with music
        durs = m["durations"]
    elif voice:
        durs = voice_durations(voice, len(shots))
    else:
        durs = estimate_durations(lines)
    # each clip is longer by the dissolve so the cut points land where the line changes
    tmp = tempfile.mkdtemp(prefix="bio-")
    clips = []
    for i, (s, d) in enumerate(zip(shots, durs)):
        c = os.path.join(tmp, f"c{i}.mp4")
        clen = d + (XF if i < len(shots) - 1 else 0)
        label = (m.get("label", m["name"]), m["years"]) if i == m.get("name_shot", 2) else None
        shot_clip(os.path.join(base, s["image"]), clen, s.get("move", "auto"), c, label,
                  box=bool(label and m.get("label_box")))
        clips.append((c, clen))
    # dissolve chain
    inputs, fc, prev, t = [], [], "0:v", 0.0
    for i, (c, clen) in enumerate(clips):
        inputs += ["-i", c]
    for i in range(1, len(clips)):
        t += durs[i - 1]
        lab = f"v{i}"
        fc.append(f"[{prev}][{i}:v]xfade=transition=fade:duration={XF}:offset={t:.3f}[{lab}]")
        prev = lab
    total = sum(durs)
    fc.append(f"[{prev}]fade=t=in:st=0:d=0.4,fade=t=out:st={total - 0.7:.3f}:d=0.7[vout]")
    cmd = ["ffmpeg", "-v", "error", "-y"] + inputs
    amap = []
    if voice or music:
        ai = len(clips)
        if voice:
            cmd += ["-i", voice]
        if music:
            cmd += ["-stream_loop", "-1", "-i", music]
        if voice and music:
            fc.append(f"[{ai + 1}:a]volume=0.18,afade=t=in:d=0.5,afade=t=out:st={total - 1.2:.3f}:d=1.2[mb];"
                      f"[{ai}:a]apad[vo];[vo][mb]amix=inputs=2:duration=longest:normalize=0[aout]")
        elif voice:
            fc.append(f"[{ai}:a]apad[aout]")
        else:
            fc.append(f"[{ai}:a]afade=t=in:d=0.5,afade=t=out:st={total - 1.2:.3f}:d=1.2[aout]")
        amap = ["-map", "[aout]", "-c:a", "aac", "-b:a", "192k"]
    cmd += ["-filter_complex", ";".join(fc), "-map", "[vout]"] + amap + [
        "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    run(cmd)
    print(f"{out}: {total:.1f} s")
    acc = 0.0
    for i, (l, d) in enumerate(zip(lines, durs), 1):
        print(f"  {i}. {acc:5.1f}-{acc + d:5.1f} s  {l}")
        acc += d


if __name__ == "__main__":
    main()
