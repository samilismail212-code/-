"""Writes index.html + compositions/*.html for the English for Iraq (Sajjad Al-Obaidi) notes promo (9:16)."""
import sys, os, random

P = sys.argv[1]
OUT = os.path.join(P, "compositions")
os.makedirs(OUT, exist_ok=True)

TOTAL = 27.0
SCENES = [("hook", 0.0, 2.5), ("reveal", 2.5, 3.9), ("books", 6.4, 11.6), ("feats", 18.0, 1.7), ("endcard", 19.7, 7.3)]


def words(text, cls="w", inner=""):
    return " ".join(f'<span class="{cls}"><span class="{inner}">{w}</span></span>' for w in text.split(" "))


def sparks(seed, n=26):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x, y = rnd.uniform(60, 1020), rnd.uniform(140, 1780)
        w = rnd.choice([3, 4, 5])
        o = rnd.uniform(0.15, 0.5)
        out.append(f'<i class="mote" style="left:{x:.0f}px;top:{y:.0f}px;width:{w}px;height:{w}px;opacity:{o:.2f}"></i>')
    return '<div class="dust">' + "".join(out) + '</div>'


COMMON_CSS = """
[data-composition-id="{id}"] {{ position:absolute; inset:0; overflow:hidden; background:var(--ground); direction:rtl; }}
[data-composition-id="{id}"] .bg {{ position:absolute; inset:-8%;
  background:
    radial-gradient(55% 36% at 45% 40%, rgba(70,110,230,0.28), rgba(70,110,230,0) 70%),
    radial-gradient(70% 40% at 80% 100%, rgba(230,57,70,0.22), rgba(230,57,70,0) 70%); }}
[data-composition-id="{id}"] .ruled {{ position:absolute; inset:-80px 0; background:repeating-linear-gradient(180deg, rgba(150,180,255,0.07) 0 2px, transparent 2px 64px); }}
[data-composition-id="{id}"] .margin {{ position:absolute; top:0; bottom:0; left:96px; width:3px; background:rgba(230,57,70,0.35); }}
[data-composition-id="{id}"] .vig {{ position:absolute; inset:0; background:radial-gradient(75% 60% at 45% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.6) 100%); }}
[data-composition-id="{id}"] .dust {{ position:absolute; inset:0; }}
[data-composition-id="{id}"] .mote {{ position:absolute; border-radius:50%; background:#cfe0ff; box-shadow:0 0 10px 2px rgba(140,170,255,0.5); }}
[data-composition-id="{id}"] .w {{ display:inline-block; overflow:hidden; vertical-align:top; padding:0.10em 0.08em 0.30em; margin:-0.10em -0.08em -0.30em; }}
[data-composition-id="{id}"] .w > span {{ display:inline-block; }}
[data-composition-id="{id}"] .kicker {{ font-weight:700; font-size:38px; color:var(--red2); }}
[data-composition-id="{id}"] .head {{ font-weight:900; font-size:92px; line-height:1.2; }}
[data-composition-id="{id}"] .red {{ color:var(--red2); }}
[data-composition-id="{id}"] .en {{ font-family:var(--font-en); direction:ltr; unicode-bidi:isolate; letter-spacing:0.01em; }}
[data-composition-id="{id}"] .stage {{ position:absolute; left:110px; right:290px; text-align:center; }}
[data-composition-id="{id}"] .ltr {{ direction:ltr; unicode-bidi:isolate; display:inline-block; }}
"""

