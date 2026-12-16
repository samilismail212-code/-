"""'Study notebook' edit for the German-learning books video: paper cards with the German tri-stripe, a magnifier on a
real phrase-table row re-typeset column by column, and a closing summary on the live footage (9:16)."""
import sys, os

P = sys.argv[1]
OUT = os.path.join(P, "compositions")
os.makedirs(OUT, exist_ok=True)

VID = 43.6
TOTAL = VID
SWISH = [0.4, 9.8, 13.4, 21.6, 27.6, 35.6, 39.0]

CSS = """
$R .ltr { direction:ltr; unicode-bidi:isolate; display:inline-block; }
$R .w { display:block; overflow:hidden; padding:0.1em 0 0.3em; margin:-0.1em 0 -0.3em; }
$R .w > span { display:inline-block; }
$R .card { position:absolute; background:#f4f1ea; color:#15171a; border-radius:8px; padding:34px 40px 34px;
  box-shadow:0 24px 60px rgba(0,0,0,0.45), 0 2px 0 rgba(0,0,0,0.08);
  background-image:linear-gradient(rgba(21,23,26,0.06) 1px, transparent 1px); background-size:100% 44px; }
$R .flag { position:absolute; left:0; right:0; top:0; height:12px; display:flex; direction:ltr; border-radius:8px 8px 0 0; overflow:hidden; }
$R .flag i { flex:1; } $R .flag i:nth-child(1){background:#15171a;} $R .flag i:nth-child(2){background:#d7263d;} $R .flag i:nth-child(3){background:#f2c230;}
$R .kick { font-weight:700; font-size:28px; color:#d7263d; white-space:nowrap; }
$R .ttl { font-weight:900; font-size:56px; line-height:1.3; white-space:nowrap; }
$R .meta { font-weight:700; font-size:30px; color:#4a4f57; white-space:nowrap; }
$R .ul { display:block; height:14px; margin-top:6px; }
$R .ul path { fill:none; stroke:#d7263d; stroke-width:6; stroke-linecap:round; stroke-dasharray:700; }
$R .chips { display:flex; gap:12px; flex-wrap:nowrap; margin-top:16px; }
$R .chip { font-weight:700; font-size:28px; padding:4px 16px 8px; border-radius:6px; border:2px solid #15171a; white-space:nowrap; }
$R .chip.r { border-color:#d7263d; color:#d7263d; }
"""


def card(id_, top, left, right, inner, rot=-1.2):
    return f"""    <div class="card" id="{id_}" style="top:{top}px; left:{left}px; right:{right}px" data-rot="{rot}">
      <div class="flag"><i></i><i></i><i></i></div>
{inner}
    </div>"""


UL = '<svg class="ul" viewBox="0 0 400 14" preserveAspectRatio="none"><path d="M4 9 C 90 3, 200 13, 396 5"/></svg>'


def inn(sel, t, js, ul=True):
    js.append(f"""tl.fromTo($('{sel}'), {{ opacity: 0, y: 80, rotation: 4 }}, {{ opacity: 1, y: 0, rotation: -1.2, duration: 0.6, ease: 'power3.out' }}, {t});
tl.fromTo($('{sel} .w > span'), {{ yPercent: 110 }}, {{ yPercent: 0, duration: 0.55, ease: 'expo.out', stagger: 0.08 }}, {t + 0.15});""")
    if ul: js.append(f"tl.fromTo($('{sel} .ul path'), {{ strokeDashoffset: 700 }}, {{ strokeDashoffset: 0, duration: 0.6, ease: 'power2.out' }}, {t + 0.55});")


def out(sel, t, js):
    js.append(f"tl.to($('{sel}'), {{ opacity: 0, y: -50, rotation: -4, duration: 0.4, ease: 'power2.in' }}, {t});")


js = []
body = []
# 01 — book one cover (text copied from the cover)
body.append(card("b1", 320, 120, 200, f"""      <div class="w"><span class="kick">کتێبی <span class="ltr">01</span></span></div>
      <div class="w"><span class="ttl">گرنگترین ڕستە بۆ</span></div>
      <div class="w"><span class="ttl">فێربوونا زمانی ئەڵمانی</span></div>
      {UL}
      <div class="w"><span class="meta">بەرهەڤکرن: عماد حسن</span></div>"""))
inn('#b1', 0.4, js); out('#b1', 8.9, js)
# 02 — how the page is built: 4 columns
body.append(card("b2", 320, 120, 200, """      <div class="w"><span class="kick">ناو کتێبەکە</span></div>
      <div class="w"><span class="ttl">هەر ڕستەیەک بە ٤ ستوون</span></div>
      <div class="chips"><span class="chip r ltr">Deutsch</span><span class="chip">گۆکردن</span><span class="chip">عەرەبی</span><span class="chip">کوردی</span></div>"""))
inn('#b2', 9.8, js, False)
js.append("tl.fromTo($('#b2 .chip'), { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.35, ease: 'back.out(2)', stagger: 0.18 }, 10.4);")
out('#b2', 13.0, js)
# 03 — magnifier on a real row + clean re-typeset of that row
ROW = [("Deutsch", "Für wieviele Tage/Nächte?", "ltr de"), ("گۆکردن", "فور ڤيفيله تاگه/نيخته؟", ""),
       ("عەرەبی", "كم يوم/ليلة؟", ""), ("کوردی", "بو چەندروژا/شەڤا؟", "")]
