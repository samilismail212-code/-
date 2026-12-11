#!/usr/bin/env python3
"""Math booklets (Al-Tabaay 2027) - colour-block chapter montage built from cover photos.

Different style from the chemistry ads: light editorial look, one full-colour chapter per booklet
(matching its cover colour), polaroid footage card, outlined chapter numbers, colour wipes,
2x2 grid finale with office / address / delivery.

Usage: python3 math_photos.py AUDIO_SOURCE.mp4 COVERS_DIR OUT.mp4 [preview times...]
Audio is taken from AUDIO_SOURCE with its first AUDIO_SKIP seconds removed.
COVERS_DIR holds blue.png, maroon.png, purple.png, green.png and blue_book.png (grid crop).
"""
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
KUFI = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf"
KUFI_REG = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Regular.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

PAPER = (244, 240, 232)
INK = (18, 18, 22)
YELLOW = (255, 205, 40)

TEACHER = "الأستاذ حيدر عبد الأئمة"
OFFICE = "مكتب القيثارة"
ADDRESS = "سنجار، دورة اليرموك"

SRC, COVERS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
AUDIO_SKIP = 8.0
DUR = float(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC])) - AUDIO_SKIP
HOOK = 3.0  # Part 3 hook before the chapters; the source audio starts after it
DUR += HOOK
N = int(DUR * FPS)

HOOK_END = HOOK
END_START = HOOK + 21.0  # chapters are timed to the audio (see start/end)

# chapter: colour, text colour, number, grade, part, footage pieces [(src_start, src_len)], speed
CHAPTERS = [
    dict(col=(150, 178, 204), txt=(20, 35, 60), num="01", grade="السادس العلمي", part="الجزء الأول",
         img="blue.png", grid="blue_book.png", start=HOOK + 0.0, end=HOOK + 4.5),
    dict(col=(112, 28, 44), txt=(255, 255, 255), num="02", grade="السادس العلمي", part="الجزء الثاني",
         img="maroon.png", grid="maroon.png", start=HOOK + 4.5, end=HOOK + 8.6),
    dict(col=(104, 36, 168), txt=(255, 255, 255), num="03", grade="السادس الأدبي", part="المنهج كامل",
         img="purple.png", grid="purple.png", start=HOOK + 8.6, end=HOOK + 14.2),
    dict(col=(24, 118, 98), txt=(255, 255, 255), num="04", grade="السادس العلمي", part="الجزء الثالث",
         img="green.png", grid="green.png", start=HOOK + 14.2, end=HOOK + 21.0),
]


def font(path, size):
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def back(t, s=1.7):  # easeOutBack
    t = clamp(t) - 1
    return 1 + (s + 1) * t ** 3 + s * t ** 2


def prog(t, start, length):
    return clamp((t - start) / length)


def text_layer(txt, fnt, fill):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    bb = d.textbbox((0, 0), txt, font=fnt)
    im = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20 - bb[0], 20), txt, font=fnt, fill=fill)
    return im.crop(im.getbbox())