COMMON_JS = """
const R = '[data-composition-id="{id}"]';
const $ = s => R + ' ' + s;
const $$ = s => document.querySelectorAll($(s));
const tl = gsap.timeline({{ paused: true }});
function rise(sel, t, stagger, dur) {{
  tl.fromTo($(sel + ' > span'), {{ yPercent: 120 }}, {{ yPercent: 0, duration: dur || 0.45, ease: 'expo.out', stagger: stagger || 0.07 }}, t);
}}
tl.fromTo($('.bg'), {{ scale: 1.06 }}, {{ scale: 1, duration: {dur}, ease: 'none' }}, 0);
tl.fromTo($('.ruled'), {{ y: 0 }}, {{ y: -64, duration: {dur}, ease: 'none' }}, 0);
$$('.mote').forEach((m, i) => {{
  const k = ((i * 37) % 11) / 11;
  tl.fromTo(m, {{ y: 0 }}, {{ y: -(50 + 120 * k), duration: {dur}, ease: 'none' }}, 0);
}});
"""


def scene(id_, dur, body, css, js, seed=1):
    html = f"""<template id="{id_}-template">
  <div data-composition-id="{id_}" data-width="1080" data-height="1920" data-duration="{dur}">
    <div class="bg"></div>
    <div class="ruled"></div>
    <div class="margin"></div>
    {sparks(seed)}
    <div class="vig"></div>
{body}
    <style>
{COMMON_CSS.format(id=id_)}
{css.replace('$R', f'[data-composition-id="{id_}"]')}
    </style>
    <script>
      (function () {{
{COMMON_JS.format(id=id_, dur=dur)}
{js}
        tl.set({{}}, {{}}, {dur});
        window.__timelines = window.__timelines || {{}};
        window.__timelines["{id_}"] = tl;
      }})();
    </script>
  </div>
</template>
"""
    with open(os.path.join(OUT, f"{id_}.html"), "w") as f:
        f.write(html)


# 1. HOOK 0-3.2: score counter 0 -> 100 ------------------------------------
scene("hook", 2.5, f"""
    <div class="stage" id="hk-k" style="top:330px"><div class="kicker">السادس الإعدادي · <span class="ltr">2027</span></div></div>
    <div class="stage" id="hk-num" style="top:395px"><span class="en score" id="hk-n">0</span><span class="en of">/100</span></div>
    <div class="stage" style="top:850px"><div id="hk-line"></div></div>
    <div class="stage" id="hk-q" style="top:895px">
      <div class="head">{words("تريد الـ100")}</div>
      <div class="head red">{words("بالإنكليزي؟")}</div>
    </div>
    <div id="hk-flash"></div>
""", """
$R #hk-num { display:flex; justify-content:center; align-items:baseline; gap:8px; direction:ltr; }
$R .score { font-size:350px; line-height:1.1; color:var(--ink); font-variant-numeric:tabular-nums; text-shadow:0 0 60px rgba(120,150,255,0.35); }
$R .of { font-size:90px; color:var(--dim); }
$R #hk-line { height:12px; width:100%; border-radius:6px; background:var(--red); transform-origin:left center; box-shadow:0 0 30px rgba(230,57,70,0.6); }
$R #hk-flash { position:absolute; inset:0; background:#fff; opacity:0; }
""", """
tl.fromTo($('#hk-k'), { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.35, ease: 'power3.out' }, 0.0);
tl.fromTo($('#hk-num'), { opacity: 0, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.4, ease: 'expo.out' }, 0.0);
const n = { v: 0 };
tl.to(n, { v: 100, duration: 0.9, ease: 'power2.in', onUpdate: () => {
  document.querySelector($('#hk-n')).textContent = Math.round(n.v);
} }, 0.1);
tl.fromTo($('#hk-n'), { color: '#f4f1ea' }, { color: '#ff4d5a', duration: 0.05 }, 1.0);
tl.fromTo($('#hk-num'), { scale: 1.12 }, { scale: 1, duration: 0.45, ease: 'expo.out' }, 1.0);
tl.fromTo($('#hk-line'), { scaleX: 0 }, { scaleX: 1, duration: 0.5, ease: 'expo.out' }, 1.0);
rise('#hk-q .w', 1.2, 0.09);
tl.to([$('#hk-k'), $('#hk-num'), $('#hk-line'), $('#hk-q')], { y: -60, opacity: 0, duration: 0.28, ease: 'power3.in', stagger: 0.03 }, 2.15);
tl.fromTo($('#hk-flash'), { opacity: 0 }, { opacity: 0.85, duration: 0.12, ease: 'power2.in' }, 2.38);
""", seed=1)

