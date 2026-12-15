"""Original score + SFX for the Lightspark promo. 120 BPM, 20 s, 48 kHz stereo.
Bar = 2 s. Writes music.wav and sfx.wav."""
import sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
DUR = 25.0
N = int(SR * DUR)
BEAT = 0.5
rng = np.random.default_rng(7)


def buf():
    return np.zeros((N, 2))


def place(out, x, t, gain=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N:
        return
    if x.ndim == 1:
        l = np.cos((pan + 1) * np.pi / 4)
        r = np.sin((pan + 1) * np.pi / 4)
        x = np.stack([x * l * 1.414, x * r * 1.414], 1)
    n = min(len(x), N - i)
    out[i:i + n] += x[:n] * gain


def env_exp(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))


def lp(x, fc, order=2):
    b, a = signal.butter(order, min(fc, SR / 2 - 100) / (SR / 2), 'low')
    return signal.lfilter(b, a, x, axis=0)


def hp(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2), 'high')
    return signal.lfilter(b, a, x, axis=0)


def bp(x, lo, hi, order=2):
    b, a = signal.butter(order, [lo / (SR / 2), hi / (SR / 2)], 'band')
    return signal.lfilter(b, a, x, axis=0)


def noise(n):
    return rng.standard_normal(n)


def saw(freq, n, phase=0.0):
    t = np.arange(n) / SR
    ph = (freq * t + phase) % 1.0
    return 2 * ph - 1


def sweep_lp(x, f0, f1, steps=64):
    """time-varying lowpass, block-wise with state carry."""
    out = np.zeros_like(x)
    seg = int(np.ceil(len(x) / steps))
    zi = None
    for k in range(steps):
        a0, a1 = k * seg, min((k + 1) * seg, len(x))
        if a0 >= a1:
            break
        f = f0 * (f1 / f0) ** (k / max(steps - 1, 1))
        b, a = signal.butter(2, min(f, SR / 2 - 200) / (SR / 2), 'low')
        if zi is None:
            zi = signal.lfilter_zi(b, a) * 0
        out[a0:a1], zi = signal.lfilter(b, a, x[a0:a1], zi=zi)
    return out


def reverb(x, secs=1.8, mix=0.25, pre=0.02):
    n = int(secs * SR)
    ir = np.stack([noise(n), noise(n)], 1) * env_exp(n, secs / 6.5)[:, None]
    ir = lp(ir, 7000)
    ir[:int(pre * SR)] = 0
    ir /= np.sqrt((ir ** 2).sum(0))
    wet = np.stack([signal.fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], 1)
    return x * (1 - mix) + wet * mix * 3


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# ---------------- instruments ----------------
def kick(big=False):
    n = int((0.7 if big else 0.42) * SR)
    t = np.arange(n) / SR
    f = 42 + 150 * np.exp(-t * 32)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * env_exp(n, 0.32 if big else 0.17)
    click = hp(noise(n), 2500) * env_exp(n, 0.004) * 0.5
    return np.tanh((body + click) * 1.6)


def clap():
    n = int(0.35 * SR)
    e = np.zeros(n)
    for d in (0, 0.011, 0.022):
        i = int(d * SR)
        e[i:] += env_exp(n - i, 0.012 if d < 0.02 else 0.09)
    return bp(noise(n), 900, 5000) * e * 0.8


def hat(open_=False):
    n = int((0.22 if open_ else 0.05) * SR)
    return hp(noise(n), 7500, 4) * env_exp(n, 0.07 if open_ else 0.012)


def snare():
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * 190 * t) * env_exp(n, 0.04)
    nz = bp(noise(n), 1500, 8000) * env_exp(n, 0.07)
    return tone * 0.5 + nz * 0.8


def pluck(m, dur=0.35, bright=4000):
    n = int(dur * SR)
    f = midi(m)
    x = saw(f, n) + saw(f * 1.006, n, 0.3) * 0.7
    x = sweep_lp(x, bright, 400, 16) * env_exp(n, dur / 3.5)
    return x * 0.35


def pad(ms, dur, cutoff=1800):
    n = int(dur * SR)
    L = np.zeros(n)
    R = np.zeros(n)
    for m in ms:
        f = midi(m)
        for det, pan in ((-0.08, -0.7), (0.0, 0.0), (0.08, 0.7)):
            v = saw(f * 2 ** (det / 12), n, rng.random())
            L += v * (1 - pan) / 2
            R += v * (1 + pan) / 2
    x = np.stack([L, R], 1)
    x = lp(x, cutoff)
    a = int(0.25 * SR)
    env = np.ones(n)
    env[:a] = np.linspace(0, 1, a)
    env[-a:] *= np.linspace(1, 0, a)
    return x * env[:, None] * 0.06


