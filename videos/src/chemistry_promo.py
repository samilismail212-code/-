#!/usr/bin/env python3
"""Promo montage for the Chemistry booklet (Part 2, 2027) - Prof. Hashim Al-Gharbawi.

Usage: python3 chemistry_promo.py COVER.jpg OUT.mp4
Renders 1080x1920 @30fps frames with Pillow, generates a synth soundtrack,
and muxes with ffmpeg.
"""
import math
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 20.0
N = int(FPS * DUR)
KUFI = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf"
KUFI_REG = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Regular.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PURPLE = (150, 40, 210)
GOLD = (255, 205, 40)


def font(path, size):
    return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(t):  # easeOutCubic
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_io(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def prog(t, start, length):
    return clamp((t - start) / length)


# ---------------------------------------------------------------- assets
cover = Image.open(sys.argv[1]).convert("RGB")
CW, CH = cover.size

# blurred, darkened background built from the cover
bg_base = cover.resize((W, int(W * CH / CW))).crop((0, 0, W, H)) if W * CH / CW >= H else \
    cover.resize((int(H * CW / CH), H))
bg_base = bg_base.crop(((bg_base.width - W) // 2, 0, (bg_base.width - W) // 2 + W, H))
bg_blur = bg_base.filter(ImageFilter.GaussianBlur(40))
bg_blur = Image.blend(bg_blur, Image.new("RGB", (W, H), (25, 5, 45)), 0.45)

# particles
rng = np.random.default_rng(7)
P = 70
px, py = rng.uniform(0, W, P), rng.uniform(0, H, P)
pv, pr, pph = rng.uniform(20, 90, P), rng.uniform(2, 7, P), rng.uniform(0, 6.28, P)

vignette = Image.new("L", (W, H), 0)
vd = ImageDraw.Draw(vignette)
for i in range(60):
    a = int(255 * (i / 60) ** 2)
    vd.rectangle((i * 9, i * 16, W - i * 9, H - i * 16), outline=None, fill=a)
vignette = vignette.filter(ImageFilter.GaussianBlur(80))
dark = Image.new("RGB", (W, H), (8, 0, 18))


def background(t, intensity=1.0):
    drift = 1.06 + 0.04 * math.sin(t * 0.4)
    bw, bh = int(W * drift), int(H * drift)
    b = bg_blur.resize((bw, bh))
    ox = int((bw - W) / 2 + 20 * math.sin(t * 0.3))
    oy = int((bh - H) / 2 + 30 * math.cos(t * 0.25))
    img = b.crop((ox, oy, ox + W, oy + H))
    if intensity < 1:
        img = Image.blend(dark, img, intensity)
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for i in range(P):
        y = (py[i] - pv[i] * t) % (H + 40) - 20
        x = px[i] + 25 * math.sin(t * 0.8 + pph[i])
        a = int(140 * (0.5 + 0.5 * math.sin(t * 2 + pph[i])) * intensity)
        r = pr[i]
        gd.ellipse((x - r, y - r, x + r, y + r), fill=(220, 150, 255, a))
    glow = glow.filter(ImageFilter.GaussianBlur(2))
    img = img.convert("RGBA")
    img.alpha_composite(glow)
    img = Image.composite(img.convert("RGB"), dark, vignette.point(lambda v: 255 - v // 2))
    return img.convert("RGBA")


def text_layer(txt, fnt, fill=(255, 255, 255), stroke=0, stroke_fill=(0, 0, 0),
               glow=None, spacing=0):
    """Render text into its own RGBA image (with optional glow)."""
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    if spacing:
        chars = list(txt)
        widths = [d.textbbox((0, 0), c, font=fnt)[2] for c in chars]
        tw = sum(widths) + spacing * (len(chars) - 1)
        bb = d.textbbox((0, 0), txt, font=fnt)
        th = bb[3]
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
        dd.text((pad - bb[0], pad), txt, font=fnt, fill=fill, stroke_width=stroke,
                stroke_fill=stroke_fill)
    if glow:
        g = Image.new("RGBA", im.size, glow + (0,))
        g.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(18)))
        out = Image.new("RGBA", im.size, (0, 0, 0, 0))
        out.alpha_composite(g)
        out.alpha_composite(g)
        out.alpha_composite(im)
        im = out
    return im


def paste(canvas, layer, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.001:
        return
    if scale != 1.0:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))),
                             Image.LANCZOS)
    if alpha < 1:
        a = layer.getchannel("A").point(lambda v: int(v * alpha))
        layer = layer.copy()
        layer.putalpha(a)
    canvas.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


