import numpy as np, subprocess, re, wave, os
os.chdir("/tmp/claude-0/s/354003845626/scratchpad")
SR=48000; DUR=87.0; FPS=30
# ---------- 1. segments (jump cuts) ----------
out=subprocess.run(["ffmpeg","-i","audio.wav","-af","silencedetect=noise=-32dB:d=0.3","-f","null","-"],capture_output=True,text=True).stderr
ss=[float(x) for x in re.findall(r"silence_start: ([0-9.]+)",out)]; se=[float(x) for x in re.findall(r"silence_end: ([0-9.]+)",out)]
PAD=0.07
keep=[]; cur=0.0
for a,b in zip(ss,se):
    if a+PAD>cur+0.2: keep.append([cur,a+PAD])
    cur=max(cur,b-PAD)
keep.append([cur,86.4])   # drop trailing tail
# forced zoom-change points (no time removed)
forced=[5.6,15.1,20.1,32.0,33.9,34.8,35.6,42.0,49.3,57.4,63.3,69.6,74.2,80.3]
segs=[]
for a,b in keep:
    pts=[a]+[f for f in forced if a+0.6<f<b-0.6]+[b]
    segs+= [[x,y] for x,y in zip(pts,pts[1:])]
zooms=[]
for i,(a,b) in enumerate(segs):
    z=1.0 if i%2==0 else 1.18
    if a in (32.0,33.9,34.8,35.6,42.0,69.6): z=1.32   # big punch on key info
    zooms.append(z)
offs=[];t=0
for a,b in segs: offs.append(t); t+=b-a
OUTDUR=t
def M(s):  # source time -> output time
    for (a,b),o in zip(segs,offs):
        if s<a: return o
        if s<=b: return o+s-a
    return OUTDUR
print("segments",len(segs),"out dur",round(OUTDUR,2))
# ---------- 2. base video ----------
W0,H0=478,850
fc=[]
for i,((a,b),z) in enumerate(zip(segs,zooms)):
    w=int(W0/z)//2*2; h=int(H0/z)//2*2; x=(W0-w)//2; y=int(min(max(0.40*H0-h*0.42,0),H0-h))
    fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,crop={w}:{h}:{x}:{y},scale=1080:1920:flags=lanczos,setsar=1,fps={FPS}[v{i}];"
              f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={max(b-a-0.012,0)}:d=0.012[a{i}];")
fc.append("".join(f"[v{i}][a{i}]" for i in range(len(segs)))+f"concat=n={len(segs)}:v=1:a=1[cv][ca];"
          "[cv]eq=contrast=1.07:saturation=1.18:brightness=0.01,unsharp=5:5:0.6,vignette=PI/5[vout]")
open("build/fc.txt","w").write("".join(fc))
if not os.path.exists("build/base.mkv"): subprocess.run(["ffmpeg","-v","error","-y","-i","in.mp4","-filter_complex_script","build/fc.txt","-map","[vout]","-map","[ca]",
  "-c:v","libx264","-preset","medium","-crf","18","-c:a","pcm_s16le","-ar",str(SR),"build/base.mkv"],check=True)
# ---------- 3. music (original, synthesized) ----------
N=int((OUTDUR+1)*SR); tt=np.arange(N)/SR
bpm=104; beat=60/bpm; mus=np.zeros(N)
def env(n,atk,dec): e=np.exp(-np.arange(n)/SR/dec); a=int(atk*SR); e[:a]*=np.linspace(0,1,a) if a>0 else 1; return e
def add(sig,t0):
    i=int(t0*SR); 
    if i>=N: return
    j=min(N,i+len(sig)); mus[i:j]+=sig[:j-i]