def bass_note(m, dur):
    n = int(dur * SR)
    f = midi(m)
    x = saw(f, n) * 0.6 + np.sin(2 * np.pi * f * np.arange(n) / SR) * 0.8
    x = lp(x, 520) * env_exp(n, dur * 1.2)
    a = int(0.004 * SR)
    x[:a] *= np.linspace(0, 1, a)
    x[-a:] *= np.linspace(1, 0, a)
    return x * 0.55


def impact(size=1.0):
    n = int(2.4 * SR)
    t = np.arange(n) / SR
    f = 30 + 90 * np.exp(-t * 7)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, 0.55)
    crack = lp(noise(n), 6000) * env_exp(n, 0.05)
    tail = lp(noise(n), 1200) * env_exp(n, 0.5) * 0.25
    return np.tanh((boom * 1.2 + crack * 0.6 + tail) * size)


def riser(dur, f0=200, f1=6000):
    n = int(dur * SR)
    x = sweep_lp(noise(n), f0, f1, 96)
    x = hp(x, 150)
    env = np.linspace(0, 1, n) ** 2.2
    t = np.arange(n) / SR
    fr = 110 * (8 ** (t / dur))
    tone = signal.sawtooth(2 * np.pi * np.cumsum(fr) / SR) * 0.15
    tone = lp(tone, 3000)
    return (x * 0.9 + tone) * env


def whoosh(dur=0.45, peak=0.7, f0=300, f1=5000):
    n = int(dur * SR)
    x = noise(n)
    u = np.arange(n) / n
    fc = f0 * (f1 / f0) ** np.minimum(u / peak, 1)
    out = np.zeros(n)
    seg = n // 48
    for k in range(48):
        a0, a1 = k * seg, n if k == 47 else (k + 1) * seg
        c = fc[a0]
        out[a0:a1] = bp(x[a0:a1], c * 0.5, min(c * 1.6, 20000))
    env = np.where(u < peak, (u / peak) ** 2, np.exp(-(u - peak) * 12))
    L = out * env
    d = int(0.012 * SR)
    R = np.concatenate([np.zeros(d), L[:-d]])
    return np.stack([L, R], 1) * 1.4


def blip(f=1760, dur=0.12, tau=0.04):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t)) * env_exp(n, tau) * 0.5


def ding():
    return blip(1568, 0.5, 0.18) * 0.8 + np.pad(blip(2349, 0.45, 0.16), (int(0.06 * SR), 0))[:int(0.5 * SR)] * 0.7


def tick():
    n = int(0.03 * SR)
    return hp(noise(n), 3000) * env_exp(n, 0.003) * 0.9 + blip(3200, 0.03, 0.004) * 0.6


def key_click():
    n = int(0.04 * SR)
    return bp(noise(n), 2000, 9000) * env_exp(n, 0.005) * 0.6


def zap(dur=0.5):
    n = int(dur * SR)
    t = np.arange(n) / SR
    fm = 1200 * np.exp(-t * 9) + 80
    x = signal.square(2 * np.pi * np.cumsum(fm) / SR) * (0.6 + 0.4 * (noise(n) > 0))
    return lp(x, 7000) * env_exp(n, 0.12) * 0.35


def coin():
    return blip(1976, 0.08, 0.03) + np.pad(blip(2637, 0.3, 0.1), (int(0.07 * SR), 0))[:int(0.38 * SR)] if False else \
        np.concatenate([blip(1976, 0.07, 0.03), blip(2637, 0.3, 0.1)])




# ---------------- extra instruments (oriental) ----------------
def oud(m, dur=0.9, bright=0.5):
    """Karplus-Strong plucked string, a bit nasal like an oud."""
    n = int(dur * SR)
    f = midi(m)
    p = int(round(SR / f))
    buf_ = lp(noise(p), 2500 + 6000 * bright)
    out = np.zeros(n)
    out[:p] = buf_
    for i in range(p, n):
        out[i] = 0.497 * (out[i - p] + out[i - p + 1]) if i - p + 1 < n else 0
    out = bp(out, 120, 5000)
    out *= env_exp(n, dur / 2.2)
    a = int(0.003 * SR)
    out[:a] *= np.linspace(0, 1, a)
    return out / (np.abs(out).max() + 1e-9) * 0.6


def doum():
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    f = 70 + 60 * np.exp(-t * 25)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(n, 0.18)
    skin = lp(noise(n), 900) * env_exp(n, 0.03) * 0.4
    return np.tanh((body + skin) * 1.4) * 0.8


