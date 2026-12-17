"""Biology-12 'microscope' edit: lens iris + measuring reticle over the footage, magnification readout with a focus pull
at each book, each book presented as a labelled glass slide, closing slide rack + office (9:16)."""
import sys, os

P = sys.argv[1]
OUT = os.path.join(P, "compositions")
os.makedirs(OUT, exist_ok=True)

VID = 48.2
CX, CY, D = 540, 840, 900
SLIDES = [  # id, t_in, t_out, num, mag, scale, title, sub  (texts copied from each cover)
    ("s1", 3.6, 22.9, "01", "×40", "1000 µm", "زیندەوەرزانی · <span class='lat'>BIOLOGY</span>", "کورسی دووێ · <span class='lat'>2027</span>"),
    ("s2", 23.5, 30.4, "02", "×100", "400 µm", "<span class='lat'>TEST BANK</span>", "پرسیار و بەرسڤ"),
    ("s3", 31.0, 40.6, "03", "×400", "100 µm", "<span class='lat'>BIOLOGY</span> · زیندەوەرزانی", "چاپی <span class='lat'>2027</span>"),
]
FOCUS = [s[1] for s in SLIDES]
TICKS = [0.9] + [s[1] + 0.5 for s in SLIDES] + [41.2, 44.6]

ticks_svg = "".join(
    f'<line x1="{CX - 300 + i * 30}" y1="{CY - (14 if i % 5 else 26)}" x2="{CX - 300 + i * 30}" y2="{CY + (14 if i % 5 else 26)}"/>' for i in range(21))
RETICLE = f"""<svg id="ret" viewBox="0 0 1080 1920">
      <circle cx="{CX}" cy="{CY}" r="{D / 2 - 6}" class="ring"/>
      <line x1="{CX - D / 2 + 30}" y1="{CY}" x2="{CX + D / 2 - 30}" y2="{CY}"/><line x1="{CX}" y1="{CY - D / 2 + 30}" x2="{CX}" y2="{CY + D / 2 - 30}"/>
      {ticks_svg}
    </svg>"""

body = [f"""
    <div id="iris" data-layout-allow-overflow></div>
    {RETICLE}
    <div id="hud">
      <div class="mag lat"><span id="mg">×40</span></div>
      <div class="bar"><i id="sb"></i><span id="sbt" class="lat">1000 µm</span></div>
    </div>
    <div class="slide" id="s0">
      <div class="frost"><span class="lat">00</span></div>
      <div class="tx"><div class="t">زیندەوەرزانی <span class='lat'>12</span></div><div class="s">ئامادەکرنا مامۆستا احمد طه</div></div>
    </div>"""]
for sid, a, b, num, mag, sc, t, s in SLIDES:
    body.append(f"""    <div class="slide" id="{sid}">
      <div class="frost"><span class="lat">{num}</span></div>
      <div class="tx"><div class="t">{t}</div><div class="s">{s}</div></div>
    </div>""")
body.append("""    <div class="slide" id="s4">
      <div class="frost"><span class="lat">01–03</span></div>
      <div class="tx"><div class="t">سێ کتێب · یەک مامۆستا</div><div class="s">مامۆستا احمد طه</div></div>
    </div>
    <div class="slide" id="s5">
      <div class="frost"><span class="lat">✓</span></div>
      <div class="tx"><div class="s">بەردەستە لە</div><div class="t">مەکتەبی ئەلقیسارە</div></div>
    </div>
    <div id="fade"></div>""")

js = [f"""
gsap.set($('#iris'), {{ xPercent: -50, yPercent: -50 }});
tl.fromTo($('#iris'), {{ width: 40, height: 40, boxShadow: '0 0 0 2400px rgba(0,0,0,1)' }},
  {{ width: {D}, height: {D}, boxShadow: '0 0 0 2400px rgba(0,0,0,0.62)', duration: 1.4, ease: 'expo.out' }}, 0.1);
tl.fromTo($('#ret'), {{ opacity: 0 }}, {{ opacity: 0.5, duration: 0.8 }}, 0.8);
tl.fromTo($('#hud'), {{ opacity: 0, y: -14 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: 'power3.out' }}, 0.9);
function slideIn(sel, t) {{
  tl.fromTo($(sel), {{ opacity: 0, x: -260 }}, {{ opacity: 1, x: 0, duration: 0.6, ease: 'power3.out' }}, t);
  tl.fromTo($(sel + ' .tx > div'), {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: 'power2.out', stagger: 0.1 }}, t + 0.3);
}}
function slideOut(sel, t) {{ tl.to($(sel), {{ opacity: 0, x: 260, duration: 0.4, ease: 'power2.in' }}, t); }}
slideIn('#s0', 0.9); slideOut('#s0', {SLIDES[0][1] - 0.5});"""]
prev_w = 300
for i, (sid, a, b, num, mag, sc, *_r) in enumerate(SLIDES):
    w = {"1000 µm": 300, "400 µm": 240, "100 µm": 150}[sc]
    js.append(f"slideIn('#{sid}', {a + 0.4}); slideOut('#{sid}', {b - 0.4});")
    if i:
        js.append(f"tl.to($('#sb'), {{ width: {w}, duration: 0.6, ease: 'power2.inOut' }}, {a});")
        js.append(f"tl.call(() => {{ document.querySelector($('#mg')).textContent = '{mag}'; document.querySelector($('#sbt')).textContent = '{sc}'; }}, null, {a + 0.3});")
        js.append(f"tl.fromTo($('#hud .mag'), {{ scale: 1.25 }}, {{ scale: 1, duration: 0.5, ease: 'back.out(2)' }}, {a + 0.3});")