def outline_layer(txt, fnt, color, width=5, alpha=110):
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    bb = d.textbbox((0, 0), txt, font=fnt, stroke_width=width)
    size = (bb[2] - bb[0] + 40, bb[3] + 40)
    a = Image.new("L", size, 0)
    b = Image.new("L", size, 0)
    ImageDraw.Draw(a).text((20 - bb[0], 20), txt, font=fnt, fill=255, stroke_width=width, stroke_fill=255)
    ImageDraw.Draw(b).text((20 - bb[0], 20), txt, font=fnt, fill=255)
    m = Image.fromarray(np.clip(np.array(a, int) - np.array(b, int), 0, 255).astype("uint8"))
    im = Image.new("RGBA", size, color + (0,))
    im.putalpha(m.point(lambda v: v * alpha // 255))
    return im.crop(im.getbbox())


def paste(canvas, layer, x, y, alpha=1.0, scale=1.0, anchor="c"):
    if alpha <= 0.001:
        return
    if scale != 1.0:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.LANCZOS)
    if alpha < 1:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    if anchor == "c":
        x, y = x - layer.width / 2, y - layer.height / 2
    elif anchor == "r":  # x = right edge, y = top
        x = x - layer.width
    canvas.alpha_composite(layer, (int(x), int(y)))


def reveal(canvas, layer, right_x, top_y, p):
    """Text rises out of an invisible slot (masked from below)."""
    if p <= 0:
        return
    off = int(layer.height * (1 - ease(p)))
    vis = layer.crop((0, 0, layer.width, layer.height - off))
    canvas.alpha_composite(vis, (int(right_x - layer.width), int(top_y + off)))


def card(img, border=16, angle=-2.5):
    w, h = img.size
    out = Image.new("RGBA", (w + border * 2, h + border * 2), (255, 255, 255, 255))
    out.paste(img, (border, border))
    pad = 70
    full = Image.new("RGBA", (out.width + pad * 2, out.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", full.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((pad + 10, pad + 24, pad + out.width + 10, pad + out.height + 24), fill=(0, 0, 0, 120))
    full.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
    full.alpha_composite(out, (pad, pad))
    return full.rotate(angle, resample=Image.BICUBIC, expand=False)


def stripes(col):
    im = Image.new("RGBA", (W, H), col + (255,))
    d = ImageDraw.Draw(im)
    dark = tuple(max(0, c - 14) for c in col) + (255,)
    for x in range(-H, W + H, 90):
        d.line([(x, 0), (x + H, H)], fill=dark, width=26)
    return im


def pin_icon(size, color):
    s = size * 4
    im = Image.new("RGBA", (s, int(s * 1.35)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s, s), fill=color)
    d.polygon([(s * 0.12, s * 0.7), (s * 0.88, s * 0.7), (s * 0.5, s * 1.33)], fill=color)
    d.ellipse((s * 0.3, s * 0.3, s * 0.7, s * 0.7), fill=INK)
    return im.resize((size, int(size * 1.35)), Image.LANCZOS)


def truck_icon(size, color):
    s = size * 4
    im = Image.new("RGBA", (int(s * 1.5), s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((s * 0.45, s * 0.1, s * 1.45, s * 0.72), s * 0.06, fill=color)
    d.polygon([(s * 0.05, s * 0.72), (s * 0.05, s * 0.42), (s * 0.15, s * 0.25), (s * 0.42, s * 0.25),
               (s * 0.42, s * 0.72)], fill=color)
    d.polygon([(s * 0.12, s * 0.42), (s * 0.19, s * 0.31), (s * 0.35, s * 0.31), (s * 0.35, s * 0.42)], fill=INK)
    for cx in (s * 0.25, s * 1.15):
        d.ellipse((cx - s * 0.15, s * 0.62, cx + s * 0.15, s * 0.92), fill=INK, outline=color, width=int(s * 0.06))
    return im.resize((int(size * 1.5), size), Image.LANCZOS)


# ---------------------------------------------------------------- footage
CARD_W, CARD_H = 740, 1060


class Clip:
    """Sequential reader over several source pieces, cropped to the card size, with speed change."""

    def __init__(self, pieces, speed, w=CARD_W, h=CARD_H):
        self.pieces, self.speed, self.w, self.h = list(pieces), speed, w, h
        self.p, self.last = None, None
        self._open()

    def _open(self):
        if not self.pieces:
            self.p = None
            return
        st, ln = self.pieces.pop(0)
        sw = self.w
        sh = int(sw * 850 / 478)
        vf = (f"setpts=PTS/{self.speed},fps={FPS},scale={sw}:{sh}:flags=lanczos,"
              f"crop={self.w}:{self.h}:0:{max(0, int((sh - self.h) * 0.35))},eq=contrast=1.05:saturation=1.1")
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(st), "-t", str(ln), "-i", SRC, "-an",
                                   "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)

    def next(self):
        while self.p is not None:
            buf = self.p.stdout.read(self.w * self.h * 3)
            if len(buf) == self.w * self.h * 3:
                self.last = Image.frombytes("RGB", (self.w, self.h), buf)
                return self.last
            self._open()
        return self.last


def still(t, w, h):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-ss", str(t), "-i", SRC, "-frames:v", "1",
                                   "-vf", f"scale={w}:{int(w * 850 / 478)},crop={w}:{h}:0:{int(w * 0.06)}",
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    return Image.frombytes("RGB", (w, h), raw)


# ---------------------------------------------------------------- assets
F = lambda s: font(KUFI, s)
FR = lambda s: font(KUFI_REG, s)
for ch in CHAPTERS:
    ch["bg"] = stripes(ch["col"])
    ch["L_num"] = outline_layer(ch["num"], font(SANS, 520), ch["txt"], width=6, alpha=120)
    ch["L_grade"] = text_layer(ch["grade"], F(78), ch["txt"])
    ch["L_part"] = text_layer(ch["part"], F(132), YELLOW if ch["txt"] == (255, 255, 255) else INK)
    ch["L_subj"] = text_layer("الرياضيات", FR(52), ch["txt"])
    ch["L_year"] = text_layer("2027", font(SANS, 46), ch["txt"])

GRID_W, GRID_H = 470, 640


def fit(img, w, h):
    """Cover-fit an image into w x h."""
    sc = max(w / img.width, h / img.height)
    im = img.resize((int(img.width * sc + 0.5), int(img.height * sc + 0.5)), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((l, t, l + w, t + h))


for ch in CHAPTERS:
    src = Image.open(f"{COVERS}/{ch['img']}").convert("RGB")
    ch["cw"] = CARD_W
    ch["chh"] = min(1080, int(CARD_W * src.height / src.width))
    # pre-upscaled base (12% larger than the card) for a sharp slow push-in
    ch["base"] = fit(src, int(ch["cw"] * 1.12), int(ch["chh"] * 1.12)).filter(
        ImageFilter.UnsharpMask(radius=2, percent=80, threshold=2))
STILLS = [fit(Image.open(f"{COVERS}/{ch['grid']}").convert("RGB"), GRID_W, GRID_H) for ch in CHAPTERS]

L_math_big = text_layer("الرياضيات", F(170), (255, 255, 255))
L_teacher_w = text_layer(TEACHER, F(64), YELLOW)
L_count = text_layer("4 ملازم جديدة", F(70), INK)
L_year_hook = text_layer("2027", font(SANS, 90), INK)
L_end_title = text_layer("ملازم الرياضيات 2027", F(66), INK)
L_end_teacher = text_layer(TEACHER, FR(50), INK)
L_avail = text_layer("متوفرة الآن لدى", FR(54), (235, 235, 235))
L_office = text_layer(OFFICE, F(104), YELLOW)
L_addr = text_layer(ADDRESS, F(60), (255, 255, 255))
L_deliv = text_layer("خدمة التوصيل متوفرة", F(56), (255, 255, 255))
PIN = pin_icon(56, YELLOW)
TRUCK = truck_icon(58, YELLOW)

readers = {}


def get_reader(key, make):
    if key not in readers:
        readers[key] = make()
    return readers[key]


def wipe(canvas, col, p):
    """Colour block sweeping up from the bottom with a black leading stripe."""
    if p <= 0:
        return
    y = int(H * (1 - ease(p)))
    d = ImageDraw.Draw(canvas)
    d.rectangle((0, y, W, H), fill=col + (255,))
    d.rectangle((0, y - 36, W, y), fill=INK + (255,))
    d.rectangle((0, y - 50, W, y - 36), fill=YELLOW + (255,))


def progress_dots(c, idx, color):
    for k in range(4):
        x = 90 + k * 50
        box = (x, 1830, x + 32, 1850)
        ImageDraw.Draw(c).rectangle(box, fill=color + ((255,) if k <= idx else (90,)))


# ---------------------------------------------------------------- render
GREEN = CHAPTERS[3]
G_SRC = Image.open(f"{COVERS}/{GREEN['img']}").convert("RGB")
G_TIGHT = G_SRC.crop((38, 28, 366, 452))
G_BOOK = card(G_TIGHT.resize((820, int(820 * G_TIGHT.height / G_TIGHT.width)), Image.LANCZOS)
              .filter(ImageFilter.UnsharpMask(2, 80, 2)), border=12, angle=0)
G_DETAILS = [  # (crop box on the cover, caption)
    ((128, 18, 322, 170), "ملزمة الرياضيات"),
    ((150, 172, 322, 306), "السادس العلمي"),
    ((78, 282, 300, 455), "طبعة 2027"),
]
G_DETAIL_IMG = [fit(G_SRC.crop(b), W, int(W * 0.78)).filter(ImageFilter.UnsharpMask(2, 90, 2)) for b, _ in G_DETAILS]
G_DETAIL_CAP = [text_layer(c, F(84), (255, 255, 255)) for _, c in G_DETAILS]
L_h_new = text_layer("وصل", F(70), INK)
L_h_part = text_layer("الجزء الثالث", F(150), YELLOW)
L_h_sub = text_layer("رياضيات السادس العلمي", F(64), (255, 255, 255))
GLOW = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(GLOW).ellipse((W / 2 - 620, 300, W / 2 + 620, 1500), fill=GREEN["col"] + (200,))
GLOW = GLOW.filter(ImageFilter.GaussianBlur(160))
HITS = [0.22, 1.30, 1.72, 2.14]  # impact times (also used by the hook sound)


def render_hook(t):
    c = Image.new("RGBA", (W, H), (10, 22, 20, 255))
    c.alpha_composite(GLOW)
    if t < 1.30 or t >= 2.56:
        # booklet slams in, shakes, then the label
        if t < 1.30:
            p = ease(prog(t, 0.0, 0.22))
            sc = 1.9 - 0.9 * p
        else:
            sc = 0.8 + 0.06 * ease(prog(t, 2.56, 0.44))
        shake = 22 * math.exp(-(t - 0.22) * 9) if t > 0.22 and t < 1.3 else 0
        dx = shake * math.sin(t * 90)
        dy = shake * math.cos(t * 77)
        paste(c, G_BOOK, W / 2 + dx, 830 + dy, ease(prog(t, 0.0, 0.12)), sc * 1.0)
        if t < 1.30:
            tp = ease(prog(t, 0.35, 0.25))
            tag = Image.new("RGBA", (L_h_new.width + 70, L_h_new.height + 36), YELLOW + (255,))
            tag.alpha_composite(L_h_new, (35, 18))
            paste(c, tag, W / 2, 250, tp, 0.6 + 0.4 * back(prog(t, 0.35, 0.3)))
            paste(c, L_h_part, W / 2, 1560, ease(prog(t, 0.5, 0.25)), 1.4 - 0.4 * ease(prog(t, 0.5, 0.25)))
            paste(c, L_h_sub, W / 2, 1720, ease(prog(t, 0.7, 0.3)))
    else:
        # three punch-in close-ups of the cover
        k = min(2, int((t - 1.30) / 0.42))
        lt = t - (1.30 + 0.42 * k)
        img = G_DETAIL_IMG[k]
        z = 1.12 - 0.12 * ease(lt / 0.42)
        paste(c, card(img, border=10, angle=(-3, 3, -2)[k]), W / 2, 820, 1.0, z * 0.92)
        bar_y = 1500
        ImageDraw.Draw(c).rectangle((0, bar_y - 80, W, bar_y + 80), fill=INK + (255,))
        ImageDraw.Draw(c).rectangle((0, bar_y + 70, W, bar_y + 80), fill=YELLOW + (255,))
        paste(c, G_DETAIL_CAP[k], W / 2 + 120 * (1 - ease(lt / 0.2)), bar_y, ease(lt / 0.12))
    for h in HITS:
        if h <= t < h + 0.12:
            c.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(170 * (1 - (t - h) / 0.12)))))
    return c


def hook_sound(path):
    sr = 44100
    n = int(sr * HOOK)
    t = np.arange(n) / sr
    out = np.zeros(n)
    rng = np.random.default_rng(3)
    # riser into the first slam
    e = int(HITS[0] * sr)
    out[:e] += 0.25 * np.linspace(0, 1, e) ** 2 * np.convolve(rng.standard_normal(e), np.ones(6) / 6, "same")
    for h in HITS:
        s = int(h * sr)
        L = min(n - s, int(0.7 * sr))
        tt = np.arange(L) / sr
        f = 40 + 140 * np.exp(-tt * 25)
        out[s:s + L] += 0.9 * np.exp(-tt * 6) * np.sin(2 * np.pi * np.cumsum(f) / sr)
        nl = min(n - s, int(0.15 * sr))
        out[s:s + nl] += 0.3 * rng.standard_normal(nl) * np.exp(-np.arange(nl) / sr * 30)
    # whoosh into the wipe
    s = int(2.55 * sr)
    L = n - s
    out[s:] += 0.35 * np.sin(np.linspace(0, np.pi, L)) * np.convolve(rng.standard_normal(L), np.ones(10) / 10, "same")
    out = np.tanh(out * 1.2) * 0.8
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((out * 32767).astype(np.int16).tobytes())


def render_chapter(idx, lt, t):
    ch = CHAPTERS[idx]
    c = ch["bg"].copy()
    # big outline number drifting up
    paste(c, ch["L_num"], 60, 40 - 40 * prog(lt, 0, ch["end"] - ch["start"]), ease(prog(lt, 0.05, 0.4)), anchor="l")
    # Ken Burns on the still: push in from 1.0 to 1.12 with a slight upward drift
    base = ch["base"]
    k = ease(prog(lt, 0, ch["end"] - ch["start"])) if lt > 0 else 0
    zw, zh = base.width / (1.0 + 0.12 * k), base.height / (1.0 + 0.12 * k)
    cx, cy = base.width / 2, base.height / 2 + 0.03 * base.height * (0.5 - k)
    fr = base.crop((int(cx - zw / 2), int(cy - zh / 2), int(cx + zw / 2), int(cy + zh / 2))
                   ).resize((ch["cw"], ch["chh"]), Image.BICUBIC)
    cd = card(fr, angle=-2.5 if idx % 2 == 0 else 2.5)
    p = back(prog(lt, 0.1, 0.55))
    paste(c, cd, W / 2 + (W * 1.0) * (1 - p) * (1 if idx % 2 == 0 else -1), 820)
    # text block, right aligned (RTL)
    rx = W - 80
    reveal(c, ch["L_subj"], rx, 1450, prog(lt, 0.55, 0.4))
    reveal(c, ch["L_grade"], rx, 1530, prog(lt, 0.7, 0.4))
    reveal(c, ch["L_part"], rx, 1640, prog(lt, 0.85, 0.45))
    paste(c, ch["L_year"], 90, 1470, ease(prog(lt, 1.0, 0.4)), anchor="l")
    progress_dots(c, idx, ch["txt"])
    # quick white flash on entry
    if lt < 0.2:
        c.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - lt / 0.2)))))
    return c