def tek():
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    nz = bp(noise(n), 1800, 7000) * env_exp(n, 0.018)
    tone = np.sin(2 * np.pi * 520 * t) * env_exp(n, 0.02) * 0.4
    return (nz + tone) * 0.8


# D hijaz: D Eb F# G A Bb C D
HJ = [50, 51, 54, 55, 57, 58, 60, 62, 63, 66, 67, 69, 70, 72, 74]

# ---------------- MUSIC ----------------
mus = buf()
drums = buf()

# INTRO 0-3.2: drone + oud motif + heartbeat + riser
place(mus, pad([38, 45, 50], 3.4, 700), 0.0, 0.9)
motif = [(0.15, 62), (0.45, 63), (0.75, 66), (1.05, 67), (1.35, 69), (1.95, 70), (2.25, 69), (2.55, 66)]
for t, m in motif:
    place(mus, oud(m, 1.1, 0.4), t, 0.55, pan=0.15)
for t in (0.0, 1.0, 2.0):
    place(drums, doum(), t, 0.6)
    place(drums, doum(), t + 0.25, 0.3)
place(mus, riser(1.6, 250, 9000), 1.6, 0.35)
for i, t in enumerate([2.7 + k * 0.0625 for k in range(8)]):
    place(drums, tek(), t, 0.15 + 0.05 * i)

# REVEAL 3.2-7.0: big pad, oud melody, soft maqsum
place(mus, pad([38, 50, 54, 57, 62], 3.9, 1500), 3.2, 1.0)
place(mus, bass_note(26, 1.8), 3.2, 1.0)
mel = [(3.4, 74), (3.65, 72), (3.9, 70), (4.15, 69), (4.65, 70), (4.9, 69), (5.15, 67), (5.4, 66),
       (5.9, 67), (6.15, 66), (6.4, 63), (6.65, 62)]
for t, m in mel:
    place(mus, oud(m, 1.0, 0.6), t, 0.6, pan=-0.1)


def maqsum(bar, g=1.0):
    for o in (0.0, 1.0):
        place(drums, doum(), bar + o, 0.75 * g)
    for o in (0.25, 0.75, 1.5):
        place(drums, tek(), bar + o, 0.5 * g, pan=0.25)
    for o in (1.75, 1.875):
        place(drums, tek(), bar + o, 0.25 * g, pan=-0.25)


for bar in (3.2, 5.2):
    maqsum(bar, 0.7)

# MAIN 7.0-20.5
chords = [[50, 54, 57], [48, 51, 55], [50, 54, 57], [43, 46, 50]]   # D, Cm, D, Gm
roots = [26, 24, 26, 31]
arp_shapes = [[62, 66, 69, 74, 69, 66], [60, 63, 67, 72, 67, 63], [62, 66, 69, 70, 69, 66], [55, 58, 62, 67, 62, 58]]
bars = list(np.arange(7.0, 20.0, 2.0))   # 7,9,...,19
for k, bar in enumerate(bars):
    c = k % 4
    lenb = min(2.0, 20.5 - bar)
    place(mus, pad([m for m in chords[c]] + [chords[c][0] + 12], lenb + 0.1, 2200 if bar < 15 else 1400), bar, 0.75)
    maqsum(bar, 1.0)
    for q in range(4):
        t = bar + q * 0.5
        if t >= 20.5:
            break
        place(drums, kick(), t, 0.9 if q in (0, 2) else 0.55)
        place(drums, hat(), t + 0.25, 0.14, pan=-0.3)
        if q in (1, 3):
            place(drums, clap(), t, 0.5)
        place(mus, bass_note(roots[c], 0.22), t + 0.25, 0.9)
        place(mus, bass_note(roots[c], 0.18), t, 0.4)
    # oud arp in 8ths
    sh = arp_shapes[c]
    for s in range(8):
        t = bar + s * 0.25
        if t >= 20.4:
            break
        place(mus, oud(sh[s % len(sh)] + (12 if (bar >= 11 and s % 4 == 3) else 0), 0.6, 0.7), t, 0.38,
              pan=(-0.35 if s % 2 else 0.35))
# lead hook over books (9-15): hijaz phrase
lead = [(9.0, 74), (9.5, 75), (9.75, 74), (10.0, 72), (10.5, 70), (11.0, 69),
        (13.0, 69), (13.5, 70), (13.75, 72), (14.0, 74), (14.5, 75), (14.75, 74)]
for t, m in lead:
    place(mus, oud(m, 0.9, 0.9), t, 0.5, pan=0.05)
place(mus, riser(1.5, 300, 10000), 19.0, 0.35)
for i in range(8):
    place(drums, snare(), 20.0 + i * 0.0625, 0.2 + 0.06 * i, pan=-0.1)

