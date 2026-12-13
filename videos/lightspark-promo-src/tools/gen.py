"""Writes compositions/*.html for the Lightspark promo (one scene per file)."""
import sys, os

OUT = sys.argv[1]

BOLT = '<svg viewBox="0 0 64 96" class="{cls}"><path d="M38 0 L6 54 H30 L22 96 L58 38 H34 Z" fill="currentColor"/></svg>'


def words(text, cls="w"):
    return " ".join(f'<span class="{cls}"><span>{w}</span></span>' for w in text.split(" "))


COMMON_CSS = """
[data-composition-id="{id}"] {{ position:absolute; inset:0; overflow:hidden; background:var(--ground); }}
[data-composition-id="{id}"] .bg {{ position:absolute; inset:-10%;
  background:
    radial-gradient(60% 40% at 50% 46%, rgba(61,107,255,0.28), rgba(61,107,255,0) 70%),
    radial-gradient(circle at 1px 1px, rgba(255,255,255,0.07) 1.5px, transparent 1.6px) 0 0/36px 36px; }}
[data-composition-id="{id}"] .w {{ display:inline-block; overflow:hidden; vertical-align:top; padding:0 0.05em 0.08em; margin:0 -0.05em -0.08em; }}
[data-composition-id="{id}"] .w > span {{ display:inline-block; }}
[data-composition-id="{id}"] .kicker {{ font-family:var(--font-mono); font-size:30px; letter-spacing:0.18em; color:var(--spark); text-transform:uppercase; }}
[data-composition-id="{id}"] .head {{ font-weight:900; font-size:112px; line-height:0.94; letter-spacing:-0.045em; }}
[data-composition-id="{id}"] .head .hl {{ color:var(--accent); }}
[data-composition-id="{id}"] .stage {{ position:absolute; left:140px; right:230px; }}
[data-composition-id="{id}"] .stage.c {{ left:190px; right:230px; text-align:center; }}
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
scene("hook", 2, f"""
    <div class="stage" id="hook-copy" style="top:460px">
      <div class="kicker" id="hook-k">International transfer</div>
      <div class="head" id="hook-h1" style="margin-top:40px">{words("Still waiting")}</div>
      <div class="head dimh" id="hook-h2">{words("3–5 days?")}</div>
    </div>
    <div class="stage" id="hook-ui" style="top:1040px">
      <div class="row"><span class="mono">STATUS</span><span class="mono pend" id="hook-status">PENDING</span></div>
      <div class="track"><div class="fill" id="hook-fill"></div></div>
      <div class="row"><span class="mono">ETA</span><span class="mono" id="hook-eta">72:00:00</span></div>
    </div>