# 2. REVEAL 3.2-7.0: ENGLISH letters slam ------------------------------------
letters = "".join(f'<span class="L" id="rv-L{i}">{c}</span>' for i, c in enumerate("ENGLISH"))
scene("reveal", 3.9, f"""
    <div id="rv-band"></div>
    <div class="stage en" id="rv-eng" style="top:430px">{letters}</div>
    <div class="stage" id="rv-for" style="top:700px"><span class="en forb" id="rv-fb">FOR IRAQ</span></div>
    <div class="stage" id="rv-by" style="top:900px">
      <div class="pre">مع</div>
      <div class="who">{words("الأستاذ سجاد العبيدي")}</div>
    </div>
    <div id="rv-flash"></div>
""", """
$R #rv-eng { display:flex; justify-content:center; font-size:205px; line-height:1; color:var(--ink); text-shadow:0 14px 40px rgba(0,0,0,0.5); }
$R .L { display:inline-block; }
$R #rv-band { position:absolute; left:-100px; right:-100px; top:690px; height:170px; background:var(--red); transform-origin:right center; }
$R .forb { display:inline-block; font-size:120px; line-height:1.2; color:#fff; letter-spacing:0.06em; }
$R .pre { font-weight:700; font-size:38px; color:var(--dim); }
$R .who { font-weight:900; font-size:56px; line-height:1.3; white-space:nowrap; }
$R #rv-flash { position:absolute; inset:0; background:#fff; }
""", """
tl.fromTo($('#rv-flash'), { opacity: 0.85 }, { opacity: 0, duration: 0.4, ease: 'power2.out' }, 0);
for (let i = 0; i < 7; i++) {
  tl.fromTo($('#rv-L' + i), { y: -260, opacity: 0, rotation: (i % 2 ? 12 : -12) }, { y: 0, opacity: 1, rotation: 0, duration: 0.42, ease: 'power4.out' }, 0.05 + i * 0.07);
}
tl.fromTo($('#rv-eng'), { scale: 1.06 }, { scale: 1, duration: 2.9, ease: 'power1.out' }, 0.5);
tl.fromTo($('#rv-band'), { scaleX: 0, rotation: -4 }, { scaleX: 1, rotation: -4, duration: 0.45, ease: 'expo.out' }, 0.6);
tl.fromTo($('#rv-fb'), { opacity: 0, scaleX: 1.6 }, { opacity: 1, scaleX: 1, duration: 0.6, ease: 'expo.out' }, 0.75);
tl.fromTo($('#rv-by .pre'), { opacity: 0 }, { opacity: 1, duration: 0.3 }, 1.5);
rise('#rv-by .w', 1.65, 0.09);
tl.to([$('#rv-eng'), $('#rv-band'), $('#rv-for'), $('#rv-by')], { x: -120, opacity: 0, duration: 0.28, ease: 'power3.in', stagger: 0.03 }, 3.6);
""", seed=2)

# 3. BOOKS 7.0-15.0 ----------------------------------------------------------
BOOKS = [
    ("cover1.jpg", "PART 1", "بدايتك الصح", "أول أربع وحدات + الأدب"),
    ("cover2.jpg", "PART 2", "الأدب والاختبارات", "مع الاختبارات الوزارية"),
    ("cover3.jpg", "TEST", "اختبر نفسك", "قبل نصف السنة"),
]
cards = "\n".join(f"""      <div class="card" id="bk-c{i}"><img src="assets/{src}" alt=""/><div class="sheen" id="bk-s{i}"></div></div>"""
                  for i, (src, *_r) in enumerate(BOOKS))