js.append("""tl.call(() => { document.querySelector($('#mg')).textContent = '×40'; document.querySelector($('#sbt')).textContent = '1000 µm'; }, null, 0.05);
slideIn('#s4', 41.0); slideOut('#s4', 44.2);
slideIn('#s5', 44.5);""")
js.append(f"tl.to($('#iris'), {{ width: 2400, height: 2400, duration: 1.2, ease: 'power2.in' }}, 41.0);")
js.append(f"tl.to($('#ret'), {{ opacity: 0, duration: 0.6 }}, 41.0);")
js.append(f"tl.fromTo($('#fade'), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5, ease: 'power1.in' }}, {VID - 0.5});")

css = f"""
$R .lat {{ font-family:"JB", monospace; direction:ltr; unicode-bidi:isolate; display:inline-block; }}
$R #iris {{ position:absolute; left:{CX}px; top:{CY}px; width:{D}px; height:{D}px; border-radius:50%; border:3px solid rgba(255,255,255,0.18); }}
$R #ret {{ position:absolute; inset:0; width:1080px; height:1920px; }}
$R #ret line, $R #ret .ring {{ stroke:rgba(150,255,200,0.9); stroke-width:2; fill:none; }}
$R #hud {{ position:absolute; left:130px; top:300px; display:flex; align-items:center; gap:22px; direction:ltr; }}
$R .mag {{ font-size:44px; color:#96ffc8; background:rgba(0,0,0,0.55); padding:4px 16px; border-radius:8px; transform-origin:0 50%; }}
$R .bar {{ display:flex; flex-direction:column; gap:4px; }}
$R #sb {{ display:block; width:300px; height:8px; background:#96ffc8; border-left:3px solid #fff; border-right:3px solid #fff; }}
$R #sbt {{ font-size:28px; color:#fff; text-shadow:0 2px 8px rgba(0,0,0,0.8); }}
$R .slide {{ position:absolute; left:120px; width:660px; top:1050px; height:170px; display:flex; flex-direction:row; border-radius:10px;
  background:linear-gradient(180deg, rgba(220,240,255,0.30), rgba(200,225,245,0.18)); border:2px solid rgba(255,255,255,0.55);
  box-shadow:0 18px 50px rgba(0,0,0,0.5), inset 0 1px 0 rgba(255,255,255,0.6); opacity:0; }}
$R .frost {{ flex:none; width:150px; display:flex; align-items:center; justify-content:center; background:rgba(245,245,240,0.92);
  border-radius:0 8px 8px 0; color:#1c2a24; font-size:40px; font-weight:900; }}
$R .tx {{ flex:1; display:flex; flex-direction:column; justify-content:center; padding:0 26px; background:rgba(5,12,10,0.6); border-radius:8px 0 0 8px; }}
$R .t {{ font-weight:900; font-size:46px; line-height:1.3; color:#fff; white-space:nowrap; }}
$R .t .lat {{ font-size:40px; }}
$R .s {{ font-weight:700; font-size:30px; line-height:1.35; color:#96ffc8; white-space:nowrap; }}
$R .s .lat {{ font-size:28px; }}
$R #fade {{ position:absolute; inset:0; background:#000; opacity:0; }}
"""
html = f"""<template id="ovl-template">
  <div data-composition-id="ovl" data-width="1080" data-height="1920" data-duration="{VID}">
{chr(10).join(body)}
    <style>
$R {{ position:absolute; inset:0; overflow:hidden; direction:rtl; }}
{css}
    </style>
    <script>
      (function () {{
        const R = '[data-composition-id="ovl"]';
        const $ = s => R + ' ' + s;
        const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
        tl.set({{}}, {{}}, {VID});
        window.__timelines = window.__timelines || {{}};
        window.__timelines["ovl"] = tl;
      }})();
    </script>
  </div>
</template>
""".replace("$R", '[data-composition-id="ovl"]')
open(os.path.join(OUT, "ovl.html"), "w").write(html)

focus_js = "      tl.set('#footage', { filter: 'blur(0px)' }, 0);\n" + "\n".join(f"      tl.set('#footage', {{ filter: 'blur(14px)' }}, {t});\n      tl.to('#footage', {{ filter: 'blur(0px)', duration: 0.7, ease: 'power2.out' }}, {t + 0.01});" for t in FOCUS)
AR = "U+0600-06FF, U+0750-077F, U+FB50-FDFF, U+FE70-FEFF, U+200C-200E"
index = f"""<!doctype html>
<html lang="ku" dir="rtl">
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
    <div id="root" data-composition-id="main" data-start="0" data-duration="{VID}" data-width="1080" data-height="1920">
      <video id="footage" class="clip" src="assets/footage.mp4" muted playsinline data-start="0" data-duration="{VID}" data-track-index="0"></video>
      <div id="s-ovl" class="scene clip" data-track-kind="graphics" data-composition-id="ovl" data-composition-src="compositions/ovl.html" data-start="0" data-duration="{VID}" data-track-index="1" data-width="1080" data-height="1920" style="z-index:2"></div>
      <audio id="voice" class="clip" src="assets/voice.wav" data-start="0" data-duration="{VID}" data-track-index="2" data-volume="1" data-fade-out="0.5"></audio>
      <audio id="music" class="clip" src="assets/music.wav" data-start="0" data-duration="{VID}" data-track-index="3" data-volume="0.09" data-fade-out="1.5"></audio>
      <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{VID}" data-track-index="4" data-volume="0.3"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{focus_js}
      tl.set({{}}, {{}}, {VID});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(P, "index.html"), "w").write(index)
print("written", ",".join(f"{t:.2f}" for t in TICKS), ",".join(str(t) for t in FOCUS), VID)
