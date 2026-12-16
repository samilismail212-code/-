# Brain-rot soundtrack: 150 BPM chiptune trap + original SFX + chopped source voice.
import numpy as np, scipy.io.wavfile as wf, scipy.signal as ss, sys
SR = 44100; B = 0.4; TOTAL = 30.4
N = int(SR * TOTAL)
rng = np.random.default_rng(7)
mix = np.zeros((N, 2))

def place(x, t, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    x = x[: N - i]
    l = np.sqrt(0.5 * (1 - pan)); r = np.sqrt(0.5 * (1 + pan))
    mix[i:i + len(x), 0] += x * g * l * 1.414
    mix[i:i + len(x), 1] += x * g * r * 1.414

def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def lp(x, fc, o=2):
    b, a = ss.butter(o, fc / (SR / 2)); return ss.lfilter(b, a, x)
def hp(x, fc, o=2):
    b, a = ss.butter(o, fc / (SR / 2), 'high'); return ss.lfilter(b, a, x)

def kick(d=0.45):
    n = int(SR * d); t = np.arange(n) / SR
    f = 45 + 120 * np.exp(-t / 0.03)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.18)
    x += 0.4 * rng.standard_normal(n) * np.exp(-t / 0.004)
    return np.tanh(2.2 * x) * 0.9
def snare():
    n = int(SR * 0.3); t = np.arange(n) / SR
    x = hp(rng.standard_normal(n), 1500) * np.exp(-t / 0.08) * 0.8
    x += np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05) * 0.6
    return np.tanh(1.5 * x)
def clap():
    n = int(SR * 0.25); t = np.arange(n) / SR
    e = sum(np.exp(-np.maximum(t - k * 0.009, 0) / 0.006) * (t >= k * 0.009) for k in range(3)) + np.exp(-t / 0.07)
    return hp(rng.standard_normal(n), 900) * e * 0.35
def hat(o=False):
    n = int(SR * (0.18 if o else 0.05)); t = np.arange(n) / SR
    return hp(rng.standard_normal(n), 7000, 4) * np.exp(-t / (0.06 if o else 0.012)) * 0.45
def b808(f0, d):
    n = int(SR * d); t = np.arange(n) / SR
    f = f0 * (1 + 0.6 * np.exp(-t / 0.02))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.003) * np.exp(-t / 0.9)
    return np.tanh(3 * x) * 0.7
def sq(f, d, duty=0.5, dec=0.15):
    n = int(SR * d); t = np.arange(n) / SR
    x = np.where((t * f) % 1 < duty, 1.0, -1.0)
    return lp(x, 5000) * env(n, 0.002, dec) * 0.22
def boom():  # original "impact boom": detuned low sines, pitch drop, saturated, smeared tail
    n = int(SR * 1.6); t = np.arange(n) / SR
    f = 38 + 70 * np.exp(-t / 0.08)
    x = sum(np.sin(2 * np.pi * np.cumsum(f * m) / SR) * w for m, w in [(1, 1), (2.01, .35), (3.03, .15)])
    x = np.tanh(3.5 * x * np.exp(-t / 0.5)) * 0.8
    x += lp(rng.standard_normal(n), 400) * np.exp(-t / 0.25) * 0.5
    return x
def riser(d):
    n = int(SR * d); t = np.arange(n) / SR; p = t / d
    x = rng.standard_normal(n)
    out = np.zeros(n); seg = 2048
    for i in range(0, n, seg):
        fc = 300 + 9000 * p[i] ** 2
        out[i:i + seg] = hp(lp(x[i:i + seg], min(fc * 1.5, 20000)), fc * 0.5, 1)
    tone = np.sin(2 * np.pi * np.cumsum(200 + 1400 * p ** 2) / SR) * 0.25
    return (out * 0.5 + tone) * p ** 1.5
def whoosh(d=0.35, up=True):
    n = int(SR * d); t = np.arange(n) / SR
    x = lp(rng.standard_normal(n), 3000) * np.sin(np.pi * t / d) ** 2
    return x * 0.6