cells = "\n".join(f'        <div class="cell" id="cl{i}"><div class="ck">{k}</div><div class="cv {c}">{v}</div></div>' for i, (k, v, c) in enumerate(ROW))
body.append(card("b3", 310, 120, 200, f"""      <div class="w"><span class="kick">نموونەیەکی ڕاستەقینە لە لاپەڕەکە</span></div>
      <div class="mag"><img src="assets/mag.jpg" alt="" /><div class="scan"></div></div>
      <div class="grid">
{cells}
      </div>"""))
inn('#b3', 13.4, js, False)
js.append("tl.fromTo($('#b3 .mag'), { scale: 0.9, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.5, ease: 'power3.out' }, 13.7);")
js.append("tl.fromTo($('#b3 .scan'), { xPercent: 0 }, { xPercent: -900, duration: 1.4, ease: 'power1.inOut' }, 14.1);")
for i in range(4):
    js.append(f"tl.fromTo($('#cl{i}'), {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: 'power3.out' }}, {15.0 + i * 0.9});")
out('#b3', 20.8, js)
# 04 — book two cover
body.append(card("b4", 320, 120, 200, f"""      <div class="w"><span class="kick">کتێبی <span class="ltr">02</span></span></div>
      <div class="w"><span class="ttl ltr lat">ZUHAUSE DEUTSCH LERNEN</span></div>
      <div class="w"><span class="ttl sm">ل ماڵ فێری زمانی ئەڵمانی ببە</span></div>
      {UL}
      <div class="chips"><span class="chip r ltr">DEUTSCH ⇄ KURDISH</span></div>"""))
inn('#b4', 21.6, js); out('#b4', 27.1, js)
# 05 — learning with pictures
body.append(card("b5", 320, 120, 200, f"""      <div class="w"><span class="kick">ناو کتێبەکە</span></div>
      <div class="w"><span class="ttl">فێربوون بە وێنە</span></div>
      {UL}
      <div class="chips"><span class="chip r ltr">Bild</span><span class="chip">وێنە</span><span class="chip r ltr">Wort</span><span class="chip">وشە</span></div>"""))
inn('#b5', 27.6, js)
js.append("tl.fromTo($('#b5 .chip'), { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.35, ease: 'back.out(2)', stagger: 0.18 }, 28.3);")
out('#b5', 35.1, js)
# 06 — summary + office, lower-left safe column
body.append(card("b6", 860, 120, 300, f"""      <div class="w"><span class="kick">کورتە</span></div>
      <div class="w"><span class="ttl xs">دوو کتێب بۆ فێربوونی ئەڵمانی</span></div>
      {UL}
      <div class="off"><span class="ol">بەردەستە لە</span><span class="on">مەکتەبی ئەلقیسارە</span></div>"""))
inn('#b6', 35.6, js)
js.append("tl.fromTo($('#b6 .off'), { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.5, ease: 'back.out(2)' }, 39.0);")
js.append(f"tl.fromTo($('#fade'), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5, ease: 'power1.in' }}, {VID - 0.5});")

css = CSS + """
$R .ttl.sm { font-size:48px; }
$R .ttl.xs { font-size:40px; }
$R .lat { font-family:"NS", sans-serif; font-size:44px; }
$R .mag { position:relative; margin-top:16px; height:174px; border-radius:10px; overflow:hidden; border:4px solid #15171a; }
$R .mag img { display:block; width:100%; height:100%; object-fit:cover; }
$R .scan { position:absolute; top:0; bottom:0; right:0; width:90px; background:linear-gradient(90deg, rgba(215,38,61,0), rgba(215,38,61,0.35), rgba(215,38,61,0)); }
$R .grid { display:grid; grid-template-columns:1fr 1fr; gap:12px 16px; margin-top:20px; }
$R .cell { border-top:3px solid #15171a; padding-top:6px; }
$R .ck { font-weight:700; font-size:28px; color:#d7263d; }
$R .cv { font-weight:900; font-size:36px; line-height:1.35; white-space:nowrap; }
$R .cv.de { font-size:30px; }
$R .off { display:flex; flex-direction:column; margin-top:18px; padding:8px 22px 12px; border-radius:8px; background:#15171a; width:max-content; }
$R .ol { font-weight:700; font-size:28px; color:#f2c230; }
$R .on { font-weight:900; font-size:46px; line-height:1.3; color:#f4f1ea; white-space:nowrap; }
$R #fade { position:absolute; inset:0; background:#000; opacity:0; }
"""
body.append('    <div id="fade"></div>')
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
      @font-face {{ font-family: "NS"; src: url("assets/fonts/cairo-latin-900-normal.woff2"); font-weight: 900 800; unicode-range: U+0000-00FF, U+2010-2027, U+21C4; }}
      @font-face {{ font-family: "NS"; src: url("assets/fonts/cairo-latin-700-normal.woff2"); font-weight: 400 700; unicode-range: U+0000-00FF, U+2010-2027, U+21C4; }}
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
      <div id="s-ovl" class="scene clip" data-track-kind="graphics" data-composition-id="ovl" data-composition-src="compositions/ovl.html" data-start="0" data-duration="{VID}" data-track-index="1" data-width="1080" data-height="1920" style="z-index:2"></div>
      <audio id="voice" class="clip" src="assets/voice.wav" data-start="0" data-duration="{VID}" data-track-index="2" data-volume="1" data-fade-out="0.5"></audio>
      <audio id="music" class="clip" src="assets/music.wav" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-volume="0.09" data-fade-out="1.5"></audio>
      <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="4" data-volume="0.35"></audio>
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
open(os.path.join(P, "index.html"), "w").write(index)
print("written", ",".join(str(t) for t in SWISH), TOTAL)
