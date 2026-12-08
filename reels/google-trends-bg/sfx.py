import json, numpy as np, wave, sys
SR = 48000
rng = np.random.default_rng(7)
def env(n, tau): return np.exp(-np.arange(n) / (tau * SR))
def bp(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
def tick(pitch):  # soft mechanical counter tick
    n = int(0.03 * SR); x = bp(rng.standard_normal(n), 2500 * pitch, 6000 * pitch) * env(n, 0.004)
    t = np.arange(n) / SR; x += 0.4 * np.sin(2 * np.pi * 1800 * pitch * t) * env(n, 0.006)
    return 0.22 * x / np.abs(x).max()
def land():  # soft wooden "tok" as a number settles
    n = int(0.25 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 880 * t) * env(n, 0.05) + 0.5 * np.sin(2 * np.pi * 1320 * t) * env(n, 0.03)
    return 0.32 * x
def pop():  # bubbly pop
    n = int(0.18 * SR); t = np.arange(n) / SR
    f = 700 * np.exp(-t * 18) + 250; ph = 2 * np.pi * np.cumsum(f) / SR
    return 0.45 * np.sin(ph) * env(n, 0.04)
def whoosh(d=0.7):
    n = int(d * SR); x = bp(rng.standard_normal(n), 300, 3500)
    e = np.sin(np.pi * np.linspace(0, 1, n)) ** 2
    return 0.25 * x / np.abs(x).max() * e
def chime():
    n = int(1.8 * SR); t = np.arange(n) / SR; x = 0
    for f, a in [(1318.5, 1), (1975.5, .6), (2637, .35), (3951, .15)]: x = x + a * np.sin(2 * np.pi * f * t) * env(n, 0.5)
    return 0.22 * x * np.minimum(1, t / 0.005)
def title():
    w = whoosh(0.9); c = chime(); out = np.zeros(len(c) + int(0.5 * SR)); out[:len(w)] += w; out[int(0.5*SR):int(0.5*SR)+len(c)] += c * 0.8; return out

scene, extra = sys.argv[1], [float(x) for x in sys.argv[3:]]
d = json.load(open('events.json'))[scene]
buf = np.zeros(int((d['dur'] + 2) * SR))
def add(x, t):
    i = int(t * SR); buf[i:i + len(x)] += x[:len(buf) - i]
last = -1
for k, t in sorted(d['ev'], key=lambda e: e[1]):
    if k == 'tick':
        if t - last < 0.04: continue
        last = t; add(tick(rng.uniform(0.9, 1.15)), t)
    elif k == 'land': add(land(), t)
    elif k == 'pop': add(pop(), t)
    elif k == 'whoosh': add(whoosh(), max(0, t - 0.1))
    elif k == 'chime': add(chime(), t)
    elif k == 'title': add(title(), 0)
for t in extra: add(whoosh(), t - 0.1)
buf = buf[:int(d['dur'] * SR)]
fade = int(0.5 * SR); buf[-fade:] *= np.linspace(1, 0, fade)
buf = np.tanh(buf * 1.2) * 0.9
pcm = (buf * 32767).astype(np.int16)
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
