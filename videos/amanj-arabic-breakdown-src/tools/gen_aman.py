"""Factual 'breakdown' edit for the grade-12 Arabic notes phone video: viewfinder HUD, freeze-frame annotation callouts
pointing at the real details printed on each cover, and a spec-comparison end card (9:16)."""
import sys, os

P = sys.argv[1]
OUT = os.path.join(P, "compositions")
os.makedirs(OUT, exist_ok=True)

VID = 30.3
TOTAL = 35.3
FZ = [("fz1", 4.0, 5.8, "fz1.png", "01 / 02"), ("fz2", 17.5, 5.8, "fz2.png", "02 / 02")]
# callouts: (dot x, dot y, label cx, label cy, tag, main, sub, t)
CO = {
    "fz1": [(500, 330, 540, 560, "ناوەڕۆک", "وەرگێڕانی تەواو بۆ کوردی", "ڕوونکردنەوە و شیکردنەوەی سەرجەم بابەتەکان", 0.5),
            (720, 1240, 560, 1040, "ئامادەکردنی", "مامۆستا ئامانج ئومێد", "ماستەر لە زمانی عەرەبی", 2.0),
            (150, 1175, 360, 820, "چاپ", "چاپی هەشتەم · <span class='ltr'>2026–2027</span>", "دەروازەیەک بەرەو <span class='ltr'>100</span>", 3.5)],
    "fz2": [(720, 590, 540, 430, "بەشەکان", "الجزء الأول و الجزء الثاني", "پۆلی <span class='ltr'>12</span>ی ئامادەیی", 0.5),
            (720, 995, 400, 880, "لق", "زانستی و وێژەیی", "بۆ هەردوو بەش", 2.0),
            (720, 1420, 520, 1100, "بەرهەمهێنەران", "م. ئومێد بشار ئاکرەیی", "م. بێوار مقداد ئاکرەیی", 3.5)],
}
SHUTTERS = [t for _, t, *_ in FZ]
TICKS = [0.5] + [t + c[7] for n, t, *_ in FZ for c in CO[n]] + [23.6]

HEAD_CSS = """
$R .ltr { direction:ltr; unicode-bidi:isolate; display:inline-block; }
$R .mono { font-family:"JB", monospace; direction:ltr; }
$R .w { display:block; overflow:hidden; padding:0.1em 0 0.3em; margin:-0.1em 0 -0.3em; }
$R .w > span { display:inline-block; }
"""


def comp(id_, dur, body, css, js, bg=None):
    html = f"""<template id="{id_}-template">
  <div data-composition-id="{id_}" data-width="1080" data-height="1920" data-duration="{dur}">
{body}
    <style>
$R {{ position:absolute; inset:0; overflow:hidden; direction:rtl; {f'background:{bg};' if bg else ''} }}
{HEAD_CSS}
{css}
    </style>
    <script>
      (function () {{
        const R = '[data-composition-id="{id_}"]';
        const $ = s => R + ' ' + s;
        const tl = gsap.timeline({{ paused: true }});
{js}
        tl.set({{}}, {{}}, {dur});
        window.__timelines = window.__timelines || {{}};
        window.__timelines["{id_}"] = tl;
      }})();
    </script>
  </div>
</template>
""".replace("$R", f'[data-composition-id="{id_}"]')
    with open(os.path.join(OUT, f"{id_}.html"), "w") as f:
        f.write(html)


