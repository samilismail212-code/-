"""Writes compositions/*.html for the Watan initiative promo (Arabic, RTL)."""
import sys, os

OUT = sys.argv[1]

HOUSE = ('<svg viewBox="0 0 100 100" class="{cls}"><path d="M50 8 L94 46 H82 V92 H60 V66 H40 V92 H18 V46 H6 Z" '
         'fill="currentColor"/></svg>')
PIN = ('<svg viewBox="0 0 64 88" class="{cls}"><path d="M32 2 C15 2 2 15 2 32 C2 56 32 86 32 86 C32 86 62 56 62 32 '
       'C62 15 49 2 32 2 Z M32 44 A12 12 0 1 1 32 20 A12 12 0 1 1 32 44 Z" fill="currentColor" fill-rule="evenodd"/></svg>')


def words(text, cls="w"):
    return " ".join(f'<span class="{cls}"><span>{w}</span></span>' for w in text.split(" "))


def hl(text):
    return " ".join(f'<span class="w"><span class="hl">{w}</span></span>' for w in text.split(" "))


COMMON_CSS = """
[data-composition-id="{id}"] {{ position:absolute; inset:0; overflow:hidden; background:var(--ground); direction:rtl; }}
[data-composition-id="{id}"] .bg {{ position:absolute; inset:-10%;
  background:
    radial-gradient(60% 40% at 50% 46%, rgba(31,178,107,0.24), rgba(31,178,107,0) 70%),
    radial-gradient(circle at 1px 1px, rgba(255,255,255,0.07) 1.5px, transparent 1.6px) 0 0/36px 36px; }}
[data-composition-id="{id}"] .w {{ display:inline-block; overflow:hidden; vertical-align:top; padding:0.08em 0.06em 0.22em; margin:-0.08em -0.06em -0.22em; }}
[data-composition-id="{id}"] .w > span {{ display:inline-block; }}
[data-composition-id="{id}"] .kicker {{ font-weight:700; font-size:36px; color:var(--spark); }}
[data-composition-id="{id}"] .kicker .num {{ color:var(--ink); }}
[data-composition-id="{id}"] .head {{ font-weight:900; font-size:98px; line-height:1.15; }}
[data-composition-id="{id}"] .hl {{ color:var(--accent); }}
[data-composition-id="{id}"] .stage {{ position:absolute; left:140px; right:210px; text-align:right; }}
[data-composition-id="{id}"] .stage.c {{ left:160px; right:210px; text-align:center; }}
"""

COMMON_JS = """
const R = '[data-composition-id="{id}"]';
const $ = s => R + ' ' + s;
const tl = gsap.timeline({{ paused: true }});
function rise(sel, t, stagger) {{
  tl.fromTo($(sel + ' > span'), {{ yPercent: 115 }}, {{ yPercent: 0, duration: 0.42, ease: 'expo.out', stagger: stagger || 0.06 }}, t);
}}
tl.fromTo($('.bg'), {{ scale: 1.08 }}, {{ scale: 1, duration: {dur}, ease: 'none' }}, 0);
"""


def scene(id_, dur, body, css, js):
    html = f"""<template id="{id_}-template">
  <div data-composition-id="{id_}" data-width="1080" data-height="1920" data-duration="{dur}">
    <div class="bg"></div>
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


# 1. HOOK 0-2 ------------------------------------------------------------
scene("hook", 3.6, f"""
    <div class="stage" id="hook-copy" style="top:440px">
      <div class="kicker" id="hook-k">أزمة السكن</div>
      <div class="head" id="hook-h1" style="margin-top:24px">{words("سنوات بالإيجار")}</div>
      <div class="head warnh" id="hook-h2">{words("والبيت حلم؟")}</div>
    </div>
    <div class="stage" id="hook-ui" style="top:1040px">
      <div class="row"><span class="lab">الحالة</span><span class="lab pend">قيد الانتظار</span></div>
      <div class="track"><div class="fill" id="hook-fill"></div></div>
      <div class="row"><span class="lab">أيام الانتظار</span><span class="lab num" id="hook-days">3,640</span></div>
    </div>
