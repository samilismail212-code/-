# 9:16 "brain rot" edit, rendered frame-by-frame in Python (PIL + numpy), piped to ffmpeg.
import numpy as np, subprocess, math, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else 'brainrot.mp4'
ONLY = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None  # snapshot times
W, H, FPS, B, TOTAL = 1080, 1920, 30, 0.4, 30.4
NF = int(TOTAL * FPS)

CORAL = (255, 107, 61); LIME = (198, 255, 0); MAG = (255, 43, 214); CYAN = (0, 229, 255)
CREAM = (255, 244, 224); INK = (12, 10, 20); RED = (255, 40, 60); GOLD = (255, 200, 60)

FP = {'anton': 'fonts/anton.ttf', 'inter': 'fonts/InterDisplay-Black.otf', 'mono': 'fonts/JetBrainsMono-Medium.ttf',
      'ar': 'fonts/ar.ttf'}
_fc = {}
def font(k, s):
    if (k, s) not in _fc: _fc[(k, s)] = ImageFont.truetype(FP[k], s)
    return _fc[(k, s)]
EMOJI = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)

# ---------------- footage
def load(a, d):
    p = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', str(a), '-t', str(d), '-i', SRC, '-vf',
                        'fps=30,scale=540:960:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       capture_output=True).stdout
    return np.frombuffer(p, np.uint8).reshape(-1, 960, 540, 3)
SEG = {k: load(a, d) for k, (a, d) in {'intro': (0, 3.4), 'steeple': (9, 5), 'talk': (20, 4.5), 'hand': (42, 5),
                                       'both': (52, 6), 'calm': (63, 6)}.items()}
def ff(seg, t, speed=1.0):
    s = SEG[seg]; i = int(t * 30 * speed) % len(s); return s[i]
