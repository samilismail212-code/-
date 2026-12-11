#!/usr/bin/env python3
"""Chemistry booklets (Prof. Hashim Al-Gharbawi, 2027) - "barcode scanner / receipt" montage.

Style (different from the earlier ads): footage stays full-screen and time-locked to its audio.
Each booklet is "scanned" (viewfinder brackets + red laser), a swinging price tag shows its catalogue
number, and a thermal receipt at the bottom prints one line per booklet. The ending turns the
receipt into the offer card (office, address, delivery) with a red "available" stamp.

Usage: python3 chem_receipt.py SOURCE.mp4 OUT.mp4 [preview times...]
"""
import math
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
KUFI = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf"
KUFI_REG = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Regular.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
PAPER = (250, 247, 238)
INK = (25, 25, 28)
RED = (230, 35, 45)
GREEN = (40, 210, 110)
PURPLE = (120, 40, 190)

TEACHER = "الأستاذ هاشم الغرباوي"
OFFICE = "مكتب القيثارة"
ADDRESS = "سنجار، دورة اليرموك"

SRC, OUT = sys.argv[1], sys.argv[2]
DUR = float(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", SRC]))
N = int(DUR * FPS)

# time-locked to the source footage
ITEMS = [  # (start, caption, receipt name, catalogue no.)
    (0.0, "الكيمياء، الجزء الثاني", "الكيمياء، الجزء الثاني", "1181"),
    (6.8, "الكيمياء، الجزء الأول", "الكيمياء، الجزء الأول", "1182"),
    (9.4, "واجبات الكيمياء", "واجبات الكيمياء", "1190"),
    (12.8, "كلاميات الكيمياء", "كلاميات الكيمياء", "1186"),
]
TEACHER_T = 17.6
END_T = 23.5


def font(path, size):
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


F = lambda s: font(KUFI, s)
FR = lambda s: font(KUFI_REG, s)
M = lambda s: ImageFont.truetype(MONO, s)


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
    if layer is None or alpha <= 0.001:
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
    if p <= 0:
        return None
    w = max(1, int(layer.width * clamp(p)))
    return layer.crop((layer.width - w, 0, layer.width, layer.height))


def caption_box(txt, size=64):
    """TikTok-style caption: white text on a black box with a purple underline."""
    t = text_layer(txt, F(size), (255, 255, 255))
    im = Image.new("RGBA", (t.width + 60, t.height + 44), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 9), 14, fill=(10, 10, 12, 235))
    d.rectangle((24, im.height - 9, im.width - 24, im.height - 1), fill=PURPLE)
    im.alpha_composite(t, (30, 16))
    return im