# HUD over the live footage: viewfinder corners, REC/timecode, opening title, closing line ----------
comp("hud", VID, """
    <div id="vf" data-layout-allow-overflow>
      <i class="c tl"></i><i class="c tr"></i><i class="c bl"></i><i class="c br"></i>
      <div id="cross"><i class="h"></i><i class="v"></i></div>
    </div>
    <div id="tc" class="mono" data-layout-allow-occlusion><span class="rec"></span><span id="tcv">00:00:00</span></div>
    <div id="title">
      <div class="w"><span class="k">ناساندن</span></div>
      <div class="w"><span class="t">اللغة العربية <span class="ltr">12</span></span></div>
      <div class="w"><span class="s">دوو ملزمە بۆ پۆلی <span class="ltr">12</span>ی ئامادەیی</span></div>
      <div class="rule"></div>
    </div>
    <div id="both">
      <div class="w"><span class="k">بەراورد</span></div>
      <div class="w"><span class="t2">دوو هەڵبژاردە بۆ یەک بابەت</span></div>
    </div>
""", """
$R #vf { position:absolute; left:110px; right:110px; top:250px; bottom:620px; }
$R .c { position:absolute; width:70px; height:70px; border:0 solid rgba(255,255,255,0.9); }
$R .tl { left:0; top:0; border-left-width:5px; border-top-width:5px; }
$R .tr { right:0; top:0; border-right-width:5px; border-top-width:5px; }
$R .bl { left:0; bottom:0; border-left-width:5px; border-bottom-width:5px; }
$R .br { right:0; bottom:0; border-right-width:5px; border-bottom-width:5px; }
$R #cross { position:absolute; left:50%; top:50%; width:44px; height:44px; margin:-22px 0 0 -22px; opacity:0.7; }
$R #cross .h { position:absolute; left:0; right:0; top:21px; height:2px; background:#fff; }
$R #cross .v { position:absolute; top:0; bottom:0; left:21px; width:2px; background:#fff; }
$R #tc { position:absolute; left:130px; top:300px; display:flex; align-items:center; gap:14px; font-size:28px; color:#fff;
  background:rgba(0,0,0,0.45); padding:6px 14px; border-radius:6px; }
$R #tc .rec { width:14px; height:14px; border-radius:50%; background:#ff3b30; }
$R #tc .fps { color:#bfc5cc; font-size:20px; }
$R #title { position:absolute; right:300px; top:900px; width:680px; }
$R #title::before, $R #both::before { content:""; position:absolute; inset:-30px -36px -34px -36px; background:rgba(8,10,14,0.72); border-radius:14px; }
$R #title > *, $R #both > * { position:relative; }
$R .k { font-weight:700; font-size:28px; color:#0c0f14; background:#7fe3c6; padding:2px 16px 6px; border-radius:6px; }
$R .t { font-weight:900; font-size:84px; line-height:1.3; color:#fff; white-space:nowrap; }
$R .t2 { font-weight:900; font-size:46px; line-height:1.3; color:#fff; white-space:nowrap; }
$R .s { font-weight:700; font-size:34px; color:#d6dbe1; white-space:nowrap; }
$R .rule { height:4px; width:200px; background:#7fe3c6; margin-top:18px; transform-origin:100% 50%; }
$R #both { position:absolute; right:300px; top:1030px; width:680px; }
""", f"""
tl.fromTo($('#vf'), {{ opacity: 0, scale: 1.06 }}, {{ opacity: 1, scale: 1, duration: 0.6, ease: 'power3.out' }}, 0.1);
tl.fromTo($('#tc'), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, 0.3);
tl.fromTo($('#tc .rec'), {{ opacity: 1 }}, {{ opacity: 0.15, duration: 0.5, ease: 'steps(1)', repeat: {int(VID / 0.5) - 2}, yoyo: true }}, 0.3);
const tc = {{ v: 0 }};
tl.fromTo(tc, {{ v: 0 }}, {{ v: {VID}, duration: {VID}, ease: 'none', onUpdate: () => {{
  const s = Math.floor(tc.v), f = Math.floor((tc.v - s) * 30);
  document.querySelector($('#tcv')).textContent = '00:' + String(s).padStart(2, '0') + ':' + String(f).padStart(2, '0'); }} }}, 0);
tl.fromTo($('#title'), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, 0.5);
tl.fromTo($('#title .w > span'), {{ yPercent: 110 }}, {{ yPercent: 0, duration: 0.6, ease: 'expo.out', stagger: 0.1 }}, 0.5);
tl.fromTo($('#title .rule'), {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.7, ease: 'power3.out' }}, 0.9);
tl.to($('#title'), {{ opacity: 0, duration: 0.3 }}, 3.6);
tl.fromTo($('#both'), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, 23.6);
tl.fromTo($('#both .w > span'), {{ yPercent: 110 }}, {{ yPercent: 0, duration: 0.6, ease: 'expo.out', stagger: 0.1 }}, 23.6);
tl.to($('#both'), {{ opacity: 0, duration: 0.35 }}, 28.6);
""")

