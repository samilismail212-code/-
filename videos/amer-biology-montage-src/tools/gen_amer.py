"""Montage for the Amer Biology grade-12 notes phone video: graded footage + titles + end card (9:16)."""
import sys, os

P = sys.argv[1]
OUT = os.path.join(P, "compositions")
os.makedirs(OUT, exist_ok=True)

VID = 41.2
TOTAL = 45.5
END_AT = 41.0

TITLE_KU = "زیندەوەرزانی 12"
NAME_KU = "مامۆستا عامر بایۆلۆجی"

CHIPS = [  # id, in, out, main, sub
    ("c1", 6.2, 11.3, "وەرزی دووەم", "ئێستا بەردەستە"),
    ("c2", 11.8, 18.6, "وەرزی یەکەم", "ئێستا بەردەستە"),
    ("c3", 21.5, 29.6, "فلاش کارت", "بۆ پۆلی 12"),
    ("c4", 30.0, 36.4, "ڕەسمە وەزارییەکان", "بە ڕەنگاوڕەنگ"),
    ("c5", 37.0, 40.9, "ئێستا بەردەستە", "لە مەکتەب"),
]

CHECK = ('<svg viewBox="0 0 100 100"><path d="M24 52 L43 70 L78 32" fill="none" stroke="#120c02" stroke-width="12" '
         'stroke-linecap="round" stroke-linejoin="round"/></svg>')


def words(text, inner=""):
    return " ".join(f'<span class="w"><span class="{inner}">{w}</span></span>' for w in text.split(" "))


BASE_CSS = """
$R .w { display:inline-block; overflow:hidden; vertical-align:top; padding:0.12em 0.08em 0.34em; margin:-0.12em -0.08em -0.34em; }
$R .w > span { display:inline-block; }
$R .gold { background:linear-gradient(100deg,#b8741c 0%,#ffd77a 22%,#fff3cf 30%,#f2a93b 44%,#a8621a 62%,#ffcf6a 82%,#b8741c 100%);
  background-size:260% 100%; background-position:100% 0; -webkit-background-clip:text; background-clip:text; color:transparent; }
$R .stage { position:absolute; left:110px; right:290px; text-align:center; }
$R .ltr { direction:ltr; unicode-bidi:isolate; display:inline-block; }
"""


def comp(id_, dur, body, css, js, bg=False):
    html = f"""<template id="{id_}-template">
  <div data-composition-id="{id_}" data-width="1080" data-height="1920" data-duration="{dur}">
{body}
    <style>
$R {{ position:absolute; inset:0; overflow:hidden; direction:rtl; {'background:#07070a;' if bg else ''} }}
{BASE_CSS}
{css}
    </style>
    <script>
      (function () {{
        const R = '[data-composition-id="{id_}"]';
        const $ = s => R + ' ' + s;
        const tl = gsap.timeline({{ paused: true }});
        function rise(sel, t, st) {{ tl.fromTo($(sel + ' > span'), {{ yPercent: 120 }}, {{ yPercent: 0, duration: 0.5, ease: 'expo.out', stagger: st || 0.08 }}, t); }}
        function shine(sel, t, d) {{ tl.fromTo($(sel), {{ backgroundPosition: '100% 0' }}, {{ backgroundPosition: '0% 0', duration: d || 1.8, ease: 'power2.inOut' }}, t); }}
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


# OVERLAY over the footage --------------------------------------------------
chips = "\n".join(f"""    <div class="chip" id="{c}">
      <div class="ck">{CHECK}</div>
      <div class="tx"><div class="m">{m}</div><div class="s">{s}</div></div>
    </div>""" for c, _a, _b, m, s in CHIPS)
chip_js = "\n".join(f"""tl.fromTo($('#{c}'), {{ opacity: 0, x: 160, scale: 0.9 }}, {{ opacity: 1, x: 0, scale: 1, duration: 0.55, ease: 'expo.out' }}, {a});
tl.fromTo($('#{c} .ck'), {{ scale: 0, rotation: -90 }}, {{ scale: 1, rotation: 0, duration: 0.5, ease: 'back.out(2.4)' }}, {a + 0.15});
tl.to($('#{c}'), {{ opacity: 0, x: -120, duration: 0.3, ease: 'power3.in' }}, {b - 0.3});""" for c, a, b, _m, _s in CHIPS)
comp("ovl", VID, f"""
    <div id="ov-shade"></div>
    <div class="stage" id="ov-title" style="top:330px">
      <div class="kick">پۆلی <span class="ltr">12</span> · <span class="ltr">2027</span></div>
      <div class="ttl gold" id="ov-t">{TITLE_KU}</div>
      <div class="who">{words(NAME_KU)}</div>
    </div>
    <div id="ov-chips">
{chips}
    </div>
