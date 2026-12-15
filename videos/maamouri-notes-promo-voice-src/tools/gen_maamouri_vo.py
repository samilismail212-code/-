"""Writes index.html + compositions/*.html for the Maamouri notes promo (Arabic, RTL, 9:16)."""
import sys, os, random

P = sys.argv[1]
OUT = os.path.join(P, "compositions")
os.makedirs(OUT, exist_ok=True)

TOTAL = 28.0
SCENES = [  # id, start, dur
    ("hook", 0.0, 3.75),
    ("reveal", 3.75, 4.5),
    ("books", 8.25, 5.35),
    ("feats", 13.6, 7.95),
    ("endcard", 21.55, 6.45),
]

STAR = """<svg viewBox="-110 -110 220 220" class="{cls}">
  <g fill="none" stroke="currentColor" stroke-width="{sw}" stroke-linejoin="round">
    <rect class="sq" x="-70" y="-70" width="140" height="140" pathLength="1"/>
    <rect class="sq" x="-70" y="-70" width="140" height="140" transform="rotate(45)" pathLength="1"/>
    <circle class="sq" r="99" pathLength="1"/>
    <circle class="sq" r="46" pathLength="1"/>
  </g>
</svg>"""

CHECK = ('<svg viewBox="0 0 100 100" class="ico"><path d="M50 4 L61 14 L76 12 L80 27 L94 34 L88 48 L94 62 L80 69 L76 84 L61 82 '
         'L50 94 L39 82 L24 84 L20 69 L6 62 L12 48 L6 34 L20 27 L24 12 L39 14 Z" fill="currentColor"/>'
         '<path d="M32 50 L45 63 L70 37" fill="none" stroke="#0b1214" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>')
PEN = ('<svg viewBox="0 0 100 100" class="ico"><path d="M50 6 L74 40 L60 88 H40 L26 40 Z" fill="currentColor"/>'
       '<path d="M50 30 V62" stroke="#0b1214" stroke-width="6" stroke-linecap="round"/><circle cx="50" cy="66" r="7" fill="#0b1214"/></svg>')


def qr():
    rnd = random.Random(11)
    cells = []
    for y in range(7):
        for x in range(7):
            fixed = (x < 2 and y < 2) or (x > 4 and y < 2) or (x < 2 and y > 4)
            if fixed or rnd.random() < 0.45:
                cells.append(f'<rect x="{x*14+2}" y="{y*14+2}" width="12" height="12" rx="2"/>')
    return f'<svg viewBox="0 0 100 100" class="qr"><g fill="currentColor">{"".join(cells)}</g></svg>'


def words(text, cls="w", inner=""):
    return " ".join(f'<span class="{cls}"><span class="{inner}">{w}</span></span>' for w in text.split(" "))


def dust(seed, n=34):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x, y = rnd.uniform(60, 1020), rnd.uniform(120, 1800)
        s = rnd.choice([3, 4, 5, 6, 8])
        o = rnd.uniform(0.25, 0.8)
        out.append(f'<i class="mote" style="left:{x:.0f}px;top:{y:.0f}px;width:{s}px;height:{s}px;opacity:{o:.2f}"></i>')
    return '<div class="dust">' + "".join(out) + '</div>'


PATTERN = ("url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='120' height='120' viewBox='0 0 120 120'>"
           "<g fill='none' stroke='%23e3b45a' stroke-width='1.2' opacity='0.55'>"
           "<rect x='38' y='38' width='44' height='44'/><rect x='38' y='38' width='44' height='44' transform='rotate(45 60 60)'/>"
           "<path d='M0 60 H16 M104 60 H120 M60 0 V16 M60 104 V120'/></g></svg>\")")

