"""Original score + SFX for the Lightspark promo. 120 BPM, 20 s, 48 kHz stereo.
Bar = 2 s. Writes music.wav and sfx.wav."""
import sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 48000
DUR = 27.0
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




# ---------------- MUSIC: English for Iraq (120 BPM, A minor) ----------------
A, B, C, D, E_ = 2.5, 6.4, 18.0, 19.7, 27.0
mus = buf()
drums = buf()

# INTRO 0-A: dark pad, pulsing low synth, riser
place(mus, pad([45, 52, 57], A + 0.2, 800), 0.0, 0.9)
for t in np.arange(0.0, 1.0, 0.25):
    place(mus, bass_note(33, 0.2), t, 0.6)
place(drums, kick(True), 1.0, 0.9)
place(mus, pad([45, 52, 57, 60, 64], 1.6, 2000), 1.0, 0.8)
place(mus, riser(1.4, 300, 10000), 1.1, 0.35)
for i, t in enumerate([2.0 + k * 0.0625 for k in range(8)]):
    place(drums, snare(), t, 0.15 + 0.06 * i)

# REVEAL A-B: letter slams + groove intro (half-time)
for i in range(7):
    place(drums, kick(), A + 0.05 + i * 0.07 + 0.3, 0.45)
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55, 60], [55, 59, 62]]
roots = [33, 29, 36, 31]
bar = A
k = 0
while bar < B - 0.01:
    c = k % 4
    place(mus, pad([m - 12 for m in chords[c]] + [chords[c][-1]], 2.0, 1600), bar, 0.75)
    place(mus, bass_note(roots[c], 1.8), bar, 0.8)
    for q in (0, 1.0):
        place(drums, kick(), bar + q, 0.7)
    place(drums, clap(), bar + 1.5, 0.4)
    bar += 2.0; k += 1

# MAIN B-D: 4-on-floor, pluck arps, offbeat bass
bar = B
k = 0
while bar < D - 0.01:
    c = k % 4
    lenb = min(2.0, D - bar)
    ch = chords[c]
    place(mus, pad([m - 12 for m in ch] + [ch[-1]], lenb + 0.1, 2600 if bar < C else 1500), bar, 0.75)
    for s_ in range(16):
        t = bar + s_ * 0.125
        if t >= D - 0.5:
            break
        if s_ % 2 == 0:
            note = ch[(s_ // 2) % len(ch)] + 12
            place(mus, pluck(note, 0.3, 5500 if bar >= 9 else 3000), t, 0.45, pan=(-0.4 if s_ % 4 == 0 else 0.4))
        if s_ % 2 == 1:
            place(drums, hat(), t, 0.12, pan=-0.3)
    for q in range(4):
        t = bar + q * 0.5
        if t >= D - 0.5:
            break
        place(drums, kick(), t, 0.95)
        place(drums, hat(True), t + 0.25, 0.2, pan=0.2)
        if q in (1, 3):
            place(drums, clap(), t, 0.6)
        place(mus, bass_note(roots[c], 0.22), t + 0.25, 0.9)
        place(mus, bass_note(roots[c] + (12 if q == 3 else 0), 0.18), t, 0.35)
    bar += 2.0; k += 1
place(mus, riser(1.5, 400, 12000), D - 1.5, 0.3)
for i in range(8):
    place(drums, snare(), D - 0.5 + i * 0.0625, 0.2 + 0.06 * i, pan=-0.1)

# OUTRO D-E
place(mus, pad([45, 57, 60, 64, 69], E_ - D, 1800), D, 1.0)
place(mus, bass_note(33, 2.5), D, 1.1)
place(drums, kick(True), D, 0.95)
for t, m in [(D + 0.5, 76), (D + 0.75, 72), (D + 1.0, 69), (D + 1.5, 72), (D + 1.75, 76), (D + 2.0, 81)]:
    place(mus, pluck(m, 0.6, 5000), t, 0.4)

pump = np.ones(N)
for t in np.arange(B, D - 0.5, 0.5):
    i = int(t * SR); n = int(0.45 * SR)
    curve = 1 - 0.6 * np.exp(-np.arange(n) / (0.08 * SR))
    pump[i:i + n] = np.minimum(pump[i:i + n], curve[:N - i])
mus *= pump[:, None]
mus = reverb(mus, 2.0, 0.2)
music = hp(mus + reverb(drums, 0.9, 0.08), 25)

# ---------------- SFX ----------------
fx = buf()
# counter ticks: positions follow power2.in on 0.15..1.55 (value = 100*u^2)
for v in range(4, 100, 4):
    u = (v / 100) ** 0.5
    t = 0.1 + 0.9 * u
    place(fx, tick(), t, 0.25 + 0.2 * v / 100, pan=0.1)
place(fx, impact(1.0), 1.0, 0.6)
place(fx, ding(), 1.05, 0.4)
place(fx, whoosh(0.4, 0.8, 300, 5000), 1.0, 0.3)
place(fx, whoosh(0.4, 0.9, 400, 8000), 2.1, 0.45)
place(fx, impact(1.3), A, 0.7)
for i in range(7):
    place(fx, hp(impact(0.5), 150)[:int(0.4 * SR)], A + 0.05 + i * 0.07 + 0.28, 0.25, pan=-0.3 + 0.1 * i)
place(fx, whoosh(0.5, 0.6, 200, 6000), A + 0.6, 0.35)
place(fx, whoosh(0.35, 0.8, 300, 5000), B - 0.3, 0.35)
for t in (B + 0.1, B + 4.88, B + 8.5):
    place(fx, whoosh(0.45, 0.75, 250, 7000), t - 0.15, 0.5, pan=0.4)
    place(fx, hp(impact(0.6), 120)[:int(0.6 * SR)], t + 0.1, 0.3)
    place(fx, blip(1320, 0.12, 0.04), t + 0.22, 0.25)
place(fx, whoosh(0.35, 0.8, 400, 6000), C - 0.3, 0.35)
place(fx, impact(0.8), C, 0.45)
for i, t in enumerate((C + 0.2, C + 0.35, C + 0.5)):
    place(fx, whoosh(0.3, 0.7, 500, 6000), t - 0.1, 0.22, pan=0.4)
    place(fx, key_click(), t + 0.35, 0.5)
    place(fx, blip(880 * 2 ** (i * 4 / 12), 0.18, 0.05), t + 0.4, 0.4)
place(fx, whoosh(0.35, 0.8, 400, 6000), D - 0.3, 0.35)
place(fx, impact(1.4), D, 0.85)
place(fx, whoosh(0.6, 0.6, 200, 5000), D + 0.05, 0.35)
place(fx, whoosh(0.35, 0.8, 400, 6000), D + 1.75, 0.3)
place(fx, ding(), D + 2.15, 0.3, pan=0.2)
place(fx, blip(1568, 0.3, 0.1), D + 3.35, 0.3)
fx = reverb(fx, 1.1, 0.12)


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