""", """
$R #ov-shade { position:absolute; left:0; right:0; top:0; height:900px; background:linear-gradient(180deg, rgba(0,0,0,0.78) 0%, rgba(0,0,0,0.45) 45%, rgba(0,0,0,0) 100%); }
$R .kick { font-weight:700; font-size:36px; color:#ffd27a; }
$R .ttl { font-weight:900; font-size:96px; line-height:1.35; white-space:nowrap; filter:drop-shadow(0 6px 24px rgba(0,0,0,0.6)); }
$R .who { font-weight:900; font-size:52px; color:#fff; line-height:1.3; text-shadow:0 4px 18px rgba(0,0,0,0.7); white-space:nowrap; }
$R #ov-chips { position:absolute; inset:0; }
$R .chip { position:absolute; right:300px; top:330px; display:flex; align-items:center; gap:24px; padding:20px 30px 20px 40px; border-radius:28px;
  background:rgba(10,8,4,0.72); border:2px solid rgba(255,200,100,0.75); box-shadow:0 18px 50px rgba(0,0,0,0.55); opacity:0; }
$R .ck { flex:none; width:96px; height:96px; border-radius:50%; background:radial-gradient(circle at 35% 30%, #ffe19a, #e59a2c); box-shadow:0 0 30px rgba(255,180,70,0.6); }
$R .ck svg { width:100%; height:100%; }
$R .m { font-weight:900; font-size:58px; line-height:1.25; color:#fff; white-space:nowrap; }
$R .s { font-weight:700; font-size:32px; line-height:1.3; color:#ffd27a; white-space:nowrap; }
""", f"""
tl.fromTo($('#ov-shade'), {{ opacity: 0.9 }}, {{ opacity: 0.55, duration: 6, ease: 'none' }}, 0);
tl.fromTo($('#ov-title .kick'), {{ opacity: 0, y: 16 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: 'power3.out' }}, 0.2);
tl.fromTo($('#ov-t'), {{ opacity: 0, scale: 1.25 }}, {{ opacity: 1, scale: 1, duration: 0.7, ease: 'expo.out' }}, 0.3);
shine('#ov-t', 0.6, 2.2);
rise('#ov-title .w', 0.9, 0.1);
tl.to($('#ov-title'), {{ opacity: 0, y: -50, duration: 0.35, ease: 'power3.in' }}, 5.6);
{chip_js}
""")

# END CARD ------------------------------------------------------------------
END_DUR = round(TOTAL - END_AT, 2)
cards = "\n".join(f'    <div class="fc" id="en-f{i}"><img src="assets/still_{t}.jpg" alt=""/></div>' for i, t in enumerate((14, 3, 37)))
comp("endcard", END_DUR, f"""
    <div id="en-glow" data-layout-allow-overflow></div>
    <div id="en-fan" data-layout-allow-overflow>
{cards}
    </div>
    <div class="stage" id="en-copy" style="top:720px">
      <div class="ttl gold" id="en-t">{TITLE_KU}</div>
      <div class="who" id="en-who">{NAME_KU}</div>
      <div class="pill" id="en-pill">ئێستا بەردەستە</div>
      <div class="office" id="en-office"><span class="ol">بەردەستە لە</span><span class="on">مەکتەبی ئەلقیسارە</span></div>
    </div>
    <div id="en-flash"></div>
""", """
$R #en-glow { position:absolute; left:-60px; top:120px; width:1000px; height:900px; background:radial-gradient(closest-side, rgba(255,160,50,0.45), rgba(255,160,50,0)); }
$R #en-fan { position:absolute; inset:0; }
$R .fc { position:absolute; left:340px; top:280px; width:220px; height:391px; border-radius:16px; overflow:hidden;
  box-shadow:0 30px 70px rgba(0,0,0,0.75), 0 0 0 3px rgba(255,200,100,0.9); transform-origin:50% 120%; }
$R .fc img { width:100%; height:100%; object-fit:cover; display:block; }
$R #en-f1 { z-index:2; }
$R .ttl { font-weight:900; font-size:82px; line-height:1.35; white-space:nowrap; }
$R .who { font-weight:900; font-size:42px; color:#fff; white-space:nowrap; }
$R .pill { display:inline-block; margin-top:20px; padding:16px 54px; border-radius:90px; font-weight:900; font-size:48px; color:#1a1004;
  background:linear-gradient(180deg,#ffe19a,#e59a2c); box-shadow:0 18px 60px rgba(240,160,60,0.5); }
$R .office { display:flex; flex-direction:column; align-items:center; width:max-content; margin:18px auto 0; padding:8px 44px 12px; border-radius:26px; background:rgba(255,200,100,0.1); border:2px solid rgba(255,200,100,0.6); }
$R .ol { font-weight:700; font-size:28px; color:#fff; }
$R .on { font-weight:900; font-size:56px; line-height:1.25; color:#ffd27a; }
$R #en-flash { position:absolute; inset:0; background:#fff3dc; }
""", """
tl.fromTo($('#en-flash'), { opacity: 0.9 }, { opacity: 0, duration: 0.5, ease: 'power2.out' }, 0);
tl.fromTo($('#en-glow'), { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.8, ease: 'power2.out' }, 0);
[[0, -150, -11], [1, 0, 0], [2, 150, 11]].forEach(([i, x, r]) => {
  tl.fromTo($('#en-f' + i), { y: 900, x: 0, rotation: 0, opacity: 0 }, { y: (i === 1 ? -20 : 20), x: x, rotation: r, opacity: 1, duration: 0.7, ease: 'power4.out' }, 0.05 + [0.1, 0, 0.2][i]);
});
tl.to($('#en-fan'), { y: -12, duration: 3.6, ease: 'sine.inOut' }, 0.8);
tl.fromTo($('#en-t'), { opacity: 0, scale: 1.3 }, { opacity: 1, scale: 1, duration: 0.6, ease: 'expo.out' }, 0.4);
shine('#en-t', 0.6, 2.0);
tl.fromTo($('#en-who'), { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: 0.4, ease: 'power3.out' }, 0.7);
tl.fromTo($('#en-pill'), { opacity: 0, y: 40, scale: 0.85 }, { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: 'back.out(2)' }, 1.0);
tl.fromTo($('#en-office'), { opacity: 0, y: 40, scale: 0.85 }, { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: 'back.out(2.2)' }, 1.5);
tl.to($('#en-pill'), { scale: 1.05, duration: 0.3, ease: 'sine.inOut', yoyo: true, repeat: 3 }, 2.2);
""", bg=True)

# ROOT ----------------------------------------------------------------------
PUNCH = [(0.0, 1.12, 1.0, 1.2), (6.15, 1.0, 1.05, 0.35), (11.75, 1.05, 1.0, 0.2), (11.95, 1.0, 1.04, 4.0),
         (21.4, 1.04, 1.09, 0.35), (29.9, 1.09, 1.02, 0.4), (36.9, 1.02, 1.08, 0.35)]
punch_js = "\n".join((f"tl.fromTo('#footage', {{ scale: {a} }}, {{ scale: {b}, duration: {d}, ease: 'expo.out' }}, {t});" if i == 0 else
                      f"tl.to('#footage', {{ scale: {b}, duration: {d}, ease: '{'expo.out' if d < 1 else 'power2.out'}' }}, {t});")
                     for i, (t, a, b, d) in enumerate(PUNCH))
AR = "U+0600-06FF, U+0750-077F, U+FB50-FDFF, U+FE70-FEFF, U+200C-200E"
index = f"""<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "NS"; src: url("assets/fonts/noto-sans-arabic-arabic-900-normal.woff2"); font-weight: 900 800; unicode-range: {AR}; }}
      @font-face {{ font-family: "NS"; src: url("assets/fonts/noto-sans-arabic-arabic-700-normal.woff2"); font-weight: 500 700; unicode-range: {AR}; }}
      @font-face {{ font-family: "NS"; src: url("assets/fonts/cairo-latin-900-normal.woff2"); font-weight: 900 800; unicode-range: U+0000-00FF, U+2010-2027; }}
      @font-face {{ font-family: "NS"; src: url("assets/fonts/cairo-latin-700-normal.woff2"); font-weight: 500 700; unicode-range: U+0000-00FF, U+2010-2027; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ width: 1080px; height: 1920px; position: relative; font-family: "NS", sans-serif; color: #fff; direction: rtl; overflow: hidden; }}
      #footage {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; transform-origin: 50% 48%; }}
      .scene {{ position: absolute; inset: 0; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
      <video id="footage" class="clip" src="assets/footage.mp4" muted playsinline data-start="0" data-duration="{VID}" data-track-index="0"></video>
      <div id="s-ovl" class="scene clip" data-track-kind="graphics" data-composition-id="ovl" data-composition-src="compositions/ovl.html" data-start="0" data-duration="{VID}" data-track-index="1" data-width="1080" data-height="1920" style="z-index:2"></div>
      <div id="s-end" class="scene clip" data-track-kind="graphics" data-composition-id="endcard" data-composition-src="compositions/endcard.html" data-start="{END_AT}" data-duration="{END_DUR}" data-track-index="2" data-width="1080" data-height="1920" style="z-index:3"></div>

      <audio id="voice" class="clip" src="assets/voice.wav" data-start="0" data-duration="{VID}" data-track-index="3" data-volume="1"></audio>
      <audio id="music" class="clip" src="assets/music.wav" data-start="0" data-duration="{TOTAL}" data-track-index="4" data-volume="0.14" data-fade-out="1.2"></audio>
      <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.35"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{punch_js}
      tl.set({{}}, {{}}, {TOTAL});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
with open(os.path.join(P, "index.html"), "w") as f:
    f.write(index)
print("written")