COMMON_CSS = """
[data-composition-id="{id}"] {{ position:absolute; inset:0; overflow:hidden; background:var(--ground); direction:rtl; }}
[data-composition-id="{id}"] .bg {{ position:absolute; inset:-8%;
  background:
    radial-gradient(55% 38% at 50% 44%, rgba(227,160,70,0.20), rgba(227,160,70,0) 70%),
    radial-gradient(90% 60% at 50% 110%, rgba(20,90,90,0.35), rgba(20,90,90,0) 70%); }}
[data-composition-id="{id}"] .pat {{ position:absolute; inset:-120px; background:{pat}; background-size:120px 120px; opacity:0.07; }}
[data-composition-id="{id}"] .vig {{ position:absolute; inset:0; background:radial-gradient(75% 60% at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.65) 100%); }}
[data-composition-id="{id}"] .dust {{ position:absolute; inset:0; }}
[data-composition-id="{id}"] .mote {{ position:absolute; border-radius:50%; background:#ffd98f; box-shadow:0 0 12px 3px rgba(255,196,99,0.55); }}
[data-composition-id="{id}"] .w {{ display:inline-block; overflow:hidden; vertical-align:top; padding:0.10em 0.08em 0.30em; margin:-0.10em -0.08em -0.30em; }}
[data-composition-id="{id}"] .w > span {{ display:inline-block; }}
[data-composition-id="{id}"] .kicker {{ font-weight:700; font-size:38px; color:var(--gold); letter-spacing:0; }}
[data-composition-id="{id}"] .head {{ font-weight:900; font-size:100px; line-height:1.2; }}
[data-composition-id="{id}"] .gold {{ color:var(--gold); }}
[data-composition-id="{id}"] .shine {{ background:linear-gradient(100deg,#a8742a 0%,#f3cf7f 18%,#fff4cf 26%,#e3a948 38%,#9a6621 56%,#f0c46c 78%,#a8742a 100%);
   background-size:260% 100%; background-position:100% 0; -webkit-background-clip:text; background-clip:text; color:transparent; }}
[data-composition-id="{id}"] .stage {{ position:absolute; left:110px; right:290px; text-align:center; }}
[data-composition-id="{id}"] .ltr {{ direction:ltr; unicode-bidi:isolate; display:inline-block; }}
"""

COMMON_JS = """
const R = '[data-composition-id="{id}"]';
const $ = s => R + ' ' + s;
const $$ = s => document.querySelectorAll($(s));
const tl = gsap.timeline({{ paused: true }});
function rise(sel, t, stagger, dur) {{
  tl.fromTo($(sel + ' > span'), {{ yPercent: 120 }}, {{ yPercent: 0, duration: dur || 0.5, ease: 'expo.out', stagger: stagger || 0.07 }}, t);
}}
function shine(sel, t, d) {{
  tl.fromTo($(sel), {{ backgroundPosition: '100% 0' }}, {{ backgroundPosition: '0% 0', duration: d || 1.6, ease: 'power2.inOut' }}, t);
}}
tl.fromTo($('.bg'), {{ scale: 1.06 }}, {{ scale: 1, duration: {dur}, ease: 'none' }}, 0);
tl.fromTo($('.pat'), {{ x: 0, y: 0 }}, {{ x: -40, y: -60, duration: {dur}, ease: 'none' }}, 0);
$$('.mote').forEach((m, i) => {{
  const k = ((i * 37) % 11) / 11;
  tl.fromTo(m, {{ y: 0, x: 0 }}, {{ y: -(60 + 140 * k), x: (k - 0.5) * 60, duration: {dur}, ease: 'none' }}, 0);
}});
"""


def scene(id_, dur, body, css, js, seed=1):
    html = f"""<template id="{id_}-template">
  <div data-composition-id="{id_}" data-width="1080" data-height="1920" data-duration="{dur}">
    <div class="bg"></div>
    <div class="pat"></div>
    {dust(seed)}
    <div class="vig"></div>
{body}
    <style>
{COMMON_CSS.format(id=id_, pat=PATTERN)}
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


# 1. HOOK 0-3.2 ------------------------------------------------------------
scene("hook", 3.75, f"""
    <div id="hook-star">{STAR.format(cls="star", sw=2.2)}</div>
    <div class="stage" id="hook-copy" style="top:745px">
      <div class="kicker" id="hook-k">السادس الإعدادي · <span class="ltr">2027</span></div>
      <div class="head" id="hook-h1" style="margin-top:20px">{words("الدرجة الكاملة")}</div>
      <div class="head" id="hook-h2">{words("بالعربي…", inner="shine")}</div>
      <div class="head" id="hook-h3">{words("تبدأ هنا.")}</div>
    </div>
    <div id="hook-flash"></div>
