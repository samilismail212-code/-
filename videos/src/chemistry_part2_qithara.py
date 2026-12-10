#!/usr/bin/env python3
"""Ad: Chemistry Part 2 (2027) by Prof. Hashim Al-Gharbawi - available at Al-Qithara office.

Usage: python3 chemistry_part2_qithara.py COVER.jpg PHONE_VIDEO.mp4 OUT.mp4 [preview times...]
Audio is taken from PHONE_VIDEO. Only the Part 2 footage of that video is used.
"""
import math
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
KUFI = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf"
KUFI_REG = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Regular.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PURPLE = (150, 40, 210)
GOLD = (255, 205, 40)
NAVY = (30, 8, 55)

OFFICE = "مكتب القيثارة"
ADDRESS = "سنجار، دورة اليرموك"

COVER, PHONE, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
DUR = float(subprocess.check_output(
    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", PHONE]))
N = int(DUR * FPS)

# timeline: (start, end, kind, footage source start)
SCENES = [
    (0.0, 3.6, "intro", None),
    (3.6, 8.0, "clip", 13.0),
    (8.0, 11.6, "title", None),
    (11.6, 16.0, "clip", 17.5),
    (16.0, 20.8, "office", None),
    (20.8, 25.2, "clip", 22.3),
    (25.2, DUR, "final", None),
]


def font(path, size):
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def prog(t, start, length):
    return clamp((t - start) / length)


# ---------------------------------------------------------------- assets
cover = Image.open(COVER).convert("RGB")
CW, CH = cover.size
bg_base = cover.resize((int(H * CW / CH), H))
bg_base = bg_base.crop(((bg_base.width - W) // 2, 0, (bg_base.width - W) // 2 + W, H)) \
    if bg_base.width >= W else cover.resize((W, H))
bg_blur = Image.blend(bg_base.filter(ImageFilter.GaussianBlur(40)), Image.new("RGB", (W, H), (25, 5, 45)), 0.45)
dark = Image.new("RGB", (W, H), (8, 0, 18))

import random
random.seed(7)
PARTS = [(random.uniform(0, W), random.uniform(0, H), random.uniform(20, 90), random.uniform(2, 7),
          random.uniform(0, 6.28)) for _ in range(70)]


def background(t):
    drift = 1.06 + 0.04 * math.sin(t * 0.4)
    bw, bh = int(W * drift), int(H * drift)
    b = bg_blur.resize((bw, bh))
    ox = int((bw - W) / 2 + 20 * math.sin(t * 0.3))
    oy = int((bh - H) / 2 + 30 * math.cos(t * 0.25))
    img = b.crop((ox, oy, ox + W, oy + H)).convert("RGBA")
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for x0, y0, v, r, ph in PARTS:
        y = (y0 - v * t) % (H + 40) - 20
        x = x0 + 25 * math.sin(t * 0.8 + ph)
        a = int(140 * (0.5 + 0.5 * math.sin(t * 2 + ph)))
        gd.ellipse((x - r, y - r, x + r, y + r), fill=(220, 150, 255, a))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(2)))
    return img


def text_layer(txt, fnt, fill=(255, 255, 255), stroke=0, stroke_fill=(0, 0, 0), glow=None, spacing=0):
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    if spacing:
        chars = list(txt)
        widths = [d.textbbox((0, 0), c, font=fnt)[2] for c in chars]
        tw, th = sum(widths) + spacing * (len(chars) - 1), d.textbbox((0, 0), txt, font=fnt)[3]
    else:
        bb = d.textbbox((0, 0), txt, font=fnt, stroke_width=stroke)
        tw, th = bb[2] - bb[0], bb[3]
    pad = 60
    im = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    dd = ImageDraw.Draw(im)
    if spacing:
        x = pad
        for c, w in zip(chars, widths):
            dd.text((x, pad), c, font=fnt, fill=fill)
            x += w + spacing
    else:
        dd.text((pad - bb[0], pad), txt, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    if glow:
        g = Image.new("RGBA", im.size, glow + (0,))
        g.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(18)))
        out = Image.new("RGBA", im.size, (0, 0, 0, 0))
        out.alpha_composite(g)
        out.alpha_composite(g)
        out.alpha_composite(im)
        im = out
    return im.crop(im.getbbox())


def paste(canvas, layer, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.001:
        return
    if scale != 1.0:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.LANCZOS)
    if alpha < 1:
        layer = layer.copy()
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    canvas.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


def framed(img, w, border=6, radius=28):
    h = int(img.height * w / img.width)
    im = img.resize((w, h), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    im.putalpha(m)
    pad = 80
    out = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    s = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((pad, pad + 25, pad + w, pad + h + 25), radius, fill=(0, 0, 0, 170))
    out.alpha_composite(s.filter(ImageFilter.GaussianBlur(30)))
    gl = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(gl).rounded_rectangle((pad - 8, pad - 8, pad + w + 8, pad + h + 8), radius + 8,
                                         fill=PURPLE + (150,))
    out.alpha_composite(gl.filter(ImageFilter.GaussianBlur(35)))
    ImageDraw.Draw(out).rounded_rectangle((pad - border, pad - border, pad + w + border - 1, pad + h + border - 1),
                                          radius + border, fill=(240, 220, 255, 255))
    out.alpha_composite(im, (pad, pad))
    return out


def light_sweep(layer, p):
    if p <= 0 or p >= 1:
        return layer
    w, h = layer.size
    sh = Image.new("L", (w, h), 0)
    x = -w * 0.6 + p * w * 2.2
    ImageDraw.Draw(sh).polygon([(x, 0), (x + 140, 0), (x + 140 - h * 0.35, h), (x - h * 0.35, h)], fill=110)
    sh = Image.composite(sh.filter(ImageFilter.GaussianBlur(25)), Image.new("L", (w, h), 0), layer.getchannel("A"))
    white = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    white.putalpha(sh)
    out = layer.copy()
    out.alpha_composite(white)
    return out


def pin_icon(size, color=GOLD):
    s = size * 4
    im = Image.new("RGBA", (s, int(s * 1.35)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s, s), fill=color)
    d.polygon([(s * 0.12, s * 0.7), (s * 0.88, s * 0.7), (s * 0.5, s * 1.33)], fill=color)
    d.ellipse((s * 0.3, s * 0.3, s * 0.7, s * 0.7), fill=NAVY)
    return im.resize((size, int(size * 1.35)), Image.LANCZOS)


def truck_icon(size, color=GOLD):
    s = size * 4
    im = Image.new("RGBA", (int(s * 1.5), s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((s * 0.45, s * 0.1, s * 1.45, s * 0.72), s * 0.06, fill=color)  # cargo box
    d.polygon([(s * 0.05, s * 0.72), (s * 0.05, s * 0.42), (s * 0.15, s * 0.25), (s * 0.42, s * 0.25),
               (s * 0.42, s * 0.72)], fill=color)  # cab (facing left for RTL)
    d.polygon([(s * 0.12, s * 0.42), (s * 0.19, s * 0.31), (s * 0.35, s * 0.31), (s * 0.35, s * 0.42)], fill=NAVY)
    for cx in (s * 0.25, s * 1.15):
        d.ellipse((cx - s * 0.15, s * 0.62, cx + s * 0.15, s * 0.92), fill=NAVY, outline=color, width=int(s * 0.06))
    return im.resize((int(size * 1.5), size), Image.LANCZOS)


def panel(lines, w=980, icon=None, tag=None):
    """Lower-third card: list of (layer) stacked, optional icon on the right, optional gold tag."""
    gap = 18
    h = sum(l.height for l in lines) + gap * (len(lines) - 1) + 70
    out = Image.new("RGBA", (w + 60, h + 110), (0, 0, 0, 0))
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((30, 70, 30 + w, 70 + h), 34, fill=(0, 0, 0, 160))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((30, 55, 30 + w, 55 + h), 34, fill=NAVY + (235,), outline=(190, 120, 255, 255), width=4)
    d.rounded_rectangle((30 + w - 14, 75, 30 + w - 4, 35 + h), 5, fill=GOLD)  # accent bar (right side, RTL)
    y = 55 + 35
    text_cx = 30 + w / 2 - (60 if icon else 0)
    for l in lines:
        out.alpha_composite(l, (int(text_cx - l.width / 2), int(y)))
        y += l.height + gap
    if icon is not None:
        out.alpha_composite(icon, (int(30 + w - 50 - icon.width), int(55 + h / 2 - icon.height / 2)))
    if tag is not None:
        tw, th = tag.width + 50, tag.height + 26
        d.rounded_rectangle((30 + w - 40 - tw, 55 - th // 2 - 10, 30 + w - 40, 55 + th // 2 - 10), th // 2, fill=GOLD)
        out.alpha_composite(tag, (int(30 + w - 40 - tw + 25), int(55 - tag.height / 2 - 10)))
    return out


# crops of the cover
face = cover.crop((330, 150, 765, 700))
title_crop = cover.crop((260, 1020, 975, 1340))
logo_crop = cover.crop((60, 100, 215, 310))
cover_f = framed(cover, 700, radius=18)
title_f = framed(title_crop, 860, border=4, radius=24)
face_f = framed(face, 640)
logo_l = logo_crop.convert("RGBA").resize((240, int(240 * logo_crop.height / logo_crop.width)), Image.LANCZOS)

F = lambda s: font(KUFI, s)
FR = lambda s: font(KUFI_REG, s)
T_arrived = text_layer("وصل الآن", F(120), glow=PURPLE)
T_part2 = text_layer("الجزء الثاني", F(170), fill=GOLD, glow=(120, 40, 0))
T_2027 = text_layer("2027", font(SANS, 220), glow=PURPLE, stroke=4, stroke_fill=(90, 20, 140))
T_chem = text_layer("الكيمياء", F(200), glow=PURPLE, stroke=3, stroke_fill=(70, 10, 110))
T_grade = text_layer("السادس العلمي، الجزء الثاني", F(70), fill=GOLD, glow=(110, 40, 0))
T_prof = text_layer("الأستاذ هاشم الغرباوي", F(90), glow=PURPLE)
T_avail = text_layer("متوفرة الآن لدى", FR(80), fill=(235, 220, 255))
T_office = text_layer(OFFICE, F(135), fill=GOLD, glow=(120, 40, 0))
T_addr_lbl = text_layer("العنوان", FR(60), fill=(235, 220, 255))
T_addr = text_layer(ADDRESS, F(90), glow=PURPLE)
T_deliv = text_layer("خدمة التوصيل متوفرة", F(70), fill=(255, 255, 255))

TAG_FONT = F(36)
PANEL1 = panel([text_layer("ملازم الكيمياء، الجزء الثاني", F(60), fill=GOLD),
                text_layer("الأستاذ هاشم الغرباوي، طبعة 2027", FR(46))],
               tag=text_layer("وصل الآن", TAG_FONT, fill=NAVY))
PANEL2 = panel([text_layer("متوفرة الآن لدى " + OFFICE, F(52), fill=GOLD),
                text_layer(ADDRESS, FR(48))],
               icon=pin_icon(70), tag=text_layer("متوفر الآن", TAG_FONT, fill=NAVY))
PANEL3 = panel([text_layer("خدمة التوصيل متوفرة", F(66), fill=GOLD),
                text_layer("اطلب ملزمتك وتوصلك لباب البيت", FR(46))],
               icon=truck_icon(80), tag=text_layer("توصيل", TAG_FONT, fill=NAVY))
CLIP_PANELS = {3.6: PANEL1, 11.6: PANEL2, 20.8: PANEL3}

CTA = panel([text_layer("متوفرة الآن لدى " + OFFICE, F(54), fill=GOLD),
             text_layer(ADDRESS, F(54)),
             text_layer("خدمة التوصيل متوفرة", FR(44), fill=(235, 220, 255))],
            w=1000)


def flash(canvas, a):
    if a > 0:
        canvas.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 255, int(255 * clamp(a)))))


# ---------------------------------------------------------------- footage
class Footage:
    """Sequential frame reader for a segment of the phone video, zoomed so its own captions are cut off."""

    def __init__(self, start, length):
        # source is 720x1280; zoom 1.3 and keep the top part (captions sit in the bottom ~25%)
        vf = (f"fps={FPS},scale={int(W * 1.3)}:{int(H * 1.3)}:flags=lanczos,"
              f"crop={W}:{H}:{int((W * 1.3 - W) / 2)}:{int(H * 0.02)},eq=saturation=1.08:contrast=1.04")
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(length + 0.5), "-i", PHONE,
                                   "-an", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                  stdout=subprocess.PIPE)
        self.last = None

    def next(self):
        buf = self.p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3:
            self.last = Image.frombytes("RGB", (W, H), buf)
        return self.last


readers = {}
grad = Image.new("L", (1, H))
for y in range(H):
    grad.putpixel((0, y), int(230 * clamp((y - H * 0.55) / (H * 0.45)) ** 1.3))
grad = grad.resize((W, H))
grad_rgba = Image.new("RGBA", (W, H), (10, 0, 25, 0))
grad_rgba.putalpha(grad)


# ---------------------------------------------------------------- render
def render(i):
    t = i / FPS
    for (s, e, kind, src) in SCENES:
        if s <= t < e:
            break
    lt = t - s
    out_a = 1 - prog(t, e - 0.35, 0.35) if kind != "final" else 1

    if kind == "clip":
        if s not in readers:
            readers[s] = Footage(src, e - s)
        fr = readers[s].next()
        c = fr.convert("RGBA")
        c.alpha_composite(grad_rgba)
        p = ease(prog(lt, 0.3, 0.6))
        paste(c, CLIP_PANELS[s], W / 2, 1660 + 120 * (1 - p), p)
        paste(c, logo_l, 150, 200, 0.9 * ease(prog(lt, 0.2, 0.5)), 0.6)
        flash(c, 0.5 * (1 - prog(lt, 0, 0.25)))
        if out_a < 1:
            c.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - out_a) * 0.8))))
        return c.convert("RGB")

    c = background(t)
    if kind == "intro":
        paste(c, logo_l, W / 2, 380, ease(prog(lt, 0.1, 0.6)) * out_a)
        paste(c, T_arrived, W / 2, 700 - 60 * (1 - ease(prog(lt, 0.3, 0.6))), ease(prog(lt, 0.3, 0.6)) * out_a)
        p = ease(prog(lt, 0.9, 0.5))
        paste(c, T_part2, W / 2, 930, p * out_a, (1.6 - 0.6 * p) * (1 + 0.02 * math.sin(t * 6)))
        paste(c, T_chem, W / 2, 1200, ease(prog(lt, 1.5, 0.5)) * out_a)
        paste(c, T_2027, W / 2, 1450, ease(prog(lt, 1.9, 0.5)) * out_a, 1.3 - 0.3 * ease(prog(lt, 1.9, 0.5)))
        flash(c, 0.6 * (1 - prog(lt, 0.9, 0.3)) if lt > 0.9 else 0)
    elif kind == "title":
        p = ease(prog(lt, 0.1, 0.7))
        paste(c, face_f, W / 2 + 300 * (1 - p), 680, p * out_a, 0.9 + 0.1 * p + 0.03 * prog(lt, 0, 3.6))
        paste(c, T_prof, W / 2, 1240, ease(prog(lt, 0.6, 0.5)) * out_a)
        paste(c, T_grade, W / 2, 1370, ease(prog(lt, 0.9, 0.5)) * out_a)
        paste(c, light_sweep(title_f, prog(lt, 1.8, 1.2)), W / 2, 1640 + 100 * (1 - ease(prog(lt, 1.2, 0.6))),
              ease(prog(lt, 1.2, 0.6)) * out_a, 0.85)
        flash(c, 0.5 * (1 - prog(lt, 0, 0.25)))
    elif kind == "office":
        paste(c, T_avail, W / 2, 560, ease(prog(lt, 0.2, 0.5)) * out_a)
        p = ease(prog(lt, 0.5, 0.6))
        paste(c, light_sweep(T_office, prog(lt, 1.3, 1.0)), W / 2, 760, p * out_a,
              (1.5 - 0.5 * p) * (1 + 0.015 * math.sin(t * 5)))
        pp = ease(prog(lt, 1.3, 0.6))
        bounce = -abs(math.sin((lt - 1.3) * 4)) * 25 * (1 - prog(lt, 1.3, 2.0)) if lt > 1.3 else 0
        paste(c, pin_icon(130), W / 2, 1060 + bounce, pp * out_a)
        paste(c, T_addr_lbl, W / 2, 1230, ease(prog(lt, 1.5, 0.5)) * out_a)
        paste(c, T_addr, W / 2 + 250 * (1 - ease(prog(lt, 1.7, 0.6))), 1350, ease(prog(lt, 1.7, 0.6)) * out_a)
        dp = ease(prog(lt, 2.5, 0.6))
        truck = truck_icon(90)
        paste(c, truck, W / 2 + 600 * (1 - dp), 1560, dp * out_a)
        paste(c, T_deliv, W / 2, 1700, ease(prog(lt, 2.8, 0.5)) * out_a)
        flash(c, 0.5 * (1 - prog(lt, 0, 0.25)))
    elif kind == "final":
        p = ease(prog(lt, 0.1, 0.9))
        sc = 1.2 - 0.2 * p + 0.03 * prog(lt, 1, 5)
        paste(c, light_sweep(cover_f, prog(lt, 1.0, 1.3)), W / 2, 740 + 200 * (1 - p), p, sc)
        pc = ease(prog(lt, 1.4, 0.6))
        pulse = 1 + 0.02 * math.sin((lt - 2.0) * 5) if lt > 2.0 else 1
        paste(c, CTA, W / 2, 1610 + 100 * (1 - pc), pc, pulse)
        flash(c, 0.6 * (1 - prog(lt, 0, 0.3)))
        if t > DUR - 0.8:
            c.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * prog(t, DUR - 0.8, 0.8)))))
    return c.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) > 4:  # preview stills
        for ts in sys.argv[4:]:
            readers.clear()
            fi = int(float(ts) * FPS)
            for (s, e, kind, src) in SCENES:
                if s <= float(ts) < e and kind == "clip":
                    readers[s] = Footage(src + float(ts) - s, e - s)
            render(fi).save(f"{OUT}_{ts}.jpg", quality=85)
        sys.exit(0)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-i", PHONE, "-map", "0:v", "-map", "1:a",
         "-af", f"afade=t=in:d=0.3,afade=t=out:st={DUR - 1.2:.2f}:d=1.2",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(N):
        ff.stdin.write(render(i).tobytes())
        if i % 90 == 0:
            print(f"frame {i}/{N}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("done", OUT)
