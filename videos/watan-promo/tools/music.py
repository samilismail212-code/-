# Original 120 BPM track, drop at 4.0s. Writes music.wav and sfx stems.
import numpy as np, wave, sys, os
SR=44100; BPM=120; B=60/BPM; DUR=21.0
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
N=int(SR*DUR); t=np.arange(N)/SR
def w(name,x):
    x=np.clip(x,-1,1); d=(x*32767).astype(np.int16)
    with wave.open(f"{out}/{name}.wav","wb") as f: f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes(d.tobytes())
def lp(x,a):  # one-pole lowpass, a in (0,1)
    y=np.empty_like(x); s=0.0
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
def lp_fast(x,cut):
    a=1-np.exp(-2*np.pi*cut/SR); 
    from numpy.lib.stride_tricks import sliding_window_view
    return lp(x,a)
def note(f): return 440*2**((f-69)/12)
rng=np.random.default_rng(7)
mix=np.zeros(N)
chords=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]  # Am F C G
bass=[45,41,36,43]
def place(sig,at,g=1.0):
    i=int(at*SR); j=min(N,i+len(sig)); mix[i:j]+=g*sig[:j-i]
def env(n,a,d): 
    e=np.ones(n); ai=int(a*SR); e[:ai]=np.linspace(0,1,ai) if ai else 1; e*=np.exp(-np.arange(n)/SR/d); return e
# pad (whole track), saw-ish via few harmonics
pad=np.zeros(N)
for bar in range(10):
    c=chords[bar%4]; s=int(bar*2*SR); e=min(N,s+int(2*SR)); tt=np.arange(e-s)/SR
    for m in c:
        f=note(m); 
        for h,g in [(1,1),(2,.35),(3,.15)]: pad[s:e]+=g*np.sin(2*np.pi*f*h*tt+h)*0.05
    x=np.minimum(1,np.minimum(tt/0.15,(2-tt)/0.15)); pad[s:e]*=x
padg=np.interp(t,[0,3.9,4.0,16,18,20,21],[0.6,1.0,0.8,0.8,1.0,0.2,0])
mix+=pad*padg
# kick
def kick():
    n=int(0.35*SR); tt=np.arange(n)/SR; f=45+110*np.exp(-tt*30)
    ph=2*np.pi*np.cumsum(f)/SR; return np.sin(ph)*np.exp(-tt*9)*0.9
K=kick()
for i in range(8,32): place(K,i*B)   # 4.0 .. 15.5
place(K,16.0,1.0)                     # logo hit
# clap on beats 2 & 4 after drop
def clap():
    n=int(0.25*SR); x=rng.standard_normal(n); x=x-lp_fast(x,900); return x*np.exp(-np.arange(n)/SR*22)*0.25
C=clap()
for i in range(8,32):
    if i%2==1: place(C,i*B)
# hats
def hat(g):
    n=int(0.06*SR); x=rng.standard_normal(n); x=x-lp_fast(x,6000); return x*np.exp(-np.arange(n)/SR*70)*g
for k in range(8,32*2):   # eighth notes, offbeats louder
    at=k*B/2
    if at<2.0: continue
    g=0.10 if k%2 else 0.04
    if at<4: g*=0.6
    if at>=16: break
    place(hat(g),at)
# bass on offbeat eighths after drop, sidechain feel
for i in range(8,32):
    bar=int(i*B//2); f=note(bass[bar%4]); n=int(0.24*SR); tt=np.arange(n)/SR
    sig=(np.sin(2*np.pi*f*tt)+0.3*np.sin(2*np.pi*2*f*tt))*np.minimum(1,tt/0.01)*np.exp(-tt*6)*0.35
    place(sig,i*B+B/2)
# stabs on downbeat of each bar after drop
for bar in range(2,8):
    c=chords[bar%4]; n=int(0.3*SR); tt=np.arange(n)/SR; sig=np.zeros(n)
    for m in c: sig+=np.sign(np.sin(2*np.pi*note(m+12)*tt))*0.03
    place(lp_fast(sig,2500)*np.exp(-tt*10),bar*2.0)
# riser 2.0 -> 3.875, then gap to drop
n=int(1.875*SR); tt=np.arange(n)/SR; x=rng.standard_normal(n)
rise=(lp_fast(x,4000)-lp_fast(x,300))*(tt/tt[-1])**2*0.25
place(rise,2.0)
# duck pad/riser just before drop for contrast
gap=(t>3.875)&(t<4.0); mix[gap]*=0.25
# master fade
mix*=np.interp(t,[0,18,20.5,21],[1,1,0.0,0])
w("music",mix*0.8)
# ---- SFX (separate stems; peaks measured when placing) ----
def save(name,x): w(name,x)
n=int(0.04*SR); x=rng.standard_normal(n); save("key",(x-lp_fast(x,2000))*np.exp(-np.arange(n)/SR*150)*0.5)
n=int(0.08*SR); tt=np.arange(n)/SR; save("click",(np.sin(2*np.pi*1800*tt)*0.4+(rng.standard_normal(n)-lp_fast(rng.standard_normal(n),3000))*0.3)*np.exp(-tt*60))
n=int(0.6*SR); tt=np.arange(n)/SR; x=rng.standard_normal(n); shape=np.exp(-((tt-0.4)/0.12)**2)
save("whoosh",(lp_fast(x,2500)-lp_fast(x,200))*shape*0.6)
n=int(0.9*SR); tt=np.arange(n)/SR; save("impact",np.sin(2*np.pi*(40+30*np.exp(-tt*8))*tt)*np.minimum(1,tt/0.003)*np.exp(-tt*4)*0.6)
n=int(0.5*SR); tt=np.arange(n)/SR; x=rng.standard_normal(n); save("swoosh_soft",(lp_fast(x,1500)-lp_fast(x,150))*np.exp(-((tt-0.25)/0.08)**2)*0.35)
print("ok")