""", """
$R #hook-star { position:absolute; left:180px; top:200px; width:540px; height:540px; color:var(--gold); }
$R .star { width:100%; height:100%; overflow:visible; filter:drop-shadow(0 0 18px rgba(240,190,100,0.7)); }
$R .sq { stroke-dasharray:1 1; stroke-dashoffset:1; }
$R #hook-copy .head { font-size:90px; }
$R #hook-flash { position:absolute; inset:0; background:#fff3d6; opacity:0; }
""", """
tl.to($('.sq'), { strokeDashoffset: 0, duration: 1.2, ease: 'power3.out', stagger: 0.1 }, 0.0);
tl.fromTo($('#hook-star'), { rotation: -30, scale: 0.86 }, { rotation: 20, scale: 1, duration: 3.75, ease: 'power1.out' }, 0);
tl.fromTo($('#hook-k'), { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.4, ease: 'power3.out' }, 0.15);
rise('#hook-h1 .w', 0.3, 0.12);
rise('#hook-h2 .w', 1.6, 0.1);
rise('#hook-h3 .w', 2.35, 0.1);
shine('#hook-h2 .shine', 1.8, 1.5);
tl.to($('#hook-star'), { scale: 2.6, opacity: 0, duration: 0.35, ease: 'power3.in' }, 3.4);
tl.to($('#hook-copy'), { scale: 1.15, opacity: 0, duration: 0.3, ease: 'power3.in' }, 3.45);
tl.fromTo($('#hook-flash'), { opacity: 0 }, { opacity: 0.9, duration: 0.15, ease: 'power2.in' }, 3.6);
""", seed=1)

# 2. REVEAL 3.2-7.0 ------------------------------------------------------
scene("reveal", 4.5, f"""
    <div id="rv-rays"></div>
    <div class="stage" id="rv-top" style="top:360px">
      <div class="kicker" id="rv-k">ملازم <span class="ltr">2027</span></div>
    </div>
    <div class="stage" id="rv-title" style="top:450px">
      <div class="cal shine" id="rv-l1">موسوعة</div>
      <div class="cal shine big" id="rv-l2">المعموري</div>
    </div>
    <div class="stage" id="rv-orn" style="top:985px"><span class="line"></span><span class="dot"></span><span class="line"></span></div>
    <div class="stage" id="rv-by" style="top:1015px">
      <div class="pre">إعداد وتنظيم</div>
      <div class="who">{words("الأستاذ هشام المعموري")}</div>
    </div>
    <div id="rv-flash"></div>