def stamp():
    n = int(SR * 0.25); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * (90 + 300 * np.exp(-t / 0.01)) * t) * np.exp(-t / 0.06)
    x += hp(rng.standard_normal(n), 2500) * np.exp(-t / 0.01) * 0.8
    return np.tanh(2 * x) * 0.8
def ding(f=1760):
    n = int(SR * 0.4); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t / 0.12) * 0.25
def glitch(d=0.3):
    n = int(SR * d); x = np.zeros(n); i = 0
    while i < n:
        L = int(SR * rng.uniform(0.008, 0.04)); f = rng.choice([110, 220, 880, 1760, 3520])
        t = np.arange(L) / SR
        x[i:i + L] = (np.sign(np.sin(2 * np.pi * f * t)) * rng.uniform(.2, .6))[: n - i]
        i += L
    return np.round(x * 4) / 4 * 0.5
def scratch(d=0.35):
    n = int(SR * d); t = np.arange(n) / SR
    rate = 1 + 0.9 * np.sin(2 * np.pi * 7 * t)
    x = lp(rng.standard_normal(n), 2500) * np.abs(rate - 1) * 1.2
    return x * np.sin(np.pi * t / d)
def tape_stop(x, d=0.5):
    n = len(x); idx = np.cumsum(np.linspace(1, 0, n) ** 1.2); idx = idx[idx < n - 1]
    return np.interp(idx, np.arange(n), x)

# ---- source voice chops
sr0, v = wf.read('src/voice.wav'); v = v.astype(float) / 32768
def vc(a, b): return v[int(a * SR):int(b * SR)] * 1.6
def pitch(x, r): return np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x)
shukran = vc(0.05, 0.62); shukran2 = vc(0.62, 1.26); tab3an = vc(66.95, 67.75)

# ---- music
A, C, D, E, F = 220.0, 261.63, 293.66, 329.63, 349.23
roots = [110.0, 87.31, 130.81, 98.0]  # Am  F  C  G
arp = [[A, C, E, 2 * A], [F, A, C, 2 * F / 1], [C * 1, E, 392.0, 2 * C], [196.0, 246.94, D, 392.0]]

def bar_drums(t0, kpat, spat, hats=True, g=1.0):
    for k in kpat: place(kick(), t0 + k * B / 2, 0.9 * g)
    for s in spat: place(snare(), t0 + s * B / 2, 0.55 * g); place(clap(), t0 + s * B / 2, 0.5 * g)
    if hats:
        for h in range(8): place(hat(h % 4 == 3), t0 + h * B / 2, 0.3 * g * (1 if h % 2 == 0 else .6), pan=.3)

def bar_music(t0, ci, g=1.0, arpd=True, bass=True):
    if bass: place(b808(roots[ci % 4] / 2 if roots[ci % 4] > 100 else roots[ci % 4], B * 4), t0, 0.55 * g)
    if arpd:
        for i in range(16):
            f = arp[ci % 4][i % 4] * (2 if i % 8 >= 4 else 1)
            place(sq(f, B / 4, 0.25 if i % 2 else 0.5, 0.08), t0 + i * B / 4, 0.55 * g, pan=-.25 if i % 2 else .25)

# A: hook 0-3.2 — drone + booms
n = int(SR * 3.2); t = np.arange(n) / SR
place(lp(np.sign(np.sin(2 * np.pi * 55 * t)), 400) * 0.18 * np.minimum(1, t / 0.4), 0)
for tt in [0.0, 0.8, 1.6]: place(boom(), tt, 0.8); place(glitch(0.12), tt, 0.4)
place(riser(0.8), 1.6, 0.5)
place(boom(), 2.4, 1.0); place(scratch(0.3), 2.4, 0.6)

# B: 3.2-9.6 (4 bars of 1.6s)
for b in range(4):
    t0 = 3.2 + b * 1.6
    bar_drums(t0, [0, 3, 5] if b % 2 == 0 else [0, 3, 6, 7], [2, 6])
    bar_music(t0, b)
# stutter chop "شكرا" on the cut-in
for k, r in enumerate([1, 1, 1, 1.25]):
    place(pitch(shukran[:int(0.14 * SR)] if k < 3 else shukran, r), 3.2 + k * 0.1 if k < 3 else 3.5, 0.9)