""", """
$R .warnh { color: var(--dim); }
$R .row { display:flex; justify-content:space-between; }
$R .lab { font-weight:700; font-size:34px; color:var(--dim); }
$R .num { direction:ltr; font-variant-numeric: tabular-nums; }
$R .pend { color:#ffb547; }
$R .track { height:14px; border-radius:7px; background:rgba(255,255,255,0.08); margin:26px 0; overflow:hidden; }
$R .fill { height:100%; width:100%; background:linear-gradient(270deg,#ffb547,#ff7a45); transform-origin:right center; }
$R .bg { background: radial-gradient(circle at 1px 1px, rgba(255,255,255,0.06) 1.5px, transparent 1.6px) 0 0/36px 36px; }
""", """
tl.fromTo($('#hook-k'), { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.3, ease: 'power3.out' }, 0.02);
rise('#hook-h1 .w', 0.05, 0.14);
rise('#hook-h2 .w', 2.0, 0.12);
tl.fromTo($('#hook-ui'), { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.4, ease: 'power3.out' }, 0.25);
tl.fromTo($('#hook-fill'), { scaleX: 0.02 }, { scaleX: 0.12, duration: 3.2, ease: 'power1.out' }, 0.3);
tl.fromTo($('#hook-h2'), { scale: 1.12, transformOrigin: 'right center' }, { scale: 1, duration: 0.5, ease: 'expo.out' }, 2.6);
tl.to($('#hook-h2'), { color: '#ff7a45', duration: 0.1 }, 2.6);
const d = { v: 3640 };
tl.to(d, { v: 3664, duration: 3.4, ease: 'none', onUpdate: () => {
  document.querySelector($('#hook-days')).textContent = Math.round(d.v).toLocaleString('en-US');
} }, 0.1);
tl.to($('#hook-copy'), { x: 14, duration: 0.04, ease: 'none', yoyo: true, repeat: 3 }, 2.6);
""")

# 2. TURN 2-4 ------------------------------------------------------------
scene("turn", 2, f"""
    <div class="stage c" id="turn-copy" style="top:640px">
      <div class="head big" id="turn-h">{words("الآن…")}<br/>{hl("صار ممكناً.")}</div>
    </div>
    <div id="turn-icon-wrap">{HOUSE.format(cls="hicon")}</div>
    <div id="turn-flash"></div>
""", """
$R .big { font-size: 140px; }
$R #turn-icon-wrap { position:absolute; left:340px; top:600px; width:350px; height:350px; color:var(--ink); opacity:0; }
$R .hicon { width:100%; height:100%; filter: drop-shadow(0 0 40px rgba(127,224,173,0.85)); }
$R #turn-flash { position:absolute; inset:0; background:#fff; opacity:0; }
""", """
tl.fromTo($('#turn-h'), { scale: 1.35 }, { scale: 1, duration: 0.5, ease: 'expo.out' }, 0);
tl.fromTo($('#turn-h .w > span'), { yPercent: 115 }, { yPercent: 0, duration: 0.35, ease: 'expo.out', stagger: 0.14 }, 0);
tl.fromTo($('.bg'), { opacity: 0.2 }, { opacity: 1, duration: 1.8, ease: 'power2.in' }, 0);
tl.to($('#turn-copy'), { scale: 0.86, opacity: 0.0, duration: 0.35, ease: 'power3.in' }, 1.45);
tl.fromTo($('#turn-icon-wrap'), { opacity: 0, scale: 0.4, y: 60 }, { opacity: 1, scale: 1, y: 0, duration: 0.3, ease: 'back.out(2)' }, 1.6);
tl.fromTo($('#turn-flash'), { opacity: 0 }, { opacity: 1, duration: 0.1, ease: 'power2.in' }, 1.88);
""")

# 3. TITLE 4-6 ------------------------------------------------------------
LOGO = f'<div class="logo"><span class="pre">مبادرة</span><span class="name">وطن</span></div>'
scene("title", 5, f"""
    <div id="title-ring"></div>
    <div class="stage c" id="title-wrap" style="top:520px">{LOGO}</div>
    <div class="stage c" id="title-sub" style="top:960px">
      <div class="sub">{words("أكثر من مليون قطعة")}<br/>{words("أرض سكنية")} <span class="w"><span class="free">مجاناً</span></span></div>
    </div>
    <div id="title-flash"></div>
""", """
$R .logo { display:flex; flex-direction:column; align-items:center; }
$R .pre { font-weight:700; font-size:64px; color:var(--dim); line-height:1.1; }
$R .name { font-weight:900; font-size:250px; line-height:1.0; color:var(--ink); text-shadow:0 0 60px rgba(31,178,107,0.55); }
$R .sub { font-weight:800; font-size:60px; line-height:1.3; color:var(--ink); }
$R .free { color: var(--accent); }
$R #title-flash { position:absolute; inset:0; background:#fff; }
$R #title-ring { position:absolute; left:115px; top:380px; width:800px; height:800px; border-radius:50%; border:3px solid rgba(127,224,173,0.7); }
""", """
tl.fromTo($('#title-flash'), { opacity: 1 }, { opacity: 0, duration: 0.45, ease: 'power2.out' }, 0);
tl.fromTo($('#title-wrap'), { scale: 1.45, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.55, ease: 'expo.out' }, 0);
tl.fromTo($('#title-ring'), { scale: 0.2, opacity: 1 }, { scale: 1.6, opacity: 0, duration: 0.9, ease: 'expo.out' }, 0);
rise('#title-sub .w', 1.3, 0.12);
tl.fromTo($('#title-wrap'), { y: 0 }, { y: -12, duration: 4.4, ease: 'none' }, 0.55);
""")


def cap(id_, num, kicker, head_html, visual, css, js, dur=2):
    body = f"""
    <div class="stage" id="{id_}-top" style="top:300px">
      <div class="kicker" id="{id_}-k"><span class="num">{num}</span> / {kicker}</div>
      <div class="head" id="{id_}-h" style="margin-top:20px">{head_html}</div>
    </div>
{visual}
"""
    shell_js = f"""
tl.fromTo($('#{id_}-k'), {{ opacity: 0, x: 30 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: 'power3.out' }}, 0);
tl.fromTo($('#{id_}-top'), {{ scale: 1.06, transformOrigin: 'right top' }}, {{ scale: 1, duration: 0.6, ease: 'expo.out' }}, 0);
rise('#{id_}-h .w', 0.02, 0.07);
"""
    scene(id_, dur, body, css, shell_js + js)


# 4. CORE 6-8 -----------------------------------------------------------
cap("core", "01", "الشرط الأساسي", f'{words("كل عائلة")}<br/>{hl("لا تملك سكناً")}', """
    <div class="stage" id="core-vis" style="top:720px">
      <div class="card">
        <div class="chk" id="core-chk">✓</div>
        <div class="txt">لا يملك أيُّ فرد منها<br/>سكناً أو عقاراً</div>
      </div>
      <div class="ok" id="core-ok">✓ مشمولة</div>
    </div>
""", """
$R .card { display:flex; align-items:center; gap:34px; padding:40px 44px; border-radius:36px; background:rgba(255,255,255,0.05); border:2px solid rgba(127,224,173,0.35); }
$R .chk { flex:none; width:96px; height:96px; border-radius:50%; background:var(--accent); color:var(--ground); font-weight:900; font-size:60px; display:flex; align-items:center; justify-content:center; box-shadow:0 0 40px rgba(31,178,107,0.7); }
$R .txt { font-weight:700; font-size:46px; line-height:1.4; }
$R .ok { display:inline-block; margin-top:44px; padding:14px 48px; border-radius:60px; background:rgba(31,178,107,0.15); border:2px solid var(--accent); color:var(--spark); font-weight:800; font-size:44px; }
""", """
tl.fromTo($('#core-vis .card'), { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.4, ease: 'expo.out' }, 0.15);
tl.fromTo($('#core-chk'), { scale: 0, rotation: -90 }, { scale: 1, rotation: 0, duration: 0.4, ease: 'back.out(2.5)' }, 0.55);
tl.fromTo($('#core-ok'), { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.35, ease: 'back.out(2.5)' }, 3.2);
""", dur=4)

# 5. INFORMAL 8-10 ---------------------------------------------------------
cap("informal", "02", "سكن زراعي أو عشوائيات؟", f'{words("يحق لك")}<br/>{hl("التقديم أيضاً.")}', """
    <div class="stage" id="inf-vis" style="top:720px">
      <div class="chip" id="inf-c0"><b>سكن على أرض زراعية</b><i>✓</i></div>
      <div class="chip" id="inf-c1"><b>سكن في العشوائيات</b><i>✓</i></div>
      <div class="note" id="inf-note">يُحتسب ضمن نقاط المفاضلة</div>
    </div>
""", """
$R .chip { display:flex; align-items:center; justify-content:space-between; padding:28px 40px; margin-bottom:22px; border-radius:30px; background:rgba(255,255,255,0.05); border:2px solid rgba(255,255,255,0.12); }
$R .chip b { font-weight:800; font-size:54px; }
$R .chip i { font-style:normal; font-weight:900; font-size:52px; color:var(--accent); }
$R .note { margin-top:22px; font-weight:700; font-size:38px; color:var(--sand); }
""", """
[0, 1].forEach(i => tl.fromTo($('#inf-c' + i), { opacity: 0, x: i ? -120 : 120 }, { opacity: 1, x: 0, duration: 0.35, ease: 'expo.out' }, 1.6 + i * 1.0));
tl.fromTo($('#inf-note'), { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.3, ease: 'power3.out' }, 3.6);
""", dur=5)

# 6. PRIORITY 10-14 (two bars) ------------------------------------------------
groups = ["الأرامل", "المطلقات", "الأيتام", "ذوو الأمراض المزمنة", "ذوو الشهداء", "السجناء السياسيون"]
gh = "\n".join(f'<div class="g" id="pr-g{i}"><span class="plus">+</span>{g}</div>' for i, g in enumerate(groups))
cap("priority", "03", "نقاط إضافية في المفاضلة", f'{words("أولوية")}<br/>{hl("للأكثر حاجة")}', f"""
    <div class="stage" id="pr-vis" style="top:680px">
      <div class="grid">{gh}</div>
    </div>
""", """
$R .grid { display:grid; grid-template-columns: 1fr 1fr; gap:18px; }
$R .g { display:flex; align-items:center; gap:18px; min-height:128px; padding:18px 24px; border-radius:30px; background:rgba(255,255,255,0.05); border:2px solid rgba(255,255,255,0.12); font-weight:800; font-size:36px; line-height:1.25; }
$R .plus { flex:none; width:58px; height:58px; border-radius:50%; background:var(--sand); color:var(--ground); font-weight:900; font-size:44px; line-height:58px; text-align:center; }
""", """
for (let i = 0; i < 6; i++) {
  const t = [1.0, 1.7, 2.4, 3.5, 5.0, 6.0][i];
  tl.fromTo($('#pr-g' + i), { opacity: 0, y: 50, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.35, ease: 'back.out(2)' }, t);
}
tl.fromTo($('#priority-top'), { y: 0 }, { y: -8, duration: 6.7, ease: 'none' }, 0.6);
""", dur=7.5)

# 7. PARALYMPIC 14-16 -------------------------------------------------------
cap("para", "04", "فئة أُضيفت مؤخراً", f'{words("الرياضيون")}<br/>{hl("البارالمبيون")}', """
    <div class="stage" id="pa-vis" style="top:720px">
      <div class="card">
        <div class="medal" id="pa-medal">★</div>
        <div class="txt">ومنتسبو اللجنة البارالمبية العراقية</div>
      </div>
    </div>
""", """
$R .card { display:flex; align-items:center; gap:34px; padding:40px 44px; border-radius:36px; background:linear-gradient(200deg, rgba(231,194,125,0.22), rgba(255,255,255,0.04)); border:2px solid rgba(231,194,125,0.45); }
$R .medal { flex:none; width:110px; height:110px; border-radius:50%; background:var(--sand); color:var(--ground); font-size:64px; display:flex; align-items:center; justify-content:center; box-shadow:0 0 50px rgba(231,194,125,0.6); }
$R .txt { font-weight:800; font-size:48px; line-height:1.35; }
""", """
tl.fromTo($('#pa-vis'), { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.4, ease: 'expo.out' }, 0.35);
tl.fromTo($('#pa-medal'), { scale: 0, rotation: 180 }, { scale: 1, rotation: 0, duration: 0.5, ease: 'back.out(2.2)' }, 0.55);
tl.to([$('#para-top'), $('#pa-vis')], { opacity: 0, duration: 0.12, ease: 'power2.in' }, 3.36);
""", dur=3.5)

# 8. END CARD 16-20 ---------------------------------------------------------
scene("endcard", 5.4, f"""
    <div id="end-ring"></div>
    <div class="stage c" id="end-logo" style="top:300px">{LOGO}</div>
    <div class="stage c" id="end-tag" style="top:580px">
      <div class="tag">{words("أرض سكنية مجانية")}<br/>{hl("لكل عائلة مستحقة.")}</div>
    </div>
    <div class="stage c" id="end-cta" style="top:780px">
      <div class="pill">قدّم عبر المنصة الرسمية</div>
      <div class="office" id="end-office"><span class="ol">التقديم متوفر لدى</span><span class="on">مكتب القيثارة</span></div>
      <div class="caps">قرار مجلس الوزراء رقم 332 لسنة 2026<br/>المحافظات خارج إقليم كردستان</div>
    </div>
    <div id="end-flash"></div>
""", """
$R .logo { display:flex; flex-direction:column; align-items:center; }
$R .pre { font-weight:700; font-size:46px; color:var(--dim); line-height:1.1; }
$R .name { font-weight:900; font-size:150px; line-height:1.0; text-shadow:0 0 60px rgba(31,178,107,0.55); }
$R .tag { font-weight:900; font-size:64px; line-height:1.3; }
$R .pill { display:inline-block; padding:24px 50px; border-radius:90px; background:var(--accent); color:#04150c; font-weight:800; font-size:46px; box-shadow:0 20px 70px rgba(31,178,107,0.45); }
$R .office { display:flex; flex-direction:column; align-items:center; margin:26px auto 0; padding:16px 40px; border-radius:32px; background:rgba(231,194,125,0.12); border:2px solid rgba(231,194,125,0.6); }
$R .ol { font-weight:700; font-size:36px; color:var(--ink); }
$R .on { font-weight:900; font-size:70px; line-height:1.25; color:var(--sand); }
$R .caps { margin-top:22px; font-weight:700; font-size:30px; line-height:1.45; color:var(--dim); }
$R #end-flash { position:absolute; inset:0; background:#fff; }
$R #end-ring { position:absolute; left:65px; top:120px; width:900px; height:900px; border-radius:50%; border:3px solid rgba(127,224,173,0.6); }
""", """
tl.fromTo($('#end-flash'), { opacity: 1 }, { opacity: 0, duration: 0.5, ease: 'power2.out' }, 0);
tl.fromTo($('#end-ring'), { scale: 0.2, opacity: 1 }, { scale: 1.7, opacity: 0, duration: 1.0, ease: 'expo.out' }, 0);
tl.fromTo($('#end-logo'), { scale: 1.4, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.6, ease: 'expo.out' }, 0);
rise('#end-tag .w', 0.35, 0.08);
tl.fromTo($('#end-cta .pill'), { opacity: 0, y: 50, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: 'back.out(2)' }, 0.5);
tl.fromTo($('#end-cta .caps'), { opacity: 0 }, { opacity: 1, duration: 0.3, ease: 'power2.out' }, 2.5);
tl.fromTo($('#end-office'), { opacity: 0, y: 40, scale: 0.85 }, { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: 'back.out(2.2)' }, 2.2);
tl.fromTo([$('#end-logo'), $('#end-tag')], { y: 0 }, { y: -10, duration: 4.8, ease: 'none' }, 0.6);
""")
print("written")