# OUTRO 20.5-25
place(mus, pad([38, 50, 54, 57, 62, 66], 4.5, 1800), 20.5, 1.0)
place(mus, bass_note(26, 2.5), 20.5, 1.1)
place(drums, kick(True), 20.5, 0.95)
for bar in (20.5, 22.5):
    maqsum(bar, 0.55 if bar < 22 else 0.35)
fin = [(21.0, 62), (21.25, 63), (21.5, 66), (21.75, 67), (22.0, 69), (22.5, 70), (22.75, 69), (23.0, 66), (23.25, 63), (23.6, 62)]
for t, m in fin:
    place(mus, oud(m, 1.3 if t > 23.5 else 0.9, 0.6), t, 0.55)
place(mus, oud(50, 1.4, 0.4), 23.6, 0.5)
place(drums, doum(), 23.6, 0.7)

# sidechain from kicks 7-20.5
pump = np.ones(N)
for t in np.arange(7.0, 20.5, 0.5):
    i = int(t * SR)
    n = int(0.45 * SR)
    curve = 1 - 0.55 * np.exp(-np.arange(n) / (0.08 * SR))
    pump[i:i + n] = np.minimum(pump[i:i + n], curve[:N - i])
mus *= pump[:, None]
mus = reverb(mus, 2.4, 0.25)
music = mus + reverb(drums, 1.0, 0.1)
music = hp(music, 25)

# ---------------- SFX ----------------
fx = buf()
for t, f in ((0.1, 2093), (0.45, 2637), (0.8, 3136)):
    place(fx, blip(f, 0.4, 0.15), t, 0.25, pan=0.2)
place(fx, whoosh(0.4, 0.8, 300, 4000), 0.05, 0.3)
place(fx, hp(kick(), 150), 0.3, 0.3)
place(fx, hp(kick(), 150), 1.1, 0.3)
place(fx, hp(kick(), 150), 1.6, 0.3)
place(fx, whoosh(0.4, 0.9, 400, 8000), 2.8, 0.45)
place(fx, impact(1.3), 3.2, 0.8)
place(fx, coin(), 3.45, 0.25)
place(fx, whoosh(0.7, 0.6, 200, 3000), 3.3, 0.25, pan=0.3)
place(fx, whoosh(0.8, 0.6, 200, 3000), 3.65, 0.25, pan=-0.3)
place(fx, ding(), 4.45, 0.3)
place(fx, whoosh(0.35, 0.8, 300, 5000), 6.65, 0.35)
for t in (7.0, 9.65, 12.3):
    place(fx, whoosh(0.5, 0.75, 250, 6000), t - 0.2, 0.5, pan=0.4)
    place(fx, hp(impact(0.6), 120)[:int(0.7 * SR)], t + 0.15, 0.3)
    place(fx, coin(), t + 0.7, 0.18, pan=-0.2)
place(fx, whoosh(0.35, 0.8, 400, 6000), 14.65, 0.35)
place(fx, impact(0.8), 15.0, 0.45)
for i, t in enumerate((15.55, 16.7, 17.85)):
    place(fx, whoosh(0.3, 0.7, 500, 6000), t - 0.1, 0.25, pan=0.4)
    place(fx, blip(880 * 2 ** (i * 4 / 12), 0.18, 0.05), t + 0.1, 0.4)
    place(fx, ding(), t + 0.25, 0.2, pan=-0.2)
place(fx, whoosh(0.35, 0.8, 400, 6000), 20.15, 0.35)
place(fx, impact(1.4), 20.5, 0.85)
place(fx, whoosh(0.6, 0.6, 200, 5000), 20.55, 0.35)
place(fx, blip(1568, 0.3, 0.1), 21.1, 0.3)
place(fx, ding(), 21.75, 0.35)
place(fx, whoosh(0.35, 0.8, 400, 6000), 22.3 - 0.25, 0.3)
place(fx, ding(), 22.3 + 0.15, 0.3, pan=0.2)
fx = reverb(fx, 1.2, 0.15)


def finish(x, peak_db=-1.0, fade_out=0.8):
    n = int(fade_out * SR)
    x[-n:] *= np.linspace(1, 0, n)[:, None]
    x = np.tanh(x * 1.1) / np.tanh(1.1)
    x *= 10 ** (peak_db / 20) / np.abs(x).max()
    return x


out = sys.argv[1]
wavfile.write(f"{out}/music.wav", SR, (finish(music) * 32767).astype(np.int16))
wavfile.write(f"{out}/sfx.wav", SR, (finish(fx, -2.0) * 32767).astype(np.int16))
print("ok")