# ---------------------------------------------------------------- price tag
def price_tag(code):
    t = text_layer("#" + code, M(64), INK)
    w, h = t.width + 120, t.height + 60
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    poly = [(10 + 50, 10), (10 + w, 10), (10 + w, 10 + h), (10 + 50, 10 + h), (10, 10 + h / 2)]
    d.polygon(poly, fill=(255, 255, 255), outline=INK)
    d.line(poly + [poly[0]], fill=INK, width=4)
    d.ellipse((38, 10 + h / 2 - 11, 60, 10 + h / 2 + 11), fill=(60, 60, 60))
    im.alpha_composite(t, (10 + 80, 10 + (h - t.height) // 2))
    return im


TAGS = {code: price_tag(code) for _, _, _, code in ITEMS}
TAG_2027 = price_tag("2027")


def draw_tag(c, tag, t_in, t, x_hole, y_hole):
    """Tag hangs from a string at (x_hole, y_hole - 140), drops in and swings."""
    lt = t - t_in
    if lt < 0:
        return
    drop = back(prog(lt, 0, 0.45))
    ang = 22 * math.exp(-lt * 2.2) * math.sin(lt * 7) + 2 * math.sin(lt * 1.5)
    # rotate around the hole: tag's hole is at its left-middle; hang it vertically (rotate -90 + swing)
    big = Image.new("RGBA", (tag.width * 2 + 40, tag.width * 2 + 40), (0, 0, 0, 0))
    hx, hy = big.width // 2, big.height // 2
    big.alpha_composite(tag, (hx - 49, hy - tag.height // 2))
    big = big.rotate(-90 + ang, resample=Image.BICUBIC, center=(hx, hy))
    ytop = y_hole - 600 * (1 - drop)
    d = ImageDraw.Draw(c)
    sx = x_hole
    d.line([(sx, 0), (sx, ytop)], fill=(240, 240, 240), width=4)
    c.alpha_composite(big, (int(sx - hx), int(ytop - hy)))


# ---------------------------------------------------------------- receipt
RW = 780
L_rc_head = text_layer("ملازم الكيمياء 2027", F(46), INK)
L_rc_teacher = text_layer(TEACHER, FR(34), INK)
RC_LINES = [(text_layer(name, F(40), INK), text_layer(code, M(38), INK)) for _, _, name, code in ITEMS]
L_total = text_layer("المجموع", F(42), INK)
L_total_n = text_layer("4 ملازم", F(42), INK)
L_rc_avail = text_layer("متوفرة الآن لدى", FR(36), INK)
L_rc_office = text_layer(OFFICE, F(62), INK)
L_rc_addr = text_layer(ADDRESS, F(40), INK)
L_rc_deliv = text_layer("خدمة التوصيل متوفرة", F(40), INK)
L_rc_thanks = text_layer("شكراً لزيارتكم", FR(32), INK)
L_stamp = text_layer("متوفر الآن", F(76), RED)


def dashed(d, y, x0, x1, gap=14):
    for x in range(int(x0), int(x1), gap * 2):
        d.line([(x, y), (min(x1, x + gap), y)], fill=INK, width=3)


def barcode(d, x0, y0, w, h, seed=5):
    r = np.random.default_rng(seed)
    x = x0
    while x < x0 + w:
        bw = int(r.integers(2, 7))
        if r.random() > 0.35:
            d.rectangle((x, y0, x + bw - 1, y0 + h), fill=INK)
        x += bw + int(r.integers(1, 4))


def build_receipt(t):
    """Return the receipt image for time t (height grows as lines print)."""
    rows = []  # (height, draw_fn)
    pad = 40

    def header(im, d, y):
        paste(im, L_rc_head, RW / 2, y + 40)
        paste(im, L_rc_teacher, RW / 2, y + 95)
        dashed(d, y + 135, pad, RW - pad)
    rows.append((150, header))

    for k, (st, _, _, _) in enumerate(ITEMS):
        p = prog(t, st + 0.6, 0.6)
        if p <= 0:
            continue

        def line(im, d, y, k=k, p=p):
            name, code = RC_LINES[k]
            paste(im, typed(name, p), RW - pad, y + 12, anchor="r")
            if p > 0.6:
                a = ease((p - 0.6) / 0.4)
                paste(im, code, pad, y + 14, a, anchor="l")
                x0 = pad + code.width + 16
                x1 = RW - pad - name.width - 16
                for x in range(int(x0), int(x1), 16):
                    d.ellipse((x, y + 42, x + 5, y + 47), fill=INK + (int(255 * a),))
        rows.append((72, line))

    if t >= TEACHER_T + 0.8:
        p = ease(prog(t, TEACHER_T + 0.8, 0.5))

        def total(im, d, y, p=p):
            dashed(d, y + 10, pad, RW - pad)
            paste(im, L_total, RW - pad, y + 28, p, anchor="r")
            paste(im, L_total_n, pad, y + 28, p, anchor="l")
        rows.append((100, total))

    if t >= END_T + 0.6:
        lt = t - END_T

        def offer(im, d, y, lt=lt):
            dashed(d, y + 10, pad, RW - pad)
            paste(im, L_rc_avail, RW / 2, y + 60, ease(prog(lt, 0.6, 0.3)))
            paste(im, L_rc_office, RW / 2, y + 130, ease(prog(lt, 0.8, 0.3)))
            paste(im, typed(L_rc_addr, prog(lt, 1.1, 0.5)), RW / 2 + L_rc_addr.width / 2, y + 195, anchor="r")
            paste(im, typed(L_rc_deliv, prog(lt, 1.5, 0.5)), RW / 2 + L_rc_deliv.width / 2, y + 260, anchor="r")
            if lt > 2.0:
                barcode(d, RW / 2 - 220, y + 335, int(440 * ease(prog(lt, 2.0, 0.4))), 70)
                paste(im, L_rc_thanks, RW / 2, y + 440, ease(prog(lt, 2.3, 0.3)))
        rows.append((480, offer))

    h = sum(r[0] for r in rows) + 40
    im = Image.new("RGBA", (RW, h + 24), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # paper with zigzag top and bottom edges
    d.rectangle((0, 12, RW, h + 12), fill=PAPER)
    for x in range(0, RW, 24):
        d.polygon([(x, 12), (x + 12, 0), (x + 24, 12)], fill=PAPER)
        d.polygon([(x, h + 12), (x + 12, h + 24), (x + 24, h + 12)], fill=PAPER)
    y = 22
    for rh, fn in rows:
        fn(im, d, y)
        y += rh
    return im


def place_receipt(c, rc, cx, bottom, scale=1.0, angle=-1.5):
    if scale != 1.0:
        rc = rc.resize((int(rc.width * scale), int(rc.height * scale)), Image.LANCZOS)
    sh = Image.new("RGBA", (rc.width + 80, rc.height + 80), (0, 0, 0, 0))
    m = rc.getchannel("A").point(lambda v: v * 150 // 255)
    sh.paste(Image.new("RGBA", rc.size, (0, 0, 0, 255)), (40, 50), m)
    sh = sh.filter(ImageFilter.GaussianBlur(18))
    sh.alpha_composite(rc, (40, 40))
    sh = sh.rotate(angle, resample=Image.BICUBIC, expand=True)
    c.alpha_composite(sh, (int(cx - sh.width / 2), int(bottom - sh.height + 40)))


# ---------------------------------------------------------------- scanner
def scanner(c, lt):
    """Viewfinder brackets close in, red laser sweeps, brackets flash green."""
    if lt > 1.3:
        return
    d = ImageDraw.Draw(c, "RGBA")
    box = (130, 330, 950, 1450)
    k = ease(prog(lt, 0, 0.3))
    grow = 120 * (1 - k)
    x0, y0, x1, y1 = box[0] - grow, box[1] - grow, box[2] + grow, box[3] + grow
    done = lt > 0.85
    col = (GREEN if done else (255, 255, 255)) + (int(255 * (1 - prog(lt, 1.0, 0.3))),)
    L = 110
    for (cx, cy, sx, sy) in [(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]:
        d.line([(cx, cy), (cx + sx * L, cy)], fill=col, width=12)
        d.line([(cx, cy), (cx, cy + sy * L)], fill=col, width=12)
    if 0.25 < lt < 0.85:
        p = (lt - 0.25) / 0.6
        y = y0 + (y1 - y0) * p
        glow = Image.new("RGBA", (W, 160), (0, 0, 0, 0))
        ImageDraw.Draw(glow).rectangle((x0, 70, x1, 90), fill=RED + (200,))
        c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(16)), (0, int(y - 80)))
        d.rectangle((x0, y - 3, x1, y + 3), fill=(255, 90, 90, 255))
    if done:
        a = int(255 * (1 - prog(lt, 1.0, 0.3)))
        r = 70 * back(prog(lt, 0.85, 0.25))
        cx, cy = W / 2, (y0 + y1) / 2
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREEN + (a,))
        if r > 30:
            d.line([(cx - r * 0.45, cy), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)],
                   fill=(255, 255, 255, a), width=max(4, int(r * 0.16)))


# ---------------------------------------------------------------- footage
class Reader:
    def __init__(self, start=0.0):
        vf = f"fps={FPS},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.7,eq=contrast=1.05:saturation=1.08"
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(start), "-i", SRC, "-an", "-vf", vf,
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.last = None

    def next(self):
        buf = self.p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3:
            self.last = Image.frombytes("RGB", (W, H), buf)
        return self.last


SHADE = Image.new("RGBA", (W, H), (0, 0, 0, 0))
_a = np.zeros((H, W), np.uint8)
_a[:420] = np.linspace(170, 0, 420)[:, None].astype(np.uint8)
_a[H - 700:] = np.linspace(0, 160, 700)[:, None].astype(np.uint8)
SHADE.putalpha(Image.fromarray(_a))

CAPS = [caption_box(cap) for _, cap, _, _ in ITEMS]
CAP_NEW = caption_box("وصلت ملازم الكيمياء 2027", 60)
CAP_TEACHER = caption_box(TEACHER, 66)
CAP_END = caption_box("اطلبها الآن", 70)


def render(i, reader):
    t = i / FPS
    fr = reader.next()
    if t >= END_T:
        k = ease(prog(t, END_T, 0.5))
        small = fr.resize((W // 6, H // 6), Image.BILINEAR).filter(ImageFilter.GaussianBlur(1 + 4 * k))
        c = Image.blend(fr, small.resize((W, H), Image.BILINEAR), k).convert("RGBA")
        c.alpha_composite(Image.new("RGBA", (W, H), (20, 8, 30, int(150 * k))))
    else:
        c = fr.convert("RGBA")
    c.alpha_composite(SHADE)

    if t < TEACHER_T:
        k = max(j for j, it in enumerate(ITEMS) if it[0] <= t)
        st = ITEMS[k][0]
        lt = t - st
        scanner(c, lt)
        if k == 0 and t < 2.6:  # hook caption first
            a = ease(prog(t, 0.1, 0.3)) * (1 - prog(t, 2.3, 0.3))
            paste(c, CAP_NEW, W / 2, 190, a, 0.8 + 0.2 * back(prog(t, 0.1, 0.35)))
        else:
            cst = 2.6 if k == 0 else st + 0.2
            paste(c, CAPS[k], W / 2, 190, ease(prog(t, cst, 0.3)), 0.8 + 0.2 * back(prog(t, cst, 0.35)))
        draw_tag(c, TAGS[ITEMS[k][3]], st + 0.5, t, W - 150, 420)
        place_receipt(c, build_receipt(t), W / 2, H - 30 + 600 * (1 - ease(prog(t, 0.4, 0.5))), 0.85)
    elif t < END_T:
        lt = t - TEACHER_T
        paste(c, CAP_TEACHER, W / 2, 190, ease(prog(lt, 0.2, 0.3)), 0.8 + 0.2 * back(prog(lt, 0.2, 0.35)))
        draw_tag(c, TAG_2027, TEACHER_T + 0.4, t, W - 150, 420)
        place_receipt(c, build_receipt(t), W / 2, H - 30, 0.85)
    else:
        lt = t - END_T
        rc = build_receipt(t)
        m = ease(prog(lt, 0, 0.6))
        bottom = (H - 30) + ((H / 2 + rc.height * 1.1 / 2 + 40) - (H - 30)) * m
        place_receipt(c, rc, W / 2, bottom, 0.85 + 0.25 * m, -1.5 + 3.5 * m)
        paste(c, CAP_END, W / 2, 150, ease(prog(lt, 0.4, 0.3)), 0.8 + 0.2 * back(prog(lt, 0.4, 0.35)))
        # red stamp slams onto the receipt
        sp = prog(lt, 2.6, 0.25)
        if sp > 0:
            st_im = Image.new("RGBA", (L_stamp.width + 70, L_stamp.height + 50), (0, 0, 0, 0))
            ImageDraw.Draw(st_im).rounded_rectangle((4, 4, st_im.width - 5, st_im.height - 5), 16, outline=RED,
                                                    width=8)
            st_im.alpha_composite(L_stamp, (35, 25))
            st_im = st_im.rotate(14, resample=Image.BICUBIC, expand=True)
            paste(c, st_im, W / 2 + 230, H / 2 + rc.height * 1.1 / 2 - 10, 0.95 * ease(sp), 2.2 - 1.2 * ease(sp))
        if t > DUR - 0.6:
            c.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * prog(t, DUR - 0.6, 0.6)))))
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
         "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-maxrate", "4000k", "-bufsize", "8000k",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT],
        stdin=subprocess.PIPE)
    for i in range(N):
        ff.stdin.write(render(i, reader).tobytes())
        if i % 150 == 0:
            print(f"frame {i}/{N}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("done", OUT)