def render_end(lt, t):
    c = Image.new("RGBA", (W, H), PAPER + (255,))
    paste(c, L_end_title, W / 2, 150, ease(prog(lt, 0.2, 0.4)))
    paste(c, L_end_teacher, W / 2, 240, ease(prog(lt, 0.4, 0.4)))
    pos = [(W * 0.27, 640), (W * 0.73, 640), (W * 0.27, 1310), (W * 0.73, 1310)]
    for k in range(4):
        st = 0.3 + k * 0.18
        s = back(prog(lt, st, 0.45))
        if s <= 0:
            continue
        tile = Image.new("RGBA", (GRID_W + 16, GRID_H + 16), CHAPTERS[k]["col"] + (255,))
        tile.paste(STILLS[k], (8, 8))
        num = text_layer(CHAPTERS[k]["num"], font(SANS, 44), (255, 255, 255))
        ImageDraw.Draw(tile).rectangle((0, 0, num.width + 30, num.height + 24), fill=CHAPTERS[k]["col"] + (255,))
        tile.alpha_composite(num, (15, 12))
        m = ease(prog(lt, 2.2, 0.6))
        x = pos[k][0] + (W / 2 - pos[k][0]) * 0.22 * m
        y = pos[k][1] + ((520 if k < 2 else 1035) - pos[k][1]) * m
        paste(c, tile, x, y, 1.0, max(0.01, s * (1 - 0.25 * m)))
    # black info panel slides up
    pp = ease(prog(lt, 2.2, 0.6))
    if pp > 0:
        top = int(H - 560 * pp)
        d = ImageDraw.Draw(c)
        d.rectangle((0, top, W, H), fill=INK + (255,))
        d.rectangle((0, top, W, top + 12), fill=YELLOW + (255,))
        paste(c, L_avail, W / 2, top + 90, ease(prog(lt, 2.6, 0.4)))
        paste(c, L_office, W / 2, top + 200, ease(prog(lt, 2.8, 0.4)),
              (1.25 - 0.25 * ease(prog(lt, 2.8, 0.4))) * (1 + 0.02 * math.sin(lt * 5)))
        a3 = ease(prog(lt, 3.3, 0.4))
        paste(c, L_addr, W / 2 + 30, top + 330, a3)
        paste(c, PIN, W / 2 + L_addr.width / 2 + 50, top + 330, a3)
        a4 = ease(prog(lt, 3.8, 0.4))
        paste(c, L_deliv, W / 2 + 40, top + 440, a4)
        paste(c, TRUCK, W / 2 - L_deliv.width / 2 - 40 - 300 * (1 - a4), top + 440, a4)
    if t > DUR - 0.6:
        c.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * prog(t, DUR - 0.6, 0.6)))))
    return c