bignums = "\n".join(f'      <div class="bn en" id="bk-n{i}" data-layout-allow-overflow data-layout-allow-occlusion>0{i + 1}</div>' for i in range(3))
labels = "\n".join(f"""      <div class="lab" id="bk-l{i}">
        <div class="lk"><span class="en tag">{k}</span></div>
        <div class="lt">{words(t)}</div>
        <div class="ls">{s}</div>
      </div>""" for i, (_src, k, t, s) in enumerate(BOOKS))
scene("books", 11.6, f"""
{bignums}
    <div id="bk-persp">
{cards}
    </div>
    <div class="stage" id="bk-labs" style="top:985px">
{labels}
    </div>
    <div id="bk-dots"><i id="bk-d0"></i><i id="bk-d1"></i><i id="bk-d2"></i></div>
""", """
$R .bn { position:absolute; left:110px; right:290px; top:170px; text-align:center; font-size:640px; line-height:1; color:transparent; -webkit-text-stroke:3px rgba(160,185,255,0.16); opacity:0; }
$R #bk-persp { position:absolute; inset:0; perspective:1800px; }
$R .card { position:absolute; left:220px; top:270px; width:460px; height:650px; border-radius:12px; overflow:hidden; opacity:0;
  box-shadow:0 50px 110px rgba(0,0,0,0.75), 0 0 0 3px rgba(255,255,255,0.85), 18px 18px 0 0 var(--red); }
$R .card img { width:100%; height:100%; object-fit:cover; display:block; }
$R .sheen { position:absolute; top:-20%; left:-60%; width:40%; height:140%; background:linear-gradient(100deg, rgba(255,255,255,0), rgba(255,255,255,0.45), rgba(255,255,255,0)); transform:rotate(12deg); }
$R #bk-labs { height:220px; }
$R .lab { position:absolute; inset:0; opacity:0; }
$R .tag { display:inline-block; padding:4px 20px 2px; background:var(--red); color:#fff; font-size:40px; line-height:1.2; border-radius:6px; }
$R .lt { font-weight:900; font-size:70px; line-height:1.35; white-space:nowrap; margin-top:6px; }
$R .ls { font-weight:700; font-size:32px; color:var(--dim); }
$R #bk-dots { position:absolute; left:110px; right:290px; top:1226px; display:flex; justify-content:center; gap:16px; }
$R #bk-dots i { display:block; width:14px; height:14px; border-radius:7px; background:rgba(255,255,255,0.25); }
""", """
const T = [0.1, 4.88, 8.5];
T.forEach((t, i) => {
  const c = '#bk-c' + i, l = '#bk-l' + i, n = '#bk-n' + i;
  tl.fromTo($(c), { opacity: 0, x: 700, rotation: 9, scale: 0.9 }, { opacity: 1, x: 0, rotation: 0, scale: 1, duration: 0.7, ease: 'expo.out' }, t);
  tl.to($(c), { rotation: -1.5, y: -12, duration: (i < 2 ? T[i + 1] - 0.45 - (t + 0.75) : 2.0), ease: 'sine.inOut' }, t + 0.75);
  tl.fromTo($(n), { opacity: 0, x: 200 }, { opacity: 1, x: 0, duration: 0.8, ease: 'expo.out' }, t + 0.05);
  tl.fromTo($('#bk-s' + i), { xPercent: 0 }, { xPercent: 450, duration: 0.8, ease: 'power2.inOut' }, t + 0.45);
  tl.fromTo($(l), { opacity: 0 }, { opacity: 1, duration: 0.01 }, t + 0.15);
  tl.fromTo($(l + ' .tag'), { scale: 0, rotation: -8 }, { scale: 1, rotation: 0, duration: 0.4, ease: 'back.out(2.5)' }, t + 0.2);
  rise(l + ' .w', t + 0.3, 0.08);
  tl.fromTo($(l + ' .ls'), { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.35, ease: 'power3.out' }, t + 0.5);
  tl.fromTo($('#bk-d' + i), { width: 14, backgroundColor: 'rgba(255,255,255,0.25)' }, { width: 46, backgroundColor: 'rgba(230,57,70,1)', duration: 0.4, ease: 'power3.out' }, t + 0.1);
  if (i < 2) {
    const o = T[i + 1];
    tl.to($(c), { x: -620, rotation: -9, opacity: 0, duration: 0.45, ease: 'power3.in' }, o - 0.4);
    tl.to($(n), { opacity: 0, x: -200, duration: 0.4, ease: 'power3.in' }, o - 0.4);
    tl.to($(l), { opacity: 0, y: -20, duration: 0.25, ease: 'power2.in' }, o - 0.3);
    tl.to($('#bk-d' + i), { width: 14, backgroundColor: 'rgba(255,255,255,0.25)', duration: 0.3 }, o);
  }
});
tl.to([$('#bk-c2'), $('#bk-n2'), $('#bk-l2'), $('#bk-dots')], { opacity: 0, y: -60, duration: 0.3, ease: 'power3.in' }, 11.25);
""", seed=3)

