"""Chemistry-12 edit: a periodic-table tile (element 12 = Mg, 24.305) that flips into the subject tile, an instrument-style
printout of the book's details typed line by line, and an office card over the closing street shot (9:16)."""
import sys, os

P = sys.argv[1]
OUT = os.path.join(P, "compositions")
os.makedirs(OUT, exist_ok=True)

VID = 29.7
FLIP = 9.6
LINES = [("بابەت", "کیمیا · <span class='lat'>CHEMISTRY</span>"), ("پۆل", "<span class='lat'>12</span>"),
         ("زنجیرە", "<span class='lat'>MASTER'S DEGREE</span>"), ("دەزگا", "<span class='lat'>MASTERLY</span>")]
LT0, LDT = 11.4, 1.3
TICKS = [1.0, 1.7, 4.8, 10.4] + [round(LT0 + i * LDT, 2) for i in range(len(LINES))] + [25.4]

HEX = '<svg class="hex" viewBox="0 0 120 120"><path d="M60 8 L105 34 L105 86 L60 112 L15 86 L15 34 Z"/><path class="in" d="M60 22 L93 41 M93 79 L60 98 M27 79 L27 41"/></svg>'
rows = "\n".join(f'        <div class="ln" id="l{i}"><span class="k">{k}</span><span class="dots"></span><span class="v">{v}</span></div>' for i, (k, v) in enumerate(LINES))
js = [f"""
// element tile: Mg facts first
tl.fromTo($('#tile'), {{ opacity: 0, scale: 0.6, rotation: -8 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.6, ease: 'back.out(2)' }}, 1.0);
tl.fromTo($('#cap1'), {{ opacity: 0, x: 30 }}, {{ opacity: 1, x: 0, duration: 0.5, ease: 'power3.out' }}, 1.7);
tl.fromTo($('#cap2'), {{ opacity: 0, x: 30 }}, {{ opacity: 1, x: 0, duration: 0.5, ease: 'power3.out' }}, 4.8);
tl.to($('#caps'), {{ opacity: 0, duration: 0.35 }}, {FLIP - 0.4});
// flip: front squeezes, back opens
tl.to($('#front'), {{ scaleX: 0, duration: 0.22, ease: 'power2.in' }}, {FLIP});
tl.fromTo($('#back'), {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.3, ease: 'back.out(2)' }}, {FLIP + 0.22});
tl.fromTo($('#tile'), {{ boxShadow: '0 0 0px rgba(53,224,240,0)' }}, {{ boxShadow: '0 0 60px rgba(53,224,240,0.9)', duration: 0.25, yoyo: true, repeat: 1 }}, {FLIP + 0.2});
// printout
tl.fromTo($('#print'), {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.5, ease: 'power3.out' }}, {LT0 - 0.6});
tl.fromTo($('#print .hex path'), {{ strokeDashoffset: 400 }}, {{ strokeDashoffset: 0, duration: 1.2, ease: 'power2.inOut' }}, {LT0 - 0.4});
tl.fromTo($('#print .hex'), {{ rotation: 0 }}, {{ rotation: 60, duration: {25.0 - LT0}, ease: 'none' }}, {LT0 - 0.4});"""]
for i in range(len(LINES)):
    t = LT0 + i * LDT
    js.append(f"tl.fromTo($('#l{i}'), {{ clipPath: 'inset(0 0 0 100%)' }}, {{ clipPath: 'inset(0 0 0 0%)', duration: 0.7, ease: 'steps(14)' }}, {t});")
    js.append(f"tl.fromTo($('#l{i} .v'), {{ color: '#35e0f0' }}, {{ color: '#ffffff', duration: 0.8 }}, {t + 0.7});")
js.append(f"""tl.to($('#tile'), {{ opacity: 0, scale: 0.8, duration: 0.4, ease: 'power2.in' }}, 24.9);
tl.to($('#print'), {{ opacity: 0, y: 30, duration: 0.4, ease: 'power2.in' }}, 24.9);
tl.fromTo($('#off'), {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.55, ease: 'back.out(2)' }}, 25.4);
tl.fromTo($('#off .on'), {{ clipPath: 'inset(0 0 0 100%)' }}, {{ clipPath: 'inset(0 0 0 0%)', duration: 0.8, ease: 'power2.out' }}, 25.7);
tl.fromTo($('#fade'), {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5, ease: 'power1.in' }}, {VID - 0.5});""")

