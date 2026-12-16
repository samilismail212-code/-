# Documentary / report-style edit of the same clip
import numpy as np, subprocess, re, wave, os
os.chdir("/tmp/claude-0/s/354003845626/scratchpad")
SR=48000; FPS=30
# ---- natural pacing: only drop pauses > 0.5s ----
out=subprocess.run(["ffmpeg","-i","audio.wav","-af","silencedetect=noise=-32dB:d=0.5","-f","null","-"],capture_output=True,text=True).stderr
ss=[float(x) for x in re.findall(r"silence_start: ([0-9.]+)",out)]; se=[float(x) for x in re.findall(r"silence_end: ([0-9.]+)",out)]
PAD=0.15; segs=[]; cur=0.0
for a,b in zip(ss,se):
    if a+PAD>cur+0.3: segs.append([cur,a+PAD])
    cur=max(cur,b-PAD)
segs.append([cur,86.4])
offs=[];t=0
for a,b in segs: offs.append(t); t+=b-a
BODY=t; INTRO=0.0; TAIL=3.0; OUTDUR=BODY+TAIL
def M(s):
    for (a,b),o in zip(segs,offs):
        if s<a: return o
        if s<=b: return o+s-a
    return BODY
print(len(segs),"segments, body",round(BODY,2))
# ---- video: slow continuous push-in per segment, filmic grade, grain ----
fc=[]
for i,(a,b) in enumerate(segs):
    d=b-a; z0=1.02 if i%2==0 else 1.10; z1=z0+0.05   # gentle drift, alternating framing
    fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS,fps={FPS},scale=w='trunc(1080*({z0}+({z1}-{z0})*t/{d:.3f})/2)*2':h=-2:eval=frame:flags=lanczos,"
              f"crop=1080:1920:(iw-1080)/2:(ih-1920)*0.38,setsar=1[v{i}];"
              f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={max(d-0.03,0):.3f}:d=0.03[a{i}];")
fc.append("".join(f"[v{i}][a{i}]" for i in range(len(segs)))+f"concat=n={len(segs)}:v=1:a=1[cv][ca];"
  f"[cv]tpad=stop_mode=clone:stop_duration={TAIL},"
  "curves=master='0/0.04 0.25/0.22 0.5/0.5 0.75/0.78 1/0.96',eq=saturation=0.82:contrast=1.04,"
  "colorbalance=rs=0.03:bs=-0.02:rh=0.02:bh=-0.03,unsharp=3:3:0.4,noise=alls=7:allf=t,vignette=PI/4.5,"
  f"fade=t=in:st=0:d=0.6,fade=t=out:st={BODY-0.4:.3f}:d=0.8[vout];[ca]apad=pad_dur={TAIL}[aout]")
open("build/fc2.txt","w").write("".join(fc))
if not os.path.exists("build/base2.mkv"): subprocess.run(["ffmpeg","-v","error","-y","-i","in.mp4","-filter_complex_script","build/fc2.txt","-map","[vout]","-map","[aout]",
  "-c:v","libx264","-preset","medium","-crf","18","-c:a","pcm_s16le","-ar",str(SR),"build/base2.mkv"],check=True)
# ---- ambient documentary score: slow piano + low drone (original, synthesized) ----
N=int((OUTDUR+1)*SR); tt=np.arange(N)/SR; mus=np.zeros(N); rng=np.random.default_rng(3)
f=lambda m:440*2**((m-69)/12)
def add(sig,t0):
    i=int(t0*SR); j=min(N,i+len(sig))
    if i<N: mus[i:j]+=sig[:j-i]
prog=[[45,57,60,64],[41,53,57,60],[48,55,60,64],[43,55,59,62]]  # Am F C G, slow
bar=4.0
for k in range(int(OUTDUR/bar)+1):
    ch=prog[k%4]; n=int(bar*1.6*SR); pt=np.arange(n)/SR
    e=np.minimum(1,pt/1.2)*np.exp(-pt/3.5)
    drone=sum(np.sin(2*np.pi*f(m-12)*pt+0.2*np.sin(2*np.pi*0.2*pt)) for m in ch[:2])*e*0.06
    add(drone,k*bar)
    for s,m in enumerate([ch[1]+12,ch[3]+12,ch[2]+12,ch[3]+12]):  # sparse piano-like notes
        if (k+s)%3==2: continue
        n2=int(2.5*SR); p2=np.arange(n2)/SR
        note=(np.sin(2*np.pi*f(m)*p2)+0.4*np.sin(4*np.pi*f(m)*p2)*np.exp(-p2*3)+0.15*np.sin(6*np.pi*f(m)*p2)*np.exp(-p2*5))*np.exp(-p2*1.6)
        note[:int(0.004*SR)]*=np.linspace(0,1,int(0.004*SR))
        add(note*0.09,k*bar+s*1.0+0.02*rng.standard_normal())