# 4. FEATURES 15.0-20.5: notebook checklist -----------------------------------
ITEMS = [("أول أربع وحدات + الأدب", "الجزء الأول · بدايتك الصح"),
         ("الأدب والاختبارات الوزارية", "الجزء الثاني"),
         ("اختبر نفسك قبل نصف السنة", "ملزمة اختبارات")]
rows = "\n".join(f"""      <div class="row" id="ft-r{i}">
        <div class="box"><svg viewBox="0 0 100 100"><path class="ck" d="M22 52 L42 72 L80 30" pathLength="1"/></svg></div>
        <div class="tx"><div class="m">{m}</div><div class="s">{s}</div></div>
      </div>""" for i, (m, s) in enumerate(ITEMS))
scene("feats", 1.7, f"""
    <div class="stage" id="ft-top" style="top:300px">
      <div class="kicker">كل اللي تحتاجه للسادس</div>
      <div class="head">{words("من البداية…")}</div>
      <div class="head red">{words("للامتحان.")}</div>
    </div>
    <div class="stage list" style="top:640px">
{rows}
    </div>
""", """
$R .list { display:flex; flex-direction:column; gap:22px; text-align:right; }
$R .row { display:flex; align-items:center; gap:24px; padding:22px 24px; border-radius:22px; height:166px;
  background:linear-gradient(200deg, rgba(120,150,255,0.14), rgba(255,255,255,0.03)); border:2px solid rgba(160,185,255,0.3); }
$R .box { flex:none; width:96px; height:96px; border-radius:20px; border:5px solid var(--red2); background:rgba(230,57,70,0.12); }
$R .box svg { width:100%; height:100%; }
$R .ck { fill:none; stroke:#fff; stroke-width:11; stroke-linecap:round; stroke-linejoin:round; stroke-dasharray:1 1; stroke-dashoffset:1; }
$R .m { font-weight:900; font-size:38px; line-height:1.3; white-space:nowrap; }
$R .s { font-weight:700; font-size:28px; line-height:1.4; color:var(--dim); }
""", """
tl.fromTo($('#ft-top .kicker'), { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.35, ease: 'power3.out' }, 0.05);
rise('#ft-top .w', 0.05, 0.08);
[0.2, 0.35, 0.5].forEach((t, i) => {
  const r = '#ft-r' + i;
  tl.fromTo($(r), { opacity: 0, x: 120 }, { opacity: 1, x: 0, duration: 0.5, ease: 'expo.out' }, t);
  tl.fromTo($(r + ' .box'), { scale: 0.4 }, { scale: 1, duration: 0.45, ease: 'back.out(2.5)' }, t + 0.05);
  tl.to($(r + ' .ck'), { strokeDashoffset: 0, duration: 0.3, ease: 'power2.out' }, t + 0.25);
  tl.to($(r + ' .box'), { backgroundColor: 'rgba(230,57,70,1)', duration: 0.15 }, t + 0.25);
  tl.fromTo($(r), { borderColor: 'rgba(255,255,255,0.9)' }, { borderColor: 'rgba(160,185,255,0.3)', duration: 0.6, ease: 'power2.out' }, t + 0.3);
});
tl.to([$('#ft-top'), $('.list')], { opacity: 0, y: -40, duration: 0.25, ease: 'power3.in', stagger: 0.05 }, 1.42);
""", seed=4)