body = f"""
    <div id="tile">
      <div id="front" class="face">
        <div class="an lat">12</div><div class="sym lat">Mg</div><div class="nm lat">Magnesium</div><div class="am lat">24.305</div>
      </div>
      <div id="back" class="face">
        <div class="an lat">12</div><div class="sym ku">کیمیا</div><div class="nm lat">CHEMISTRY</div><div class="am">پۆلی <span class="lat">12</span></div>
      </div>
    </div>
    <div id="caps">
      <div class="cap" id="cap1">ژمارەی ئەتۆمی <span class="lat">12</span> ← مەگنیسیۆم</div>
      <div class="cap" id="cap2">و پۆلی <span class="lat">12</span> ← ...</div>
    </div>
    <div id="print">
      <div class="ph">{HEX}<span class="pt">زانیاری کتێب</span><span class="pid lat">REF-CHEM-12</span></div>
{rows}
    </div>
    <div id="off"><span class="ol">بەردەستە لە</span><span class="on">مەکتەبی ئەلقیسارە</span></div>
    <div id="fade"></div>
"""
css = """
$R .lat { font-family:"JB", monospace; direction:ltr; unicode-bidi:isolate; display:inline-block; }
$R #tile { position:absolute; right:200px; top:300px; width:250px; height:268px; border-radius:10px; background:rgba(14,10,40,0.82);
  border:4px solid #35e0f0; }
$R .face { position:absolute; inset:0; padding:14px 18px; transform-origin:50% 50%; color:#fff; }
$R #back { transform:scaleX(0); }
$R .an { position:absolute; left:18px; top:12px; font-size:34px; color:#35e0f0; }
$R .sym { position:absolute; left:0; right:0; top:58px; text-align:center; font-size:92px; line-height:1; font-weight:900; }
$R .sym.ku { font-family:"NS", sans-serif; font-size:62px; top:52px; }
$R #back .nm { top:160px; }
$R #back .am { top:196px; font-family:"NS", sans-serif; }
$R .nm { position:absolute; left:0; right:0; top:168px; text-align:center; font-size:28px; }
$R .am { position:absolute; left:0; right:0; top:204px; text-align:center; font-size:28px; color:#cbd2ff; font-weight:700; }
$R #caps { position:absolute; right:200px; top:580px; width:700px; text-align:right; }
$R .cap { display:block; width:max-content; margin:0 0 12px auto; font-weight:900; font-size:40px; color:#fff; background:rgba(14,10,40,0.78);
  padding:8px 22px 14px; border-radius:8px; border-right:6px solid #35e0f0; white-space:nowrap; }
$R #print { position:absolute; left:120px; top:845px; width:540px; padding:20px 26px 22px; border-radius:10px; background:rgba(10,8,28,0.86);
  border:2px solid rgba(53,224,240,0.7); }
$R .ph { display:flex; align-items:center; gap:14px; padding-bottom:12px; margin-bottom:8px; border-bottom:2px dashed rgba(53,224,240,0.5); }
$R .hex { width:46px; height:46px; flex:none; }
$R .hex path { fill:none; stroke:#35e0f0; stroke-width:6; stroke-dasharray:400; stroke-linejoin:round; }
$R .pt { font-weight:900; font-size:34px; color:#fff; }
$R .pid { margin-inline-start:auto; font-size:28px; color:#35e0f0; }
$R .ln { display:flex; align-items:baseline; gap:10px; padding:0; white-space:nowrap; }
$R .k { font-weight:700; font-size:30px; color:#9aa3d6; }
$R .dots { flex:1; border-bottom:3px dotted rgba(154,163,214,0.5); transform:translateY(-8px); }
$R .v { font-weight:900; font-size:32px; color:#fff; }
$R .v .lat { font-size:28px; }
$R #off { position:absolute; left:120px; top:960px; display:flex; flex-direction:column; padding:12px 30px 18px; border-radius:10px;
  background:rgba(10,8,28,0.86); border:2px solid #35e0f0; }
$R .ol { font-weight:700; font-size:30px; color:#35e0f0; }
$R .on { font-weight:900; font-size:60px; line-height:1.3; color:#fff; white-space:nowrap; }
$R #fade { position:absolute; inset:0; background:#000; opacity:0; }
"""
html = f"""<template id="ovl-template">
  <div data-composition-id="ovl" data-width="1080" data-height="1920" data-duration="{VID}">
{body}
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

AR = "U+0600-06FF, U+0750-077F, U+FB50-FDFF, U+FE70-FEFF, U+200C-200E, U+2190-2194"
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
      tl.set({{}}, {{}}, {VID});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(os.path.join(P, "index.html"), "w").write(index)
print("written", ",".join(str(t) for t in TICKS), str(FLIP), VID)
