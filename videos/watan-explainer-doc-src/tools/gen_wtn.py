"""Documentary-style edit of the Watan-initiative talking-head video: multicam-style cuts, factual cards, calm score (9:16)."""
import sys, os

P = sys.argv[1]
OUT = os.path.join(P, "compositions")
os.makedirs(OUT, exist_ok=True)

VID = 86.9
END_AT = 86.9
TOTAL = 92.5

# Cards are timed to where the speaker says the matching words (whisper word timestamps).
LT = [  # id, in, out, tag, headline, sub
    ("l1", 12.6, 17.8, "مبادرة وطن", "التسجيل في المبادرة", "شرح خطوات وشروط التقديم"),
    ("l2", 23.0, 30.4, "الفئات المشمولة", "المشمولون بالرعاية", "شبكة الحماية الاجتماعية من أبرز المشمولين"),
    ("l3", 68.8, 75.6, "توزيع الأراضي", "التوزيع حسب المحافظة", "داخل المحافظة التي يسكنها المتقدّم"),
]
PRIO = [("الأيتام", 32.0), ("المطلّقات", 33.8), ("الأرامل", 34.6), ("ذوو الأمراض المزمنة", 36.0), ("المشمولون بالرعاية الاجتماعية", 39.3)]
PRIO_IN, PRIO_OUT = 31.4, 47.8
COND = [("لا يملك أي فرد من الأسرة سكناً", 50.4), ("يحق لساكني العشوائيات التقديم", 54.5), ("حتى على الأراضي الزراعية", 55.6)]
COND_IN, COND_OUT = 49.8, 60.6
DATA_IN, DATA_OUT = 76.4, 86.6
TICKS = [0.4, 12.6, 23.0, PRIO_IN] + [t for _, t in PRIO] + [COND_IN] + [t for _, t in COND] + [68.8, DATA_IN]

DOT = '<span class="dot"></span>'