# simple reverb: a few decaying echoes
rev=mus.copy()
for dly,g in [(0.031,0.5),(0.047,0.45),(0.073,0.4),(0.113,0.32),(0.17,0.25),(0.26,0.18)]:
    d=int(dly*SR); rev[d:]+=mus[:-d]*g
mus=rev; mus*=np.minimum(1,tt/2.0); fo=int(3*SR); mus[-fo:]*=np.linspace(1,0,fo)
mus=mus/np.max(np.abs(mus))*0.8
with wave.open("build/music2.wav","wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mus[:int(OUTDUR*SR)],-1,1)*32767).astype(np.int16).tobytes())
# ---- ASS: sober captions, lower third, chapters, data panel ----
def ts(x): x=max(0,x); return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
caps=[(0.0,1.9,"مرحباً بكم، كيف حالكم؟"),(2.1,5.5,"في هذا الفيديو نتكلم عن مبادرة وطن"),
(5.6,8.3,"ونشرح لكم كل التفاصيل"),(8.6,12.5,"التسجيل فقط من خلال حسابك"),(12.6,15.0,"على منصة مبادرة وطن"),
(15.1,19.8,"ومن خلالها تقدر تحصل على سكن"),(20.1,23.9,"لا يوجد إرجاء أو انتظار"),(24.2,28.2,"الفئات المشمولة بالمبادرة"),
(28.5,31.9,"في المجموعة الأولى"),(32.0,35.5,"الأيتام، المطلقات، الأرامل"),(35.6,38.5,"المشمولين بالرعاية الاجتماعية"),
(38.6,41.9,"يعني الفئات الاجتماعية بالدرجة الأولى"),(42.0,47.7,"وكذلك ذوو السجناء السياسيين"),(49.3,53.1,"ويجب الالتزام بالشروط"),
(53.4,57.0,"وبعدها ننتقل للمنطقة"),(57.4,63.0,"والعراق يتقدم بأشياء كثيرة"),(63.3,66.0,"ولازم نتذكر كل الشروط"),
(66.4,69.4,"وطبعاً الكل سيشارك"),(69.6,74.0,"في كل محافظة توزيع أراضٍ"),(74.2,79.0,"وقالوا يمكن التسجيل على السكن")]
ev=[]
for a,b,text in caps:
    oa,ob=M(a),M(b)
    ev.append(f"Dialogue: 3,{ts(oa)},{ts(ob)},Sub,,0,0,0,,{{\\fad(120,120)}}{text}")
def rect(t0,t1,x1,y1,x2,y2,col="&HFFFFFF&",a="&H00&",layer=4,fad="250,250"):
    ev.append(f"Dialogue: {layer},{ts(t0)},{ts(t1)},Box,,0,0,0,,{{\\an7\\pos(0,0)\\1c{col}\\1a{a}\\fad({fad})\\p1}}m {x1} {y1} l {x2} {y1} l {x2} {y2} l {x1} {y2}{{\\p0}}")
def line_reveal(t0,t1,x1,x2,y,col="&HFFFFFF&",th=3,layer=5):  # grows right->left (RTL)
    ev.append(f"Dialogue: {layer},{ts(t0)},{ts(t1)},Box,,0,0,0,,{{\\an7\\pos(0,0)\\1c{col}\\clip({x2},0,{x2},1920)\\t(0,500,\\clip({x1},0,{x2},1920))\\fad(0,250)\\p1}}m {x1} {y} l {x2} {y} l {x2} {y+th} l {x1} {y+th}{{\\p0}}")
def txt(t0,t1,x,y,s,size,style="Lbl",an=9,col="&HFFFFFF&",fad="300,250",layer=6,extra=""):
    ev.append(f"Dialogue: {layer},{ts(t0)},{ts(t1)},{style},,0,0,0,,{{\\an{an}\\pos({x},{y})\\fs{size}\\1c{col}\\fad({fad}){extra}}}{s}")
ACC="&H3AB0E8&"  # muted amber accent (BGR)
# persistent bug (top right)
txt(0.8,BODY,1020,70,"مبادرة وطن  |  شرح",34,col="&HDDDDDD&",fad="600,400")
rect(0.8,BODY,1028,72,1032,112,ACC,layer=6,fad="600,400")
# opening lower third
lt0,lt1=M(0.4),M(8.2)
rect(lt0,lt1,0,1180,1080,1400,"&H000000&","&H70&",layer=4)
line_reveal(lt0,lt1,120,1010,1215,ACC,4)
txt(lt0+0.3,lt1,1000,1235,"مبادرة وطن",78,style="LblB")
txt(lt0+0.6,lt1,1000,1335,"آلية التسجيل والفئات المشمولة",42,col="&HCCCCCC&")
# chapter markers
chapters=[(8.6,"٠١","التسجيل"),(24.2,"٠٢","الفئات المشمولة"),(49.3,"٠٣","الشروط"),(69.6,"٠٤","توزيع الأراضي")]
for s,num,name in chapters:
    c0=M(s); c1=c0+3.2
    txt(c0,c1,1000,200,num,64,style="LblB",col=ACC)
    line_reveal(c0+0.1,c1,700,1000,282,"&HFFFFFF&",2)
    txt(c0+0.25,c1,1000,300,name,48)
# data panel: eligible groups (appear as he names them)
p0,p1=M(31.6),M(48.0)
rect(p0,p1,60,140,700,640,"&H000000&","&H60&",layer=4)
line_reveal(p0,p1,60,700,140,ACC,4)
txt(p0+0.2,p1,670,175,"الفئات المشمولة — حسب المتحدث",36,col="&HBBBBBB&")
items=[(32.0,"الأيتام"),(33.9,"المطلقات"),(34.8,"الأرامل"),(35.6,"المشمولون بالرعاية الاجتماعية"),(42.0,"ذوو السجناء السياسيين")]
for k,(s,name) in enumerate(items):
    y=255+k*74
    rect(M(s),p1,655,y+12,670,y+27,ACC,layer=6)
    txt(M(s),p1,630,y,name,44,fad="350,250")
    if k<4: rect(M(s),p1,110,y+62,670,y+63,"&HFFFFFF&","&HB0&",layer=5)
# condition note + land note in same sober style
for s,e,head,body in [(49.3,57.0,"ملاحظة","يجب استيفاء شروط المبادرة قبل التسجيل"),(69.6,74.1,"النطاق","توزيع أراضٍ في جميع المحافظات")]:
    a0,a1=M(s)+0.4,M(e)
    rect(a0,a1,60,380,1020,560,"&H000000&","&H60&",layer=4)
    rect(a0,a1,1012,380,1020,560,ACC,layer=5)
    txt(a0+0.15,a1,985,400,head,36,col=ACC)
    txt(a0+0.3,a1,985,455,body,46)
# closing card on black
c0=BODY+0.3
txt(c0,OUTDUR,540,880,"للتفاصيل الرسمية والشروط الكاملة",52,an=5,style="LblB",fad="500,400")
txt(c0+0.4,OUTDUR,540,970,"راجع المنصة الرسمية لمبادرة وطن",42,an=5,col="&HBBBBBB&",fad="500,400")
line_reveal(c0+0.2,OUTDUR,340,740,1040,ACC,3)
hdr="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Noto Sans Arabic,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,0,0,0,0,100,100,0,0,1,0,3,2,90,90,330,1
Style: Lbl,Noto Sans Arabic,44,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,0,2,9,0,0,0,1
Style: LblB,Noto Kufi Arabic,60,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,0,2,9,0,0,0,1
Style: Box,Noto Sans Arabic,20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open("build/edit2.ass","w").write(hdr+"\n".join(ev)+"\n")
afc=("[0:a]highpass=f=70,afftdn=nf=-30,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-1.5:LRA=10,asplit=2[voice][sc];"
     "[1:a]volume=0.22,lowpass=f=6000[mus];[mus][sc]sidechaincompress=threshold=0.04:ratio=5:attack=60:release=600[duck];"
     "[voice][duck]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[aout];[0:v]ass=build/edit2.ass[vout]")
subprocess.run(["ffmpeg","-v","error","-y","-i","build/base2.mkv","-i","build/music2.wav","-filter_complex",afc,
  "-map","[vout]","-map","[aout]","-c:v","libx264","-preset","slow","-crf","25","-pix_fmt","yuv420p","-tune","grain",
  "-c:a","aac","-b:a","192k","-movflags","+faststart","/home/user/-/output/mubadarat_watan_documentary.mp4"],check=True)
print("done")