place(ding(2093), 5.6, 0.8); place(glitch(0.25), 6.4, 0.5); place(boom(), 7.2, 0.6)
place(pitch(shukran2, 0.8), 8.0, 0.9); place(scratch(), 8.8, 0.5)

# C: 9.6-16 checklist (4 bars)
for b in range(4):
    t0 = 9.6 + b * 1.6
    bar_drums(t0, [0, 2, 4, 6], [2, 6]); bar_music(t0, b, 1.0)
for k in range(8):
    place(stamp(), 9.6 + 0.8 * k, 0.85); place(ding(1568 + 120 * k), 9.6 + 0.8 * k + 0.05, 0.5)

# D: 16-20.8 context window fills — accelerating kick + riser
times = [16 + x for x in np.cumsum([0] + [0.4] * 4 + [0.2] * 8 + [0.1] * 12)[:-1]]
for i, tt in enumerate(times):
    if tt < 20.4: place(kick(0.2), tt, 0.5 + 0.4 * i / len(times))
place(riser(4.4), 16.0, 0.9)
for b in range(2): bar_music(16 + b * 1.6, b, 0.6, bass=False)
place(glitch(0.4), 20.0, 0.8)
crunch = mix[int(19.6 * SR):int(20.0 * SR), 0].copy()
place(tape_stop(crunch), 20.0, 0.6)

# E: 20.8-24 DROP (2 bars)
place(boom(), 20.8, 1.1); place(tab3an, 20.8, 1.0)
for b in range(2):
    t0 = 20.8 + b * 1.6
    bar_drums(t0, [0, 3, 4, 7], [2, 6], g=1.1)
    place(b808(55, 0.8), t0, 0.9); place(b808(55 * 1.19, 0.4), t0 + 0.8, 0.9); place(b808(41.2, 0.4), t0 + 1.2, 0.9)
    for i in range(16):
        place(sq(arp[b][(i * 3) % 4] * 2, B / 4, 0.125, 0.05), t0 + i * B / 4, 0.5, pan=np.sin(i))
for k in range(4): place(pitch(shukran[:int(0.12 * SR)], 1 + 0.15 * k), 22.4 + 0.1 * k, 0.8)
place(pitch(shukran2, 1.5), 23.2, 0.8); place(whoosh(), 23.6, 0.6)

# F: 24-28.8 lofi heart moment
for b in range(3):
    t0 = 24 + b * 1.6; ci = [0, 1, 3][b]
    ch = np.zeros(int(SR * 1.6)); tt = np.arange(len(ch)) / SR
    for f in arp[ci][:3]: ch += np.sin(2 * np.pi * f / 2 * tt) * 0.12 + np.sin(2 * np.pi * f * tt) * 0.05
    ch *= np.minimum(1, tt / 0.05) * np.exp(-tt / 1.4)
    place(lp(ch, 1500), t0, 0.9)
    place(lp(kick(), 2000), t0, 0.4); place(lp(kick(), 2000), t0 + 1.0, 0.3)
    place(lp(snare(), 2500), t0 + 0.8, 0.2)
cr = (rng.random(int(SR * 4.8)) > 0.9985) * rng.standard_normal(int(SR * 4.8)) * 0.5
place(cr + lp(rng.standard_normal(int(SR * 4.8)), 3000) * 0.012, 24.0)

# G: end card
place(boom(), 28.8, 1.0); place(ding(2637), 28.8, 0.7); place(ding(3520), 29.0, 0.5)
n = int(SR * 1.6); tt = np.arange(n) / SR
place(sum(np.sin(2 * np.pi * f * tt) for f in [220, 277.18, 329.63, 440]) * 0.08 * np.exp(-tt / 0.9), 28.8)

# master
mix = np.tanh(mix * 1.1)
fade = int(SR * 0.15); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix /= np.abs(mix).max() / 0.95
wf.write('music.wav', SR, (mix * 32767).astype(np.int16))
print('ok', TOTAL)