def comp(id_, dur, body, css, js, bg=None):
    html = f"""<template id="{id_}-template">
  <div data-composition-id="{id_}" data-width="1080" data-height="1920" data-duration="{dur}">
{body}
    <style>
$R {{ position:absolute; inset:0; overflow:hidden; direction:rtl; {f'background:{bg};' if bg else ''} }}
$R .ltr {{ direction:ltr; unicode-bidi:isolate; display:inline-block; }}
$R .w {{ display:block; overflow:hidden; padding:0.1em 0 0.3em; margin:-0.1em 0 -0.3em; }}
$R .w > span {{ display:inline-block; }}
$R .tag {{ display:inline-block; font-weight:700; font-size:28px; color:#16120a; background:#e9b44c; padding:2px 18px 6px; border-radius:6px; }}
$R .panel {{ position:absolute; right:300px; width:680px; padding:26px 34px 30px 30px; background:rgba(9,12,18,0.82);
  border-radius:14px; box-shadow:0 20px 60px rgba(0,0,0,0.45); }}
$R .bar {{ position:absolute; right:0; top:0; bottom:0; width:8px; background:#e9b44c; border-radius:0 14px 14px 0; transform-origin:50% 0; }}
$R .h {{ font-weight:900; font-size:50px; line-height:1.3; color:#f5f3ee; white-space:nowrap; margin-top:10px; }}
$R .sub {{ font-weight:700; font-size:30px; line-height:1.35; color:#c9cdd4; white-space:nowrap; margin-top:4px; }}
$R .row {{ display:flex; align-items:center; gap:18px; margin-top:16px; }}
$R .row .t {{ font-weight:700; font-size:42px; line-height:1.3; color:#f5f3ee; white-space:nowrap; }}
$R .dot {{ flex:none; width:16px; height:16px; border-radius:50%; background:#e9b44c; box-shadow:0 0 0 6px rgba(233,180,76,0.18); }}
{css}
    </style>
    <script>
      (function () {{
        const R = '[data-composition-id="{id_}"]';
        const $ = s => R + ' ' + s;
        const tl = gsap.timeline({{ paused: true }});
        function panelIn(sel, t) {{
          tl.fromTo($(sel), {{ opacity: 0, x: 40 }}, {{ opacity: 1, x: 0, duration: 0.5, ease: 'power3.out' }}, t);
          tl.fromTo($(sel + ' .bar'), {{ scaleY: 0 }}, {{ scaleY: 1, duration: 0.45, ease: 'power3.out' }}, t);
          tl.fromTo($(sel + ' .w > span'), {{ yPercent: 110 }}, {{ yPercent: 0, duration: 0.55, ease: 'expo.out', stagger: 0.08 }}, t + 0.12);
        }}
        function panelOut(sel, t) {{ tl.to($(sel), {{ opacity: 0, x: -30, duration: 0.35, ease: 'power2.in' }}, t); }}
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


def lower(id_, tag, h, sub):
    return f"""    <div class="panel lt" id="{id_}"><div class="bar"></div>
      <div class="w"><span class="tag">{tag}</span></div>
      <div class="w"><span class="h">{h}</span></div>
      <div class="w"><span class="sub">{sub}</span></div>
    </div>"""


# OVERLAY -------------------------------------------------------------------
body = f"""
    <div id="shade-top"></div><div id="shade-bot"></div>
    <div id="title">
      <div class="w"><span class="tag">مبادرة وطن</span></div>
      <div class="w"><span class="tt">مَن يحق له التقديم؟</span></div>
      <div class="w"><span class="sub">شرح الشروط والفئات المشمولة</span></div>
      <div id="title-rule"></div>
    </div>
    <div id="bug"><span class="bd"></span>مبادرة وطن · شرح الشروط</div>
{chr(10).join(lower(*x[:1], *x[3:]) for x in LT)}
    <div class="panel" id="prio"><div class="bar"></div>
      <div class="w"><span class="tag">الأولوية في التقديم</span></div>
{chr(10).join(f'      <div class="row" id="p{i}">{DOT}<span class="t">{t}</span></div>' for i, (t, _) in enumerate(PRIO))}
    </div>
    <div class="panel" id="cond"><div class="bar"></div>
      <div class="w"><span class="tag">شروط التقديم</span></div>
{chr(10).join(f'      <div class="row" id="c{i}">{DOT}<span class="t">{t}</span></div>' for i, (t, _) in enumerate(COND))}
    </div>
    <div class="panel" id="data"><div class="bar"></div>
      <div class="w"><span class="sub">أكثر من</span></div>
      <div class="num"><span class="ltr" id="num">1,000,000</span></div>
      <div class="w"><span class="h">قطعة أرض سكنية مجانية</span></div>
      <div id="grid">{''.join(f'<i class="g" id="g{i}"></i>' for i in range(60))}</div>
      <div class="src">بحسب إعلان الحكومة العراقية عن المبادرة</div>
    </div>
"""
css = """
$R #shade-top { position:absolute; left:0; right:0; top:0; height:760px; background:linear-gradient(180deg, rgba(0,0,0,0.72), rgba(0,0,0,0)); }
$R #shade-bot { position:absolute; left:0; right:0; bottom:0; height:1100px; background:linear-gradient(0deg, rgba(0,0,0,0.6), rgba(0,0,0,0)); }
$R #title { position:absolute; right:300px; top:320px; width:680px; }
$R .tt { font-weight:900; font-size:74px; line-height:1.3; color:#fff; white-space:nowrap; }
$R #title-rule { height:4px; width:220px; background:#e9b44c; margin-top:20px; transform-origin:100% 50%; }
$R #bug { position:absolute; right:300px; top:300px; display:flex; align-items:center; gap:12px; font-weight:700; font-size:26px; color:#f5f3ee;
  background:rgba(9,12,18,0.6); padding:6px 18px 10px; border-radius:8px; }