kick_n=int(0.35*SR); kt=np.arange(kick_n)/SR
kick=np.sin(2*np.pi*(45*kt+ (110/18)*(1-np.exp(-18*kt))))*np.exp(-kt*9)
rng=np.random.default_rng(7)
clap=rng.standard_normal(int(0.2*SR))*env(int(0.2*SR),0.001,0.05)
hat=np.diff(rng.standard_normal(int(0.05*SR)+1))*env(int(0.05*SR),0,0.012)
chords=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]  # Am F C G
f=lambda m:440*2**((m-69)/12)
nb=int(OUTDUR/beat)+2
for k in range(nb):
    t0=k*beat
    if k%4 in (0,2) or (k%8==7): add(kick*0.9,t0)
    if k%4 in (1,3): add(clap*0.35,t0)
    add(hat*0.25,t0+beat/2); add(hat*0.12,t0)
    ch=chords[(k//4)%4]
    # pluck arpeggio 8ths
    for s in range(2):
        m=ch[(k*2+s)%3]+12; n=int(0.4*SR); pt=np.arange(n)/SR
        pl=(np.sin(2*np.pi*f(m)*pt)+0.3*np.sin(4*np.pi*f(m)*pt))*np.exp(-pt*9)
        add(pl*0.16,t0+s*beat/2)
    if k%4==0:  # pad + bass
        n=int(4*beat*SR); pt=np.arange(n)/SR; e=np.minimum(1,pt/0.3)*np.minimum(1,(4*beat-pt)/0.3)
        pad=sum(np.sin(2*np.pi*f(m)*pt+0.3*np.sin(2*np.pi*0.5*pt)) for m in ch)*e*0.05
        bass=np.tanh(2*np.sin(2*np.pi*f(ch[0]-24)*pt))*e*0.18
        add(pad+bass,t0)
mus*=np.minimum(1,tt/1.0); fo=int(2*SR); mus[-fo:]*=np.linspace(1,0,fo)
mus=mus/np.max(np.abs(mus))*0.9
# ---------- 4. SFX ----------
sfx=np.zeros(N)
def whoosh(t0,d=0.45):
    n=int(d*SR); x=rng.standard_normal(n); 
    # moving resonant-ish filter by cumulative smoothing with varying alpha
    a=np.linspace(0.02,0.35,n); y=np.zeros(n); acc=0
    for i in range(n): acc+=a[i]*(x[i]-acc); y[i]=acc
    e=np.sin(np.pi*np.arange(n)/n)**2
    i=int(t0*SR); j=min(N,i+n); sfx[i:j]+=(y*e*1.2)[:j-i]
def pop(t0,fr=880):
    n=int(0.12*SR); pt=np.arange(n)/SR; s=np.sin(2*np.pi*(fr*pt+fr*2*pt*pt*4))*np.exp(-pt*35)*0.5
    i=int(t0*SR); j=min(N,i+n); sfx[i:j]+=s[:j-i]
EV={}  # graphic events in output time (filled below, shared with ASS)
# ---------- 5. ASS ----------
def ts(x): x=max(0,x); h=int(x//3600); m=int(x%3600//60); s=x%60; return f"{h}:{m:02d}:{s:05.2f}"
YEL="&H0033D4FF&"; WHT="&H00FFFFFF&"; RED="&H003838E8&"; GRN="&H0066D36A&"
caps=[(0.0,1.9,"مرحباً بكم، كيف حالكم؟"),(2.1,5.5,"في هذا الفيديو نتكلم عن {Y}مبادرة وطن"),
(5.6,8.3,"ونشرح لكم {Y}كل التفاصيل"),(8.6,12.5,"التسجيل فقط {Y}من خلال حسابك"),
(12.6,15.0,"على منصة {Y}مبادرة وطن"),(15.1,19.8,"ومن خلالها تقدر {Y}تحصل على سكن"),
(20.1,23.9,"لا يوجد {Y}إرجاء أو انتظار"),(24.2,28.2,"{Y}الفئات المشمولة {W}بالمبادرة"),
(28.5,31.9,"في المجموعة الأولى"),(32.0,33.8,"{Y}الأيتام"),(33.9,34.7,"{Y}المطلقات"),(34.8,35.5,"{Y}الأرامل"),
(35.6,38.5,"المشمولين {Y}بالرعاية الاجتماعية"),(38.6,41.9,"يعني الفئات الاجتماعية {Y}بالدرجة الأولى"),
(42.0,47.7,"وكذلك {Y}ذوو السجناء السياسيين"),(49.3,53.1,"ويجب {Y}الالتزام بالشروط"),
(53.4,57.0,"وبعدها ننتقل {Y}للمنطقة"),(57.4,63.0,"والعراق يتقدم {Y}بأشياء كثيرة"),
(63.3,66.0,"ولازم نتذكر {Y}كل الشروط"),(66.4,69.4,"وطبعاً {Y}الكل سيشارك"),
(69.6,74.0,"في كل محافظة {Y}توزيع أراضٍ"),(74.2,79.0,"وقالوا {Y}يمكن التسجيل على السكن")]
def split_words(text,maxw=3):
    # tokens keep colour markers
    toks=[];col="W"
    for part in re.split(r"(\{[YW]\})",text):
        if part in ("{Y}","{W}"): col=part[1]; continue
        for w in part.split(): toks.append((w,col))
    groups=[toks[i:i+maxw] for i in range(0,len(toks),maxw)]
    if len(groups)>1 and len(groups[-1])==1: last=groups.pop(); groups[-1]=groups[-1]+last
    return groups
ev=[]
for a,b,text in caps:
    oa,ob=M(a),M(b); gs=split_words(text); L=[sum(len(w) for w,_ in g) for g in gs]; tot=sum(L); t=oa
    for g,l in zip(gs,L):
        d=(ob-oa)*l/tot; 
        s="".join(("{\\c%s}"%(YEL if c=="Y" else WHT))+w+" " for w,c in g).strip()
        ev.append(f"Dialogue: 2,{ts(t)},{ts(t+d)},Cap,,0,0,0,,{{\\fscx70\\fscy70\\t(0,90,\\fscx112\\fscy112)\\t(90,170,\\fscx100\\fscy100)}}{s}")
        t+=d
# graphics
def rect(t0,t1,x1,y1,x2,y2,col,layer=5,alpha="&H00&",reveal=True):
    cx=(x1+x2)//2
    rv=f"\\clip({cx},0,{cx},1920)\\t(0,200,\\clip(0,0,1080,1920))" if reveal else ""
    ev.append(f"Dialogue: {layer},{ts(t0)},{ts(t1)},Box,,0,0,0,,{{\\an7\\pos(0,0)\\1c{col}\\1a{alpha}\\bord0\\shad0{rv}\\fad(0,200)\\p1}}m {x1} {y1} l {x2} {y1} l {x2} {y2} l {x1} {y2}{{\\p0}}")
def banner(t0,t1,text,y=300,col=RED,size=84,layer=5):
    w=min(1000,int(size*0.62*len(text))+140)
    rect(t0,t1,540-w//2,y-int(size*0.95),540+w//2,y+int(size*0.95),col,layer)
    ev.append(f"Dialogue: {layer+1},{ts(t0+0.12)},{ts(t1)},Ban,,0,0,0,,{{\\an5\\pos(540,{y})\\fs{size}\\fad(120,200)\\t(0,150,\\fscx108\\fscy108)\\t(150,250,\\fscx100\\fscy100)}}{text}")
    whoosh(max(t0-0.15,0))
# Hook
h0,h1=0.0,M(5.5)
rect(0.05,h1,90,120,990,400,RED)
ev.append(f"Dialogue: 6,{ts(0.2)},{ts(h1)},Ban,,0,0,0,,{{\\an5\\pos(540,225)\\fs150\\fad(150,250)\\fscx60\\fscy60\\t(0,200,\\fscx110\\fscy110)\\t(200,300,\\fscx100\\fscy100)}}مبادرة وطن")
ev.append(f"Dialogue: 6,{ts(0.6)},{ts(h1)},Ban,,0,0,0,,{{\\an5\\pos(540,340)\\fs60\\1c{YEL}\\fad(200,250)}}كل ما تحتاج تعرفه")
whoosh(0.0); pop(0.25,700)
banner(M(8.6),M(15.0),"سجّل من حسابك",y=280,col=GRN)
banner(M(15.1),M(19.8),"فرصة للحصول على سكن",y=280)
# Eligible groups card
c0,c1=M(24.2),M(47.9)
ev.append(f"Dialogue: 5,{ts(c0)},{ts(c1)},Box,,0,0,0,,{{\\an7\\pos(0,0)\\1c&H000000&\\1a&H50&\\fad(200,250)\\p1}}m 50 110 l 1030 110 l 1030 440 l 50 440{{\\p0}}")
ev.append(f"Dialogue: 6,{ts(c0)},{ts(c1)},Ban,,0,0,0,,{{\\an5\\pos(540,185)\\fs70\\1c{YEL}\\fad(200,250)}}الفئات المشمولة")
whoosh(c0-0.15)
items=[(32.0,"الأيتام"),(33.9,"المطلقات"),(34.8,"الأرامل"),(35.6,"الرعاية الاجتماعية"),(42.0,"ذوو السجناء السياسيين")]
for k,(s,name) in enumerate(items):
    t0=M(s); t1=M(items[k+1][0]) if k+1<len(items) else c1
    ev.append(f"Dialogue: 7,{ts(t0)},{ts(t1)},Ban,,0,0,0,,{{\\an5\\pos(540,345)\\fs100\\fscx40\\fscy40\\t(0,120,\\fscx115\\fscy115)\\t(120,200,\\fscx100\\fscy100)}}✔ {name}")
    pop(t0,700+k*120)
banner(M(49.3),M(57.0),"الشروط مهمة!",y=280,col=RED)
banner(M(63.3),M(66.2),"تذكّر الشروط",y=280,col=RED)
banner(M(69.6),M(74.1),"توزيع أراضٍ في كل المحافظات",y=280,col=GRN,size=64)
# End CTA
e0=M(79.5); e1=OUTDUR
rect(e0,e1,140,1255,940,1445,RED)
ev.append(f"Dialogue: 6,{ts(e0+0.15)},{ts(e1)},Ban,,0,0,0,,{{\\an5\\pos(540,1350)\\fs80\\t(0,150,\\fscx110\\fscy110)\\t(150,250,\\fscx100\\fscy100)\\t(600,800,\\fscx106\\fscy106)\\t(800,1000,\\fscx100\\fscy100)}}شارك الفيديو")
ev.append(f"Dialogue: 6,{ts(e0+0.5)},{ts(e1)},Ban,,0,0,0,,{{\\an5\\pos(540,1500)\\fs60\\1c{YEL}\\fad(200,0)}}واشترك بالقناة")
whoosh(e0-0.15); pop(e0+0.5,1100)
# progress bar (stepped every 0.25s)
st=0.0
while st<OUTDUR:
    w=int(1080*min(1,(st+0.25)/OUTDUR))
    ev.append(f"Dialogue: 9,{ts(st)},{ts(min(st+0.25,OUTDUR))},Box,,0,0,0,,{{\\an7\\pos(0,1900)\\1c{YEL}\\p1}}m 0 0 l {w} 0 l {w} 20 l 0 20{{\\p0}}"); st+=0.25
hdr=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Noto Kufi Arabic,94,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,7,4,2,60,60,430,1
Style: Ban,Noto Kufi Arabic,74,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,3,2,5,40,40,40,1
Style: Box,Noto Kufi Arabic,20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open("build/edit.ass","w").write(hdr+"\n".join(ev)+"\n")
def wav(name,x):
    x=np.clip(x,-1,1); d=(x*32767).astype(np.int16)
    with wave.open(name,"wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())
wav("build/music.wav",mus[:int(OUTDUR*SR)]); wav("build/sfx.wav",sfx[:int(OUTDUR*SR)]*0.8)
# ---------- 6. final mix + render ----------
afc=("[0:a]highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=80,loudnorm=I=-16:TP=-1.5:LRA=9,asplit=2[voice][sc];"
     "[1:a]volume=0.32[mus];[mus][sc]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=350[duck];"
     "[2:a]volume=0.7[fx];[voice][duck][fx]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.95[aout];"
     "[0:v]ass=build/edit.ass[vout]")
subprocess.run(["ffmpeg","-v","error","-y","-i","build/base.mkv","-i","build/music.wav","-i","build/sfx.wav","-filter_complex",afc,
  "-map","[vout]","-map","[aout]","-c:v","libx264","-preset","slow","-crf","19","-pix_fmt","yuv420p","-profile:v","high",
  "-c:a","aac","-b:a","192k","-ar",str(SR),"-movflags","+faststart","/home/user/-/output/mubadarat_watan_edit.mp4"],check=True)
print("done")