def framed(img, w, border=6, radius=28, shadow=True):
    """Resize image to width w, round corners, white-ish border and drop shadow."""
    h = int(img.height * w / img.width)
    im = img.resize((w, h), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius, fill=255)
    im.putalpha(m)
    pad = 80
    out = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    if shadow:
        s = Image.new("RGBA", out.size, (0, 0, 0, 0))
        ImageDraw.Draw(s).rounded_rectangle((pad, pad + 25, pad + w, pad + h + 25), radius,
                                            fill=(0, 0, 0, 170))
        out.alpha_composite(s.filter(ImageFilter.GaussianBlur(30)))
        gl = Image.new("RGBA", out.size, (0, 0, 0, 0))
        ImageDraw.Draw(gl).rounded_rectangle((pad - 8, pad - 8, pad + w + 8, pad + h + 8), radius + 8,
                                             fill=PURPLE + (150,))
        out.alpha_composite(gl.filter(ImageFilter.GaussianBlur(35)))
    ImageDraw.Draw(out).rounded_rectangle((pad - border, pad - border, pad + w + border - 1,
                                           pad + h + border - 1), radius + border,
                                          fill=(240, 220, 255, 255))
    out.alpha_composite(im, (pad, pad))
    return out


def light_sweep(layer, p):
    """Diagonal shine across a layer, p in [0,1]."""
    if p <= 0 or p >= 1:
        return layer
    w, h = layer.size
    sh = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(sh)
    x = -w * 0.6 + p * w * 2.2
    d.polygon([(x, 0), (x + 140, 0), (x + 140 - h * 0.35, h), (x - h * 0.35, h)], fill=110)
    sh = sh.filter(ImageFilter.GaussianBlur(25))
    sh = Image.composite(sh, Image.new("L", (w, h), 0), layer.getchannel("A"))
    white = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    white.putalpha(sh)
    out = layer.copy()
    out.alpha_composite(white)
    return out


# crops of the cover (in cover pixel coords)
face = cover.crop((330, 150, 765, 700))
title_crop = cover.crop((260, 1020, 975, 1340))
grade_crop = cover.crop((770, 130, 970, 240))
logo_crop = cover.crop((60, 100, 215, 310))
year_crop = cover.crop((60, 1195, 225, 1270))

face_f = framed(face, 760)
cover_f = framed(cover, 820, radius=18)
logo_l = logo_crop.convert("RGBA").resize((300, int(300 * logo_crop.height / logo_crop.width)), Image.LANCZOS)

# text layers
T_now = text_layer("انتظروا", font(KUFI, 110), glow=PURPLE)
T_new = text_layer("الإصدار الجديد", font(KUFI, 120), fill=GOLD, glow=(120, 40, 0))
T_2027 = text_layer("2027", font(SANS, 300), glow=PURPLE, stroke=4, stroke_fill=(90, 20, 140))
T_chem = text_layer("الكيمياء", font(KUFI, 230), glow=PURPLE, stroke=3, stroke_fill=(70, 10, 110))
T_chem_en = text_layer("CHEMISTRY", font(SANS, 64), spacing=38, fill=(230, 210, 255))
T_grade = text_layer("السادس العلمي", font(KUFI, 120), fill=(255, 255, 255), glow=PURPLE)
T_part = text_layer("الجزء الثاني", font(KUFI, 100), fill=GOLD, glow=(110, 40, 0))
T_prof1 = text_layer("الأستاذ", font(KUFI_REG, 80), fill=(230, 210, 255))
T_prof2 = text_layer("هاشم الغرباوي", font(KUFI, 130), glow=PURPLE)
T_cta = text_layer("احجز نسختك الآن", font(KUFI, 100), fill=(40, 10, 60))
T_cta_sub = text_layer("ملزمة الكيمياء، السادس العلمي، الجزء الثاني، 2027", font(KUFI_REG, 40),
                       fill=(235, 220, 255))

# CTA pill background
pill_w, pill_h = T_cta.width + 20, T_cta.height - 40
PILL = Image.new("RGBA", (pill_w + 40, pill_h + 40), (0, 0, 0, 0))
ImageDraw.Draw(PILL).rounded_rectangle((20, 20, pill_w + 20, pill_h + 20), pill_h // 2, fill=GOLD + (255,))
PILL.alpha_composite(T_cta, ((PILL.width - T_cta.width) // 2, (PILL.height - T_cta.height) // 2 + 6))


def flash(canvas, a):
    if a > 0:
        canvas.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 255, int(255 * clamp(a)))))