$R #bug .bd { width:10px; height:10px; border-radius:50%; background:#e9b44c; }
$R .lt { top:1010px; }
$R #prio { top:640px; }
$R #cond { top:800px; }
$R #data { top:650px; }
$R .num { font-weight:900; font-size:120px; line-height:1.2; color:#e9b44c; text-align:right; }
$R #grid { display:grid; grid-template-columns:repeat(15, 1fr); gap:10px; margin-top:22px; width:560px; }
$R .g { display:block; height:22px; border-radius:4px; background:rgba(233,180,76,0.9); }
$R .src { font-weight:500; font-size:24px; color:#9aa0a8; margin-top:20px; white-space:nowrap; }
"""
js = ["""
tl.fromTo($('#shade-top'), { opacity: 1 }, { opacity: 0.55, duration: 8.5, ease: 'none' }, 0);
tl.fromTo($('#title .w > span'), { yPercent: 110 }, { yPercent: 0, duration: 0.7, ease: 'expo.out', stagger: 0.12 }, 0.4);
tl.fromTo($('#title-rule'), { scaleX: 0 }, { scaleX: 1, duration: 0.8, ease: 'power3.out' }, 0.9);
tl.to($('#title'), { opacity: 0, y: -24, duration: 0.45, ease: 'power2.in' }, 7.6);
tl.fromTo($('#bug'), { opacity: 0, x: 20 }, { opacity: 1, x: 0, duration: 0.5, ease: 'power3.out' }, 8.4);
"""]
for id_, a, b, *_ in LT:
    js.append(f"panelIn('#{id_}', {a}); panelOut('#{id_}', {b - 0.35});")
js.append(f"panelIn('#prio', {PRIO_IN}); panelOut('#prio', {PRIO_OUT - 0.35});")
for i, (_, t) in enumerate(PRIO):
    js.append(f"tl.fromTo($('#p{i}'), {{ opacity: 0, x: 30 }}, {{ opacity: 1, x: 0, duration: 0.45, ease: 'power3.out' }}, {t});")
    js.append(f"tl.fromTo($('#p{i} .dot'), {{ scale: 0 }}, {{ scale: 1, duration: 0.4, ease: 'back.out(3)' }}, {t + 0.05});")
js.append(f"panelIn('#cond', {COND_IN}); panelOut('#cond', {COND_OUT - 0.35});")
for i, (_, t) in enumerate(COND):
    js.append(f"tl.fromTo($('#c{i}'), {{ opacity: 0, x: 30 }}, {{ opacity: 1, x: 0, duration: 0.45, ease: 'power3.out' }}, {t});")
    js.append(f"tl.fromTo($('#c{i} .dot'), {{ scale: 0 }}, {{ scale: 1, duration: 0.4, ease: 'back.out(3)' }}, {t + 0.05});")
js.append(f"""panelIn('#data', {DATA_IN}); panelOut('#data', {DATA_OUT - 0.35});
tl.to($('#bug'), {{ opacity: 0, duration: 0.4 }}, {DATA_IN - 0.4});
const cnt = {{ v: 0 }};
tl.fromTo(cnt, {{ v: 0 }}, {{ v: 1000000, duration: 2.2, ease: 'power3.out', onUpdate: () => {{
  document.querySelector($('#num')).textContent = Math.round(cnt.v).toLocaleString('en-US'); }} }}, {DATA_IN + 0.2});
tl.fromTo($('#data .num'), {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: 'power3.out' }}, {DATA_IN + 0.15});
tl.fromTo($('#grid .g'), {{ opacity: 0.08, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: 'power2.out', stagger: {{ each: 0.03, from: 'start' }} }}, {DATA_IN + 0.4});
tl.fromTo($('#data .src'), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5 }}, {DATA_IN + 2.4});""")
comp("ovl", VID, body, css, "\n".join(js))

# END CARD ------------------------------------------------------------------
END_DUR = round(TOTAL - END_AT, 2)
comp("endcard", END_DUR, """
    <div id="en" class="c">
      <div class="w"><span class="tag">مبادرة وطن</span></div>
      <div class="w"><span class="k">للتقديم والاستفسار</span></div>
      <div class="w"><span class="o">مكتب القيثارة</span></div>
      <div id="en-rule"></div>
      <div class="w"><span class="s">قدّم مبكراً واحرص على اكتمال مستمسكاتك</span></div>
    </div>
