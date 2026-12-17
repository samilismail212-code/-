# Soft documentary underscore + subtle UI sfx for the Watan explainer edit.
import numpy as np, scipy.io.wavfile as wf, scipy.signal as ss, sys
SR = 44100; TOTAL = float(sys.argv[3]); P = sys.argv[1]
rng = np.random.default_rng(11)
def lp(x, fc):
    b, a = ss.butter(2, fc / (SR / 2)); return ss.lfilter(b, a, x)

# --- music: slow pad progression (Dm - Bb - F - C), 8 s per chord, + sparse felt-piano notes
N = int(SR * TOTAL); m = np.zeros((N, 2))
chords = [[146.83, 174.61, 220.0, 293.66], [116.54, 146.83, 174.61, 233.08], [87.31, 130.81, 174.61, 220.0], [130.81, 164.81, 196.0, 261.63]]
CL = 8.0
for k in range(int(TOTAL / CL) + 1):
    t0 = k * CL; n = int(SR * (CL + 3)); t = np.arange(n) / SR
    e = np.minimum(1, t / 2.5) * np.exp(-np.maximum(t - CL, 0) / 1.0)
    for j, f in enumerate(chords[k % 4]):
        x = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.001 * t) + 0.15 * np.sin(2 * np.pi * f * 0.5 * t)) * e * 0.05
        x *= 1 + 0.15 * np.sin(2 * np.pi * (0.13 + 0.05 * j) * t)
        pan = [-.5, .5, -.2, .2][j]
        i = int(t0 * SR); L = min(n, N - i)
        if L > 0:
            m[i:i + L, 0] += x[:L] * (1 - pan); m[i:i + L, 1] += x[:L] * (1 + pan)
    # piano: two soft notes per chord
    for q, off in enumerate([0.0, 4.0]):
        f = chords[k % 4][[3, 2][q]] * 2; n2 = int(SR * 3); t = np.arange(n2) / SR
        x = sum(np.sin(2 * np.pi * f * h * t) * a * np.exp(-t * (1.2 + h)) for h, a in [(1, 1), (2, .35), (3, .12)])
        x *= np.minimum(1, t / 0.004) * 0.06
        i = int((t0 + off + 1.0) * SR); L = min(n2, N - i)
        if L > 0: m[i:i + L, 0] += x[:L]; m[i:i + L, 1] += x[:L]
m[:, 0] = lp(m[:, 0], 2500); m[:, 1] = lp(m[:, 1], 2500)
fi = int(SR * 2); m[:fi] *= np.linspace(0, 1, fi)[:, None]
fo = int(SR * 2.5); m[-fo:] *= np.linspace(1, 0, fo)[:, None]
m /= np.abs(m).max() / 0.9
wf.write(f'{P}/assets/music.wav', SR, (m * 32767).astype(np.int16))

# --- sfx: soft "tick" on each card, airy swell on the end card
s = np.zeros((N, 2))
def put(x, t, g=1):
    i = int(t * SR); L = min(len(x), N - i); s[i:i + L, 0] += x[:L] * g; s[i:i + L, 1] += x[:L] * g
def tick():
    n = int(SR * 0.25); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1320 * t) * 0.5 + np.sin(2 * np.pi * 2640 * t) * 0.2) * np.exp(-t / 0.05) * 0.5
def swell(d=1.6):
    n = int(SR * d); t = np.arange(n) / SR
    return lp(rng.standard_normal(n), 1800) * np.sin(np.pi * t / d) ** 2 * 0.25
for t in [float(x) for x in sys.argv[2].split(',')]: put(tick(), t)
put(swell(), TOTAL - 5.6, 1.0)
def shutter():
    n = int(SR * 0.12); t = np.arange(n) / SR
    c = lambda o: np.exp(-np.maximum(t - o, 0) / 0.006) * (t >= o)
    return (rng.standard_normal(n) * (c(0) + 0.7 * c(0.045))) * 0.6
for t in [float(x) for x in sys.argv[4].split(",")]: put(shutter(), t, 1.4)
s /= max(np.abs(s).max(), 1e-9) / 0.9
wf.write(f'{P}/assets/sfx.wav', SR, (s * 32767).astype(np.int16))
print('ok')