# ---------------------------------------------------------------- scenes
def render(i):
    t = i / FPS
    c = background(t, intensity=ease(t / 1.2) if t < 1.2 else 1.0)

    # Scene 1: 0 - 3.4  "انتظروا الإصدار الجديد 2027"
    if t < 3.6:
        out = 1 - prog(t, 3.1, 0.4)
        paste(c, T_now, W / 2, 620 - 60 * (1 - ease(prog(t, 0.2, 0.6))), ease(prog(t, 0.2, 0.6)) * out)
        paste(c, T_new, W / 2, 800, ease(prog(t, 0.6, 0.6)) * out, 0.8 + 0.2 * ease(prog(t, 0.6, 0.6)))
        s = 1.6 - 0.6 * ease(prog(t, 1.2, 0.5))
        paste(c, T_2027, W / 2, 1150, ease(prog(t, 1.2, 0.4)) * out, s * (1 + 0.02 * math.sin(t * 6)))
        paste(c, logo_l, W / 2, 1530, ease(prog(t, 1.8, 0.6)) * out)
        flash(c, 0.7 * (1 - prog(t, 1.2, 0.35)) if t > 1.2 else 0)

    # Scene 2: 3.4 - 7.4  face close-up + teacher name
    if 3.3 < t < 7.7:
        p_in = ease(prog(t, 3.4, 0.7))
        out = 1 - prog(t, 7.2, 0.4)
        sc = 0.85 + 0.15 * p_in + 0.04 * prog(t, 3.4, 4)
        paste(c, face_f, W / 2 + 300 * (1 - p_in), 780, p_in * out, sc)
        paste(c, T_prof1, W / 2, 1420, ease(prog(t, 4.2, 0.5)) * out)
        paste(c, T_prof2, W / 2 + 200 * (1 - ease(prog(t, 4.5, 0.6))), 1580, ease(prog(t, 4.5, 0.6)) * out)
        flash(c, 0.6 * (1 - prog(t, 3.4, 0.3)) if t > 3.4 else 0)

    # Scene 3: 7.4 - 11.6  الكيمياء / CHEMISTRY / title crop
    if 7.3 < t < 11.9:
        out = 1 - prog(t, 11.3, 0.4)
        p = ease(prog(t, 7.5, 0.6))
        paste(c, T_chem, W / 2, 640, p * out, 1.5 - 0.5 * p)
        # CHEMISTRY reveal: letter spacing collapses
        pe = ease(prog(t, 8.1, 0.9))
        paste(c, T_chem_en, W / 2, 860, pe * out, 1.25 - 0.25 * pe)
        tc = framed(title_crop, 860, border=4, radius=24)
        paste(c, light_sweep(tc, prog(t, 9.4, 1.2)), W / 2, 1320 + 120 * (1 - ease(prog(t, 8.8, 0.7))),
              ease(prog(t, 8.8, 0.7)) * out)
        flash(c, 0.6 * (1 - prog(t, 7.5, 0.3)) if t > 7.5 else 0)

    # Scene 4: 11.6 - 14.6  السادس العلمي - الجزء الثاني
    if 11.5 < t < 14.9:
        out = 1 - prog(t, 14.3, 0.4)
        paste(c, T_grade, W / 2 - 300 * (1 - ease(prog(t, 11.7, 0.6))), 760, ease(prog(t, 11.7, 0.6)) * out)
        paste(c, T_part, W / 2 + 300 * (1 - ease(prog(t, 12.1, 0.6))), 940, ease(prog(t, 12.1, 0.6)) * out)
        g = framed(grade_crop, 560, border=4, radius=20)
        paste(c, g, W / 2, 1300, ease(prog(t, 12.6, 0.6)) * out, 0.9 + 0.1 * ease(prog(t, 12.6, 0.6)))

    # Scene 5: 14.6 - 20  full cover reveal + CTA
    if t > 14.5:
        p = ease(prog(t, 14.7, 0.9))
        sc = 1.25 - 0.25 * p + 0.03 * prog(t, 15.6, 4.4)
        cf = light_sweep(cover_f, prog(t, 15.8, 1.3))
        paste(c, cf, W / 2, 860 + 200 * (1 - p), p, sc * 0.95)
        pc = ease(prog(t, 16.6, 0.6))
        pulse = 1 + 0.035 * math.sin((t - 16.6) * 5) if t > 17.2 else 1
        paste(c, PILL, W / 2, 1640, pc, (0.7 + 0.3 * pc) * pulse)
        paste(c, T_cta_sub, W / 2, 1780, ease(prog(t, 17.0, 0.6)))
        flash(c, 0.7 * (1 - prog(t, 14.7, 0.35)) if t > 14.7 else 0)
        # fade to black
        if t > 19.4:
            c.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * prog(t, 19.4, 0.6)))))
    return c.convert("RGB")


