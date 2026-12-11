#!/usr/bin/env python3
"""Chemistry booklets (Prof. Hussein Qais Al-Hashemi, 2027) - "hazard / lab warning" montage.

Style (different from the earlier ads): full-bleed footage kept time-locked to the original audio,
yellow/black caution tapes, glitch (RGB split + slice) transitions, film grain, typed checklists of
each booklet's chapters, a 0 -> 964 counter, and a caution-tape end card with office/address/delivery.

Usage: python3 chem_hazard.py SOURCE.mp4 OUT.mp4 [preview times...]
"""
import math
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
KUFI = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf"
KUFI_REG = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Regular.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
YEL = (255, 214, 0)
BLK = (12, 12, 12)
WHITE = (255, 255, 255)

TEACHER = "حسين قيس الهاشمي"
OFFICE = "مكتب القيثارة"
ADDRESS = "سنجار، دورة اليرموك"

SRC, OUT = sys.argv[1], sys.argv[2]
DUR = float(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC]))
N = int(DUR * FPS)

# sections are time-locked to the source footage (and therefore to its audio)
CUTS = [8.4, 14.8, 21.0, 29.0]
HOOK_END = 1.4


def font(path, size):
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


F = lambda s: font(KUFI, s)
FR = lambda s: font(KUFI_REG, s)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def back(t, s=1.8):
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


def paste(canvas, layer, x, y, alpha=1.0, scale=1.0, anchor="c"):
    if alpha <= 0.001 or layer is None:
        return
    if scale != 1.0:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.LANCZOS)
    if alpha < 1:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    if anchor == "c":
        x, y = x - layer.width / 2, y - layer.height / 2
    elif anchor == "r":
        x = x - layer.width
    canvas.alpha_composite(layer, (int(x), int(y)))


def typed(layer, p):
    """RTL typing: reveal the layer from its right edge."""
    if p <= 0:
        return None
    w = max(1, int(layer.width * clamp(p)))
    return layer.crop((layer.width - w, 0, layer.width, layer.height))


def tag(txt, fnt, fg=BLK, bg=YEL, padx=34, pady=14):
    t = text_layer(txt, fnt, fg)
    im = Image.new("RGBA", (t.width + padx * 2, t.height + pady * 2), bg + (255,))
    im.alpha_composite(t, (padx, pady))
    return im


def hazard_icon(size):
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(s / 2, s * 0.06), (s * 0.97, s * 0.92), (s * 0.03, s * 0.92)], fill=YEL)
    d.polygon([(s / 2, s * 0.22), (s * 0.84, s * 0.84), (s * 0.16, s * 0.84)], fill=BLK)
    d.rectangle((s * 0.46, s * 0.38, s * 0.54, s * 0.66), fill=YEL)
    d.ellipse((s * 0.45, s * 0.71, s * 0.55, s * 0.80), fill=YEL)
    return im.resize((size, size), Image.LANCZOS)


def pin_icon(size, color=YEL):
    s = size * 4
    im = Image.new("RGBA", (s, int(s * 1.35)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s, s), fill=color)
    d.polygon([(s * 0.12, s * 0.7), (s * 0.88, s * 0.7), (s * 0.5, s * 1.33)], fill=color)
    d.ellipse((s * 0.3, s * 0.3, s * 0.7, s * 0.7), fill=BLK)
    return im.resize((size, int(size * 1.35)), Image.LANCZOS)