# FREEZE-FRAME breakdowns -----------------------------------------------------------------------------
for fid, start, dur, img, idx in FZ:
    lines, labels, js = [], [], []
    for i, (dx, dy, lx, ly, tag, main, sub, t) in enumerate(CO[fid]):
        lines.append(f'<line id="ln{i}" x1="{dx}" y1="{dy}" x2="{lx}" y2="{ly}" />')
        lines.append(f'<circle id="dt{i}" cx="{dx}" cy="{dy}" r="14" /><circle id="rg{i}" class="ring" cx="{dx}" cy="{dy}" r="14" />')
        labels.append(f"""      <div class="lab" id="lb{i}" style="left:{lx}px; top:{ly}px">
        <div class="tag">{tag}</div><div class="m">{main}</div><div class="s">{sub}</div>
      </div>""")
        js.append(f"""tl.fromTo($('#dt{i}'), {{ attr: {{ r: 0 }} }}, {{ attr: {{ r: 12 }}, duration: 0.35, ease: 'back.out(3)' }}, {t});
tl.fromTo($('#rg{i}'), {{ attr: {{ r: 12 }}, opacity: 1 }}, {{ attr: {{ r: 46 }}, opacity: 0, duration: 0.8, ease: 'power2.out' }}, {t});
tl.fromTo($('#ln{i}'), {{ strokeDashoffset: 1200 }}, {{ strokeDashoffset: 0, duration: 0.5, ease: 'power2.inOut' }}, {t + 0.1});
tl.fromTo($('#lb{i}'), {{ opacity: 0, scale: 0.92 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: 'power3.out' }}, {t + 0.45});""")
    comp(fid, dur, f"""
    <div id="zw">
      <img id="still" src="assets/{img}" alt="" />
      <div id="dim"></div>
      <svg id="lines" viewBox="0 0 1080 1920">{''.join(lines)}</svg>
{chr(10).join(labels)}
    </div>
    <div id="flash"></div>
    <div id="idx" class="mono"><span class="d"></span>FREEZE · {idx}</div>
""", """
$R #zw { position:absolute; inset:0; transform-origin:50% 45%; }
$R #still { position:absolute; inset:0; width:1080px; height:1920px; object-fit:cover; }
$R #dim { position:absolute; inset:0; background:rgba(5,8,12,0.28); }
$R #lines { position:absolute; inset:0; width:1080px; height:1920px; overflow:visible; }
$R line { stroke:#7fe3c6; stroke-width:4; stroke-dasharray:1200; }
$R circle { fill:#7fe3c6; }
$R .ring { fill:none; stroke:#7fe3c6; stroke-width:4; }
$R .lab { position:absolute; transform:translate(-50%,-50%); padding:14px 24px 18px; border-radius:12px; background:rgba(8,10,14,0.86);
  border:2px solid rgba(127,227,198,0.85); text-align:right; white-space:nowrap; box-shadow:0 14px 40px rgba(0,0,0,0.5); }
$R .tag { font-weight:700; font-size:28px; color:#7fe3c6; }
$R .m { font-weight:900; font-size:40px; line-height:1.35; color:#fff; }
$R .s { font-weight:700; font-size:30px; line-height:1.35; color:#cfd5dc; }
$R #flash { position:absolute; inset:0; background:#fff; }
$R #idx { position:absolute; left:130px; top:300px; display:flex; align-items:center; gap:12px; font-size:28px; color:#0c0f14;
  background:#7fe3c6; padding:6px 14px; border-radius:6px; }
$R #idx .d { width:12px; height:12px; border-radius:2px; background:#0c0f14; }
""", f"""
tl.fromTo($('#flash'), {{ opacity: 0.85 }}, {{ opacity: 0, duration: 0.35, ease: 'power2.out' }}, 0);
tl.fromTo($('#zw'), {{ scale: 1 }}, {{ scale: 1.045, duration: {dur}, ease: 'none' }}, 0);
tl.fromTo($('#dim'), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.4 }}, 0.1);
tl.fromTo($('#idx'), {{ opacity: 0, x: -20 }}, {{ opacity: 1, x: 0, duration: 0.35, ease: 'power3.out' }}, 0.1);
{chr(10).join(js)}
""")