""", """
$R .dimh { color: var(--dim); }
$R .row { display:flex; justify-content:space-between; }
$R .mono { font-family:var(--font-mono); font-size:30px; letter-spacing:0.12em; color:var(--dim); }
$R .pend { color:#ffb547; }
$R .track { height:14px; border-radius:7px; background:rgba(255,255,255,0.08); margin:28px 0; overflow:hidden; }
$R .fill { height:100%; width:100%; background:linear-gradient(90deg,#ffb547,#ff7a45); transform-origin:left center; }
$R .bg { background: radial-gradient(circle at 1px 1px, rgba(255,255,255,0.06) 1.5px, transparent 1.6px) 0 0/36px 36px; }
""", """
tl.fromTo($('#hook-k'), { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.3, ease: 'power3.out' }, 0.02);
rise('#hook-h1 .w', 0.05, 0.12);
rise('#hook-h2 .w', 0.75, 0.1);
tl.fromTo($('#hook-ui'), { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.4, ease: 'power3.out' }, 0.25);
tl.fromTo($('#hook-fill'), { scaleX: 0.02 }, { scaleX: 0.14, duration: 1.6, ease: 'power1.out' }, 0.3);
tl.fromTo($('#hook-h2'), { scale: 1.12, transformOrigin: 'left center' }, { scale: 1, duration: 0.5, ease: 'expo.out' }, 1.35);
tl.to($('#hook-h2'), { color: '#ff7a45', duration: 0.1 }, 1.35);
const eta = { v: 259200 };
tl.to(eta, { v: 259140, duration: 1.9, ease: 'none', onUpdate: () => {
  const s = Math.round(eta.v), h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), ss = s % 60;
  document.querySelector($('#hook-eta')).textContent = [h, m, ss].map(n => String(n).padStart(2, '0')).join(':');
} }, 0.1);
tl.to($('#hook-copy'), { x: -14, duration: 0.04, ease: 'none', yoyo: true, repeat: 3 }, 1.35);
""")

# 2. TURN 2-4 ------------------------------------------------------------
scene("turn", 2, f"""
    <div class="stage c" id="turn-copy" style="top:620px">
      <div class="head big" id="turn-h">{words("Not")}<br/>{words("anymore.")}</div>
    </div>
    <div id="turn-bolt-wrap">{BOLT.format(cls="bolt")}</div>
    <div id="turn-flash"></div>
""", """
$R .big { font-size: 150px; }
$R #turn-bolt-wrap { position:absolute; left:390px; top:560px; width:300px; height:450px; color:var(--ink); opacity:0; }
$R .bolt { width:100%; height:100%; filter: drop-shadow(0 0 40px rgba(143,176,255,0.9)); }
$R #turn-flash { position:absolute; inset:0; background:#fff; opacity:0; }
""", """
tl.fromTo($('#turn-h'), { scale: 1.35 }, { scale: 1, duration: 0.5, ease: 'expo.out' }, 0);
tl.fromTo($('#turn-h .w > span'), { yPercent: 110 }, { yPercent: 0, duration: 0.35, ease: 'expo.out', stagger: 0.12 }, 0);
tl.fromTo($('.bg'), { opacity: 0.2 }, { opacity: 1, duration: 1.8, ease: 'power2.in' }, 0);
tl.to($('#turn-copy'), { scale: 0.86, opacity: 0.0, duration: 0.35, ease: 'power3.in' }, 1.45);
tl.fromTo($('#turn-bolt-wrap'), { opacity: 0, scale: 0.4, rotation: -8 }, { opacity: 1, scale: 1, rotation: 0, duration: 0.3, ease: 'back.out(2)' }, 1.6);
tl.fromTo($('#turn-flash'), { opacity: 0 }, { opacity: 1, duration: 0.1, ease: 'power2.in' }, 1.88);
""")

# 3. LOGO 4-6 ------------------------------------------------------------
LOGO = f'<div class="logo">{BOLT.format(cls="lbolt")}<span class="word">Lightspark</span></div>'
scene("logo", 2, f"""
    <div id="logo-ring"></div>
    <div class="stage c" id="logo-wrap" style="top:700px">{LOGO}</div>
    <div class="stage c" id="logo-sub" style="top:900px">
      <div class="sub">{words("Money that moves", "w")}<br/><span class="w"><span class="hl2">like light.</span></span></div>
    </div>
    <div id="logo-flash"></div>
""", """
$R .logo { display:inline-flex; align-items:center; gap:26px; }
$R .lbolt { width:70px; height:105px; color:var(--accent); filter: drop-shadow(0 0 30px rgba(61,107,255,0.9)); }
$R .word { font-weight:700; font-size:112px; letter-spacing:-0.05em; }
$R .sub { font-weight:600; font-size:54px; line-height:1.15; letter-spacing:-0.02em; color:var(--dim); }
$R .hl2 { color: var(--ink); }
$R #logo-flash { position:absolute; inset:0; background:#fff; }
$R #logo-ring { position:absolute; left:140px; top:380px; width:800px; height:800px; border-radius:50%; border:3px solid rgba(143,176,255,0.7); }
""", """
tl.fromTo($('#logo-flash'), { opacity: 1 }, { opacity: 0, duration: 0.45, ease: 'power2.out' }, 0);
tl.fromTo($('#logo-wrap'), { scale: 1.45, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.55, ease: 'expo.out' }, 0);
tl.fromTo($('#logo-ring'), { scale: 0.2, opacity: 1 }, { scale: 1.6, opacity: 0, duration: 0.9, ease: 'expo.out' }, 0);
tl.fromTo($('.lbolt'), { rotation: -14, scale: 0.6 }, { rotation: 0, scale: 1, duration: 0.6, ease: 'back.out(2.2)' }, 0.02);
rise('#logo-sub .w', 0.3, 0.06);
tl.fromTo($('#logo-wrap'), { y: 0 }, { y: -12, duration: 1.4, ease: 'none' }, 0.55);
""")


# Capability scene shell -------------------------------------------------------
def cap(id_, num, kicker, head_html, visual, css, js):
    body = f"""
    <div class="stage" id="{id_}-top" style="top:300px">
      <div class="kicker" id="{id_}-k"><span class="num">{num}</span> / {kicker}</div>
      <div class="head" id="{id_}-h" style="margin-top:36px">{head_html}</div>
    </div>
{visual}
"""
    shell_css = "$R .num { color: var(--ink); }\n"
    shell_js = f"""
tl.fromTo($('#{id_}-k'), {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: 'power3.out' }}, 0);
tl.fromTo($('#{id_}-top'), {{ scale: 1.06, transformOrigin: 'left top' }}, {{ scale: 1, duration: 0.6, ease: 'expo.out' }}, 0);
rise('#{id_}-h .w', 0.02, 0.07);
"""
    scene(id_, 2, body, shell_css + css, shell_js + js)


# 4. PAYOUTS 6-8 -----------------------------------------------------------
cap("payouts", "01", "Global payouts", f'{words("Pay out")}<br/>{words("worldwide.")}<br/><span class="w"><span class="hl">Instantly.</span></span>', """
    <div class="stage" id="pay-vis" style="top:740px; height:520px">
      <svg viewBox="0 0 710 400" class="arc">
        <path id="pay-path" d="M30 320 C 200 -40, 510 -40, 680 320" fill="none" stroke="rgba(143,176,255,0.85)" stroke-width="5" stroke-linecap="round" pathLength="1"/>
      </svg>
      <div class="node" id="pay-a" style="left:0px"><div class="dot"></div><div class="lab">NEW YORK<br/><b>$1,000 USD</b></div></div>
      <div class="node" id="pay-b" style="right:0px; text-align:right"><div class="dot" style="margin-left:auto"></div><div class="lab">MANILA<br/><b id="pay-amt">₱0</b></div></div>
      <div id="pay-ok" class="ok">✓ SETTLED</div>
    </div>
""", """
$R .arc { position:absolute; left:0; top:0; width:710px; height:400px; }
$R .node { position:absolute; top:290px; width:330px; }
$R .dot { width:60px; height:60px; border-radius:50%; background:var(--accent); box-shadow:0 0 40px rgba(61,107,255,0.9); }
$R .lab { margin-top:24px; font-family:var(--font-mono); font-size:28px; letter-spacing:0.1em; color:var(--dim); line-height:1.5; }
$R .lab b { color:var(--ink); font-family:var(--font-display); font-size:46px; letter-spacing:-0.02em; font-weight:700; }
$R .ok { position:absolute; left:50%; top:120px; margin-left:-170px; width:340px; text-align:center; padding:18px 0; border-radius:60px; background:rgba(61,220,151,0.14); border:2px solid var(--ok); color:var(--ok); font-family:var(--font-mono); font-size:34px; letter-spacing:0.12em; }
""", """
tl.fromTo($('#pay-a'), { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.35, ease: 'expo.out' }, 0.15);
tl.fromTo($('#pay-b'), { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.35, ease: 'expo.out' }, 0.25);
tl.fromTo($('#pay-path'), { attr: { 'stroke-dasharray': '1 1', 'stroke-dashoffset': 1 } }, { attr: { 'stroke-dashoffset': 0 }, duration: 0.6, ease: 'power2.inOut' }, 0.4);
tl.fromTo($('#pay-b .dot'), { scale: 1 }, { scale: 1.5, duration: 0.12, yoyo: true, repeat: 1, ease: 'power2.out' }, 1.0);
const amt = { v: 0 };
tl.to(amt, { v: 57340, duration: 0.5, ease: 'power3.out', onUpdate: () => {
  document.querySelector($('#pay-amt')).textContent = '₱' + Math.round(amt.v).toLocaleString('en-US');
} }, 0.95);
tl.fromTo($('#pay-ok'), { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.35, ease: 'back.out(2.5)' }, 1.05);
""")

# 5. RAILS 8-10 -------------------------------------------------------------
chips = [("USD", "Fiat"), ("USDC", "Stablecoin"), ("BTC", "Bitcoin"), ("MXN", "Local rails")]
chip_html = "\n".join(f'<div class="chip" id="rail-c{i}"><b>{c}</b><span>{l}</span></div>' for i, (c, l) in enumerate(chips))
cap("rails", "02", "One integration", f'{words("One API.")}<br/><span class="w"><span class="hl">Every</span></span> {words("rail.")}', f"""
    <div class="stage" id="rail-vis" style="top:660px">
      {chip_html}
      <div class="code" id="rail-code"><span class="m">POST</span> /grid/transfers <span class="c">→ 200 OK</span></div>
    </div>
""", """
$R .chip { display:flex; align-items:baseline; justify-content:space-between; padding:22px 36px; margin-bottom:18px; border-radius:28px; background:rgba(255,255,255,0.05); border:2px solid rgba(255,255,255,0.1); }
$R .chip b { font-size:60px; font-weight:900; letter-spacing:-0.03em; }
$R .chip span { font-family:var(--font-mono); font-size:30px; color:var(--dim); letter-spacing:0.08em; }
$R #rail-c2 { border-color: var(--accent); background: rgba(61,107,255,0.14); }
$R .code { margin-top:30px; font-family:var(--font-mono); font-size:31px; color:var(--ink); }
$R .code .m { color:var(--spark); }
$R .code .c { color:var(--ok); }
""", """
[0, 1, 2, 3].forEach(i => tl.fromTo($('#rail-c' + i), { opacity: 0, x: i % 2 ? 120 : -120 }, { opacity: 1, x: 0, duration: 0.35, ease: 'expo.out' }, 0.35 + i * 0.18));
tl.fromTo($('#rail-code'), { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.3, ease: 'power3.out' }, 0.95);
""")

# 6. UMA 10-12 --------------------------------------------------------------
cap("uma", "03", "Universal Money Address", f'{words("Pay anyone.")}<br/><span class="w"><span class="hl">Like</span></span> {words("email.")}', """
    <div class="stage" id="uma-vis" style="top:670px">
      <div class="lbl">TO</div>
      <div class="field"><span id="uma-typed"></span><span class="caret" id="uma-caret"></span></div>
      <div class="send" id="uma-send"><span id="uma-btn">Send $250</span></div>
    </div>
""", """
$R .lbl { font-family:var(--font-mono); font-size:30px; color:var(--dim); letter-spacing:0.14em; margin-bottom:18px; }
$R .field { height:150px; border-radius:32px; background:rgba(255,255,255,0.06); border:2px solid rgba(143,176,255,0.5); display:flex; align-items:center; padding:0 40px; font-family:var(--font-mono); font-size:50px; }
$R .caret { display:inline-block; width:5px; height:64px; background:var(--spark); margin-left:6px; }
$R .send { margin-top:40px; height:150px; border-radius:75px; background:var(--accent); display:flex; align-items:center; justify-content:center; font-weight:700; font-size:58px; letter-spacing:-0.02em; box-shadow:0 20px 80px rgba(61,107,255,0.5); }
""", """
const addr = '$ana@wallet.mx';
const typed = { n: 0 };
tl.fromTo($('#uma-vis'), { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.35, ease: 'expo.out' }, 0.2);
tl.to(typed, { n: addr.length, duration: 0.72, ease: 'none', onUpdate: () => {
  document.querySelector($('#uma-typed')).textContent = addr.slice(0, Math.round(typed.n));
} }, 0.35);
tl.fromTo($('#uma-send'), { scale: 1 }, { scale: 0.93, duration: 0.08, yoyo: true, repeat: 1, ease: 'power2.inOut' }, 1.18);
tl.to($('#uma-send'), { backgroundColor: '#3ddc97', boxShadow: '0 20px 80px rgba(61,220,151,0.45)', duration: 0.15 }, 1.35);
tl.set($('#uma-btn'), { textContent: '✓ Sent' }, 1.35);
tl.fromTo($('#uma-btn'), { scale: 1.3 }, { scale: 1, duration: 0.3, ease: 'back.out(3)' }, 1.35);
tl.to($('#uma-caret'), { opacity: 0, duration: 0.01 }, 1.1);
""")

# 7. SPARK 12-14 ------------------------------------------------------------
cap("spark", "04", "Built on Spark", f'{words("Bitcoin.")}<br/><span class="w"><span class="hl">Instant.</span></span><br/>{words("Self-custodial.")}', """
    <div class="stage" id="sp-vis" style="top:730px">
      <div class="card">
        <div class="lbl">WALLET BALANCE</div>
        <div class="bal"><span class="b">₿</span><span id="sp-bal">0.00000000</span></div>
        <div class="bars"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>
      </div>
    </div>
""", """
$R .head { font-size: 100px; }
$R .card { border-radius:40px; padding:46px 50px; background:linear-gradient(140deg, rgba(61,107,255,0.35), rgba(255,255,255,0.04)); border:2px solid rgba(143,176,255,0.35); }
$R .lbl { font-family:var(--font-mono); font-size:28px; letter-spacing:0.14em; color:var(--spark); }
$R .bal { margin-top:20px; font-weight:700; font-size:80px; letter-spacing:-0.03em; font-variant-numeric: tabular-nums; }
$R .bal .b { color:#f7a93b; margin-right:12px; }
$R .bars { display:flex; gap:12px; align-items:flex-end; height:90px; margin-top:24px; }
$R .bars i { flex:1; height:100%; background:var(--accent); border-radius:8px; transform-origin:bottom center; }
""", """
tl.fromTo($('#sp-vis'), { opacity: 0, y: 80 }, { opacity: 1, y: 0, duration: 0.4, ease: 'expo.out' }, 0.3);
const bal = { v: 0 };
tl.to(bal, { v: 0.25, duration: 1.0, ease: 'power2.out', onUpdate: () => {
  document.querySelector($('#sp-bal')).textContent = bal.v.toFixed(8);
} }, 0.5);
tl.fromTo($('.bars i'), { scaleY: 0.05 }, { scaleY: i => 0.25 + 0.075 * i, duration: 0.5, ease: 'expo.out', stagger: 0.05 }, 0.55);
""")

# 8. ALWAYS 14-16 -----------------------------------------------------------
days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN", "24/7"]
day_html = "".join(f'<div class="day" data-layout-allow-safe-zone id="al-d{i}">{d}</div>' for i, d in enumerate(days))
cap("always", "05", "No cut-offs. No borders.", f'{words("Always on.")}', f"""
    <div class="stage" id="al-vis" style="top:520px; height:440px">
      <div class="win">{day_html}</div>
    </div>
    <div class="stage" id="al-foot" style="top:960px">
      <div class="foot">{words("Weekends. Holidays.")}<br/>{words("3 a.m.")}</div>
    </div>
""", """
$R .win { position:relative; width:710px; height:420px; overflow:hidden; }
$R .day { position:absolute; left:0; top:0; width:710px; height:420px; font-weight:900; font-size:250px; letter-spacing:-0.06em; line-height:420px; color:var(--ink); }
$R #al-d7 { color: var(--accent); text-shadow: 0 0 60px rgba(61,107,255,0.7); }
$R .foot { font-weight:600; font-size:56px; line-height:1.15; color:var(--dim); letter-spacing:-0.02em; }
""", """
for (let i = 0; i < 8; i++) {
  const t = 0.25 + i * 0.13;
  tl.fromTo($('#al-d' + i), { yPercent: 100 }, { yPercent: 0, duration: 0.11, ease: 'power2.out' }, t);
  if (i < 7) tl.to($('#al-d' + i), { yPercent: -100, duration: 0.11, ease: 'power2.in' }, t + 0.13);
}
tl.fromTo($('#al-d7'), { scale: 1.25, transformOrigin: 'left center' }, { scale: 1, duration: 0.4, ease: 'expo.out' }, 1.16);
rise('#al-foot .w', 0.45, 0.05);
tl.to([$('#always-top'), $('#al-vis'), $('#al-foot')], { opacity: 0, duration: 0.12, ease: 'power2.in' }, 1.86);
""")

# 9. END CARD 16-20 -----------------------------------------------------------
scene("endcard", 4, f"""
    <div id="end-ring"></div>
    <div class="stage c" id="end-logo" style="top:420px">{LOGO}</div>
    <div class="stage c" id="end-tag" style="top:600px">
      <div class="tag">{words("Move money")}<br/>{words("at the")}<br/><span class="w"><span class="hl">speed of light.</span></span></div>
    </div>
    <div class="stage c" id="end-cta" style="top:1000px">
      <div class="pill">lightspark.com <span class="arr">→</span></div>
      <div class="caps">PAYOUTS · STABLECOINS<br/>BITCOIN · UMA</div>
    </div>
    <div id="end-flash"></div>
""", """
$R .logo { display:inline-flex; align-items:center; gap:22px; }
$R .lbolt { width:64px; height:96px; color:var(--accent); filter: drop-shadow(0 0 30px rgba(61,107,255,0.9)); }
$R .word { font-weight:700; font-size:100px; letter-spacing:-0.05em; }
$R .tag { font-weight:900; font-size:88px; line-height:0.98; letter-spacing:-0.045em; }
$R .tag .hl { color: var(--accent); }
$R .pill { display:inline-block; padding:30px 60px; border-radius:90px; background:var(--ink); color:var(--ground); font-weight:700; font-size:52px; letter-spacing:-0.02em; }
$R .caps { margin-top:44px; font-family:var(--font-mono); font-size:28px; line-height:1.5; letter-spacing:0.16em; color:var(--dim); }
$R #end-flash { position:absolute; inset:0; background:#fff; }
$R #end-ring { position:absolute; left:90px; top:240px; width:900px; height:900px; border-radius:50%; border:3px solid rgba(143,176,255,0.6); }
""", """
tl.fromTo($('#end-flash'), { opacity: 1 }, { opacity: 0, duration: 0.5, ease: 'power2.out' }, 0);
tl.fromTo($('#end-ring'), { scale: 0.2, opacity: 1 }, { scale: 1.7, opacity: 0, duration: 1.0, ease: 'expo.out' }, 0);
tl.fromTo($('#end-logo'), { scale: 1.4, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.6, ease: 'expo.out' }, 0);
tl.fromTo($('.lbolt'), { rotation: -14, scale: 0.6 }, { rotation: 0, scale: 1, duration: 0.6, ease: 'back.out(2.2)' }, 0.02);
rise('#end-tag .w', 0.35, 0.08);
tl.fromTo($('#end-cta .pill'), { opacity: 0, y: 50, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.5, ease: 'back.out(2)' }, 1.5);
tl.fromTo($('#end-cta .caps'), { opacity: 0 }, { opacity: 1, duration: 0.4, ease: 'power2.out' }, 1.7);
tl.fromTo($('.arr'), { x: 0 }, { x: 14, duration: 0.25, yoyo: true, repeat: 3, ease: 'sine.inOut' }, 2.1);
tl.fromTo([$('#end-logo'), $('#end-tag')], { y: 0 }, { y: -10, duration: 3.4, ease: 'none' }, 0.6);
""")
print("written")