""", """
$R #rv-rays { position:absolute; left:-550px; top:-290px; width:2000px; height:2000px;
  background:repeating-conic-gradient(from 0deg at 50% 50%, rgba(255,205,120,0.10) 0deg 5deg, rgba(255,205,120,0) 5deg 15deg);
  -webkit-mask:radial-gradient(circle at 50% 50%, #000 0%, rgba(0,0,0,0) 48%); mask:radial-gradient(circle at 50% 50%, #000 0%, rgba(0,0,0,0) 48%); }
$R .cal { font-family:var(--font-cal); font-weight:700; font-size:170px; line-height:1.25; filter:drop-shadow(0 6px 30px rgba(230,160,60,0.45)); }
$R .cal.big { font-size:190px; line-height:1.15; }
$R #rv-orn { display:flex; align-items:center; justify-content:center; gap:22px; }
$R .line { display:block; width:170px; height:3px; background:linear-gradient(90deg, rgba(227,180,90,0), var(--gold)); }
$R .line:last-child { transform:scaleX(-1); }
$R .dot { display:block; width:18px; height:18px; background:var(--gold); transform:rotate(45deg); }
$R .pre { font-weight:700; font-size:36px; color:var(--dim); }
$R .who { font-weight:900; font-size:56px; white-space:nowrap; line-height:1.3; }
$R #rv-flash { position:absolute; inset:0; background:#fff3d6; }
""", """
tl.fromTo($('#rv-flash'), { opacity: 0.9 }, { opacity: 0, duration: 0.45, ease: 'power2.out' }, 0);
tl.fromTo($('#rv-rays'), { rotation: 0, opacity: 0 }, { rotation: 46, opacity: 1, duration: 4.5, ease: 'none' }, 0);
tl.to($('#rv-rays'), { opacity: 1, duration: 0.6 }, 0);
tl.fromTo($('#rv-l1'), { clipPath: 'inset(0% 0% 0% 100%)', y: 20 }, { clipPath: 'inset(0% 0% 0% 0%)', y: 0, duration: 0.8, ease: 'power3.out' }, 0.1);
tl.fromTo($('#rv-l2'), { clipPath: 'inset(0% 0% 0% 100%)', y: 20 }, { clipPath: 'inset(0% 0% 0% 0%)', y: 0, duration: 0.95, ease: 'power3.out' }, 0.45);
tl.fromTo($('#rv-title'), { scale: 1.12 }, { scale: 1, duration: 3.6, ease: 'power2.out' }, 0);
shine('#rv-l1', 0.5, 2.6);
shine('#rv-l2', 0.8, 2.6);
tl.fromTo($('#rv-k'), { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.4, ease: 'power3.out' }, 0.9);
tl.fromTo($$('.line'), { scaleX: 0 }, { scaleX: 1, duration: 0.6, ease: 'expo.out' }, 1.2);
tl.fromTo($('.dot'), { scale: 0, rotation: 0 }, { scale: 1, rotation: 45, duration: 0.5, ease: 'back.out(3)' }, 1.25);
tl.fromTo($('.pre'), { opacity: 0 }, { opacity: 1, duration: 0.4 }, 1.4);
rise('#rv-by .w', 1.5, 0.09);
tl.to([$('#rv-top'), $('#rv-title'), $('#rv-orn'), $('#rv-by')], { opacity: 0, y: -40, duration: 0.25, ease: 'power3.in', stagger: 0.03 }, 4.2);
""", seed=2)

# 3. BOOKS 7.0-15.0 ------------------------------------------------------
BOOKS = [
    ("cover1.jpg", "01", "الجزء الأول", "قواعد اللغة العربية"),
    ("cover3.jpg", "02", "الجزء الثاني", "قواعد اللغة العربية"),
    ("cover2.jpg", "03", "موسوعة المعموري", "الأدب والنصوص"),
]
cards = "\n".join(f"""      <div class="card" id="bk-c{i}">
        <img src="assets/{src}" alt=""/>
        <div class="sheen" id="bk-s{i}"></div>
      </div>""" for i, (src, *_r) in enumerate(BOOKS))
labels = "\n".join(f"""      <div class="lab" id="bk-l{i}">
        <div class="lk"><span class="ltr num">{n}</span><span class="sep"></span>{k}</div>
        <div class="lt">{words(t)}</div>
      </div>""" for i, (_s, n, k, t) in enumerate(BOOKS))
scene("books", 5.35, f"""
    <div id="bk-glow" data-layout-allow-overflow></div>
    <div id="bk-persp">
{cards}
    </div>
    <div class="stage" id="bk-labs" style="top:1062px">
{labels}
    </div>
    <div id="bk-dots"><i id="bk-d0"></i><i id="bk-d1"></i><i id="bk-d2"></i></div>
""", """
$R #bk-glow { position:absolute; left:-30px; top:160px; width:960px; height:1100px; background:radial-gradient(closest-side, rgba(240,180,90,0.45), rgba(240,180,90,0)); }
$R #bk-persp { position:absolute; inset:0; perspective:1800px; }
$R .card { position:absolute; left:180px; top:280px; width:540px; height:768px; border-radius:14px; overflow:hidden; opacity:0;
  box-shadow:0 50px 110px rgba(0,0,0,0.75), 0 0 0 3px rgba(240,196,110,0.9), 0 0 60px rgba(240,180,90,0.35); }
$R .card img { width:100%; height:100%; object-fit:cover; display:block; }
$R .sheen { position:absolute; top:-20%; left:-60%; width:45%; height:140%; background:linear-gradient(100deg, rgba(255,255,255,0), rgba(255,246,220,0.55), rgba(255,255,255,0)); transform:rotate(12deg); }
$R #bk-labs { height:200px; }
$R .lab { position:absolute; inset:0; opacity:0; }
$R .lk { display:flex; align-items:center; justify-content:center; gap:18px; font-weight:700; font-size:36px; color:var(--gold); }
$R .num { font-weight:900; }
$R .sep { display:block; width:40px; height:3px; background:var(--gold); }
$R .lt { font-weight:900; font-size:64px; white-space:nowrap; line-height:1.35; }
$R #bk-dots { position:absolute; left:110px; right:290px; top:1236px; display:flex; justify-content:center; gap:16px; }
$R #bk-dots i { display:block; width:14px; height:14px; border-radius:7px; background:rgba(240,196,110,0.3); }
""", """
const T = [0.0, 1.45, 3.0];
tl.fromTo($('#bk-glow'), { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.8, ease: 'power2.out' }, 0);
T.forEach((t, i) => {
  const c = '#bk-c' + i, l = '#bk-l' + i;
  tl.fromTo($(c), { opacity: 0, x: 620, rotationY: 70, scale: 0.82, z: -200 },
                 { opacity: 1, x: 0, rotationY: 0, scale: 1, z: 0, duration: 0.8, ease: 'expo.out' }, t);
  tl.to($(c), { rotationY: -7, rotationX: 2, y: -14, duration: (i < 2 ? Math.max(0.1, T[i + 1] - 0.4 - (t + 0.95)) : 1.05), ease: 'sine.inOut' }, t + 0.95);
  tl.fromTo($('#bk-s' + i), { xPercent: 0 }, { xPercent: 420, duration: 0.9, ease: 'power2.inOut' }, t + 0.55);
  tl.fromTo($(l), { opacity: 0 }, { opacity: 1, duration: 0.01 }, t + 0.2);
  tl.fromTo($(l + ' .lk'), { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.4, ease: 'power3.out' }, t + 0.25);
  rise(l + ' .w', t + 0.35, 0.08);
  tl.fromTo($('#bk-d' + i), { width: 14, backgroundColor: 'rgba(240,196,110,0.3)' }, { width: 46, backgroundColor: 'rgba(240,196,110,1)', duration: 0.4, ease: 'power3.out' }, t + 0.1);
  if (i < 2) {
    const o = T[i + 1] - 0.05;
    tl.to($(c), { x: -560, rotationY: -60, scale: 0.75, opacity: 0, duration: 0.7, ease: 'power3.in' }, o - 0.35);
    tl.to($(l), { opacity: 0, y: -20, duration: 0.25, ease: 'power2.in' }, o - 0.2);
    tl.to($('#bk-d' + i), { width: 14, backgroundColor: 'rgba(240,196,110,0.3)', duration: 0.3 }, o);
  }
});
tl.to($('#bk-c2'), { scale: 0.6, y: -200, opacity: 0, duration: 0.3, ease: 'power3.in' }, 5.05);
tl.to([$('#bk-l2'), $('#bk-dots'), $('#bk-glow')], { opacity: 0, duration: 0.25, ease: 'power2.in' }, 5.05);
""", seed=3)

# 4. FEATURES 15.0-20.5 -----------------------------------------------------
bars = "".join(f'<i id="ft-b{i}"></i>' for i in range(7))
scene("feats", 7.95, f"""
    <div class="stage" id="ft-top" style="top:300px">
      <div class="kicker" id="ft-k">ليش موسوعة المعموري؟</div>
      <div class="head" id="ft-h" style="font-size:96px">{words("مو بس")} {words("ملزمة.", inner="shine")}</div>
    </div>
    <div class="stage list" style="top:565px">
      <div class="row" id="ft-r0">
        <div class="ib">{CHECK}</div>
        <div class="tx"><div class="m">أسئلة موافقة كلياً</div><div class="s">لنمط الأسئلة والأفكار الوزارية</div></div>
      </div>
      <div class="row" id="ft-r1">
        <div class="ib">{qr()}<div class="bars">{bars}</div></div>
        <div class="tx"><div class="m">باركود صوتي</div><div class="s">اقرأ السؤال واسمعه… لسرعة الحفظ</div></div>
      </div>
      <div class="row" id="ft-r2">
        <div class="ib">{PEN}</div>
        <div class="tx"><div class="m">صياغة احترافية</div><div class="s">لجميع الأسئلة بقلم الأستاذ نفسه</div></div>
      </div>
    </div>
""", """
$R .list { display:flex; flex-direction:column; gap:22px; text-align:right; }
$R .row { display:flex; align-items:center; gap:30px; padding:26px 30px; border-radius:30px; height:190px;
  background:linear-gradient(200deg, rgba(240,196,110,0.16), rgba(255,255,255,0.03)); border:2px solid rgba(240,196,110,0.45); }
$R .ib { position:relative; flex:none; width:136px; height:136px; border-radius:50%; background:radial-gradient(circle at 35% 30%, #f7d68c, #c88a32);
  display:flex; align-items:center; justify-content:center; box-shadow:0 0 40px rgba(240,180,90,0.45); color:#0b1214; }
$R .ico { width:92px; height:92px; color:#0b1214; }
$R #ft-r0 .ico, $R #ft-r2 .ico { color:#0b1214; }
$R .qr { width:62px; height:62px; color:#0b1214; margin-top:-28px; }
$R .bars { position:absolute; left:38px; right:38px; bottom:24px; height:24px; display:flex; align-items:flex-end; justify-content:space-between; }
$R .bars i { display:block; width:6px; height:26px; border-radius:3px; background:#0b1214; transform-origin:50% 100%; }
$R .m { font-weight:900; font-size:46px; line-height:1.3; }
$R .s { font-weight:700; font-size:29px; line-height:1.4; color:var(--dim); }
""", """
tl.fromTo($('#ft-k'), { opacity: 0, y: 18 }, { opacity: 1, y: 0, duration: 0.4, ease: 'power3.out' }, 0.05);
rise('#ft-h .w', 0.15, 0.1);
shine('#ft-h .shine', 0.4, 1.4);
[0.25, 3.5, 5.3].forEach((t, i) => {
  const r = '#ft-r' + i;
  tl.fromTo($(r), { opacity: 0, x: 140 }, { opacity: 1, x: 0, duration: 0.6, ease: 'expo.out' }, t);
  tl.fromTo($(r + ' .ib'), { scale: 0, rotation: -120 }, { scale: 1, rotation: 0, duration: 0.6, ease: 'back.out(2.2)' }, t + 0.1);
  tl.fromTo($(r + ' .tx'), { opacity: 0, x: 40 }, { opacity: 1, x: 0, duration: 0.5, ease: 'power3.out' }, t + 0.2);
  tl.fromTo($(r), { borderColor: 'rgba(255,230,170,1)' }, { borderColor: 'rgba(240,196,110,0.45)', duration: 0.9, ease: 'power2.out' }, t + 0.3);
});
for (let i = 0; i < 7; i++) {
  tl.fromTo($('#ft-b' + i), { scaleY: 0.2 }, { scaleY: 1, duration: 0.18 + (i % 3) * 0.05, ease: 'sine.inOut', yoyo: true, repeat: 15 }, 3.75 + i * 0.04);
}
tl.to([$('#ft-top'), $('.list')], { opacity: 0, y: -40, duration: 0.25, ease: 'power3.in', stagger: 0.05 }, 7.65);
""", seed=4)

# 5. END CARD 20.5-25 ---------------------------------------------------------
fan = "\n".join(f'      <div class="fc" id="en-f{i}"><img src="assets/cover{n}.jpg" alt=""/></div>' for i, n in enumerate((1, 2, 3)))
scene("endcard", 6.45, f"""
    <div id="en-glow" data-layout-allow-overflow></div>
    <div id="en-fan" data-layout-allow-overflow>
{fan}
    </div>
    <div class="stage" id="en-copy" style="top:715px">
      <div class="big shine" id="en-h">متوفرة الآن</div>
      <div class="sub" id="en-sub">موسوعة المعموري · السادس الإعدادي <span class="ltr">2027</span></div>
      <div class="pill" id="en-pill">احجز نسختك الآن</div>
      <div class="office" id="en-office"><span class="ol">تجدها في</span><span class="on">مكتب القيثارة</span></div>
    </div>
    <div id="en-flash"></div>
""", """
$R #en-glow { position:absolute; left:-30px; top:100px; width:960px; height:820px; background:radial-gradient(closest-side, rgba(240,180,90,0.5), rgba(240,180,90,0)); }
$R #en-fan { position:absolute; inset:0; }
$R .fc { position:absolute; left:325px; top:270px; width:250px; height:355px; border-radius:10px; overflow:hidden;
  box-shadow:0 34px 80px rgba(0,0,0,0.7), 0 0 0 3px rgba(240,196,110,0.9); transform-origin:50% 120%; }
$R .fc img { width:100%; height:100%; object-fit:cover; display:block; }
$R #en-f1 { z-index:2; }
$R .big { font-weight:900; font-size:104px; line-height:1.25; }
$R .sub { font-weight:700; font-size:32px; color:var(--ink); opacity:0.85; margin-top:4px; }
$R .office { display:flex; flex-direction:column; align-items:center; width:max-content; margin:24px auto 0; padding:10px 44px 14px; border-radius:30px; background:rgba(240,196,110,0.12); border:2px solid rgba(240,196,110,0.6); }
$R .ol { font-weight:700; font-size:30px; color:var(--ink); }
$R .on { font-weight:900; font-size:60px; line-height:1.2; color:var(--gold); }
$R .pill { display:inline-block; margin-top:26px; padding:22px 56px; border-radius:90px; font-weight:900; font-size:50px; color:#1a1206;
  background:linear-gradient(180deg,#fbe1a0,#e0a543); box-shadow:0 18px 60px rgba(240,170,70,0.5); }
$R #en-flash { position:absolute; inset:0; background:#fff3d6; }
""", """
tl.fromTo($('#en-flash'), { opacity: 0.85 }, { opacity: 0, duration: 0.5, ease: 'power2.out' }, 0);
tl.fromTo($('#en-glow'), { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.8, ease: 'power2.out' }, 0);
const fan = [[0, -150, -12], [1, 0, 0], [2, 150, 12]];
fan.forEach(([i, x, r], k) => {
  tl.fromTo($('#en-f' + i), { y: 900, x: 0, rotation: 0, opacity: 0 }, { y: (i === 1 ? -20 : 20), x: x, rotation: r, opacity: 1, duration: 0.8, ease: 'back.out(1.4)' }, 0.05 + [0.1, 0, 0.2][i]);
});
tl.to($('#en-fan'), { y: -14, duration: 5.4, ease: 'sine.inOut' }, 0.9);
tl.fromTo($('#en-h'), { scale: 1.4, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.6, ease: 'expo.out' }, 0.95);
shine('#en-h', 1.1, 2.4);
tl.fromTo($('#en-sub'), { opacity: 0, y: 16 }, { opacity: 0.85, y: 0, duration: 0.4, ease: 'power3.out' }, 1.4);
tl.fromTo($('#en-pill'), { opacity: 0, y: 40, scale: 0.85 }, { opacity: 1, y: 0, scale: 1, duration: 0.55, ease: 'back.out(2)' }, 2.15);
tl.fromTo($('#en-office'), { opacity: 0, y: 40, scale: 0.85 }, { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: 'back.out(2.2)' }, 2.9);
tl.to($('#en-pill'), { scale: 1.05, duration: 0.3, ease: 'sine.inOut', yoyo: true, repeat: 5 }, 3.0);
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
      @font-face {{ font-family: "RQ"; src: url("assets/fonts/aref-ruqaa-arabic-700-normal.woff2"); font-weight: 700; }}
      :root {{
        --ground: #0a1214;
        --ink: #f7efe0;
        --dim: #b9ab90;
        --gold: #f0c46e;
        --font-display: "WT", sans-serif;
        --font-cal: "RQ", "WT", serif;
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
      <audio id="voice" class="clip" src="assets/voice.wav" data-start="0.3" data-duration="25" data-track-index="5" data-volume="1"></audio>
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
