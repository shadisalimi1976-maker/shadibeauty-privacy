import json, numpy as np, wave
SC="/tmp/claude-0/s/617713573344/scratchpad"
SR=48000; T=138.32
ev=json.load(open(SC+"/sfx.json"))
rng=np.random.default_rng(1)
def envl(n,a,r):
    e=np.ones(n); ka=int(a*SR); kr=int(r*SR)
    e[:ka]=np.linspace(0,1,ka); e[-kr:]*=np.linspace(1,0,kr)**2; return e
def bp(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X[(f<lo)|(f>hi)]=0; return np.fft.irfft(X,len(x))
def whoosh(d=0.45,g=0.5):
    n=int(d*SR); x=rng.standard_normal(n); seg=8; out=np.zeros(n)
    for i in range(seg):
        a,b=i*n//seg,(i+1)*n//seg; c=300+2500*np.sin(np.pi*(i+.5)/seg); out[a:b]=bp(x[a:b],c*0.5,c*1.6)
    return out/np.abs(out).max()*np.sin(np.linspace(0,np.pi,n))**2*g
def pop(g=0.35):
    n=int(0.09*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*(900-5000*t)*t)*np.exp(-t*45)*g
def tick(g=0.25):
    n=int(0.04*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*2400*t)+rng.standard_normal(n)*0.3)*np.exp(-t*120)*g
def ding(g=0.3):
    n=int(0.9*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*1318*t)+0.5*np.sin(2*np.pi*1976*t)+0.25*np.sin(2*np.pi*2637*t))*np.exp(-t*5)*g
def slam(g=0.55):
    n=int(0.5*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*(90-60*t)*t)*np.exp(-t*9)+bp(rng.standard_normal(n),100,1500)*np.exp(-t*25)*0.6)*g
def zap(g=0.3):
    n=int(0.7*SR); t=np.arange(n)/SR
    return np.sin(2*np.pi*(400+1600*t)*t)*np.sin(np.pi*t/0.7)*0.6*g+bp(rng.standard_normal(n),3000,9000)*np.sin(np.pi*t/0.7)*0.2*g
def glitch(g=0.35):
    n=int(0.28*SR); x=np.sign(np.sin(2*np.pi*np.cumsum(rng.choice([180,420,960,60],n)/SR)))*(rng.random(n)>0.3)
    return bp(x.astype(float),100,6000)*envl(n,0.005,0.08)*g
def key(g=0.2):
    n=int(0.05*SR); t=np.arange(n)/SR; return bp(rng.standard_normal(n),1500,7000)*np.exp(-t*90)*g
K={"whoosh":lambda:whoosh(0.45,0.45),"whoosh_s":lambda:whoosh(0.28,0.28),"pop":pop,"tick":tick,"ding":ding,"slam":slam,"zap":zap,"glitch":glitch,"key":key,"swish":lambda:whoosh(0.3,0.3)}
N=int(T*SR); mix=np.zeros(N)
for t,k in ev:
    s=K[k](); i=int(max(0,t)*SR); j=min(N,i+len(s)); mix[i:j]+=s[:j-i]
pad=np.zeros(N); chords=[(220,277.2,329.6),(196,246.9,293.7),(174.6,220,261.6),(196,246.9,293.7)]
for ci in range(int(T/8)+1):
    a=int(ci*8*SR); b=min(N,int((ci+1)*8*SR)+SR); tc=np.arange(b-a)/SR
    for f in chords[ci%4]: pad[a:b]+=np.sin(2*np.pi*f*tc+np.sin(2*np.pi*0.2*tc))*np.sin(np.pi*np.clip(tc/9,0,1))
pad=pad/np.abs(pad).max()*0.06
tt=np.arange(N)/SR; pad*=np.where(tt>131.3,2.0,1.0)*np.clip((T-tt)/1.5,0,1)
out=np.clip(mix*0.8+pad,-1,1)
w=wave.open(SC+"/sfx.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()