def truck_icon(size, color=YEL):
    s = size * 4
    im = Image.new("RGBA", (int(s * 1.5), s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((s * 0.45, s * 0.1, s * 1.45, s * 0.72), s * 0.06, fill=color)
    d.polygon([(s * 0.05, s * 0.72), (s * 0.05, s * 0.42), (s * 0.15, s * 0.25), (s * 0.42, s * 0.25),
               (s * 0.42, s * 0.72)], fill=color)
    d.polygon([(s * 0.12, s * 0.42), (s * 0.19, s * 0.31), (s * 0.35, s * 0.31), (s * 0.35, s * 0.42)], fill=BLK)
    for cx in (s * 0.25, s * 1.15):
        d.ellipse((cx - s * 0.15, s * 0.62, cx + s * 0.15, s * 0.92), fill=BLK, outline=color, width=int(s * 0.06))
    return im.resize((int(size * 1.5), size), Image.LANCZOS)


# ---------------------------------------------------------------- caution tape
TAPE_H = 120
_tape_txt = text_layer("ملازم الكيمياء 2027", F(54), BLK)


def make_tape(length):
    im = Image.new("RGBA", (length, TAPE_H), YEL + (255,))
    d = ImageDraw.Draw(im)
    seg = 300 + _tape_txt.width + 60
    x = 0
    while x < length:
        for k in range(0, 300, 60):  # stripes block
            xx = x + k
            d.polygon([(xx, 0), (xx + 30, 0), (xx + 30 - TAPE_H * 0.5, TAPE_H), (xx - TAPE_H * 0.5, TAPE_H)], fill=BLK)
        im.alpha_composite(_tape_txt, (x + 330, (TAPE_H - _tape_txt.height) // 2))
        x += seg
    d.rectangle((0, 0, length, 6), fill=BLK)
    d.rectangle((0, TAPE_H - 6, length, TAPE_H), fill=BLK)
    return im, seg


TAPE, TAPE_SEG = make_tape(3600)


def draw_tape(canvas, angle, cy, offset, scroll):
    """Tape rotated by angle, centred vertically at cy, slid horizontally by offset, scrolling."""
    x0 = int(scroll) % TAPE_SEG
    strip = TAPE.crop((x0, 0, x0 + 2200, TAPE_H))
    big = Image.new("RGBA", (2200, 2200), (0, 0, 0, 0))
    sh = Image.new("RGBA", (2200, TAPE_H + 40), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((0, 20, 2200, TAPE_H + 20), fill=(0, 0, 0, 150))
    big.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (0, 1100 - TAPE_H // 2 - 6))
    big.alpha_composite(strip, (0, 1100 - TAPE_H // 2))
    big = big.rotate(angle, resample=Image.BICUBIC)
    canvas.alpha_composite(big, (int(W / 2 - 1100 + offset), int(cy - 1100)))


# ---------------------------------------------------------------- static overlays
def make_vignette():
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.62)) ** 2)
    a = np.clip((r - 0.55) / 0.6, 0, 1) ** 1.5 * 210
    im = Image.new("RGBA", (W, H), BLK + (0,))
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    return im


VIGNETTE = make_vignette()
rng = np.random.default_rng(11)
GRAIN = []
for _ in range(6):
    g = rng.integers(0, 255, (H // 2, W // 2), dtype=np.uint8)
    im = Image.fromarray(g).resize((W, H), Image.NEAREST).convert("RGBA")
    im.putalpha(12)
    GRAIN.append(im)


def bottom_shade(h0=0.55, a_max=235):
    col = np.clip((np.arange(H) - H * h0) / (H * (1 - h0)), 0, 1) ** 1.2 * a_max
    im = Image.new("RGBA", (W, H), BLK + (0,))
    im.putalpha(Image.fromarray(np.repeat(col[:, None], W, 1).astype(np.uint8)))
    return im


SHADE_B = bottom_shade()
SHADE_T = SHADE_B.transpose(Image.FLIP_TOP_BOTTOM)

# ---------------------------------------------------------------- text assets
L_arrived = text_layer("وصلت", F(250), YEL)
L_arrived_sub = text_layer("ملازم الكيمياء للسادس العلمي", F(62), WHITE)
HAZ = hazard_icon(84)

SECTIONS = [
    dict(t0=0.0, t1=CUTS[0], tag="الجزء الثاني",
         items=["4  الكيمياء الكهربائية", "5  الكيمياء التناسقية", "6  طرائق التحليل الكيميائي",
                "7  الكيمياء العضوية", "8  الكيمياء الحياتية", "الواجبات"], start=HOOK_END + 0.3),
    dict(t0=CUTS[0], t1=CUTS[1], tag="الجزء الأول",
         items=["1  الثرموداينمك", "2  الاتزان الكيميائي", "3  الاتزان الأيوني", "الواجبات"], start=CUTS[0] + 0.4),
    dict(t0=CUTS[1], t1=CUTS[2], tag="وزاريات الكيمياء", items=None, start=CUTS[1] + 0.3),
    dict(t0=CUTS[2], t1=CUTS[3], tag="الجزء الثاني", items=None, start=CUTS[2] + 0.3),
]
for s in SECTIONS:
    s["L_tag"] = tag(s["tag"], F(58))
    if s["items"]:
        s["L_items"] = [text_layer(it, F(50), WHITE) for it in s["items"]]
L_list_title = text_layer("محتويات الملزمة", FR(40), YEL)
L_2027 = text_layer("2027", font(SANS, 54), YEL)

# 964 section
L_q = text_layer("سؤال وزاري مع الحلول", F(70), WHITE)
L_years = tag("من 2013 إلى 2026", F(52))
# teacher section
L_prof = text_layer("الأستاذ", FR(58), WHITE)
L_teacher = text_layer(TEACHER, F(92), YEL)
L_grade = text_layer("للسادس العلمي", F(60), WHITE)
L_parts = [tag("الجزء الأول", F(44), BLK, YEL, 26, 10), tag("الجزء الثاني", F(44), BLK, YEL, 26, 10),
           tag("وزاريات 964", F(44), BLK, YEL, 26, 10)]
# end card
L_avail = text_layer("متوفرة الآن لدى", FR(64), WHITE)
L_office = text_layer(OFFICE, F(140), YEL)
L_addr = text_layer(ADDRESS, F(70), WHITE)
L_deliv = text_layer("خدمة التوصيل متوفرة", F(66), WHITE)
PIN = pin_icon(64)
TRUCK = truck_icon(70)


# ---------------------------------------------------------------- footage
class Reader:
    def __init__(self, start=0.0):
        vf = (f"fps={FPS},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.8,"
              "eq=contrast=1.08:saturation=1.12:brightness=-0.02")
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(start), "-i", SRC, "-an", "-vf", vf,
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.last = None

    def next(self):
        buf = self.p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3:
            self.last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        return self.last


def glitch(arr, amt, seed):
    """RGB split + horizontal slice displacement. amt in [0,1]."""
    if amt <= 0:
        return arr
    r = np.random.default_rng(seed)
    out = arr.copy()
    k = int(28 * amt)
    out[:, :, 0] = np.roll(arr[:, :, 0], k, axis=1)
    out[:, :, 2] = np.roll(arr[:, :, 2], -k, axis=1)
    for _ in range(int(10 * amt) + 1):
        y = r.integers(0, H - 40)
        h = r.integers(12, 120)
        out[y:y + h] = np.roll(out[y:y + h], int(r.integers(-160, 160) * amt), axis=1)
    return out


# ---------------------------------------------------------------- render
def checklist(c, sec, t):
    items = sec["L_items"]
    lt = t - sec["start"]
    if lt < 0:
        return
    n = len(items)
    row = 74
    panel_h = 110 + n * row
    top = H - 170 - panel_h
    p = ease(prog(lt, 0, 0.35))
    if p <= 0:
        return
    pw = int(780 * p)
    d = ImageDraw.Draw(c)
    d.rectangle((W - 60 - pw, top, W - 60, top + panel_h), fill=(0, 0, 0, 190))
    d.rectangle((W - 68, top, W - 60, top + panel_h), fill=YEL)
    paste(c, L_list_title, W - 100, top + 22, ease(prog(lt, 0.2, 0.3)), anchor="r")
    for k, it in enumerate(items):
        st = 0.35 + k * 0.42
        tp = prog(lt, st, 0.35)
        if tp <= 0:
            continue
        y = top + 90 + k * row
        bx = W - 140
        d.rectangle((bx, y + 8, bx + 40, y + 48), outline=YEL, width=4)
        if tp >= 1:  # tick
            d.line([(bx + 8, y + 28), (bx + 18, y + 40), (bx + 34, y + 14)], fill=YEL, width=6)
        paste(c, typed(it, tp), bx - 24, y + 2, anchor="r")


def render(i, reader):
    t = i / FPS
    fr = reader.next()
    # glitch around cuts
    g = 0.0
    for ct in CUTS:
        d = abs(t - ct)
        if d < 0.22:
            g = max(g, 1 - d / 0.22)
    if t < 0.15:
        g = max(g, 1 - t / 0.15)
    arr = glitch(fr, g, i)
    if t >= CUTS[3]:  # end card background: blurred & dark
        small = Image.fromarray(arr).resize((W // 4, H // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
        c = small.resize((W, H), Image.BILINEAR).convert("RGBA")
        c.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(170 * ease(prog(t, CUTS[3], 0.4))))))
    else:
        c = Image.fromarray(arr).convert("RGBA")
    c.alpha_composite(VIGNETTE)

    if t < HOOK_END:  # ---- hook
        dark = 1 - ease(prog(t, 1.1, 0.3))
        c.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(200 * dark))))
        pin = ease(prog(t, 0.0, 0.25))
        out = ease(prog(t, 1.1, 0.3))
        draw_tape(c, 11, 520, -1500 * (1 - pin) + 1800 * out, t * 500)
        draw_tape(c, -9, 1420, 1500 * (1 - pin) - 1800 * out, -t * 500)
        jit = (np.random.default_rng(i).integers(-12, 12) if t < 0.9 else 0)
        a = ease(prog(t, 0.25, 0.15)) * (1 - out)
        paste(c, L_arrived, W / 2 + jit, 900, a, 1.5 - 0.5 * back(prog(t, 0.25, 0.3)))
        paste(c, L_arrived_sub, W / 2, 1100, ease(prog(t, 0.5, 0.3)) * (1 - out))
    elif t < CUTS[3]:  # ---- sections
        sec = next(s for s in SECTIONS if s["t0"] <= t < s["t1"])
        lt = t - sec["start"]
        c.alpha_composite(SHADE_T)
        # HUD: hazard icon + tag (top right), 2027 (top left)
        tp = back(prog(lt, 0, 0.35))
        if tp > 0:
            paste(c, sec["L_tag"], W - 60 + (1 - tp) * 500, 110, 1.0, anchor="r")
            paste(c, HAZ, W - 80 - sec["L_tag"].width - 60 + (1 - tp) * 500, 150, 1.0)
        paste(c, L_2027, 60, 120, ease(prog(lt, 0.2, 0.3)), anchor="l")
        if sec["items"]:
            c.alpha_composite(SHADE_B)
            checklist(c, sec, t)
        elif sec["tag"] == "وزاريات الكيمياء":
            c.alpha_composite(SHADE_B)
            cp = ease(prog(lt, 0.2, 1.6))
            num = int(round(964 * cp))
            L_num = text_layer(f"+{num}", font(SANS, 230), YEL)
            pop = 1 + 0.12 * math.exp(-(lt - 1.8) * 8) if lt > 1.8 else 1
            paste(c, L_num, W / 2, 1420, ease(prog(lt, 0.15, 0.2)), pop)
            paste(c, L_q, W / 2, 1600, ease(prog(lt, 1.0, 0.4)))
            paste(c, L_years, W / 2, 1730, ease(prog(lt, 1.6, 0.4)), 0.8 + 0.2 * back(prog(lt, 1.6, 0.4)))
        else:  # teacher
            c.alpha_composite(SHADE_B)
            paste(c, typed(L_prof, prog(lt, 0.2, 0.3)), W - 90, 1290, anchor="r")
            paste(c, typed(L_teacher, prog(lt, 0.45, 0.8)), W - 90, 1380, anchor="r")
            ImageDraw.Draw(c).rectangle((W - 90 - int(L_teacher.width * ease(prog(lt, 1.3, 0.4))), 1545,
                                         W - 90, 1555), fill=YEL)
            paste(c, typed(L_grade, prog(lt, 1.5, 0.4)), W - 90, 1580, anchor="r")
            x = W - 90
            for k, chip in enumerate(L_parts):
                p = back(prog(lt, 2.3 + k * 0.25, 0.35))
                if p > 0:
                    paste(c, chip, x - chip.width / 2, 1740, 1.0, max(0.01, p))
                x -= chip.width + 24
    else:  # ---- end card
        lt = t - CUTS[3]
        sc = lt * 260
        draw_tape(c, 0, 150, 0, sc)
        draw_tape(c, 0, H - 150, 0, -sc)
        paste(c, HAZ, W / 2, 470, ease(prog(lt, 0.2, 0.3)), 1.4 * back(prog(lt, 0.2, 0.4)) or 0.01)
        paste(c, L_avail, W / 2, 640, ease(prog(lt, 0.4, 0.3)))
        op = ease(prog(lt, 0.6, 0.35))
        paste(c, L_office, W / 2, 820, op, (1.4 - 0.4 * op) * (1 + 0.015 * math.sin(lt * 6)))
        a3 = ease(prog(lt, 1.1, 0.35))
        ImageDraw.Draw(c).rectangle((W / 2 - 330 * a3, 960, W / 2 + 330 * a3, 968), fill=YEL)
        paste(c, L_addr, W / 2 + 40, 1090, a3)
        paste(c, PIN, W / 2 + L_addr.width / 2 + 75, 1090, a3)
        a4 = ease(prog(lt, 1.5, 0.35))
        paste(c, L_deliv, W / 2 + 45, 1250, a4)
        paste(c, TRUCK, W / 2 - L_deliv.width / 2 - 55 - 300 * (1 - a4), 1250, a4)
        x = W / 2 + (sum(ch.width for ch in L_parts) + 48) / 2
        for k, chip in enumerate(L_parts):
            p = back(prog(lt, 2.0 + k * 0.2, 0.35))
            if p > 0:
                paste(c, chip, x - chip.width / 2, 1450, 1.0, max(0.01, p))
            x -= chip.width + 24
        if t > DUR - 0.6:
            c.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * prog(t, DUR - 0.6, 0.6)))))

    c.alpha_composite(GRAIN[i % len(GRAIN)])
    # yellow flash bar on cuts
    for ct in CUTS:
        if 0 <= t - ct < 0.1:
            y = int(H * ((t - ct) / 0.1))
            ImageDraw.Draw(c).rectangle((0, y - 60, W, y + 60), fill=YEL + (200,))
    return c.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 3:
        for ts in sys.argv[3:]:
            i = int(float(ts) * FPS)
            render(i, Reader(i / FPS)).save(f"{OUT}_{ts}.jpg", quality=85)
        sys.exit(0)
    reader = Reader()
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-i", SRC, "-map", "0:v", "-map", "1:a",
         "-af", f"afade=t=out:st={DUR - 1.0:.2f}:d=1.0",
         "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-maxrate", "3500k", "-bufsize", "7000k",
         "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(N):
        ff.stdin.write(render(i, reader).tobytes())
        if i % 150 == 0:
            print(f"frame {i}/{N}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("done", OUT)
