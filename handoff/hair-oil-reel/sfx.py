import numpy as np, wave
SR=48000; TOT=37.0
out=np.zeros(int(SR*TOT))
rng=np.random.default_rng(1)
def add(t,sig,g=1.0):
    i=int(t*SR); n=min(len(sig),len(out)-i); out[i:i+n]+=sig[:n]*g
def whoosh(d=0.4,rev=False):
    n=int(SR*d); x=rng.standard_normal(n)
    env=np.sin(np.linspace(0,np.pi,n))**2
    if rev: env=np.linspace(0,1,n)**2*np.exp(-np.linspace(0,0,n))
    # simple lowpass sweep via moving average of varying width
    y=np.convolve(x,np.ones(24)/24,'same')-np.convolve(x,np.ones(200)/200,'same')
    return y*env*0.5
def popf(f0=900,f1=500,d=0.07):
    n=int(SR*d); t=np.arange(n)/SR; f=np.linspace(f0,f1,n)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*45)*0.45
def ding(f=1320,d=0.5):
    t=np.arange(int(SR*d))/SR
    return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*f*2*t))*np.exp(-t*7)*0.22
def tick():
    t=np.arange(int(SR*0.012))/SR
    return rng.standard_normal(len(t))*np.exp(-t*500)*0.35
def thump():
    t=np.arange(int(SR*0.3))/SR
    return np.sin(2*np.pi*(70+60*np.exp(-t*20))*t)*np.exp(-t*12)*0.6
panels=[(1.2,3.45),(6.8,10.8),(10.8,13.55),(14.6,19.15),(19.3,27.2),(27.2,31.95),(32.0,34.0),(34.0,99)]
for a,b in panels:
    add(a,whoosh(0.45)); 
    if b<37: add(b-0.35,whoosh(0.35),0.6)
for t in [0.1,6.06]: add(t,thump())
for t in [1.35,1.5,2.24,2.6,4.06,7.3,7.5,10.24,10.84,11.0,11.96,12.1,14.26,16.24,17.0,18.08,19.66,19.98,21.18,22.9,24.2,25.74,27.26,32.1,32.84,34.1,34.9,35.9]:
    add(t,popf())
for t in [27.8,28.75,31.3,11.0]: add(t,ding())
for i in range(8): add(35.15+i*0.08,tick())
add(35.9,ding(1760,0.6))
for i in range(7): add(8.5+0.16*i+0.5,popf(1400,1100,0.04),0.5)
out=np.clip(out,-1,1)
w=wave.open('sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