# END CARD: spec comparison ---------------------------------------------------------------------------
END_DUR = round(TOTAL - VID, 2)
def col(i, img, who, ed, yr, extra):
    return f"""      <div class="col" id="col{i}">
        <div class="cv"><img src="assets/{img}" alt="" /></div>
        <div class="nm">{who}</div>
        <div class="ln">چاپی {ed} · <span class="ltr">{yr}</span></div>
        <div class="ln hi">{extra}</div>
      </div>"""
comp("endcard", END_DUR, f"""
    <div id="hd">
      <div class="w"><span class="k">بەراورد</span></div>
      <div class="w"><span class="t">اللغة العربية <span class="ltr">12</span></span></div>
    </div>
    <div id="cols">
{col(0, 'cov_blue.jpg', 'ئامانج ئومێد', 'هەشتەم', '2026–2027', 'وەرگێڕان بۆ کوردی')}
{col(1, 'cov_green.jpg', 'ئومێد بشار و بێوار مقداد', 'یازدەهەم', '2025–2026', 'زانستی و وێژەیی')}
    </div>
    <div id="office"><span class="ol">بەردەستە لە</span><span class="on">مەکتەبی ئەلقیسارە</span></div>
""", """
$R #hd { position:absolute; right:300px; left:120px; top:330px; }
$R .k { font-weight:700; font-size:28px; color:#0c0f14; background:#7fe3c6; padding:2px 16px 6px; border-radius:6px; }
$R .t { font-weight:900; font-size:72px; line-height:1.3; color:#fff; white-space:nowrap; }
$R #cols { position:absolute; left:120px; right:180px; top:520px; display:flex; gap:24px; }
$R .col { flex:1; min-width:0; text-align:center; }
$R .cv { height:250px; border-radius:12px; overflow:hidden; margin-bottom:12px; border:2px solid rgba(127,227,198,0.5); }
$R .cv img { width:100%; height:100%; object-fit:cover; object-position:50% 0; display:block; }
$R .nm { font-weight:900; font-size:32px; line-height:1.3; color:#fff; white-space:nowrap; }
$R .ln { font-weight:700; font-size:28px; line-height:1.35; color:#c5ccd3; white-space:nowrap; }
$R .ln.hi { color:#7fe3c6; }
$R #office { position:absolute; left:200px; width:500px; top:950px; display:flex; flex-direction:column; align-items:center;
  padding:8px 44px 12px; border-radius:16px; background:rgba(127,227,198,0.1); border:2px solid rgba(127,227,198,0.7); white-space:nowrap; }
$R .ol { font-weight:700; font-size:28px; color:#cfd5dc; }
$R .on { font-weight:900; font-size:50px; line-height:1.3; color:#7fe3c6; }
""", """
tl.fromTo($('#hd .w > span'), { yPercent: 110 }, { yPercent: 0, duration: 0.6, ease: 'expo.out', stagger: 0.1 }, 0.2);
tl.fromTo($('#col0'), { opacity: 0, y: 50 }, { opacity: 1, y: 0, duration: 0.6, ease: 'power3.out' }, 0.4);
tl.fromTo($('#col1'), { opacity: 0, y: 50 }, { opacity: 1, y: 0, duration: 0.6, ease: 'power3.out' }, 0.55);
tl.fromTo($('.nm, .ln'), { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.35, ease: 'power2.out', stagger: 0.06 }, 0.9);
tl.fromTo($('#office'), { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.5, ease: 'back.out(2)' }, 1.8);
""", bg="radial-gradient(120% 70% at 50% 30%, #17202a 0%, #07090d 75%)")