# 5. END CARD 20.5-25 ----------------------------------------------------------
fan = "\n".join(f'      <div class="fc" id="en-f{i}"><img src="assets/cover{n}.jpg" alt=""/></div>' for i, n in enumerate((1, 2, 3)))
scene("endcard", 7.3, f"""
    <div id="en-glow" data-layout-allow-overflow></div>
    <div id="en-fan" data-layout-allow-overflow>
{fan}
    </div>
    <div class="stage" id="en-copy" style="top:705px">
      <div class="brand en" id="en-brand">ENGLISH <span class="redt">FOR IRAQ</span></div>
      <div class="big" id="en-h">متوفرة الآن</div>
      <div class="sub" id="en-sub">الأستاذ سجاد العبيدي · السادس الإعدادي <span class="ltr">2027</span></div>
      <div class="pill" id="en-pill">احجز نسختك الآن</div>
      <div class="office" id="en-office"><span class="ol">تجدها في</span><span class="on">مكتب القيثارة</span></div>
    </div>
    <div id="en-flash"></div>
""", """
$R #en-glow { position:absolute; left:-30px; top:100px; width:960px; height:800px; background:radial-gradient(closest-side, rgba(90,130,255,0.4), rgba(90,130,255,0)); }
$R #en-fan { position:absolute; inset:0; }
$R .fc { position:absolute; left:325px; top:265px; width:250px; height:352px; border-radius:10px; overflow:hidden;
  box-shadow:0 34px 80px rgba(0,0,0,0.7), 0 0 0 3px rgba(255,255,255,0.85); transform-origin:50% 120%; }
$R .fc img { width:100%; height:100%; object-fit:cover; display:block; }
$R #en-f1 { z-index:2; }
$R .brand { font-size:58px; line-height:1.1; color:var(--ink); letter-spacing:0.04em; }
$R .redt { color:var(--red2); }
$R .big { font-weight:900; font-size:96px; line-height:1.25; }
$R .sub { font-weight:700; font-size:30px; color:var(--ink); opacity:0.85; }
$R .pill { display:inline-block; margin-top:22px; padding:20px 54px; border-radius:90px; font-weight:900; font-size:48px; color:#fff;
  background:linear-gradient(180deg,#ff5a66,#d42a37); box-shadow:0 18px 60px rgba(230,57,70,0.5); }
$R .office { display:flex; flex-direction:column; align-items:center; width:max-content; margin:20px auto 0; padding:8px 44px 12px; border-radius:26px; background:rgba(255,255,255,0.06); border:2px solid rgba(255,255,255,0.45); }
$R .ol { font-weight:700; font-size:28px; color:var(--dim); }
$R .on { font-weight:900; font-size:56px; line-height:1.2; color:var(--ink); }
$R #en-flash { position:absolute; inset:0; background:#fff; }
""", """
tl.fromTo($('#en-flash'), { opacity: 0.85 }, { opacity: 0, duration: 0.45, ease: 'power2.out' }, 0);
tl.fromTo($('#en-glow'), { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.8, ease: 'power2.out' }, 0);
const fan = [[0, -150, -11], [1, 0, 0], [2, 150, 11]];
fan.forEach(([i, x, r]) => {
  tl.fromTo($('#en-f' + i), { y: 900, x: 0, rotation: 0, opacity: 0 }, { y: (i === 1 ? -20 : 20), x: x, rotation: r, opacity: 1, duration: 0.7, ease: 'power4.out' }, 0.05 + [0.1, 0, 0.2][i]);
});
tl.to($('#en-fan'), { y: -14, duration: 6.2, ease: 'sine.inOut' }, 0.9);
tl.fromTo($('#en-brand'), { opacity: 0, scaleX: 1.5 }, { opacity: 1, scaleX: 1, duration: 0.6, ease: 'expo.out' }, 0.2);
tl.fromTo($('#en-h'), { scale: 1.3, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.5, ease: 'expo.out' }, 0.3);
tl.fromTo($('#en-sub'), { opacity: 0, y: 14 }, { opacity: 0.85, y: 0, duration: 0.4, ease: 'power3.out' }, 0.7);
tl.fromTo($('#en-pill'), { opacity: 0, y: 40, scale: 0.85 }, { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: 'back.out(2)' }, 3.2);
tl.fromTo($('#en-office'), { opacity: 0, y: 40, scale: 0.85 }, { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: 'back.out(2.2)' }, 2.0);
tl.to($('#en-pill'), { scale: 1.05, duration: 0.3, ease: 'sine.inOut', yoyo: true, repeat: 5 }, 3.9);
""", seed=5)

