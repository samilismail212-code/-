import numpy as np, wave, json
SR=44100
def rd(p):
    f=wave.open(p); return np.frombuffer(f.readframes(f.getnframes()),np.int16)/32768.0
def peak(x):  # sample of max smoothed envelope (5ms window)
    k=int(.005*SR); e=np.convolve(np.abs(x),np.ones(k)/k,'same'); return int(np.argmax(e))
G=json.load(open('audio/grid.json')); T=lambda s:G['phase']+s*G['beat']/0.5
music=rd('audio/music.wav'); out=np.zeros(len(music)); log=[]
ev=[('key',T(2.25+i*.125),.30) for i in range(5)]+[('click',T(3.0),.40),('click',T(3.5),.45),('impact',T(4.0),.55),
    ('whoosh',T(9.75),.45),('swoosh_soft',T(11.0),.35),('swoosh_soft',T(12.0),.35),('swoosh_soft',T(13.0),.35)]
for name,at,g in ev:
    x=rd(f'audio/{name}.wav'); pk=peak(x); s=int(round(at*SR))-pk
    out[s:s+len(x)]+=g*x; log.append((name,round(at,4),f'peak@{pk/SR*1000:.1f}ms',f'starts {s/SR:.4f}'))
for l in log: print(*l)
m=music+out*0.55
m=m[:int(20.0*SR)]
d=(np.clip(m,-1,1)*32767).astype(np.int16)
with wave.open('audio/mix.wav','wb') as f: f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes(d.tobytes())