# ROOT -------------------------------------------------------------------------------------------------
AR = "U+0600-06FF, U+0750-077F, U+FB50-FDFF, U+FE70-FEFF, U+200C-200E"
fz_divs = "\n".join(f'      <div id="s-{f}" class="scene clip" data-track-kind="graphics" data-composition-id="{f}" data-composition-src="compositions/{f}.html" data-start="{s}" data-duration="{d}" data-track-index="{2 + k}" data-width="1080" data-height="1920" style="z-index:3"></div>'
                    for k, (f, s, d, *_r) in enumerate(FZ))
index = f"""<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "NS"; src: url("assets/fonts/noto-sans-arabic-arabic-900-normal.woff2"); font-weight: 900 800; unicode-range: {AR}; }}
      @font-face {{ font-family: "NS"; src: url("assets/fonts/noto-sans-arabic-arabic-700-normal.woff2"); font-weight: 400 700; unicode-range: {AR}; }}
      @font-face {{ font-family: "NS"; src: url("assets/fonts/cairo-latin-900-normal.woff2"); font-weight: 900 800; unicode-range: U+0000-00FF, U+2010-2027; }}
      @font-face {{ font-family: "NS"; src: url("assets/fonts/cairo-latin-700-normal.woff2"); font-weight: 400 700; unicode-range: U+0000-00FF, U+2010-2027; }}
      @font-face {{ font-family: "JB"; src: url("assets/fonts/JetBrainsMono-Medium.ttf"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ width: 1080px; height: 1920px; position: relative; font-family: "NS", sans-serif; color: #fff; direction: rtl; overflow: hidden; }}
      #footage {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }}
      .scene {{ position: absolute; inset: 0; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
      <video id="footage" class="clip" src="assets/footage.mp4" muted playsinline data-start="0" data-duration="{VID}" data-track-index="0"></video>
      <div id="s-hud" class="scene clip" data-track-kind="graphics" data-composition-id="hud" data-composition-src="compositions/hud.html" data-start="0" data-duration="{VID}" data-track-index="1" data-width="1080" data-height="1920" style="z-index:2"></div>
{fz_divs}
      <div id="s-end" class="scene clip" data-track-kind="graphics" data-composition-id="endcard" data-composition-src="compositions/endcard.html" data-start="{VID}" data-duration="{END_DUR}" data-track-index="4" data-width="1080" data-height="1920" style="z-index:5"></div>
      <audio id="voice" class="clip" src="assets/voice.wav" data-start="0" data-duration="{VID}" data-track-index="5" data-volume="1" data-fade-out="0.4"></audio>
      <audio id="music" class="clip" src="assets/music.wav" data-start="0" data-duration="{TOTAL}" data-track-index="6" data-volume="0.1" data-fade-out="1.5"></audio>
      <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="7" data-volume="0.3"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.set({{}}, {{}}, {TOTAL});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
with open(os.path.join(P, "index.html"), "w") as f:
    f.write(index)
print("written", ",".join(f"{t:.2f}" for t in TICKS), ",".join(str(t) for t in SHUTTERS), TOTAL)