def render(i):
    t = i / FPS
    if t < HOOK_END:
        c = render_hook(t)
        wipe(c, CHAPTERS[0]["col"], prog(t, HOOK_END - 0.4, 0.4))
    elif t < END_START:
        idx = next(k for k, ch in enumerate(CHAPTERS) if t < ch["end"])
        lt = t - CHAPTERS[idx]["start"]
        ln = CHAPTERS[idx]["end"] - CHAPTERS[idx]["start"]
        c = render_chapter(idx, lt, t)
        nxt = CHAPTERS[idx + 1]["col"] if idx < 3 else PAPER
        wipe(c, nxt, prog(lt, ln - 0.4, 0.4))
    else:
        c = render_end(t - END_START, t)
    return c.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 4:  # preview stills
        for ts in sys.argv[4:]:
            readers.clear()
            render(int(float(ts) * FPS)).save(f"{OUT}_{ts}.jpg", quality=85)
        sys.exit(0)
    hook_wav, mix_wav = OUT + ".hook.wav", OUT + ".mix.wav"
    hook_sound(hook_wav)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(AUDIO_SKIP), "-i", SRC, "-i", hook_wav, "-filter_complex",
         f"[0:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,afade=t=in:d=0.15[m];"
         f"[1:a]aresample=44100,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:{HOOK},apad=whole_dur={HOOK}[h];"
         f"[h][m]concat=n=2:v=0:a=1,atrim=0:{DUR:.3f},"
         f"afade=t=out:st={DUR - 1.0:.2f}:d=1.0[a]", "-map", "[a]", mix_wav], check=True)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-i", mix_wav, "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(N):
        ff.stdin.write(render(i).tobytes())
        if i % 150 == 0:
            print(f"frame {i}/{N}", flush=True)
    ff.stdin.close()
    ff.wait()
    os.remove(hook_wav)
    os.remove(mix_wav)
    print("done", OUT)