# ---------------------------------------------------------------- audio
def soundtrack(path):
    sr = 44100
    n = int(sr * DUR)
    t = np.arange(n) / sr
    bpm = 120
    beat = 60 / bpm
    out = np.zeros(n)
    # chord progression (Am - F - C - G), one per 2 bars
    chords = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 261.63, 329.63],
              [196.0, 246.94, 293.66]]
    seg = beat * 8
    for k in range(int(DUR / seg) + 1):
        s, e = int(k * seg * sr), min(n, int((k + 1) * seg * sr))
        if s >= n:
            break
        tt = t[s:e] - k * seg
        env = np.minimum(1, tt / 0.6) * np.minimum(1, (seg - tt) / 0.6)
        for f in chords[k % 4]:
            for det in (-0.6, 0.6):
                out[s:e] += 0.05 * env * np.sign(np.sin(2 * np.pi * (f + det) * tt)) * 0.4
                out[s:e] += 0.05 * env * np.sin(2 * np.pi * (f / 2 + det) * tt)
    # arpeggio
    step = beat / 4
    for k in range(int(DUR / step)):
        st = k * step
        if st < 1.2:
            continue
        ch = chords[int(st / seg) % 4]
        f = ch[k % 3] * (2 if k % 8 < 4 else 4)
        s = int(st * sr)
        L = int(0.18 * sr)
        e = min(n, s + L)
        tt = np.arange(e - s) / sr
        out[s:e] += 0.06 * np.exp(-tt * 18) * np.sin(2 * np.pi * f * tt)
    # kick + hat from 1.2s
    for k in range(int(DUR / beat)):
        st = k * beat
        if st < 1.2 or st > 19.4:
            continue
        s = int(st * sr)
        L = int(0.35 * sr)
        e = min(n, s + L)
        tt = np.arange(e - s) / sr
        freq = 50 + 120 * np.exp(-tt * 30)
        out[s:e] += 0.55 * np.exp(-tt * 9) * np.sin(2 * np.pi * np.cumsum(freq) / sr)
        hs = int((st + beat / 2) * sr)
        he = min(n, hs + int(0.05 * sr))
        if hs < n:
            out[hs:he] += 0.08 * np.random.default_rng(k).standard_normal(he - hs) * \
                np.exp(-np.arange(he - hs) / sr * 80)
    # whooshes / impacts at scene changes
    for st in (1.2, 3.4, 7.5, 11.7, 14.7):
        s = int((st - 0.5) * sr)
        e = int(st * sr)
        noise = np.random.default_rng(int(st * 10)).standard_normal(e - s)
        env = np.linspace(0, 1, e - s) ** 2
        out[s:e] += 0.18 * env * np.convolve(noise, np.ones(8) / 8, "same")
        L = int(0.8 * sr)
        tt = np.arange(L) / sr
        e2 = min(n, e + L)
        out[e:e2] += 0.5 * (np.exp(-tt * 5) * np.sin(2 * np.pi * 45 * tt))[: e2 - e]
    # master fade
    out *= np.minimum(1, t / 0.8) * np.minimum(1, (DUR - t) / 1.2)
    out = np.tanh(out * 1.4) * 0.85
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    out_path = sys.argv[2]
    wav = out_path + ".wav"
    soundtrack(wav)
    if len(sys.argv) > 3:  # preview stills: pass times
        for ts in sys.argv[3:]:
            render(int(float(ts) * FPS)).save(f"{out_path}_{ts}.jpg", quality=85)
        sys.exit(0)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
         out_path], stdin=subprocess.PIPE)
    for i in range(N):
        ff.stdin.write(render(i).tobytes())
        if i % 60 == 0:
            print(f"frame {i}/{N}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("done", out_path)