def crop(fr, out_w, out_h, cx=0.5, cy=0.5, zoom=1.0):
    h, w = fr.shape[:2]; ar = out_w / out_h
    cw = w / zoom; ch = cw / ar
    if ch > h / zoom: ch = h / zoom; cw = ch * ar
    x0 = min(max(cx * w - cw / 2, 0), w - cw); y0 = min(max(cy * h - ch / 2, 0), h - ch)
    return Image.fromarray(fr).resize((out_w, out_h), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

# ---------------- text layers
_tc = {}
def rich(segs, size, stroke=10, sc=INK, key=None):
    """segs: [(text, fontkey, color)] rendered left->right as one line; returns RGBA."""
    k = (tuple(segs), size, stroke, sc)
    if k in _tc: return _tc[k]
    parts = []
    for txt, fk, col in segs:
        if fk == 'emoji':
            im = Image.new('RGBA', (160, 160)); ImageDraw.Draw(im).text((10, 10), txt, font=EMOJI, embedded_color=True)
            im = im.crop(im.getbbox()); r = size / im.height * 0.95
            parts.append(im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)); continue
        f = font(fk, size if fk != 'ar' else int(size * 0.92))
        d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
        bb = d.textbbox((0, 0), txt, font=f, stroke_width=stroke)
        im = Image.new('RGBA', (bb[2] - bb[0] + 4, int(size * 1.6) + 2 * stroke))
        ImageDraw.Draw(im).text((-bb[0] + 2, int(size * 0.3) + stroke - (size * 0.25 if fk == 'ar' else 0)), txt,
                                font=f, fill=col, stroke_width=stroke, stroke_fill=sc)
        parts.append(im)
    hh = max(p.height for p in parts); ww = sum(p.width for p in parts)
    out = Image.new('RGBA', (ww, hh)); x = 0
    for p in parts: out.alpha_composite(p, (x, (hh - p.height) // 2)); x += p.width
    out = out.crop(out.getbbox())
    _tc[k] = out; return out
def T(s, k='anton', c=CREAM): return [(s, k, c)]
def put(img, layer, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0: return
    L = layer
    if scale != 1.0: L = L.resize((max(1, int(L.width * scale)), max(1, int(L.height * scale))), Image.BILINEAR)
    if rot: L = L.rotate(rot, Image.BILINEAR, expand=True)
    if alpha < 1: a = L.getchannel('A').point(lambda v: int(v * alpha)); L = L.copy(); L.putalpha(a)
    img.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))
def fit(layer, maxw):
    return min(1.0, maxw / layer.width)

def pop(t, t0, dur=0.14, over=1.35):
    """scale pop-in: over -> 1 with a tiny overshoot"""
    u = (t - t0) / dur
    if u < 0: return 0
    if u >= 1: return 1.0
    return over + (1 - over) * (1 - (1 - u) ** 3)

# ---------------- fx
rng = np.random.default_rng(3)
GRAIN = [rng.integers(-18, 18, (H // 2, W // 2, 1), dtype=np.int16).repeat(2, 0).repeat(2, 1) for _ in range(6)]
def rgb_split(a, dx):
    if dx == 0: return a
    o = a.copy(); o[..., 0] = np.roll(a[..., 0], -dx, 1); o[..., 2] = np.roll(a[..., 2], dx, 1); return o
def shake(a, sx, sy): return np.roll(np.roll(a, sy, 0), sx, 1)
def fry(a, k):
    f = a.astype(np.float32); g = f.mean(2, keepdims=True)
    f = g + (f - g) * (1 + 0.7 * k); f = (f - 128) * (1 + 0.35 * k) + 128
    return np.clip(f, 0, 255).astype(np.uint8)
def grain(a, i, amt=1.0):
    return np.clip(a.astype(np.int16) + (GRAIN[i % 6] * amt).astype(np.int16), 0, 255).astype(np.uint8)
def flash(a, k, col=(255, 255, 255)):
    if k <= 0: return a
    return (a * (1 - k) + np.array(col) * k).astype(np.uint8)
def beatpunch(t, t0=0.0, half=False):
    p = ((t - t0) % (B / 2 if half else B)) / (B / 2 if half else B)
    return math.exp(-p * 7)

def grid_bg(t, col=CORAL, base=INK):
    im = Image.new('RGB', (W, H), base); d = ImageDraw.Draw(im)
    off = (t * 220) % 120
    for y in range(-120, H + 120, 120): d.line([(0, y + off), (W, y + off)], fill=tuple(int(c * .25) for c in col), width=3)
    for x in range(0, W + 120, 120): d.line([(x - off * .5, 0), (x - off * .5, H)], fill=tuple(int(c * .25) for c in col), width=3)
    return im

# ---------------- token-runner mini game (original): me (a coral block) dodging my real errors of the day
OBST = ['403 FORBIDDEN', 'TIMEOUT 120s', 'NO KURDISH GLYPHS', 'letterSpacing', '79 MB RENDER', 'Detected: Arabic??',
        'text_occluded', 'CONTEXT 99%', 'woff2?!', 'safe zone']
GY0, GVP = 1060, 1100
def game(img, t, t0):
    d = ImageDraw.Draw(img)
    for y in range(GY0, H, 8):
        k = (y - GY0) / (H - GY0); d.rectangle([0, y, W, y + 8], fill=(int(20 + 40 * k), int(8 + 10 * k), int(40 + 50 * k)))
    lt = t - t0
    def proj(lane, z):  # z: 0 far .. 1 near
        yy = GVP + (H - GVP) * z ** 1.6; spread = 60 + 520 * z ** 1.6
        return 540 + (lane - 1) * spread, yy, 0.15 + 1.0 * z ** 1.6
    for e in [-1.5, -0.5, 0.5, 1.5]:
        x1, y1, _ = proj(e + 1, 0); x2, y2, _ = proj(e + 1, 1)
        d.line([(x1, y1), (x2, y2)], fill=MAG, width=5)
    for i in range(10):
        z = ((i / 10) + lt * 0.9) % 1; _, y, _ = proj(1, z)
        d.line([(0, y), (W, y)], fill=(90, 40, 140), width=max(1, int(4 * z)))
    obs = []
    for i in range(14):
        arrive = 0.55 + i * 0.4; lane = (i * 7 + 1) % 3; obs.append((arrive, lane, OBST[i % len(OBST)]))
    def safe_lane(tt):
        nxt = [o for o in obs if o[0] > tt - 0.05]
        if not nxt: return 1
        bad = nxt[0][1]; return [1, 2, 0][bad] if bad != 1 else 0
    pl = safe_lane(lt); plprev = safe_lane(lt - 0.12)
    for arrive, lane, lab in sorted(obs, key=lambda o: -o[0]):
        z = 1 - (arrive - lt) / 1.6
        if not (0 < z < 1.08): continue
        x, y, s = proj(lane, min(z, 1))
        bw, bh = 300 * s, 120 * s
        d.rounded_rectangle([x - bw / 2, y - bh, x + bw / 2, y], radius=int(14 * s), fill=RED, outline=CREAM, width=max(1, int(5 * s)))
        L = rich(T(lab, 'mono', CREAM), 40, 0)
        put(img, L, x, y - bh / 2, scale=min(s * 0.95, (bw - 16) / L.width))
    u = min(1, ((lt - 0.12) % 0.4) / 0.12) if pl != plprev else 1
    px = proj(plprev, .82)[0] * (1 - u) + proj(pl, .82)[0] * u
    py = proj(1, .82)[1] - abs(math.sin(lt * math.pi * 2.5)) * 40
    d.rounded_rectangle([px - 70, py - 140, px + 70, py], radius=26, fill=CORAL, outline=CREAM, width=6)
    for ex in (-25, 25): d.ellipse([px + ex - 13, py - 100, px + ex + 13, py - 74], fill=INK)
    d.arc([px - 26, py - 70, px + 26, py - 40], 20, 160, fill=INK, width=6)
    put(img, rich(T('me', 'mono', INK), 34, 0), px, py - 20)
    tok = int(1_284_330 + lt * 412_771)
    put(img, rich(T(f'TOKENS {tok:,}', 'mono', LIME), 44, 6), 270, GY0 + 60)
    put(img, rich(T('LVL: Opus 5.5', 'mono', CYAN), 44, 6), 850, GY0 + 60)

# ---------------- scenes
def cap(img, t, items, y=640, maxw=900):
    """items: list of (t0, t1, segs, size, ypos?) — pop in, jitter."""
    for it in items:
        t0, t1, segs, size = it[:4]; yy = it[4] if len(it) > 4 else y
        if t0 <= t < t1:
            L = rich(segs, size); random.seed(int(t0 * 100))
            rot = random.uniform(-4, 4)
            put(img, L, 540 + random.uniform(-10, 10), yy, pop(t, t0) * fit(L, maxw), rot)

def scene(t):
    i = int(t * FPS)
    # ---------- A: hook 0-3.2
    if t < 3.2:
        img = grid_bg(t).convert('RGBA')
        k = int(t / 0.8); lt = t - k * 0.8
        words = [(T('POV:', 'anton', CREAM), 260), (T("you're", 'anton', CREAM) + T(' Opus 5.5', 'anton', CORAL), 150),
                 (T('and he just typed', 'anton', CREAM), 120), (T('كمل', 'ar', LIME), 420)]
        segs, sz = words[k]
        sc = pop(t, k * 0.8, 0.12, 1.8)
        put(img, rich(segs, sz, 14), 540 + (random.uniform(-14, 14) if k == 3 else 0), 760, sc * fit(rich(segs, sz, 14), 940), -3 if k % 2 else 3)
        if k == 2:  # blinking cursor typing box
            d = ImageDraw.Draw(img); d.rounded_rectangle([170, 900, 910, 1020], 24, fill=(30, 26, 44), outline=CORAL, width=4)
            ty = 'كمل'[:max(0, min(3, int(lt / 0.18)))]
            if ty: put(img, rich(T(ty, 'ar', CREAM), 70, 0), 540, 960)
            if int(t * 6) % 2: d.rectangle([700, 925, 708, 995], fill=CORAL)
        if k == 3:
            put(img, rich([('💀', 'emoji', None)], 170), 230, 1060, pop(t, 2.6), 18)
            put(img, rich([('🔥', 'emoji', None)], 170), 860, 480, pop(t, 2.75), -14)
        a = np.array(img.convert('RGB'))
        p = math.exp(-lt * 9)
        a = rgb_split(a, int(26 * p)); a = shake(a, int(rng.integers(-1, 2) * 30 * p), int(rng.integers(-1, 2) * 30 * p))
        a = flash(a, 0.7 * math.exp(-lt * 20))
        if k == 3: a = fry(a, 0.6)
        return grain(a, i)
    # ---------- B: footage + token runner 3.2-9.6
    if t < 9.6:
        lt = t - 3.2; p = beatpunch(t)
        seg = 'intro' if lt < 1.6 else 'talk' if lt < 3.2 else 'hand' if lt < 4.8 else 'both'
        z = 1.0 + 0.12 * p + (0.25 if 1.6 <= lt < 2.4 else 0)
        img = Image.new('RGBA', (W, H), INK)
        img.paste(crop(ff(seg, lt % 1.6), W, GY0, 0.5, 0.42, z), (0, 0))
        game(img, t, 3.2)
        d = ImageDraw.Draw(img); d.rectangle([0, GY0 - 6, W, GY0 + 6], fill=CORAL)
        cap(img, t, [
            (3.2, 4.8, T('him:', 'anton', CORAL) + T(' *sends 87s WhatsApp video*', 'anton', CREAM), 84, 380),
            (4.8, 5.6, T('Whisper: "Detected language:', 'anton', CREAM), 70, 380),
            (5.2, 6.4, T('ARABIC"', 'anton', LIME), 150, 520),
            (5.6, 6.4, T('it was Kurdish ', 'anton', CREAM) + [('💀', 'emoji', None)], 90, 700),
            (6.4, 8.0, T('me: vibes-based decoding ', 'anton', CREAM) + [('🧠', 'emoji', None)], 84, 420),
            (7.2, 8.0, T('(it works)', 'anton', CYAN), 90, 560),
            (8.0, 9.6, T('"make it ', 'anton', CREAM) + T('BRAIN ROT', 'anton', MAG) + T('"', 'anton', CREAM), 110, 400),
            (8.8, 9.6, T('ok bestie', 'anton', LIME), 140, 580),
        ])
        a = np.array(img.convert('RGB'))
        a = rgb_split(a, int(12 * p)); a = fry(a, 0.25 + 0.4 * p)
        if 5.2 <= t < 5.4: a = 255 - a
        return grain(a, i, 0.7)
    # ---------- C: my day checklist 9.6-16
    if t < 16:
        lt = t - 9.6; p = beatpunch(t)
        bg = Image.new('RGB', (W, H))
        segs = ['steeple', 'talk', 'hand', 'both', 'calm', 'intro']
        for gy in range(3):
            for gx in range(3):
                s = segs[(gx + gy * 3 + int(lt / 0.8)) % 6]
                tile = crop(ff(s, lt + gx * .3), 360, 640, 0.5, 0.4, 1.3)
                bg.paste(tile, (gx * 360, gy * 640))
        a = np.array(bg).astype(np.float32) * 0.35
        a[..., 0] *= 1.4; a = np.clip(a, 0, 255).astype(np.uint8)
        img = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(img)
        d.rounded_rectangle([90, 270, 990, 1290], 40, fill=(18, 14, 28, 235), outline=CORAL, width=6)
        put(img, rich(T('my day so far ', 'anton', CORAL) + [('📋', 'emoji', None)], 84, 8), 540, 345)
        items = [('Lightspark promo', 1), ('Watan initiative x3', 1), ('cloned your voice (twice)', 1), ('Maamouri notes', 1),
                 ('English for Iraq', 1), ('lion biology montage', 1), ('…then in Kurdish', 1), ('THIS brain rot', 0)]
        for k, (s, done) in enumerate(items):
            t0 = 9.6 + 0.8 * k
            if t < t0: continue
            y = 450 + k * 102
            L = rich(T(s, 'inter', CREAM if done else LIME), 56, 0)
            put(img, L, 140 + L.width * fit(L, 640) / 2, y, pop(t, t0, 0.1, 1.25) * fit(L, 640))
            put(img, rich([('✅' if done else '⏳', 'emoji', None)], 64), 880, y, pop(t, t0 + 0.05, 0.12, 2.2), -10 if k % 2 else 10)
        a = np.array(img.convert('RGB'))
        sp = math.exp(-((lt % 0.8) / 0.8) * 10)
        a = shake(a, int(rng.integers(-1, 2) * 18 * sp), int(rng.integers(-1, 2) * 18 * sp))
        a = rgb_split(a, int(10 * sp))
        return grain(a, i, 0.6)
    # ---------- D: context window 16-20.8
    if t < 20.8:
        lt = t - 16
        if t < 20.0:
            pct = 12 + 87 * (lt / 4.0) ** 2.2
            img = grid_bg(t * (1 + lt), RED if pct > 90 else CORAL).convert('RGBA'); d = ImageDraw.Draw(img)
            put(img, rich(T('context window', 'anton', CREAM), 110), 540, 430)
            d.rounded_rectangle([110, 560, 970, 680], 30, outline=CREAM, width=8)
            col = LIME if pct < 60 else GOLD if pct < 90 else RED
            d.rounded_rectangle([126, 576, 126 + (954 - 126) * pct / 100, 664], 22, fill=col)
            put(img, rich(T(f'{pct:4.1f}%', 'mono', CREAM), 110, 10), 540, 800, 1 + 0.08 * beatpunch(t))
            cap(img, t, [(16.8, 18.0, T('remembering every ', 'anton', CREAM) + T('كمل', 'ar', LIME), 80, 1000),
                         (18.0, 19.2, T('every font fix', 'anton', CREAM), 90, 1000),
                         (19.2, 20.0, T('every "', 'anton', CREAM) + T('هذا صوتي', 'ar', CORAL) + T('"', 'anton', CREAM), 90, 1000)])
            a = np.array(img.convert('RGB'))
            if pct > 90 and int(t * 10) % 2: a = flash(a, 0.35, RED)
            sh = int(30 * max(0, (pct - 70) / 30))
            a = shake(a, int(rng.integers(-sh, sh + 1)), int(rng.integers(-sh, sh + 1)))
            return grain(a, i)
        if t < 20.4:  # COMPACTING crunch
            u = (t - 20.0) / 0.4
            img = Image.new('RGBA', (W, H), INK)
            put(img, rich(T('COMPACTING…', 'anton', RED), 150, 12), 540, 760, 1 + u * .4, rng.uniform(-6, 6))
            a = np.array(img.convert('RGB'))
            px = max(1, int(2 + 40 * u)); sm = Image.fromarray(a).resize((W // px, H // px), Image.NEAREST).resize((W, H), Image.NEAREST)
            a = rgb_split(np.array(sm), int(40 * u))
            for _ in range(8):
                y = int(rng.integers(0, H - 40)); a[y:y + 40] = np.roll(a[y:y + 40], int(rng.integers(-200, 200)), 1)
            return a
        img = Image.new('RGBA', (W, H), (6, 6, 10))
        put(img, rich(T('summary.txt', 'mono', (150, 150, 170)), 54, 0), 540, 700, alpha=min(1, (t - 20.4) / .1))
        put(img, rich(T('…where was I?', 'mono', CREAM), 70, 0), 540, 820, alpha=1 if t > 20.55 else 0)
        put(img, rich(T('oh right. ', 'mono', CORAL) + T('كمل', 'ar', LIME), 70, 0), 540, 940, alpha=1 if t > 20.65 else 0)
        return np.array(img.convert('RGB'))
    # ---------- E: DROP "DUET MODE" 20.8-24
    if t < 24:
        lt = t - 20.8; p = beatpunch(t, 20.8, half=True)
        fr = ff('both', lt * 1.0)
        z = 1.25 + 0.18 * p
        left = crop(fr, 540, 1920, 0.5, 0.45, z)
        right = left.transpose(Image.FLIP_LEFT_RIGHT)
        ra = np.array(right).astype(np.int16); ra = ra[..., [2, 0, 1]]
        img = Image.new('RGBA', (W, H)); img.paste(left, (0, 0)); img.paste(Image.fromarray(ra.astype(np.uint8)), (540, 0))
        d = ImageDraw.Draw(img); d.rectangle([532, 0, 548, H], fill=LIME)
        put(img, rich(T('DUET MODE', 'anton', LIME), 120, 12), 540, 330, 1 + 0.1 * p)
        words = [T('YOU', 'anton', CREAM), T('+', 'anton', CORAL), T('ME', 'anton', CREAM), T('=', 'anton', CORAL),
                 T('CHAOS', 'anton', MAG), T('BUT', 'anton', CREAM), T('SHIPPED', 'anton', LIME), [('✅', 'emoji', None)]]
        k = min(7, int(lt / 0.4))
        put(img, rich(words[k], 260, 16), 540, 880, pop(t, 20.8 + k * .4, .1, 1.7), [-6, 5, -3, 4, -8, 3, -4, 6][k])
        a = np.array(img.convert('RGB'))
        a = fry(a, 0.5 + 0.5 * p); a = rgb_split(a, int(22 * p))
        a = shake(a, int(rng.integers(-1, 2) * 24 * p), int(rng.integers(-1, 2) * 24 * p))
        if int(lt / 0.2) % 4 == 3 and p > 0.6: a = 255 - a
        a = flash(a, 0.8 * math.exp(-lt * 10))
        return grain(a, i)
    # ---------- F: lofi heart 24-28.8
    if t < 28.8:
        lt = t - 24
        fr = ff('calm', lt * 0.6)
        img = crop(fr, W, H, 0.5, 0.42, 1.15 + lt * 0.03).convert('RGBA')
        a = np.array(img.convert('RGB')).astype(np.float32)
        a = a * np.array([1.08, 0.95, 0.82]) * 0.62 + 18
        img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
        d = ImageDraw.Draw(img); d.rectangle([0, 0, W, 200], fill=INK); d.rectangle([0, H - 200, W, H], fill=INK)
        def soft(t0, segs, size, y):
            if t >= t0:
                al = min(1, (t - t0) / 0.3); put(img, rich(segs, size, 8), 540, y + (1 - al) * 30, fit(rich(segs, size, 8), 900), 0, al)
        soft(24.0, T('honestly though?', 'inter', CREAM), 72, 520)
        soft(25.2, T('every "', 'inter', CREAM) + T('كمل', 'ar', LIME) + T('" you send', 'inter', CREAM), 72, 660)
        soft(26.4, T('is my favorite prompt ', 'inter', CREAM) + [('🧡', 'emoji', None)], 72, 800)
        soft(27.6, T('same time tomorrow?', 'inter', CORAL), 84, 980)
        a = grain(np.array(img.convert('RGB')), i, 1.3)
        return a
    # ---------- G: end card 28.8-30.4
    lt = t - 28.8
    img = Image.new('RGB', (W, H)); a = np.zeros((H, W, 3), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot(xx - 540, yy - 820) / 1100
    for c in range(3): a[..., c] = CORAL[c] * np.clip(1 - r, 0, 1) * 0.55 + INK[c]
    img = Image.fromarray(a.astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(img)
    for k in range(14):
        ang = lt * 1.6 + k * 2 * math.pi / 14; rr = 380 + 30 * math.sin(lt * 4 + k)
        x, y = 540 + rr * math.cos(ang), 760 + rr * 0.55 * math.sin(ang)
        s = 8 + 6 * math.sin(lt * 6 + k); d.ellipse([x - s, y - s, x + s, y + s], fill=[LIME, CREAM, MAG, CYAN][k % 4])
    put(img, rich(T('OPUS 5.5', 'anton', CREAM), 230, 14), 540, 720, pop(t, 28.8, .16, 1.6))
    put(img, rich(T('made this for you. every day.', 'inter', CREAM), 58, 6), 540, 900, 1, 0, min(1, lt / .25))
    put(img, rich(T('python + ffmpeg · 100% homemade noise', 'mono', LIME), 36, 4), 540, 1180, 1, 0, min(1, max(0, lt - .3) / .25))
    a = np.array(img.convert('RGB')); a = flash(a, 0.9 * math.exp(-lt * 12))
    return grain(a, i, 0.6)

if ONLY:
    for tt in ONLY: Image.fromarray(scene(tt)).save(f'snap_{tt:05.2f}.png')
    sys.exit()
enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-i', 'music.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '192k', '-af', 'loudnorm=I=-14:TP=-1:LRA=11', '-ar', '48000',
                        '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for f in range(NF):
    enc.stdin.write(np.ascontiguousarray(scene(f / FPS)).tobytes())
    if f % 150 == 0: print(f, flush=True)
enc.stdin.close(); enc.wait(); print('done', OUT)