""", """
$R .c { position:absolute; right:300px; width:680px; top:640px; }
$R .k { font-weight:700; font-size:46px; line-height:1.3; color:#c9cdd4; margin-top:24px; }
$R .o { font-weight:900; font-size:104px; line-height:1.3; color:#f5f3ee; white-space:nowrap; }
$R #en-rule { height:4px; width:260px; background:#e9b44c; margin:22px 0 22px; transform-origin:100% 50%; }
$R .s { font-weight:700; font-size:32px; line-height:1.35; color:#e9b44c; white-space:nowrap; }
""", """
tl.fromTo($('.w > span'), { yPercent: 110 }, { yPercent: 0, duration: 0.7, ease: 'expo.out', stagger: 0.14 }, 0.3);
tl.fromTo($('#en-rule'), { scaleX: 0 }, { scaleX: 1, duration: 0.8, ease: 'power3.out' }, 0.8);
tl.to($('#en'), { y: -14, duration: 4.6, ease: 'sine.inOut' }, 0.9);
""", bg="radial-gradient(120% 80% at 70% 35%, #1b2230 0%, #090c12 70%)")

# ROOT: multicam-style cuts (wide / medium / close) on phrase boundaries + slow drift
SHOTS = [  # start, scale_from, scale_to, originY%
    (0.0, 1.0, 1.06, 45), (8.8, 1.32, 1.36, 34), (15.3, 1.04, 1.09, 45), (22.5, 1.3, 1.34, 36),
    (30.8, 1.0, 1.07, 46), (38.2, 1.16, 1.2, 40), (49.2, 1.02, 1.08, 46), (60.4, 1.3, 1.34, 35),
    (68.7, 1.14, 1.19, 40), (76.4, 1.0, 1.08, 46),
]
cut_js = []
for i, (t, a, b, oy) in enumerate(SHOTS):
    end = SHOTS[i + 1][0] if i + 1 < len(SHOTS) else VID
    cut_js.append(f"tl.set('#footage', {{ scale: {a}, transformOrigin: '50% {oy}%' }}, {t});")
    cut_js.append(f"tl.to('#footage', {{ scale: {b}, duration: {round(end - t - 0.05, 2)}, ease: 'none' }}, {t + 0.01});")
cut_js.append(f"tl.fromTo('#fade', {{ opacity: 1 }}, {{ opacity: 0, duration: 0.6, ease: 'power1.out' }}, 0);")
cut_js.append(f"tl.to('#fade', {{ opacity: 1, duration: 0.5, ease: 'power1.in' }}, {VID - 0.5});")
cut_js = "\n".join("      " + x for x in cut_js)

AR = "U+0600-06FF, U+0750-077F, U+FB50-FDFF, U+FE70-FEFF, U+200C-200E"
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
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ width: 1080px; height: 1920px; position: relative; font-family: "NS", sans-serif; color: #fff; direction: rtl; overflow: hidden; }}
      #footage {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }}
      #fade {{ position: absolute; inset: 0; background: #000; z-index: 4; pointer-events: none; }}
      .scene {{ position: absolute; inset: 0; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
      <video id="footage" class="clip" src="assets/footage.mp4" muted playsinline data-start="0" data-duration="{VID}" data-track-index="0"></video>
      <div id="s-ovl" class="scene clip" data-track-kind="graphics" data-composition-id="ovl" data-composition-src="compositions/ovl.html" data-start="0" data-duration="{VID}" data-track-index="1" data-width="1080" data-height="1920" style="z-index:2"></div>
      <div id="s-end" class="scene clip" data-track-kind="graphics" data-composition-id="endcard" data-composition-src="compositions/endcard.html" data-start="{END_AT}" data-duration="{END_DUR}" data-track-index="2" data-width="1080" data-height="1920" style="z-index:5"></div>
      <div id="fade"></div>
      <audio id="voice" class="clip" src="assets/voice.wav" data-start="0" data-duration="{VID}" data-track-index="3" data-volume="1" data-fade-out="0.4"></audio>
      <audio id="music" class="clip" src="assets/music.wav" data-start="0" data-duration="{TOTAL}" data-track-index="4" data-volume="0.09" data-fade-out="2"></audio>
      <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.22"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{cut_js}
      tl.set({{}}, {{}}, {TOTAL});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
with open(os.path.join(P, "index.html"), "w") as f:
    f.write(index)
print("written", ",".join(str(t) for t in TICKS))