# ROOT ----------------------------------------------------------------------
FF = "U+0600-06FF, U+0750-077F, U+FB50-FDFF, U+FE70-FEFF, U+200C-200E"
hosts = "\n".join(
    f'      <div id="s-{i}" class="scene clip" data-track-kind="graphics" data-composition-id="{i}" data-composition-src="compositions/{i}.html" '
    f'data-start="{s}" data-duration="{d}" data-track-index="1" data-width="1080" data-height="1920"></div>' for i, s, d in SCENES)
index = f"""<!doctype html>
<html lang="ar" dir="rtl">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/gsap.min.js"></script>
    <style>
      @font-face {{ font-family: "WT"; src: url("assets/fonts/cairo-arabic-900-normal.woff2"); font-weight: 900; unicode-range: {FF}; }}
      @font-face {{ font-family: "WT"; src: url("assets/fonts/cairo-arabic-800-normal.woff2"); font-weight: 800; unicode-range: {FF}; }}
      @font-face {{ font-family: "WT"; src: url("assets/fonts/cairo-arabic-700-normal.woff2"); font-weight: 700; unicode-range: {FF}; }}
      @font-face {{ font-family: "WT"; src: url("assets/fonts/cairo-latin-900-normal.woff2"); font-weight: 900 800; unicode-range: U+0000-00FF, U+2010-2027, U+2190-21FF; }}
      @font-face {{ font-family: "WT"; src: url("assets/fonts/cairo-latin-700-normal.woff2"); font-weight: 500 700; unicode-range: U+0000-00FF, U+2010-2027, U+2190-21FF; }}
      @font-face {{ font-family: "AN"; src: url("assets/fonts/anton-latin-400-normal.woff2"); font-weight: 400; }}
      :root {{
        --ground: #0a0f1f;
        --ink: #f4f1ea;
        --dim: #a3abc2;
        --red: #e63946;
        --red2: #ff4d5a;
        --font-display: "WT", sans-serif;
        --font-en: "AN", "WT", sans-serif;
      }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: var(--ground); }}
      #root {{ width: 1080px; height: 1920px; position: relative; font-family: var(--font-display); color: var(--ink); direction: rtl; }}
      .scene {{ position: absolute; inset: 0; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
{hosts}

      <audio id="music" class="clip" src="assets/music.wav" data-start="0" data-duration="{TOTAL}" data-track-index="3" data-volume="0.16" data-fade-out="1.2"></audio>
      <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{TOTAL}" data-track-index="4" data-volume="0.35"></audio>
      <audio id="voice" class="clip" src="assets/voice.wav" data-start="1.2" data-duration="23.1" data-track-index="5" data-volume="1"></audio>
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
print("written")
