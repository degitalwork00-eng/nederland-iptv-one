# -*- coding: utf-8 -*-
"""
Static site generator for the Netherlands IPTV site (Dutch, nl).
Every brand / domain / price / count / WhatsApp / legal value comes from ../site-config.json.
Change site-config.json, then run:  python3 tools/build.py
Output: static HTML at the repo root (index.html + one folder per page).

Live site: see "live_url" in site-config.json (Vercel, auto-deploys from main). Check it after every push.
"""
import json, os, re, html, urllib.parse, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, "site-config.json"), encoding="utf-8"))

B = C["brand"]
DOMAIN = C["domain"]
BASE = "https://" + DOMAIN
CH = C["channels"]
VOD = C["vod"]
UP = C["uptime"]
CUR = C["currency"]
WA = "".join(ch for ch in str(C["whatsapp"]) if ch.isdigit())
LANG = C.get("language", "nl")
TODAY = datetime.date.today().isoformat()
YEAR = datetime.date.today().year


# ---------------------------------------------------------------- helpers
def esc(t):
    return html.escape(str(t), quote=False).replace('"', "&quot;")


def money(v):
    return CUR + "&nbsp;" + ("%.2f" % v).replace(".", ",")


def money_txt(v):  # plain text (WhatsApp messages, JSON-LD)
    return CUR + " " + ("%.2f" % v).replace(".", ",")


def months_label(m):
    return "1 maand" if m == 1 else "%d maanden" % m


TIERS = []
for _p in C["plans"]:
    if _p["name"] not in TIERS:
        TIERS.append(_p["name"])


def plans(tier):
    return sorted([p for p in C["plans"] if p["name"] == tier], key=lambda p: p["months"])


def plan(tier, months):
    for p in C["plans"]:
        if p["name"] == tier and p["months"] == months:
            return p
    return None


ALL = sorted(C["plans"], key=lambda p: (TIERS.index(p["name"]), p["months"]))
MIN_PRICE = min(p["price"] for p in ALL)
LONGEST = max(ALL, key=lambda p: p["months"])
CHEAPEST_PM = min(ALL, key=lambda p: p["price"] / p["months"])
SHORTEST = min(ALL, key=lambda p: p["months"])
MULTI = C.get("multi_screen_12mo_eur", {})


def wa(msg):
    return "https://wa.me/%s?text=%s" % (WA, urllib.parse.quote(msg))


def wa_plan(p):
    return wa("Hallo, ik wil het abonnement %s %s (%s) bestellen bij %s."
              % (p["name"], months_label(p["months"]), money_txt(p["price"]), B))


WA_TRIAL = wa("Hallo, ik wil graag de gratis proef van 24 uur van %s. Mijn apparaat: " % B)
WA_INFO = wa("Hallo, ik heb een vraag over %s." % B)
WA_LIST = wa("Hallo, kunnen jullie mij de volledige zenderlijst van %s sturen?" % B)
WA_HELP = wa("Hallo, mijn IPTV werkt niet meer. Mijn apparaat en app: ")
WA_ORDER = wa("Hallo, ik wil een abonnement bestellen bij %s. Mijn apparaat: " % B)


def img(pid, alt, cls="", eager=False):
    src = "https://images.unsplash.com/photo-%s?w=1200&q=80" % pid
    return ('<img src="%s" alt="%s" width="1200" height="800"%s%s>'
            % (src, esc(alt), ' class="%s"' % cls if cls else "",
               ' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"'))


# Real Unsplash photos (ids found on unsplash.com), chosen by section topic, dark / cinematic mood
I = {
    "screen_room": "1688678004647-945d5aaf91c1",   # large screen in a dark room, people watching
    "home_split":  "1461151304267-38535e780c79",   # modern living room with a big TV
    "projector":   "1762541693135-fb989de961e1",   # projector beams in an empty cinema
    "auditorium":  "1650475958723-e8d850c26f67",   # people sitting in a dark auditorium
    "stadium":     "1706675780107-7c43cc487928",   # football match in a stadium at night
    "crowd":       "1629217855633-79a6925d6c47",   # people watching a football game in a stadium
    "remote_tv":   "1649731929606-cb8a84d7006e",   # person holding a remote in front of a TV
    "remote_hand": "1584905066893-7d5c142ba4e1",   # hand holding a black remote
    "remote_table":"1538131587570-641359811581",   # remote control in front of a television
    "tv_cabinet":  "1646861039459-fd9e3aabf3fb",   # flat screen TV on a cabinet
    "phone_night": "1510717029971-27681a0e9da9",   # person holding a smartphone at night
    "phone_sil":   "1423784346385-c1d4dac9893a",   # silhouette holding a smartphone
    "android":     "1576176243977-7c62b6472a31",   # man holding an Android smartphone
    "servers":     "1695668548342-c0c1ad479aee",   # rack of servers
    "cables":      "1558494949-ef010cbdcc31",      # network cables
    "datacenter":  "1564457461758-8ff96e439e83",   # server room, blue cables
}

NAV = [
    ("/", "Home"),
    ("/beste-iptv-nederland/", "Beste IPTV"),
    ("/tarieven/", "Tarieven"),
    ("/zenders/", "Zenders"),
    ("/installatie/", "Installatie"),
    ("/proefabonnement/", "Proef"),
    ("/faq/", "FAQ"),
]
LEGAL = [
    ("/colofon/", "Colofon"),
    ("/algemene-voorwaarden/", "Algemene voorwaarden"),
    ("/privacybeleid/", "Privacybeleid"),
    ("/restitutiebeleid/", "Restitutiebeleid"),
]

# Colours live here only. Dutch blue #21468B / red #AE1C28 / orange #FF7F00 (decoration + button with dark text).
CSS = r"""
:root{--bg:#07080b;--bg2:#0c0e14;--card:#12151d;--card2:#171b25;--line:#242a39;--txt:#eef0f5;--mut:#a4abbb;--blue:#21468B;--blue-rgb:33,70,139;--red:#AE1C28;--red-rgb:174,28,40;--orange:#FF7F00;--orange-rgb:255,127,0;--on-orange:#1a0f00;--acc:#FF8A1F;--acc2:#8AA9E0;--ok:#8AA9E0;--r:18px}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{background:var(--bg);color:var(--txt);font:16px/1.65 Inter,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;overflow-x:hidden}
img{max-width:100%;display:block}
a{color:var(--acc2);text-decoration:none}a:hover{text-decoration:underline}
h1,h2,h3{font-family:Sora,Inter,system-ui,sans-serif;line-height:1.15;letter-spacing:-.02em}
h1{font-size:clamp(2rem,5.4vw,3.6rem);font-weight:800}
h2{font-size:clamp(1.6rem,3.6vw,2.4rem);font-weight:750;margin-bottom:.6em}
h3{font-size:1.15rem;font-weight:700;margin-bottom:.4em}
p+p{margin-top:.8em}
.wrap{width:100%;max-width:1160px;margin:0 auto;padding:0 20px}
.sec{padding:76px 0}.sec.alt{background:var(--bg2)}
.kicker{display:inline-block;color:var(--acc);font-weight:700;font-size:.8rem;letter-spacing:.14em;text-transform:uppercase;margin-bottom:.8em}
.lead{color:var(--mut);font-size:1.08rem;max-width:760px}
.mut{color:var(--mut)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:.5em;padding:.9em 1.4em;border-radius:999px;font-weight:700;border:1px solid transparent;transition:transform .15s,box-shadow .15s,background .15s;text-decoration:none!important;text-align:center}
.btn:hover{transform:translateY(-2px)}
.btn-p,.btn-wa{background:var(--orange);color:var(--on-orange);box-shadow:0 10px 30px -10px rgba(var(--orange-rgb),.6)}
.btn-s{background:var(--blue);color:#fff;box-shadow:0 10px 30px -10px rgba(var(--blue-rgb),.8)}
.btn-g{background:rgba(255,255,255,.06);border-color:var(--line);color:var(--txt)}
.btns{display:flex;flex-wrap:wrap;gap:12px;margin-top:26px}
/* header */
.hd{position:sticky;top:0;z-index:50;background:rgba(7,8,11,.84);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}
.hd .wrap{display:flex;align-items:center;justify-content:space-between;height:66px;gap:16px}
.logo{font-family:Sora,sans-serif;font-weight:800;font-size:1.12rem;color:var(--txt)!important;white-space:nowrap;text-decoration:none!important}
.logo span{color:var(--orange)}
.nav{display:flex;gap:2px;align-items:center}
.nav a{color:var(--mut);padding:8px 11px;border-radius:10px;font-weight:600;font-size:.93rem;text-decoration:none}
.nav a:hover,.nav a[aria-current]{color:var(--txt);background:rgba(255,255,255,.06)}
.nav .btn{padding:.6em 1.1em;margin-left:8px;color:var(--on-orange)}
.nav .btn:hover{background:var(--orange)}
.burger{display:none;background:none;border:1px solid var(--line);color:var(--txt);border-radius:10px;width:44px;height:40px;font-size:1.2rem;cursor:pointer}
@media(max-width:1100px){.burger{display:block}.nav{position:absolute;top:67px;left:0;right:0;flex-direction:column;align-items:stretch;background:#0a0c11;border-bottom:1px solid var(--line);padding:12px 20px 20px;display:none}.nav.open{display:flex}.nav a{padding:12px}.nav .btn{margin:8px 0 0}}
/* hero */
.hero{position:relative;min-height:min(86vh,760px);display:flex;align-items:flex-end;overflow:hidden;isolation:isolate}
.hero>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2;filter:saturate(.9) brightness(.6)}
.hero::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,rgba(7,8,11,.4) 0%,rgba(7,8,11,.62) 45%,var(--bg) 100%),radial-gradient(80% 60% at 15% 80%,rgba(var(--blue-rgb),.28),transparent 70%)}
.hero .wrap{padding-top:120px;padding-bottom:64px}
.hero p.lead{color:#d3d7e0;margin-top:18px}
.hero.sm{min-height:min(62vh,560px)}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-top:38px;max-width:880px}
.stat{background:rgba(18,21,29,.78);border:1px solid var(--line);border-radius:14px;padding:14px 16px;backdrop-filter:blur(6px)}
.stat b{display:block;font-family:Sora,sans-serif;font-size:1.45rem;color:#fff}
.stat span{color:var(--mut);font-size:.86rem}
@media(max-width:700px){.stats{grid-template-columns:repeat(2,1fr)}}
/* grids & cards */
.g2{display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:center}
.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.g4{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
@media(max-width:900px){.g2{grid-template-columns:1fr;gap:28px}.g3{grid-template-columns:1fr}.g4{grid-template-columns:repeat(2,1fr)}}
@media(max-width:480px){.g4{grid-template-columns:1fr}}
.g2>*,.g3>*,.g4>*{min-width:0}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:24px}
.card p{color:var(--mut)}
a.card{color:var(--txt);text-decoration:none;transition:border-color .15s}a.card:hover{border-color:var(--acc2);text-decoration:none}
.ico{width:44px;height:44px;border-radius:12px;display:grid;place-items:center;background:rgba(var(--orange-rgb),.14);color:var(--acc);font-size:1.3rem;margin-bottom:14px}
.ph{border-radius:var(--r);overflow:hidden;border:1px solid var(--line);aspect-ratio:16/10;background:var(--card)}
.ph img{width:100%;height:100%;object-fit:cover;filter:brightness(.85) saturate(.95)}
.list{list-style:none;margin-top:16px}
.list li{padding-left:28px;position:relative;margin:.5em 0;color:var(--mut)}
.list li::before{content:"✓";position:absolute;left:0;color:var(--ok);font-weight:800}
/* pricing */
.tier-h{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:8px;margin:34px 0 14px}
.tier-h h3{font-size:1.35rem;margin:0}
.prices{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.pc{position:relative;background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:26px 22px;display:flex;flex-direction:column}
.pc.hl{border-color:var(--orange);background:linear-gradient(180deg,rgba(var(--orange-rgb),.12),var(--card) 60%)}
.pc .tag{position:absolute;top:-12px;left:22px;background:var(--red);color:#fff;font-size:.74rem;font-weight:800;padding:4px 10px;border-radius:999px;text-transform:uppercase;letter-spacing:.06em}
.pc .dur{color:var(--mut);font-weight:600}
.pc .amt{font-family:Sora,sans-serif;font-size:2.1rem;font-weight:800;margin:6px 0 2px}
.pc .pm{color:var(--acc2);font-weight:600;font-size:.92rem}
.pc ul{list-style:none;margin:16px 0 20px;flex:1}
.pc li{color:var(--mut);font-size:.93rem;padding:4px 0 4px 22px;position:relative}
.pc li::before{content:"✓";position:absolute;left:0;color:var(--ok)}
.pc .btn{width:100%}
/* tables */
.tw{overflow-x:auto;border:1px solid var(--line);border-radius:var(--r);-webkit-overflow-scrolling:touch}
table{width:100%;border-collapse:collapse;min-width:520px}
th,td{padding:14px 16px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
th{background:var(--card2);font-family:Sora,sans-serif;font-size:.92rem}
td{color:var(--mut)}tr:last-child td{border-bottom:0}
td b{color:var(--txt)}
/* steps */
.steps{counter-reset:s;display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.step{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:26px}
.step::before{counter-increment:s;content:counter(s);display:grid;place-items:center;width:42px;height:42px;border-radius:50%;background:var(--blue);color:#fff;font-weight:800;font-family:Sora,sans-serif;margin-bottom:14px}
.step p{color:var(--mut)}
@media(max-width:900px){.steps{grid-template-columns:1fr}}
/* devices / pills */
.dev{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px}
.dev span,.dev a{background:var(--card);border:1px solid var(--line);border-radius:999px;padding:8px 14px;font-weight:600;font-size:.92rem}
.dev a{color:var(--txt);text-decoration:none;transition:border-color .15s,background .15s}.dev a:hover{border-color:var(--acc2);background:var(--card2);text-decoration:none}
.anchor{scroll-margin-top:84px}
.dev a.dl{display:inline-flex;align-items:center;gap:8px}.dev a.dl small{font-size:.68rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--acc2)}
.dev a.dl small::before{content:"↓ "}
.ol{margin:12px 0 0 1.2em;color:var(--mut)}.ol li{margin:.45em 0;padding-left:4px}
/* reviews */
.rv{border:1px dashed var(--line);border-radius:var(--r);padding:26px;color:var(--mut);background:rgba(255,255,255,.015);min-height:120px;display:flex;align-items:center;justify-content:center;text-align:center;font-size:.95rem}
/* faq */
.faq{max-width:860px}
.faq details{background:var(--card);border:1px solid var(--line);border-radius:14px;margin-bottom:10px;overflow:hidden}
.faq summary{cursor:pointer;padding:18px 52px 18px 20px;font-weight:700;list-style:none;position:relative}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";position:absolute;right:20px;top:50%;transform:translateY(-50%);font-size:1.4rem;color:var(--acc2)}
.faq details[open] summary::after{content:"–"}
.faq .ans{padding:0 20px 20px;color:var(--mut)}
/* cta band */
.cta{position:relative;overflow:hidden;border-radius:24px;border:1px solid var(--line);isolation:isolate;padding:56px 36px}
.cta>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2;filter:brightness(.4)}
.cta::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(90deg,rgba(7,8,11,.93),rgba(7,8,11,.5))}
.cta p{color:#d3d7e0;max-width:620px}
@media(max-width:600px){.cta{padding:40px 22px}}
.prose{max-width:820px}
.prose h2{margin-top:1.6em}.prose h3{margin-top:1.3em}
.prose>h2:first-child,.prose>.kicker+h2{margin-top:0}
.prose p,.prose li{color:var(--mut)}
.prose ul,.prose ol{margin:.8em 0 .8em 1.3em}
.note{border-left:3px solid var(--orange);background:rgba(var(--orange-rgb),.08);padding:14px 18px;border-radius:0 12px 12px 0;color:var(--mut);margin-top:18px}
.crumb{font-size:.86rem;color:var(--mut);margin-bottom:14px}.crumb a{color:var(--mut)}
.todo{color:var(--acc);font-weight:700}
/* footer */
.ft{position:relative;padding:56px 0 30px;background:#05060a;border-top:1px solid var(--line)}
.ft .cols{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:30px}
.ft h3{font-family:Sora,sans-serif;font-size:1rem;font-weight:700;line-height:1.65;letter-spacing:normal;margin:0 0 12px}
.ft a{display:block;color:var(--mut);padding:3px 0}
.ft a.btn-ft{display:inline-flex;padding:.9em 1.4em;background:#25D366;color:#052e16;font-weight:700;transform:none;text-decoration:none}
.ft a.btn-ft:hover{transform:none;filter:brightness(1.06);text-decoration:none}
.ft p{color:var(--mut);font-size:.93rem}
.ft .bar{display:flex;flex-wrap:wrap;gap:10px 22px;border-top:1px solid var(--line);margin-top:34px;padding-top:20px;color:var(--mut);font-size:.85rem}
@media(max-width:800px){.ft .cols{grid-template-columns:1fr}}
.wa-f{position:fixed;right:18px;bottom:18px;z-index:60;width:58px;height:58px;border-radius:50%;background:#1faa59;display:grid;place-items:center;box-shadow:0 10px 30px -8px rgba(0,0,0,.6)}
.wa-f svg{width:30px;height:30px;fill:#fff}
"""

# Homepage-only CSS (animated split hero). Included only when the body contains class="hero fx
FX_CSS = r"""
.hero.fx>img{transform-origin:60% 45%;animation:kb 40s ease-in-out infinite alternate;will-change:transform}
@keyframes kb{from{transform:scale(1)}to{transform:scale(1.14) translate(-1.5%,-1%)}}
.hero.fx .fu{animation:fu .9s cubic-bezier(.2,.7,.2,1) both}
.hero.fx .d0{animation-delay:.1s}.hero.fx .d1{animation-delay:.25s}.hero.fx .d2{animation-delay:.55s}.hero.fx .d3{animation-delay:.85s}.hero.fx .d4{animation-delay:1.15s}
@keyframes fu{from{opacity:0;transform:translateY(26px)}to{opacity:1;transform:none}}
.live{display:inline-flex;align-items:center;gap:8px;margin-bottom:18px;padding:6px 13px 6px 11px;border-radius:999px;background:rgba(7,8,11,.6);border:1px solid rgba(255,255,255,.14);backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);font-size:.74rem;font-weight:800;letter-spacing:.16em;color:#fff}
.live i{position:relative;width:8px;height:8px;border-radius:50%;background:var(--orange)}
.live i::after{content:"";position:absolute;inset:0;border-radius:50%;background:var(--orange);animation:ping 1.6s ease-out infinite}
@keyframes ping{from{transform:scale(1);opacity:.75}to{transform:scale(3);opacity:0}}
.hero.fx .stat b{font-variant-numeric:tabular-nums}
.mq{position:absolute;left:0;right:0;bottom:0;overflow:hidden;border-top:1px solid rgba(255,255,255,.08);background:rgba(7,8,11,.6);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);-webkit-mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent);mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent)}
.mq-t{display:flex;width:max-content;animation:mq 38s linear infinite}
.mq-t span{flex:none;padding:15px 0;font-family:Sora,Inter,sans-serif;font-weight:700;font-size:.92rem;letter-spacing:.06em;text-transform:uppercase;color:#d7dbe4;white-space:nowrap}
.mq-t b{color:var(--acc);margin:0 22px;font-weight:800}
@keyframes mq{to{transform:translateX(-50%)}}
@media(max-width:600px){.mq-t span{font-size:.8rem;padding:12px 0}.mq-t b{margin:0 14px}}
.hero.split{min-height:0;display:block;overflow:hidden}
.hero.split::after{background:radial-gradient(55% 60% at 8% 30%,rgba(var(--blue-rgb),.3),transparent 70%),radial-gradient(45% 55% at 95% 70%,rgba(var(--orange-rgb),.12),transparent 70%)}
.hero.split .wrap.hs{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,.95fr);gap:56px;align-items:center;padding-top:72px;padding-bottom:112px}
.hero.split h1{font-size:clamp(2rem,4vw,3.25rem)}
.hero.split .stats{grid-template-columns:repeat(4,minmax(0,1fr));max-width:none}
.hs-fig{position:relative;margin:0;border-radius:24px;overflow:hidden;aspect-ratio:4/3;background:var(--card);border:1px solid var(--line);box-shadow:0 40px 90px -30px rgba(0,0,0,.85),0 18px 40px -24px rgba(var(--blue-rgb),.6)}
.hs-fig img{width:100%;height:100%;object-fit:cover;transform-origin:55% 50%;animation:kb 40s ease-in-out infinite alternate;will-change:transform}
.live-f{position:absolute;top:16px;left:16px;margin:0;z-index:1}
@media(max-width:1100px){.hero.split .stats{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:900px){.hero.split .wrap.hs{grid-template-columns:minmax(0,1fr);gap:0;padding-top:56px;padding-bottom:96px}.hero.split::after{display:none}.hero.split .hs-fig{position:absolute;inset:0;z-index:-1;aspect-ratio:auto;border:0;border-radius:0;box-shadow:none}.hero.split .hs-fig::after{content:"";position:absolute;inset:0;z-index:0;background:linear-gradient(180deg,rgba(7,8,11,.66) 0%,rgba(7,8,11,.76) 35%,rgba(7,8,11,.88) 65%,rgba(7,8,11,.96) 88%,var(--bg) 100%),radial-gradient(70% 45% at 0% 20%,rgba(var(--blue-rgb),.3),transparent 70%)}.hero.split .live-f{left:auto;right:16px;top:14px;z-index:1}}
@media(prefers-reduced-motion:reduce){.hero.fx>img,.hs-fig img,.hero.fx .fu,.live i::after,.mq-t{animation:none!important}.hero.fx .fu{opacity:1;transform:none}}
"""

JS_COUNT = "(function(){var h=document.querySelector('.hero.fx');if(!h||!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches)return;var e=h.querySelectorAll('[data-n]');e.forEach(function(x){x.textContent='0'+x.dataset.s});var io=new IntersectionObserver(function(en){if(!en[0].isIntersecting)return;io.disconnect();setTimeout(function(){var t0=performance.now(),D=1800;function f(t){var p=Math.min((t-t0)/D,1),k=1-Math.pow(1-p,3);e.forEach(function(x){x.textContent=Math.round(k*x.dataset.n)+x.dataset.s});if(p<1)requestAnimationFrame(f)}requestAnimationFrame(f)},1100)},{threshold:.25});io.observe(h)})();"
JS = "document.querySelector('.burger').addEventListener('click',function(){var n=document.querySelector('.nav');n.classList.toggle('open');this.setAttribute('aria-expanded',n.classList.contains('open'))});"

WA_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38a9.9 9.9 0 0 0 4.74 1.21h.01c5.46 0 9.91-4.45 9.91-9.91A9.85 9.85 0 0 0 12.04 2zm5.8 14.13c-.24.68-1.42 1.3-1.95 1.35-.5.05-.97.23-3.27-.68-2.77-1.09-4.52-3.92-4.66-4.1-.13-.18-1.11-1.48-1.11-2.82s.7-2 .95-2.27c.25-.27.54-.34.72-.34h.52c.17 0 .39-.06.61.47.24.56.8 1.94.87 2.08.07.14.11.3.02.48-.09.18-.14.3-.27.46-.14.16-.29.36-.41.48-.14.14-.28.29-.12.56.16.27.71 1.17 1.52 1.9 1.05.93 1.93 1.22 2.2 1.36.27.14.43.11.59-.07.16-.18.68-.79.86-1.07.18-.27.36-.23.61-.14.25.09 1.59.75 1.86.89.27.14.45.2.52.32.07.11.07.66-.17 1.34z"/></svg>')


# ---------------------------------------------------------------- shared sections
def trust():
    return '''<section class="sec alt"><div class="wrap">
<span class="kicker">Transparant</span>
<h2>Een abonnement zonder verrassingen</h2>
<div class="g3" style="margin-top:26px">
<div class="card"><div class="ico" aria-hidden="true">✕</div><h3>Geen contract</h3><p>Je kiest een looptijd en betaalt één keer. Er is niets om op te zeggen.</p></div>
<div class="card"><div class="ico" aria-hidden="true">€</div><h3>Geen verborgen kosten</h3><p>De prijs die je ziet, is de prijs die je betaalt. Geen activatiekosten en geen toeslag bij het bestellen.</p></div>
<div class="card"><div class="ico" aria-hidden="true">↻</div><h3>Geen automatische verlenging</h3><p>Aan het einde van je looptijd stopt het abonnement vanzelf. Je verlengt alleen als jij dat wilt.</p></div>
</div></div></section>'''


def price_card(p, best=False):
    pm = p["price"] / p["months"]
    feats = ["1 scherm", "%s zenders" % CH, "%s films en series" % VOD, "Geen automatische verlenging"]
    li = "".join("<li>%s</li>" % f for f in feats)
    tag = '<span class="tag">Laagste prijs per maand</span>' if best else ""
    pmtxt = "dat is %s per maand" % money(pm) if p["months"] > 1 else "eenmalige betaling"
    return f'''<div class="pc{' hl' if best else ''}">{tag}
<div class="dur">{p["name"]} · {months_label(p["months"])}</div>
<div class="amt">{money(p["price"])}</div><div class="pm">{pmtxt}</div>
<ul>{li}</ul>
<a class="btn {'btn-p' if best else 'btn-g'}" href="{wa_plan(p)}" target="_blank" rel="noopener">Bestellen via WhatsApp</a></div>'''


def pricing(title="Onze IPTV abonnementen", intro=None, sid="prijzen"):
    intro = intro or ("Eén pakket, meerdere looptijden. Onder elke prijs zie je wat je per maand betaalt: "
                      "hoe langer de looptijd, hoe lager de prijs per maand.")
    out = [f'<section class="sec" id="{sid}"><div class="wrap"><span class="kicker">Prijzen</span><h2>{title}</h2><p class="lead">{intro}</p>']
    for t in TIERS:
        ps = plans(t)
        best = min(ps, key=lambda p: p["price"] / p["months"])
        out.append(f'<div class="tier-h"><h3>{t}</h3><span class="mut">vanaf {money(min(x["price"] for x in ps))}</span></div><div class="prices">')
        out += [price_card(p, p is best) for p in ps]
        out.append("</div>")
    out.append(f'<p class="note">Eerst testen? De proef van 24&nbsp;uur is gratis en zonder creditcard, aan te vragen via WhatsApp: <a href="{WA_TRIAL}" target="_blank" rel="noopener">gratis proef aanvragen</a>.</p>')
    out.append("</div></section>")
    return "".join(out)


def multi_table():
    if not MULTI:
        return ""
    rows = "".join(
        f'<tr><td><b>{k} schermen</b></td><td>12 maanden</td><td><b>{money(v)}</b></td><td>{money(v / 12)} per maand</td>'
        f'<td><a href="{wa("Hallo, ik wil het abonnement voor %s schermen, 12 maanden (%s) bestellen bij %s." % (k, money_txt(v), B))}" target="_blank" rel="noopener">Bestellen</a></td></tr>'
        for k, v in sorted(MULTI.items(), key=lambda kv: int(kv[0])))
    return f'''<section class="sec alt" id="meerdere-schermen"><div class="wrap">
<span class="kicker">Meerdere schermen</span><h2>Op meerdere tv's tegelijk kijken</h2>
<p class="lead">Wil je in huis op meerdere apparaten tegelijk kijken? Kies dan een abonnement voor meerdere schermen, met een looptijd van 12 maanden.</p>
<div class="tw" style="margin-top:24px"><table><thead><tr><th>Schermen</th><th>Looptijd</th><th>Prijs</th><th>Per maand</th><th>Bestellen</th></tr></thead><tbody>{rows}</tbody></table></div>
</div></section>'''


DEVICES = [("smart-tv-samsung", "Samsung Smart TV"), ("smart-tv-lg", "LG Smart TV"), ("android-box", "Android box"),
           ("android-tv", "Android TV"), ("fire-tv-stick", "Fire TV Stick"), ("iphone-ipad", "iPhone en iPad"),
           ("android-smartphone", "Android-smartphone"), ("pc-mac", "Windows-pc en Mac")]


def devices(pid="tv_cabinet", alt="Flatscreen-tv op een tv-meubel, klaar voor IPTV", links=True):
    if links:
        pills = "".join('<a href="/apparaten/#%s">%s</a>' % (a, n) for a, n in DEVICES)
    else:
        pills = "".join("<span>%s</span>" % n for a, n in DEVICES)
    return f'''<section class="sec"><div class="wrap g2">
<div><span class="kicker">Apparaten</span><h2>Op al je schermen</h2>
<p class="lead">Smart TV, Android box, Fire TV Stick, smartphone, tablet of computer: je hebt alleen een IPTV-app en je inloggegevens nodig.</p>
<div class="dev">{pills}</div>
<div class="btns"><a class="btn btn-g" href="/installatie/">Bekijk de installatiegids</a></div></div>
<div class="ph">{img(I[pid], alt)}</div>
</div></section>'''


def steps():
    return f'''<section class="sec alt"><div class="wrap">
<span class="kicker">Bestellen</span><h2>Klaar in 3 stappen</h2>
<div class="steps" style="margin-top:26px">
<div class="step"><h3>Stuur ons een WhatsApp</h3><p>Kies je looptijd en klik op „Bestellen via WhatsApp”: het bericht staat al voor je klaar.</p></div>
<div class="step"><h3>Ontvang je inloggegevens</h3><p>Je krijgt je gegevens via WhatsApp, met hulp om ze in je app in te voeren.</p></div>
<div class="step"><h3>Kijken maar</h3><p>Open je IPTV-app, voer je gegevens in en kijk naar zenders, films en series.</p></div>
</div>
<div class="btns"><a class="btn btn-wa" href="{WA_INFO}" target="_blank" rel="noopener">Stuur een WhatsApp</a></div>
</div></section>'''


def trial(pid="phone_night", alt="Persoon met een smartphone in het donker, om een gratis IPTV-proef aan te vragen",
          title="24 uur gratis testen", text=None):
    text = text or ("Proef van 24&nbsp;uur, gratis en zonder creditcard. Stuur ons via WhatsApp welk apparaat je gebruikt "
                    "en test de kwaliteit thuis, op je eigen internetverbinding.")
    return f'''<section class="sec"><div class="wrap"><div class="cta">{img(I[pid], alt)}
<span class="kicker">Gratis proef</span><h2>{title}</h2>
<p>{text}</p>
<div class="btns"><a class="btn btn-wa" href="{WA_TRIAL}" target="_blank" rel="noopener">Vraag je proef van 24 uur aan</a><a class="btn btn-g" href="/proefabonnement/">Hoe werkt de proef?</a></div>
</div></div></section>'''


# Real customer reviews ONLY, word for word, from the customer's own messages (none received yet for this site).
# Name = first name (+ last-name initial only if visible). Stars/date only if visible in the source.
REVIEWS_HOME = []


def review_card(r):
    stars = ('<div style="color:var(--acc);letter-spacing:2px;margin-bottom:8px" aria-label="%d van 5">%s</div>'
             % (r["stars"], "★" * r["stars"])) if r.get("stars") else ""
    txt = "<br>".join(esc(x) for x in r["lines"])
    date = " · %s" % esc(r["date"]) if r.get("date") else ""
    return ('<figure class="card" style="display:flex;flex-direction:column;justify-content:space-between;gap:16px;margin:0">' + stars
            + '<blockquote style="font-size:1.08rem;line-height:1.6;color:var(--txt)">“' + txt + '”</blockquote>'
            + '<figcaption style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px"><b>' + esc(r["name"]) + '</b>'
            + '<span style="font-size:.8rem;font-weight:700;color:var(--ok)">✓ Geverifieerde klantreview' + date + '</span></figcaption></figure>')


PLACEHOLDER = '<!-- REVIEW PLACEHOLDER %d: real customer review goes here -->\n<div class="rv">Plaats gereserveerd voor een geverifieerde klantreview</div>'


def reviews(h2="Ervaringen van klanten", items=()):
    # Never invent reviews, names or scores. Empty slots stay as placeholders.
    cards = [review_card(r) for r in list(items)[:6]]
    while len(cards) < 3:
        cards.append(PLACEHOLDER % (len(cards) + 1))
    return ('<section class="sec alt" id="reviews"><div class="wrap">\n'
            '<span class="kicker">Reviews</span><h2>' + h2 + '</h2>\n'
            '<p class="lead">Hier publiceren we alleen reviews van echte klanten.</p>\n'
            '<div class="g3" style="margin-top:24px">\n' + "\n".join(cards) + '\n</div></div></section>')


def faq(items, title="Veelgestelde vragen", kicker="FAQ"):
    q = "".join(f'<details><summary>{esc(a)}</summary><div class="ans">{b}</div></details>' for a, b in items)
    return f'<section class="sec" id="faq"><div class="wrap"><span class="kicker">{kicker}</span><h2>{title}</h2><div class="faq" style="margin-top:22px">{q}</div></div></section>'


def strip_tags(s):
    return re.sub(r"<[^>]+>", "", s).replace("&nbsp;", " ")


def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": a,
                            "acceptedAnswer": {"@type": "Answer", "text": strip_tags(b)}} for a, b in items]}


def crumbs_ld(path, name):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": BASE + "/"},
        {"@type": "ListItem", "position": 2, "name": name, "item": BASE + path}]}


def cu(v):
    """Wrap a stat value for the count-up: the final value stays in the HTML (no-JS / reduced motion)."""
    raw = v.replace("&nbsp;", " ")
    m = re.match(r"(\d+)(.*)", raw)
    if not m:
        return "<b>%s</b>" % v
    return '<b data-n="%s" data-s="%s">%s</b>' % (m.group(1), m.group(2), v)


MARQUEE = ["Live tv", "Sport", "Films", "Series", "Nieuws", "Kids", "Documentaires"]


def hero(pid, alt, h1, lead, crumb=None, small=True, stats=False, ctas=True, fx=False):
    if fx:
        items = "".join("<span>%s<b>•</b></span>" % m for m in MARQUEE)
        st = (f'<div class="stats fu d4"><div class="stat">{cu(CH)}<span>zenders</span></div><div class="stat">{cu(VOD)}<span>films en series</span></div>'
              f'<div class="stat">{cu(UP)}<span>beschikbaarheid</span></div><div class="stat">{cu("24&nbsp;uur")}<span>gratis proef</span></div></div>') if stats else ""
        bt = f'''<div class="btns fu d3"><a class="btn btn-s" href="/tarieven/">Bekijk de prijzen</a><a class="btn btn-wa" href="{WA_TRIAL}" target="_blank" rel="noopener">24 uur gratis testen</a></div>''' if ctas else ""
        return ('<section class="hero fx split"><div class="wrap hs">'
                '<div class="hs-txt"><span class="live fu d0"><i></i>LIVE</span>'
                f'<h1 class="fu d1">{h1}</h1><p class="lead fu d2">{lead}</p>{bt}{st}</div>'
                f'<figure class="hs-fig fu d2">{img(I[pid], alt, eager=True)}<span class="live live-f"><i></i>LIVE</span></figure>'
                '</div>'
                f'<div class="mq" aria-hidden="true"><div class="mq-t">{items}{items}{items}{items}</div></div></section>')
    st = ""
    if stats:
        st = f'''<div class="stats"><div class="stat"><b>{CH}</b><span>zenders</span></div><div class="stat"><b>{VOD}</b><span>films en series</span></div><div class="stat"><b>{UP}</b><span>beschikbaarheid</span></div><div class="stat"><b>24&nbsp;uur</b><span>gratis proef</span></div></div>'''
    cr = f'<nav class="crumb" aria-label="Kruimelpad"><a href="/">Home</a> › {crumb}</nav>' if crumb else ""
    bt = f'''<div class="btns"><a class="btn btn-s" href="{'#prijzen' if crumb == 'Tarieven' else '/tarieven/'}">Bekijk de prijzen</a><a class="btn btn-wa" href="{WA_TRIAL}" target="_blank" rel="noopener">24 uur gratis testen</a></div>''' if ctas else ""
    return f'''<section class="hero{' sm' if small else ''}">{img(I[pid], alt, eager=True)}<div class="wrap">{cr}<h1>{h1}</h1><p class="lead">{lead}</p>{bt}{st}</div></section>'''


def page(path, title, desc, body, ld=(), og_img="screen_room"):
    nav = "".join(f'<a href="{u}"{" aria-current=\"page\"" if u == path else ""}>{n}</a>' for u, n in NAV)
    fnav = "".join(f'<a href="{u}">{n}</a>' for u, n in NAV if u != "/")
    flegal = "".join(f'<a href="{u}">{n}</a>' for u, n in LEGAL)
    lds = "".join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld)
    fx = 'class="hero fx' in body
    return f'''<!DOCTYPE html>
<html lang="{LANG}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}{path}">
<meta name="robots" content="index,follow">
<meta property="og:type" content="website">
<meta property="og:locale" content="nl_NL">
<meta property="og:site_name" content="{esc(B)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:image" content="https://images.unsplash.com/photo-{I[og_img]}?w=1200&amp;q=80">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#07080b">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="preconnect" href="https://images.unsplash.com">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&amp;family=Sora:wght@700;800&amp;display=swap" rel="stylesheet">
<style>{CSS}{FX_CSS if fx else ""}</style>
{lds}
</head>
<body>
<header class="hd"><div class="wrap"><a class="logo" href="/">{esc(B)}<span>.</span></a>
<button class="burger" aria-label="Menu" aria-expanded="false">☰</button>
<nav class="nav" aria-label="Hoofdmenu">{nav}<a class="btn btn-p" href="{WA_TRIAL}" target="_blank" rel="noopener">Gratis proef 24 uur</a></nav></div></header>
<main>
{body}
</main>
<footer class="ft"><div class="wrap"><div class="cols">
<div><a class="logo" href="/">{esc(B)}<span>.</span></a><p style="margin-top:12px">IPTV-abonnement voor Nederland: {CH} zenders, {VOD} films en series en een gratis proef van 24&nbsp;uur via WhatsApp. Geen contract, geen verborgen kosten, geen automatische verlenging.</p>
<div class="btns"><a class="btn btn-ft" href="{WA_INFO}" target="_blank" rel="noopener">WhatsApp</a></div></div>
<div><h3>De site</h3>{fnav}<a href="/apparaten/">Apparaten en IPTV box</a></div>
<div><h3>Juridisch</h3>{flegal}</div>
</div>
<div class="bar"><span>© {YEAR} {esc(B)}</span><span>Eenmalige betaling</span><span>Geen automatische verlenging</span><span>Beschikbaarheid {UP}</span></div>
</div></footer>
<a class="wa-f" href="{WA_INFO}" target="_blank" rel="noopener" aria-label="Neem contact op met {esc(B)} via WhatsApp">{WA_SVG}</a>
<script>{JS}{JS_COUNT if fx else ""}</script>
</body>
</html>'''


PAGES = []


def write(path, html_text):
    d = os.path.join(ROOT, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html_text)
    PAGES.append(path)


def section(inner, alt=False, sid=None):
    return f'<section class="sec{" alt" if alt else ""}"{" id=%s" % chr(34) + sid + chr(34) if sid else ""}><div class="wrap">{inner}</div></section>'


def split(text_html, pid, alt_txt, alt=False, img_first=False):
    a, b = f'<div class="prose">{text_html}</div>', f'<div class="ph">{img(I[pid], alt_txt)}</div>'
    return f'<section class="sec{" alt" if alt else ""}"><div class="wrap g2">{b + a if img_first else a + b}</div></section>'




L12 = LONGEST
L1 = SHORTEST

# ================================================================ HOME  (seed: iptv nederland — owner chose generic use of "iptv totaal" only, 2026-12-02)
home_faq = [
    (f"Wat is {B}?",
     f"{B} is een IPTV-dienst voor Nederland: je kijkt {CH} zenders en {VOD} films en series via je internetverbinding, op je tv, Android box, smartphone of computer."),
    ("Kan ik eerst testen voordat ik betaal?",
     f"Ja. Vraag via WhatsApp de gratis proef van 24&nbsp;uur aan, zonder creditcard. Zo test je de zenders en de beeldkwaliteit thuis. Lees meer over het <a href=\"/proefabonnement/\">IPTV proefabonnement</a>."),
    ("Zit er een contract of automatische verlenging aan?",
     "Nee. Je betaalt één keer voor de looptijd die je kiest. Er is geen contract en het abonnement wordt niet automatisch verlengd."),
    ("Wat kost een IPTV abonnement?",
     f"Een maand kost {money(L1['price'])}. Voor {months_label(L12['months'])} betaal je {money(L12['price'])}, dat is {money(L12['price'] / L12['months'])} per maand. Alle prijzen staan op de <a href=\"/tarieven/\">pagina tarieven</a>."),
    ("Welke apparaten werken?",
     "Samsung en LG Smart TV's, Android TV, Android boxen, Fire TV Stick, iPhone, iPad, Android-smartphones, Windows-pc's en Macs. In de <a href=\"/installatie/\">installatiegids</a> lees je per apparaat welke app je gebruikt."),
    ("Werkt het ook als IPTV België?",
     f"{B} is gemaakt voor kijkers in Nederland. Woon je in België en zoek je Belgische IPTV? Vraag dan eerst de gratis proef van 24&nbsp;uur aan, zodat je zelf ziet of de zenders die je wilt erbij zitten en of het beeld vloeiend is op je verbinding."),
    ("Waar lees ik ervaringen van klanten?",
     "In het blok „Ervaringen van klanten” op deze pagina. We publiceren daar alleen echte reviews van klanten."),
]
home_body = (
    hero("home_split", "Moderne woonkamer met een grote televisie voor IPTV streaming",
         "IPTV Nederland: live tv, films en series op al je schermen",
         f"{B} geeft je {CH} zenders en {VOD} films en series via IPTV streaming. Geen contract en geen automatische verlenging. Test eerst 24&nbsp;uur gratis via WhatsApp.",
         small=False, stats=True, fx=True)
    + split(f'''<span class="kicker">Alles in één</span><h2>Live tv, films en series in één abonnement</h2>
<p>Zoek je IPTV totaal, dus live tv, sport, films en series in één abonnement? Met {B} kijk je {CH} zenders en {VOD} films en series op aanvraag, op het moment dat het jou uitkomt.</p>
<ul class="list"><li>Live zenders en een grote bibliotheek met films en series</li><li>Op tv, smartphone, tablet en computer</li><li>Bij elk abonnement inbegrepen</li></ul>''',
            "projector", "Lichtbundel van een projector in een lege bioscoopzaal, voor films en series via IPTV", img_first=True)
    + trust()
    + pricing("IPTV pakketten: kies je looptijd",
              f"IPTV kopen zonder verrassingen: één pakket, vier looptijden en altijd zonder contract. De voordeligste keuze is {months_label(L12['months'])} voor {money(L12['price'])}, dat is {money(L12['price'] / L12['months'])} per maand.")
    + split(f'''<span class="kicker">Beeldkwaliteit</span><h2>IPTV 4K en HD: wat heb je nodig?</h2>
<p>Of IPTV 4K bij jou thuis werkt, hangt af van drie dingen: een tv die 4K aankan, een snelle verbinding (reken op 25 Mbit/s per scherm) en het beeldformaat van de zender of film. Voor HD is 10 Mbit/s per scherm genoeg.</p>
<p>Twijfel je? Test het tijdens de gratis proef van 24&nbsp;uur, op je eigen tv en je eigen verbinding.</p>''',
            "tv_cabinet", "Flatscreen-tv op een meubel, geschikt voor IPTV in HD en 4K", alt=True)
    + split(f'''<span class="kicker">Sport</span><h2>Sport live op je tv</h2>
<p>Sportzenders horen bij het aanbod: voetbal, autosport en andere grote wedstrijden live op je televisie. Wil je weten welke zenders erbij zitten? Vraag de zenderlijst op via WhatsApp.</p>
<div class="btns"><a class="btn btn-g" href="/zenders/">Bekijk de zenders</a></div>''',
            "stadium", "Voetbalwedstrijd in een verlicht stadion bij avond, live te volgen via IPTV")
    + devices()
    + steps()
    + trial()
    + reviews("Ervaringen van klanten", REVIEWS_HOME)
    + section(f'''<span class="kicker">Gidsen</span><h2>Goed beginnen</h2>
<div class="g4" style="margin-top:22px">
<a class="card" href="/beste-iptv-nederland/"><h3>Beste IPTV Nederland</h3><p>De criteria om een betrouwbare aanbieder te kiezen.</p></a>
<a class="card" href="/tarieven/"><h3>Tarieven</h3><p>Alle looptijden en de prijs per maand.</p></a>
<a class="card" href="/installatie/"><h3>Installatie</h3><p>IPTV Smarters Pro, Smart IPTV en andere apps.</p></a>
<a class="card" href="/faq/"><h3>IPTV werkt niet?</h3><p>Oplossingen voor de meest voorkomende problemen.</p></a>
</div>''')
    + faq(home_faq)
)
write("/", page("/", f"IPTV Nederland: {CH} zenders, 24 uur gratis testen | {B}",
                f"IPTV Nederland: {CH} zenders, {VOD} films en series, IPTV streaming op al je schermen. Geen contract, geen automatische verlenging, 24 uur gratis testen.",
                home_body, og_img="home_split",
                ld=[{"@context": "https://schema.org", "@type": "Organization", "name": B, "url": BASE + "/"},
                    {"@context": "https://schema.org", "@type": "WebSite", "name": B, "url": BASE + "/", "inLanguage": LANG},
                    faq_ld(home_faq)]))

# ================================================================ BESTE  (seed: beste iptv nederland)
best_faq = [
    ("Wat is de beste IPTV aanbieder?",
     "Dat is de aanbieder die bij jou thuis stabiel blijft, ook 's avonds en tijdens grote wedstrijden, op jouw apparaat. Dat weet je pas zeker na een test. Daarom kun je bij ons eerst 24&nbsp;uur gratis proberen."),
    ("Hoe herken je een betrouwbare IPTV aanbieder?",
     "Een betrouwbare aanbieder laat je eerst testen, toont duidelijke prijzen, werkt zonder contract, verlengt niet automatisch en is bereikbaar als je een vraag hebt. Ontbreekt een van deze punten, wees dan voorzichtig."),
    ("Is de duurste IPTV de beste?",
     "Nee. Een hoge prijs garandeert geen stabiel beeld, en een extreem lage prijs zonder proef of contactmogelijkheid is een waarschuwingssignaal. Vergelijk op de criteria op deze pagina."),
    ("Welke looptijd is het voordeligst?",
     f"Hoe langer de looptijd, hoe lager de prijs per maand. Bij {B} kost {months_label(L12['months'])} {money(L12['price'])}, dat is {money(L12['price'] / L12['months'])} per maand, tegenover {money(L1['price'])} voor één maand."),
    ("Bieden de beste aanbieders een gratis proef?",
     "Dat is een goede graadmeter. Een aanbieder die zeker is van zijn kwaliteit, laat je eerst testen. Onze proef duurt 24&nbsp;uur en je hebt geen creditcard nodig."),
]
crit = [
    ("Stabiliteit", "Geen haperingen in de avond of tijdens wedstrijden", f"Beschikbaarheid van {UP}, zelf te controleren tijdens de proef"),
    ("Aanbod", "Aantal zenders en films en series", f"{CH} zenders, {VOD} films en series"),
    ("Beeldkwaliteit", "HD, en 4K als je tv het aankan", "Test het beeld op je eigen tv tijdens de proef"),
    ("Gratis proef", "Eerst testen, dan pas betalen", "24 uur, zonder creditcard, via WhatsApp"),
    ("Contract", "Geen contract en geen automatische verlenging", "Eenmalige betaling, geen automatische verlenging"),
    ("Prijs", "Duidelijke prijzen en de prijs per maand", f"Vanaf {money(MIN_PRICE)}, {months_label(L12['months'])} voor {money(L12['price'])}"),
    ("Contact", "Een echte manier om de dienst te bereiken", "WhatsApp"),
    ("Apparaten", "Smart TV, Android box, Fire TV Stick, mobiel en pc", "Al deze apparaten, met een installatiegids"),
]
crit_rows = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in crit)
best_body = (
    hero("auditorium", "Mensen in een donkere zaal voor een groot scherm, symbool voor het vergelijken van IPTV aanbieders",
         "Beste IPTV Nederland: zo kies je een betrouwbare IPTV aanbieder",
         "Wat is de beste IPTV voor Nederland? Geen ranglijst kan dat voor jou beantwoorden. De beste IPTV aanbieder is de dienst die bij jou thuis stabiel blijft, op jouw tv en op de momenten dat jij kijkt. Hieronder lees je waar je op let.",
         crumb="Beste IPTV Nederland")
    + f'''<section class="sec"><div class="wrap prose">
<span class="kicker">Vergelijken</span>
<h2>IPTV aanbieders vergelijken: 8 criteria</h2>
<p>Of je nu IPTV vergelijken wilt op prijs of op stabiliteit: deze criteria kun je bij elke aanbieder zelf controleren. Bij IPTV abonnementen vergelijken kijk je dus niet alleen naar de prijs per maand, maar ook naar de proef, het contract en het contact.</p>
</div><div class="wrap"><div class="tw" style="margin-top:22px"><table><thead><tr><th>Criterium</th><th>Waar je op let</th><th>{B}</th></tr></thead><tbody>{crit_rows}</tbody></table></div></div></section>'''
    + split('''<span class="kicker">Stabiliteit</span><h2>Welke IPTV is de beste voor jou?</h2>
<p>De beste IPTV is niet de dienst met het hoogste aantal zenders, maar de dienst waarvan het beeld niet bevriest tijdens een belangrijke wedstrijd. Dat ontdek je alleen door te testen op de momenten dat jij echt tv kijkt.</p>
<p>Wat is de beste IPTV in jouw situatie? Test 's avonds, op je eigen verbinding en je eigen apparaat. Daarvoor is de gratis proef van 24&nbsp;uur bedoeld.</p>''',
            "servers", "Serverrack in een datacenter, de basis van een stabiele IPTV-dienst", alt=True, img_first=True)
    + f'''<section class="sec"><div class="wrap prose">
<span class="kicker">Betrouwbaar</span><h2>Betrouwbare IPTV aanbieders herkennen</h2>
<p>Betrouwbare IPTV begint bij openheid. Een goede IPTV aanbieder vertelt vooraf wat je krijgt, wat het kost en hoe je hem bereikt. Let op deze waarschuwingssignalen:</p>
<ul>
<li>Je kunt niet testen voordat je betaalt.</li>
<li>Een „levenslang” abonnement of een extreem lage prijs, zonder bereikbaar contact.</li>
<li>Een automatische verlenging die in de kleine lettertjes staat.</li>
<li>Geen antwoord als je vóór de aankoop een vraag stelt.</li>
</ul>
<p>Zoektermen als “goed IPTV” of “beste IP TV” leiden vaak naar dezelfde lijstjes. Een lijstje vervangt geen eigen test.</p>
<h2>IPTV aanbieder review: hoe lees je die?</h2>
<p>Een IPTV aanbieder review op een vergelijkingssite is niet altijd onafhankelijk: veel IPTV aanbieders review-pagina's zijn zelf verkopers met een eigen belang. Lees daarom kritisch: wordt er iets gemeten, of alleen geroepen? Staan er ook minder positieve ervaringen tussen?</p>
<h2>Beste IPTV aanbieders: waarom wij geen ranglijst geven</h2>
<p>Wie zoekt op “beste IPTV aanbieder Nederland” of “beste IPTV aanbieders Nederland”, krijgt vooral ranglijsten met merknamen. Die lijsten veranderen voortdurend: een overzicht van “IPTV aanbieders 2027” is over een paar maanden alweer verouderd. Ook voor wie zoekt op “IPTV beste aanbieder” of “beste IPTV aanbieder 2027 Nederland” geldt: de criteria hierboven blijven geldig, ongeacht de naam van de aanbieder.</p>
<h3>Beste IPTV Nederland 2027</h3>
<p>Ook de beste IPTV 2027 moet bij jou thuis zijn waarde bewijzen. Kijk naar wat blijft: een proef, duidelijke prijzen, geen contract en een bereikbaar aanspreekpunt. Ook wie zoekt op “IPTV abonnement beste” komt uiteindelijk hier uit: eerst testen, dan kiezen.</p>
</div></section>'''
    + pricing("Ons aanbod, criterium voor criterium",
              "Een helder IPTV-abonnement: één pakket, vier looptijden, geen contract en geen automatische verlenging.")
    + trust() + devices("remote_tv", "Persoon met een afstandsbediening voor een televisie") + steps() + trial()
    + reviews() + faq(best_faq)
)
write("/beste-iptv-nederland/", page("/beste-iptv-nederland/",
      f"Beste IPTV Nederland 2027: IPTV aanbieders vergelijken | {B}",
      "Beste IPTV Nederland: zo vergelijk je IPTV aanbieders op stabiliteit, proef, prijs en contract, en herken je een betrouwbare IPTV aanbieder.",
      best_body, ld=[crumbs_ld("/beste-iptv-nederland/", "Beste IPTV Nederland"), faq_ld(best_faq)], og_img="auditorium"))

# ================================================================ TARIEVEN  (seed: iptv abonnement kopen)
price_faq = [
    ("Is de goedkoopste IPTV ook de beste keuze?",
     "Niet altijd. De goedkoopste IPTV zonder proef en zonder bereikbaar contact kan je uiteindelijk meer kosten. Kijk naar de prijs per maand én naar wat je ervoor krijgt, en test eerst."),
    ("Hoe sluit ik een IPTV abonnement af?",
     "Een IPTV abonnement afsluiten gaat via WhatsApp: klik bij de gewenste looptijd op „Bestellen via WhatsApp”. Je ontvangt daarna je inloggegevens."),
    ("Welke betaalmethoden zijn er?",
     f"{esc(C['payment_methods'])}. De details staan in de <a href=\"/algemene-voorwaarden/\">algemene voorwaarden</a>."),
    ("Wordt mijn abonnement automatisch verlengd?",
     "Nee. Je betaalt één keer en het abonnement stopt aan het einde van de looptijd. Verlengen doe je alleen als jij dat wilt."),
    ("Kan ik mijn geld terugkrijgen?",
     "Ja, volgens ons <a href=\"/restitutiebeleid/\">restitutiebeleid</a>: binnen 1 maand na aankoop volledig, tussen 1 en 2 maanden 50%, daarna niet meer."),
]
pl = plans(TIERS[0])
offers = [{"@type": "Offer", "name": "%s %s" % (p["name"], months_label(p["months"])), "price": "%.2f" % p["price"],
           "priceCurrency": "EUR", "url": BASE + "/tarieven/", "availability": "https://schema.org/InStock"} for p in ALL]
product_ld = {"@context": "https://schema.org", "@type": "Product", "name": "%s IPTV-abonnement" % B,
              "description": "IPTV-abonnement met %s zenders en %s films en series, zonder contract en zonder automatische verlenging." % (CH, VOD),
              "brand": {"@type": "Brand", "name": B},
              "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": "%.2f" % MIN_PRICE,
                         "highPrice": "%.2f" % max([p["price"] for p in ALL] + [float(v) for v in MULTI.values()]),
                         "offerCount": len(offers) + len(MULTI), "offers": offers}}
price_body = (
    hero("remote_hand", "Hand met een zwarte afstandsbediening, klaar om een IPTV abonnement te kiezen",
         "IPTV abonnement kopen: alle prijzen en looptijden",
         f"Eén pakket, vier looptijden, vanaf {money(MIN_PRICE)}. Je betaalt één keer, zonder contract en zonder automatische verlenging.",
         crumb="Tarieven")
    + pricing("Prijzen per looptijd")
    + multi_table()
    + f'''<section class="sec"><div class="wrap prose">
<span class="kicker">Goedkoop</span><h2>Goedkope IPTV zonder verrassingen</h2>
<p>Wil je IPTV goedkoop houden, kies dan de langste looptijd: {months_label(L12['months'])} kost {money(L12['price'])}, dat is {money(L12['price'] / L12['months'])} per maand. Voor één maand betaal je {money(L1['price'])}.</p>
<p>Zoek je op “goedkoop IPTV”? Let dan niet alleen op de prijs. Een abonnement is pas voordelig als het beeld stabiel blijft en je iemand kunt bereiken als er iets misgaat.</p>
<h2>Zo werkt IPTV kopen</h2>
<p>Zoek je op “IPTV kopen Nederland”? Bij ons bestel je via WhatsApp: je kiest je looptijd, betaalt één keer en ontvangt je inloggegevens. Er komt geen contract aan te pas.</p>
<ol><li>Klik bij de gewenste looptijd op „Bestellen via WhatsApp”.</li><li>Betaal met een van de <a href="/algemene-voorwaarden/">betaalmethoden</a>.</li><li>Ontvang je gegevens en voer ze in je IPTV-app in.</li></ol>
</div></section>'''
    + trust() + steps() + trial() + reviews() + faq(price_faq)
)
write("/tarieven/", page("/tarieven/",
      f"IPTV abonnement kopen vanaf {money_txt(MIN_PRICE)} | {B}",
      f"IPTV abonnement kopen: 1, 3, 6 of 12 maanden, vanaf {money_txt(MIN_PRICE)}. Goedkope IPTV zonder contract en zonder automatische verlenging. 24 uur gratis testen.",
      price_body, ld=[crumbs_ld("/tarieven/", "Tarieven"), product_ld, faq_ld(price_faq)], og_img="remote_hand"))

# ================================================================ INSTALLATIE  (seed: IPTV Smarters Pro)
inst_faq = [
    ("Welke IPTV app is het beste?",
     "Dat hangt van je apparaat af: Smart IPTV of IBO Player op een Samsung of LG Smart TV, TiviMate of IPTV Smarters Pro op een Android box en Fire TV Stick, Smarters Player Lite op iPhone en iPad, en VLC of IPTV Smarters Pro op een computer."),
    ("Hoe weet ik of ik de echte IPTV Smarters Pro heb?",
     "Download de app alleen via de officiële downloadpagina van IPTV Smarters, of op iPhone en iPad als Smarters Player Lite in de App Store. Er circuleren onofficiële kopieën onder dezelfde naam, onder andere in Google Play."),
    ("Is Smart IPTV gratis?",
     "Smart IPTV heeft een proefperiode en daarna een betaalde activatie bij de maker van de app. Die betaling is voor de app, niet voor de zenders."),
    ("Hoe zet ik ondertiteling aan in IPTV Smarters Pro op een LG TV?",
     "Open tijdens het afspelen het menu van de speler (meestal met OK of de pijltjestoetsen van je afstandsbediening) en kies de optie voor ondertiteling. Ondertiteling verschijnt alleen als de film of serie die zelf bevat. Lukt het niet, stuur ons dan een WhatsApp."),
    ("Bevat een IPTV-app zelf zenders?",
     "Nee. Een app of kastje is alleen een speler. Zonder IPTV-abonnement is er niets om af te spelen."),
    ("Wat zijn M3U en Xtream Codes?",
     "Twee manieren om je abonnement in een app te zetten: een M3U playlist is één link met al je zenders; met Xtream Codes voer je een gebruikersnaam, wachtwoord en serveradres in. Je ontvangt ze via WhatsApp."),
]
apps_rows = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c}</td></tr>" for a, b, c in [
    ("Samsung / LG Smart TV", "Smart IPTV, IBO Player", "App-winkel van de tv"),
    ("Android box / Android TV", "TiviMate, IPTV Smarters Pro", "Google Play (TiviMate), officiële downloadpagina (IPTV Smarters Pro)"),
    ("Fire TV Stick", "TiviMate, IPTV Smarters Pro", "Amazon Appstore of de app Downloader"),
    ("iPhone / iPad", "Smarters Player Lite (IPTV Smarters)", "App Store"),
    ("Android-smartphone", "IPTV Smarters Pro", "Officiële downloadpagina"),
    ("Windows-pc / Mac", "IPTV Smarters Pro, VLC", "Officiële websites"),
])
inst_body = (
    hero("remote_tv", "Persoon met een afstandsbediening voor een tv, klaar om IPTV Smarters Pro te installeren",
         "IPTV Smarters Pro en andere IPTV apps installeren",
         "Welke IPTV app kies je, hoe installeer je hem en waar voer je je gegevens in? De gids voor Smart TV, Android box, Fire TV Stick, smartphone en computer.",
         crumb="Installatie")
    + split('''<span class="kicker">IPTV Smarters Pro</span><h2>IPTV Smarters Pro: de populairste IPTV player</h2>
<p>IPTV Smarters Pro is een gratis speler voor Android, Android TV, Fire TV Stick, Windows en Mac. De app bevat zelf geen zenders: je voert de gegevens van je abonnement in en de app speelt je zenders, films en series af.</p>
<h3>Zo installeer je IPTV Smarters Pro</h3>
<ol><li>Download de app via de <a href="https://getiptvsmarters.com/download" target="_blank" rel="noopener">officiële downloadpagina</a> (Android, Android TV, Windows, Mac).</li>
<li>Open de app en kies „Login with Xtream Codes API”.</li>
<li>Vul de gebruikersnaam, het wachtwoord en het serveradres in die je via WhatsApp kreeg.</li>
<li>Wacht tot de lijst is geladen: je zenders, films en series verschijnen.</li></ol>
<p class="note">Installeer IPTV Smarters Pro nooit via een kopie in Google Play: de officiële app staat daar niet. Op iPhone en iPad heet de officiële app Smarters Player Lite.</p>''',
            "android", "Man met een Android-smartphone die een IPTV app installeert")
    + f'''<section class="sec alt"><div class="wrap">
<span class="kicker">Apps</span><h2>Wat is de beste IPTV app per apparaat?</h2>
<p class="lead">Een IPTV player, in het Nederlands ook IPTV speler genoemd, is de app die je zenders laat zien. Welke het beste werkt, hangt af van je scherm:</p>
<div class="tw" style="margin-top:22px"><table><thead><tr><th>Apparaat</th><th>Aanbevolen apps</th><th>Waar te vinden</th></tr></thead><tbody>{apps_rows}</tbody></table></div>
<p class="note">De app en de inhoud zijn twee verschillende dingen: de app speelt af, het abonnement levert de zenders. Smart IPTV en IBO Player vragen een aparte, betaalde activatie bij hun maker.</p>
</div></section>'''
    + split('''<span class="kicker">Smart TV</span><h2>IPTV Smart TV-apps: Samsung en LG</h2>
<h3>IPTV apps Samsung TV</h3>
<p>Op een Samsung Smart TV (Tizen) installeer je de app Smart IPTV of IBO Player via de app-winkel van de tv. Zoek je een “IPTV app Samsung TV”, dan zijn dit de twee bekendste IPTV Samsung apps.</p>
<ol><li>Open de Samsung Apps-winkel en zoek Smart IPTV of IBO Player.</li><li>Start de app en noteer het MAC-adres op het scherm.</li><li>Voer op de officiële website van de app het MAC-adres en je M3U-link in.</li><li>Herstart de app: je zenders verschijnen.</li></ol>
<h3>IPTV app LG</h3>
<p>Op een LG Smart TV (webOS) werkt het hetzelfde: zoek je speler in de LG Content Store, installeer hem en voer je gegevens in.</p>''',
            "tv_cabinet", "Flatscreen-tv op een meubel, klaar voor de app Smart IPTV", img_first=True)
    + split('''<span class="kicker">Android</span><h2>IPTV Android TV en Android box</h2>
<p>Een Android IPTV app installeer je op een Android TV of Android box. TiviMate is geliefd om zijn overzichtelijke tv-gids en werkt fijn met de afstandsbediening; IPTV Smarters Pro is eenvoudiger om mee te beginnen.</p>
<h3>TiviMate IPTV Player</h3>
<p>Installeer TiviMate IPTV Player via Google Play, kies „Xtream Codes” of „M3U playlist” en voer je gegevens in.</p>
<h3>Fire TV Stick</h3>
<p>Op de stick van Amazon installeer je je app via de Appstore, of met de app Downloader als je speler daar niet in staat.</p>
<h3>IPTV app Windows en Mac</h3>
<p>Op een computer gebruik je IPTV Smarters Pro (Windows en Mac) of VLC: open in VLC een netwerkstream en plak je M3U-link.</p>''',
            "remote_table", "Afstandsbediening voor een televisie met een Android box", alt=True)
    + f'''<section class="sec"><div class="wrap prose">
<span class="kicker">Inloggen</span><h2>M3U playlist en Xtream Codes</h2>
<p>Na je bestelling of voor de proef ontvang je via WhatsApp je gegevens, op een van deze twee manieren:</p>
<ul><li><b>M3U playlist</b>: één link, die je plakt in Smart IPTV, VLC of een andere speler.</li>
<li><b>Xtream Codes</b>: gebruikersnaam, wachtwoord en serveradres, voor IPTV Smarters Pro, TiviMate of IBO Player.</li></ul>
<p>Zoek je naar “IPTV M3U-lijsten Nederland”, “IPTV M3U lijsten Nederland” of een “M3U lijst IPTV”? Een werkende lijst krijg je alleen van je eigen aanbieder, bij je abonnement of proef. Lijsten die online rondgaan, zijn niet van ons en vaak onbetrouwbaar.</p>
<div class="btns"><a class="btn btn-wa" href="{WA_INFO}" target="_blank" rel="noopener">Hulp bij installeren</a></div>
</div></section>'''
    + steps() + trust() + reviews() + faq(inst_faq)
)
write("/installatie/", page("/installatie/",
      f"IPTV Smarters Pro installeren + beste IPTV app per apparaat | {B}",
      "IPTV Smarters Pro, Smart IPTV, TiviMate en VLC installeren op Samsung, LG, Android TV, Fire TV Stick, iPhone en Windows. Met M3U playlist en Xtream Codes.",
      inst_body, ld=[crumbs_ld("/installatie/", "Installatie"), faq_ld(inst_faq)], og_img="remote_tv"))

# ================================================================ ZENDERS  (seed: IPTV Zenders)
cat = [("Nederlandse zenders", "Algemene en thematische zenders uit Nederland."),
       ("Sport", "Voetbal, autosport en andere grote wedstrijden live."),
       ("Films", "Filmzenders, naast de bibliotheek met films op aanvraag."),
       ("Series", "Seriezenders en series op aanvraag."),
       ("Nieuws", "Nieuwszenders om bij te blijven."),
       ("Kinderen", "Zenders voor kinderen en de hele familie."),
       ("Documentaires", "Natuur, geschiedenis en wetenschap."),
       ("Internationaal", "Zenders uit andere landen en in andere talen.")]
cat_cards = "".join(f'<div class="card"><h3>{a}</h3><p>{b}</p></div>' for a, b in cat)
zen_faq = [
    ("Hoeveel IPTV zenders krijg ik?",
     f"Het abonnement geeft toegang tot {CH} zenders en {VOD} films en series."),
    ("Kan ik de volledige IPTV zenderlijst zien?",
     f"Ja. Vraag de zenderlijst op via WhatsApp, of test alles zelf met de gratis proef van 24&nbsp;uur: <a href=\"{WA_LIST}\" target=\"_blank\" rel=\"noopener\">zenderlijst opvragen</a>."),
    ("Zit een bepaalde zender of competitie erbij?",
     "Stuur ons via WhatsApp de naam van de zender of competitie. We vertellen je eerlijk of die erbij zit, en je kunt het tijdens de proef zelf nakijken."),
]
zen_body = (
    hero("crowd", "Publiek in een stadion tijdens een voetbalwedstrijd, live te zien via IPTV zenders",
         "IPTV zenders: welke zenders en categorieën krijg je?",
         f"{CH} zenders en {VOD} films en series, ingedeeld in duidelijke categorieën. Zo weet je wat je kunt verwachten voordat je bestelt.",
         crumb="Zenders")
    + section(f'''<span class="kicker">Categorieën</span><h2>De IPTV zenders per categorie</h2>
<p class="lead">We noemen hier geen losse zenders of competities zonder bevestiging. Wil je zeker weten dat jouw zender erbij zit, vraag het ons dan of test het tijdens de proef.</p>
<div class="g4" style="margin-top:24px">{cat_cards}</div>''')
    + split(f'''<span class="kicker">Zenderlijst</span><h2>De IPTV zenderlijst opvragen</h2>
<p>De volledige IPTV zenderlijst verandert regelmatig. Daarom sturen we je de actuele lijst via WhatsApp, in plaats van een lijst op de site die snel verouderd is.</p>
<div class="btns"><a class="btn btn-wa" href="{WA_LIST}" target="_blank" rel="noopener">Zenderlijst opvragen</a></div>''',
            "screen_room", "Groot scherm in een donkere kamer met kijkers, voor de IPTV zenderlijst", alt=True)
    + split('''<span class="kicker">Films en series</span><h2>Films en series op aanvraag</h2>
<p>Naast live zenders krijg je een bibliotheek met films en series die je kijkt wanneer jij wilt, op tv, smartphone, tablet of computer.</p>''',
            "projector", "Projectorlicht in een lege bioscoopzaal, voor films op aanvraag", img_first=True)
    + pricing() + devices() + steps() + trial() + reviews() + faq(zen_faq)
)
write("/zenders/", page("/zenders/",
      f"IPTV zenders en zenderlijst: {CH} zenders | {B}",
      f"IPTV zenders per categorie: Nederlandse zenders, sport, films, series, nieuws en kinderen. {CH} zenders; vraag de volledige IPTV zenderlijst op via WhatsApp.",
      zen_body, ld=[crumbs_ld("/zenders/", "Zenders"), faq_ld(zen_faq)], og_img="crowd"))

# ================================================================ PROEFABONNEMENT  (seed: iptv proefabonnement)
proef_faq = [
    ("Is de IPTV proef echt gratis?",
     "Ja. De proef duurt 24&nbsp;uur, is gratis en je hebt geen creditcard nodig."),
    ("Hoe vraag ik de IPTV gratis proef aan?",
     f"Stuur ons een WhatsApp met het apparaat waarop je wilt kijken. Je ontvangt je proefgegevens en hulp bij het installeren: <a href=\"{WA_TRIAL}\" target=\"_blank\" rel=\"noopener\">proef aanvragen</a>."),
    ("Wat gebeurt er na de proefperiode?",
     "De proef stopt vanzelf na 24&nbsp;uur. Er wordt niets in rekening gebracht en er start geen abonnement. Wil je verder kijken, dan bestel je zelf een looptijd."),
    ("Kan ik de proef op meerdere apparaten gebruiken?",
     "De proef is bedoeld om te testen op het apparaat waarop je straks wilt kijken. Vertel ons welk apparaat dat is."),
]
proef_body = (
    hero("phone_night", "Persoon met een smartphone in het donker die een IPTV proefabonnement aanvraagt",
         "IPTV proefabonnement: 24 uur gratis testen",
         "Test eerst, betaal pas als het bevalt. De proef duurt 24&nbsp;uur, is gratis en je hebt geen creditcard nodig. Aanvragen gaat via WhatsApp.",
         crumb="Proefabonnement")
    + f'''<section class="sec"><div class="wrap prose">
<span class="kicker">Zo werkt het</span><h2>IPTV test 24 uur: zo werkt het</h2>
<p>De IPTV proefperiode duurt 24&nbsp;uur. Je IPTV gratis proef vraag je aan via WhatsApp: vertel ons welk apparaat je gebruikt, dan sturen we je de proefgegevens en helpen we je met installeren.</p>
<ol><li>Stuur ons een WhatsApp met je apparaat.</li><li>Ontvang je proefgegevens.</li><li>Kijk 24&nbsp;uur lang, gratis en zonder creditcard.</li></ol>
<div class="btns"><a class="btn btn-wa" href="{WA_TRIAL}" target="_blank" rel="noopener">Vraag je IPTV proef aan</a></div>
</div></section>'''
    + split('''<span class="kicker">Checklist</span><h2>Wat test je tijdens de IPTV test?</h2>
<p>Haal alles uit je 24 uur. Controleer tijdens de IPTV test vooral:</p>
<ul><li>Het beeld 's avonds, tussen 20 en 23 uur, als iedereen kijkt.</li>
<li>Een live wedstrijd of een drukbekeken uitzending.</li>
<li>De zenders die jij echt kijkt.</li>
<li>Een film of serie op aanvraag.</li>
<li>Hoe snel je antwoord krijgt op een vraag via WhatsApp.</li></ul>''',
            "remote_tv", "Persoon met een afstandsbediening die tijdens een IPTV test zenders bekijkt", alt=True)
    + trust() + pricing("Na de proef: kies je looptijd") + devices() + reviews() + faq(proef_faq)
)
write("/proefabonnement/", page("/proefabonnement/",
      f"IPTV proefabonnement: 24 uur gratis testen | {B}",
      "IPTV proefabonnement: test 24 uur gratis, zonder creditcard. IPTV proefperiode aanvragen via WhatsApp, met een checklist om alles te testen.",
      proef_body, ld=[crumbs_ld("/proefabonnement/", "Proefabonnement"), faq_ld(proef_faq)], og_img="phone_night"))

# ================================================================ APPARATEN  (seed: iptv box kopen)
INST = '<a href="/installatie/">installatiegids</a>'
DEV = [
    dict(id="smart-tv-samsung", name="Samsung Smart TV", diff="Gemiddeld", apps=["Smart IPTV", "IBO Player"],
         intro="Recente Samsung Smart TV's draaien op Tizen. Je hebt geen kastje nodig: de IPTV-app installeer je rechtstreeks op de tv, via de app-winkel.",
         steps=["Verbind de tv met internet, bij voorkeur met een netwerkkabel.",
                "Open de Samsung Apps-winkel en zoek Smart IPTV of IBO Player.",
                "Start de app: die toont het MAC-adres van je tv.",
                "Stuur ons via WhatsApp het model van je tv en volg de " + INST + "."],
         tip="Afhankelijk van het model en het jaar staat een app soms niet in de winkel. Een Fire TV Stick of Android box via HDMI lost dat op.",
         img=("tv_cabinet", "Flatscreen-tv op een meubel, klaar voor IPTV zonder kastje")),
    dict(id="smart-tv-lg", name="LG Smart TV", diff="Gemiddeld", apps=["Smart IPTV", "IBO Player"],
         intro="LG Smart TV's werken met webOS. Net als bij Samsung installeer je de IPTV-app direct op de tv, zonder extra apparaat.",
         steps=["Controleer of de tv met internet verbonden is.",
                "Open de LG Content Store en zoek je speler.",
                "Installeer en open de app: die toont het MAC-adres.",
                "Stuur ons via WhatsApp het model van je tv voor de volgende stap."],
         tip="Smart IPTV en IBO Player zijn spelers met een eigen, betaalde activatie bij de maker, los van je IPTV-abonnement.",
         img=("remote_hand", "Hand met een afstandsbediening die een IPTV-app opent op een Smart TV")),
    dict(id="android-box", name="Android box", diff="Makkelijk", apps=["TiviMate", "IPTV Smarters Pro", "VLC"],
         intro="Een Android box is een IPTV ontvanger die je via HDMI op elke tv aansluit. Zo wordt een oudere tv een Smart TV. Bijna alle IPTV-apps bestaan voor Android.",
         steps=["Sluit de box aan via HDMI en verbind hem met internet (kabel aanbevolen).",
                "Log in met je Google-account.",
                "Installeer je IPTV-app.",
                "Open de app en voer de gegevens in die je via WhatsApp kreeg."],
         tip="Kies een box met officiële Android TV-certificering: die heeft Google Play. Goedkope boxen draaien soms op een onofficiële Android-versie zonder Google Play.",
         img=("remote_table", "Afstandsbediening voor een tv met een aangesloten Android box")),
    dict(id="android-tv", name="Android TV", diff="Makkelijk", apps=["TiviMate", "IPTV Smarters Pro", "VLC"],
         intro="Veel tv's (onder andere Sony, Philips en TCL) hebben Android TV of Google TV ingebouwd. Dan heb je geen kastje nodig: de app staat direct op de tv.",
         steps=["Open Google Play via het menu van de tv.",
                "Zoek en installeer je speler (of download IPTV Smarters Pro via de officiële pagina).",
                "Open de app en kies inloggen met gegevens.",
                "Voer de gegevens in die je via WhatsApp kreeg."],
         tip="TiviMate is gemaakt voor de afstandsbediening en heeft een duidelijke tv-gids.",
         img=None),
    dict(id="fire-tv-stick", name="Fire TV Stick", diff="Gemiddeld", apps=["TiviMate", "IPTV Smarters Pro", "VLC"],
         intro="De Fire TV Stick van Amazon is een kleine HDMI-stick, ideaal voor een oudere of niet-slimme tv.",
         steps=["Steek de stick in een HDMI-poort en verbind hem met wifi.",
                "Zoek je speler in de Amazon Appstore.",
                "Staat hij er niet in, installeer dan de app Downloader en geef die toestemming om apps te installeren.",
                "Open de speler en voer je gegevens in."],
         tip="Is de wifi achter de tv zwak? Gebruik dan de ethernetadapter van Amazon voor Fire TV.",
         img=None),
    dict(id="iphone-ipad", name="iPhone en iPad", diff="Makkelijk", apps=["IPTV Smarters Pro", "VLC"],
         intro="Op iPhone en iPad kijk je overal in huis, zonder tv. De officiële app van IPTV Smarters heet in de App Store Smarters Player Lite.",
         steps=["Open de App Store.", "Installeer Smarters Player Lite.", "Voeg je account toe met de gegevens uit WhatsApp."],
         tip="Met AirPlay stuur je het beeld naar een Apple TV of een tv die AirPlay ondersteunt, als de app dat toestaat.",
         img=("phone_night", "Smartphone in de hand in het donker, om IPTV te kijken op iPhone of iPad")),
    dict(id="android-smartphone", name="Android-smartphone", diff="Makkelijk", apps=["IPTV Smarters Pro", "VLC"],
         intro="Je Android-smartphone wordt een tv voor onderweg en in huis.",
         steps=["Download IPTV Smarters Pro via de officiële pagina of VLC via Google Play.", "Installeer de app.", "Voeg je account toe met de gegevens uit WhatsApp."],
         tip="Video in HD verbruikt veel mobiele data: kijk liever via wifi.",
         img=None),
    dict(id="pc-mac", name="Windows-pc en Mac", diff="Makkelijk", apps=["IPTV Smarters Pro", "VLC"],
         intro="Op een computer heb je geen extra apparaat nodig. IPTV Smarters Pro bestaat voor Windows en Mac, en VLC is een gratis speler die op beide werkt.",
         steps=["Download IPTV Smarters Pro of VLC via de officiële website.", "Installeer en open de app.",
                "Log in met je gegevens, of open in VLC een netwerkstream met je M3U-link."],
         tip="Sluit de computer aan met een netwerkkabel en pauzeer grote downloads voor een vloeiender beeld.",
         img=("phone_sil", "Silhouet van een persoon met een smartphone, IPTV kijken zonder kastje")),
]
# Official download sources only (checked 2026-12-02).
# IPTV Smarters Pro: not on Google Play -> never link Play Store copies, never iptvsmarters.com.
# Android / Android TV / Fire TV / Windows / Mac -> getiptvsmarters.com/download ; iOS -> Smarters Player Lite (App Store).
APP_LINKS = {
    "Smart IPTV": "https://siptv.app/",
    "IBO Player": "https://iboplayer.com/",
    "TiviMate": "https://play.google.com/store/apps/details?id=ar.tvplayer.tv",
    "VLC": "https://www.videolan.org/vlc/",
    ("IPTV Smarters Pro", "iphone-ipad"): "https://apps.apple.com/nl/app/smarters-player-lite/id1628995509",
    ("IPTV Smarters Pro", "android-box"): "https://getiptvsmarters.com/download",
    ("IPTV Smarters Pro", "android-tv"): "https://getiptvsmarters.com/download",
    ("IPTV Smarters Pro", "fire-tv-stick"): "https://getiptvsmarters.com/download",
    ("IPTV Smarters Pro", "android-smartphone"): "https://getiptvsmarters.com/download",
    ("IPTV Smarters Pro", "pc-mac"): "https://getiptvsmarters.com/download",
}


def app_pill(app, dev_id):
    url = APP_LINKS.get((app, dev_id)) or (APP_LINKS.get(app) if app != "IPTV Smarters Pro" else None)
    label = "Smarters Player Lite" if (app, dev_id) == ("IPTV Smarters Pro", "iphone-ipad") else app
    if not url:
        return "<span>%s</span>" % label
    return '<a class="dl" href="%s" target="_blank" rel="noopener">%s <small>Downloaden</small></a>' % (url, label)


dev_rows = "".join(f'<tr><td><b><a href="#{d["id"]}">{d["name"]}</a></b></td><td>{", ".join(d["apps"])}</td><td>{d["diff"]}</td></tr>' for d in DEV)
dev_secs = []
for i, d in enumerate(DEV):
    chips = "".join(app_pill(a, d["id"]) for a in d["apps"])
    stp = "".join("<li>%s</li>" % x for x in d["steps"])
    inner = f'''<span class="kicker">Apparaat {i+1} / {len(DEV)}</span><h3 style="font-size:clamp(1.4rem,3vw,2rem)">{d["name"]}</h3>
<p class="lead">{d["intro"]}</p>
<h4 style="margin-top:22px">Geschikte apps</h4><div class="dev" style="margin-top:10px">{chips}</div>
<h4 style="margin-top:22px">Aan de slag</h4><ol class="ol">{stp}</ol>
<p class="note"><b>Tip:</b> {d["tip"]}</p>'''
    body_d = (f'<div class="wrap g2"><div>{inner}</div><div class="ph">{img(I[d["img"][0]], d["img"][1])}</div></div>'
              if d["img"] else f'<div class="wrap"><div style="max-width:820px">{inner}</div></div>')
    dev_secs.append(f'<section class="sec{" alt" if i % 2 == 0 else ""} anchor" id="{d["id"]}">{body_d}</section>')

app_faq = [
    ("Moet ik een IPTV kastje kopen?",
     "Niet als je een Samsung, LG of Android Smart TV hebt: dan installeer je de app direct op de tv. Een kastje is handig voor een oudere tv, of als de app op je tv niet beschikbaar of traag is."),
    ("Wat is de beste IPTV-box?",
     "Een recente box met Android TV-certificering, 4K als je tv dat ondersteunt, een netwerkpoort voor een stabiele verbinding en genoeg geheugen. Een Fire TV Stick is een compact alternatief."),
    ("Kan ik hetzelfde abonnement op meerdere apparaten gebruiken?",
     "Je kunt de app op meerdere apparaten installeren. Wil je op meerdere schermen tegelijk kijken, kies dan een abonnement voor meerdere schermen: zie de <a href=\"/tarieven/\">tarieven</a>."),
]
app_body = (
    hero("screen_room", "Groot scherm in een donkere kamer, IPTV met of zonder kastje",
         "IPTV box kopen? Zo kies je het juiste kastje, of helemaal geen",
         "Voordat je een IPTV box gaat kopen: met een Smart TV heb je vaak geen kastje nodig. Hier lees je per apparaat welke app je gebruikt, en waar je op let als je toch een IPTV kastje wilt kopen.",
         crumb="Apparaten", ctas=False)
    + f'''<section class="sec"><div class="wrap prose">
<span class="kicker">Kastje of niet</span><h2>IPTV met kastje of IPTV zonder kastje?</h2>
<p>IPTV kastjes, IPTV ontvangers, IPTV boxen: het zijn verschillende namen voor hetzelfde. Een IPTV ontvanger is een speler die je via HDMI op je tv aansluit. Heb je een Smart TV van Samsung, LG of met Android TV, dan kijk je IPTV zonder kastje: de app staat dan direct op de tv.</p>
<p>IPTV met kastje is handig als je tv ouder is, als de app niet in de winkel van je tv staat of als de tv traag reageert. Een IPTV box met abonnement hoef je niet als pakket te kopen: je koopt het kastje zelf in de winkel en bij ons alleen het abonnement.</p>
<h2>Het beste IPTV kastje: onze criteria</h2>
<p>Wat is de beste IPTV-box? We noemen liever criteria dan één model:</p>
<ul><li>Officiële Android TV-certificering, voor toegang tot Google Play en de beste apps.</li>
<li>4K-uitgang als je tv 4K is.</li>
<li>Een netwerkpoort: een kabel is stabieler dan wifi.</li>
<li>Genoeg geheugen, zodat de app vlot blijft.</li></ul>
<p>Een Formuler IPTV kastje is een bekend voorbeeld van een box die speciaal voor IPTV is gemaakt; mensen zoeken er ook op als “IPTV kastje Formuler”. Ook IPTV ontvangers van andere merken werken, zolang ze aan de criteria hierboven voldoen. Een IPTV kastje kopen doe je dus bij een gewone winkel; wij leveren het abonnement.</p>
<h2>Bestaat een tv kastje met alle zenders?</h2>
<p>Een kastje voor alle tv zenders bestaat niet: een kastje is alleen een speler en bevat zelf geen zenders. Advertenties voor een “tv kastje alle zenders” verkopen meestal een kastje dat vooraf is ingesteld met een pakket van onbekende herkomst. Het Europese Hof van Justitie oordeelde in 2017 (Filmspeler-arrest) dat de verkoop van zulke kant-en-klare kastjes met toegang tot illegaal aanbod in strijd kan zijn met het auteursrecht.</p>
</div></section>'''
    + f'''<section class="sec alt"><div class="wrap">
<span class="kicker">Overzicht</span><h2>Welke app op welk apparaat?</h2>
<div class="tw" style="margin-top:22px"><table><thead><tr><th>Apparaat</th><th>IPTV-apps</th><th>Moeilijkheid</th></tr></thead><tbody>{dev_rows}</tbody></table></div>
<p class="note"><b>Belangrijk:</b> download apps alleen via de officiële bronnen op deze pagina (website van de maker, Google Play of App Store): er circuleren onofficiële kopieën onder dezelfde namen. Smart IPTV en IBO Player vragen een aparte, betaalde activatie, naast je IPTV-abonnement.</p>
<p class="mut" style="margin-top:14px">De stappen per app staan in onze <a href="/installatie/">installatiegids</a>.</p>
<h3 style="margin-top:28px">Per apparaat</h3>
</div></section>'''
    + "".join(dev_secs)
    + f'''<section class="sec"><div class="wrap"><div class="cta">{img(I["cables"], "Netwerkkabels in een switch, voor een stabiele IPTV ontvanger")}
<span class="kicker">Bestellen</span><h2>Staat jouw apparaat in de lijst?</h2>
<p>Bestel via WhatsApp en vertel ons welk apparaat je gebruikt: we sturen je gegevens en helpen je de juiste app te kiezen.</p>
<div class="btns"><a class="btn btn-wa" href="{WA_ORDER}" target="_blank" rel="noopener">Bestellen via WhatsApp</a><a class="btn btn-g" href="/installatie/">Installatiegids</a><a class="btn btn-g" href="/tarieven/">Bekijk de prijzen</a></div>
</div></div></section>'''
    + reviews() + faq(app_faq)
)
write("/apparaten/", page("/apparaten/",
      f"IPTV box kopen? Beste IPTV kastje of zonder kastje | {B}",
      "IPTV box kopen of IPTV zonder kastje? Het beste IPTV kastje kiezen, IPTV ontvangers en de juiste app voor Samsung, LG, Android TV, Fire TV Stick en meer.",
      app_body, ld=[crumbs_ld("/apparaten/", "Apparaten"), faq_ld(app_faq)], og_img="screen_room"))

# ================================================================ FAQ  (seed: hoe werkt iptv) — all related questions from keywords.csv
BEST = '<a href="/beste-iptv-nederland/">beste IPTV Nederland</a>'
faq_main = [
    ("Wat is IPTV en hoe werkt het in Nederland?",
     "IPTV staat voor Internet Protocol Television: tv via je internetverbinding in plaats van via de kabel of een schotel. In Nederland werkt het zoals overal: een app op je tv of kastje haalt de zenders via internet binnen. Je hebt een stabiele verbinding, een geschikt apparaat en een abonnement nodig."),
    ("Wat heb ik nodig om IPTV op mijn televisie te kijken?",
     "Een internetverbinding (10 Mbit/s per scherm voor HD, 25 Mbit/s voor 4K), een Smart TV of een kastje zoals een Android box of Fire TV Stick, een IPTV-app en de gegevens van je abonnement."),
    ("Welke apparaten zijn geschikt voor het streamen van internet-tv?",
     "Samsung en LG Smart TV's, Android TV, Android boxen, Fire TV Stick, iPhone, iPad, Android-smartphones, Windows-pc's en Macs. Op de pagina <a href=\"/apparaten/\">apparaten</a> staat per apparaat welke app je gebruikt."),
    ("Waar moet ik op letten als ik een IPTV-abonnement koop in Nederland?",
     "Op een gratis proef, duidelijke prijzen, geen contract, geen automatische verlenging, een bereikbaar contact en eerlijke informatie over wat je krijgt. Vraag ook wie de rechten heeft op de zenders en films. Meer hierover op " + BEST + "."),
    ("Wat kost een IPTV-abonnement met Nederlandse en internationale zenders?",
     f"Bij {B} kost een maand {money(L1['price'])} en {months_label(L12['months'])} {money(L12['price'])} ({money(L12['price'] / L12['months'])} per maand). Alle prijzen staan op de <a href=\"/tarieven/\">pagina tarieven</a>."),
    ("Wat is IPTV en hoe werkt het precies?",
     "De zenders worden als datastroom via internet verstuurd. Je IPTV-app ontvangt die stroom, zet hem om in beeld en geluid en toont een zenderlijst en tv-gids. Films en series op aanvraag start je wanneer je wilt."),
    ("Hoe werkt IPTV?",
     "Kort gezegd: abonnement nemen, app installeren, gegevens invoeren, kijken. Het abonnement levert de zenders, de app speelt ze af op je scherm."),
    ("Wat is de beste IPTV voor Nederland?",
     "De dienst die bij jou thuis stabiel blijft, met een proef, duidelijke prijzen en geen contract. Lees onze criteria op " + BEST + "."),
    ("Welke IPTV is de beste?",
     "Dat verschilt per huishouden: je verbinding, je apparaat en de zenders die je kijkt bepalen het. Test daarom altijd eerst."),
    ("Wat is de beste IPTV aanbieder?",
     "Een aanbieder die je laat testen, eerlijk is over prijzen en aanbod, geen contract oplegt en bereikbaar is als er iets misgaat."),
    ("Welke IPTV app is het beste?",
     "Op Samsung en LG: Smart IPTV of IBO Player. Op Android TV, Android box en Fire TV Stick: TiviMate of IPTV Smarters Pro. Op iPhone en iPad: Smarters Player Lite. Zie de <a href=\"/installatie/\">installatiegids</a>."),
    ("Wat is de beste IPTV?",
     "De beste IPTV is de dienst die op jouw momenten vloeiend speelt. Een gratis proef is de enige manier om dat zeker te weten."),
    ("Welke IPTV-aanbieder heeft de meeste internationale zenders?",
     f"Zenderaantallen van aanbieders zijn eigen opgaven en moeilijk te controleren. Bij ons zijn het {CH} zenders, ook internationale. Vraag de zenderlijst op via WhatsApp en controleer zelf of jouw zenders erbij zitten."),
    ("Welke IPTV app voor Samsung TV?",
     "Op een Samsung Smart TV gebruik je Smart IPTV of IBO Player, uit de app-winkel van de tv. Beide vragen een eigen activatie bij de maker van de app."),
    ("Hoe vind je een stabiele en betrouwbare IPTV-server?",
     "Test op drukke momenten, zoals 's avonds en tijdens grote wedstrijden, op je eigen verbinding. Een betrouwbare aanbieder biedt daar een proef voor en is bereikbaar als het beeld hapert."),
    ("Welke IPTV aanbieder is de beste?",
     "Er is geen vaste winnaar. Vergelijk aanbieders op stabiliteit, proef, prijs, contract en contact, zoals uitgelegd op " + BEST + "."),
    ("Hoe stel je IPTV in op een Smart TV voor live tv en VOD?",
     "Installeer een IPTV-app uit de winkel van je tv, voer je M3U-link of Xtream Codes-gegevens in en wacht tot de lijst geladen is. Live tv vind je onder de zenders, films en series (VOD) onder de bibliotheek van de app."),
    ("Wat houdt een compleet IPTV-aanbod in?",
     "Live zenders, films en series op aanvraag, een tv-gids (EPG), apps voor de gangbare apparaten en hulp bij installatie. Vraag vooraf wat er precies inzit."),
    ("Hoe kies je de beste IPTV-app?",
     "Kies eerst op apparaat en daarna op gebruiksgemak: een duidelijke tv-gids, werkt goed met de afstandsbediening en wordt bijgewerkt door de maker. Download altijd via de officiële bron."),
    ("Bevat een IPTV-app automatisch tv-zenders?",
     "Nee. Een IPTV-app is een lege speler. De zenders komen van je abonnement."),
    ("Waar kan ik een IPTV-abonnement kopen?",
     "Bij ons bestel je via WhatsApp: kies een looptijd op de <a href=\"/tarieven/\">pagina tarieven</a> en klik op „Bestellen via WhatsApp”."),
]
faq_body = (
    hero("datacenter", "Serverruimte met blauwe netwerkkabels, de techniek achter IPTV",
         "Hoe werkt IPTV? Antwoorden op de meestgestelde vragen",
         "Hoe werkt IPTV, wat doe je als IPTV niet meer werkt, en is IPTV legaal? Hier vind je de antwoorden, en hulp via WhatsApp als je er niet uitkomt.",
         crumb="FAQ")
    + f'''<section class="sec"><div class="wrap prose">
<span class="kicker">Problemen oplossen</span><h2>IPTV werkt niet meer? Zo los je het op</h2>
<ol><li>Start je tv, kastje en modem opnieuw op.</li>
<li>Controleer je internetsnelheid: 10 Mbit/s per scherm voor HD, 25 Mbit/s voor 4K.</li>
<li>Gebruik een netwerkkabel in plaats van wifi als dat kan.</li>
<li>Werk je IPTV-app bij of installeer hem opnieuw.</li>
<li>Controleer of je abonnement nog loopt.</li></ol>
<h3>IPTV Smarters Pro werkt niet meer</h3>
<p>Wis de cache van de app (Instellingen › Apps › IPTV Smarters Pro › Opslag), log opnieuw in en controleer of je de officiële versie gebruikt. Onofficiële kopieën stoppen vaak zonder waarschuwing.</p>
<h3>IPTV Smarters Home blijft hangen op account wisselen</h3>
<p>Sluit de app volledig af, wis de cache, start het apparaat opnieuw op en voeg het account opnieuw toe. Blijft het hangen, verwijder dan alle opgeslagen accounts en log opnieuw in.</p>
<h3>IPTV met VPN: nodig of niet?</h3>
<p>Een VPN is niet nodig om te kijken. Soms helpt een VPN als je internetprovider videostreams vertraagt, maar het kan ook vertraging toevoegen. Een VPN verandert niets aan de vraag of een bron legaal is.</p>
<p>Lukt het niet? <a href="{WA_HELP}" target="_blank" rel="noopener">Stuur ons een WhatsApp</a> met je apparaat en je app.</p>
<h2>Is IPTV legaal?</h2>
<p>IPTV als techniek is legaal: ook grote Nederlandse tv-aanbieders gebruiken het. Of je IPTV legaal kijken kunt, hangt af van de vraag of de aanbieder toestemming heeft van de rechthebbenden van de zenders, films en series.</p>
<p>Op vragen als “IPTV Nederland legaal” of “IPTV abonnement Nederland legaal” is het eerlijke antwoord: dat hangt af van de bron. Sinds het Filmspeler-arrest van het Europese Hof van Justitie (2017) mag je ook als kijker niet streamen uit een bron zonder toestemming van de rechthebbenden. Hetzelfde geldt voor een zogenaamd “illegaal kastje tv”: een kastje dat vooraf is ingesteld met zo'n pakket.</p>
<h3>Legale IPTV aanbieders herkennen</h3>
<p>Legale IPTV aanbieders kunnen laten zien dat ze de rechten hebben op wat ze uitzenden. Vraag daar dus naar, bij elke aanbieder.</p>
</div></section>'''
    + faq(faq_main, title="Alle vragen over IPTV", kicker="Vragen en antwoorden")
    + steps() + trial() + reviews()
)
write("/faq/", page("/faq/",
      f"Hoe werkt IPTV? Vragen, problemen en legaliteit | {B}",
      "Hoe werkt IPTV? Wat te doen als IPTV of IPTV Smarters Pro niet meer werkt, IPTV met VPN, en wanneer is IPTV legaal? Alle antwoorden.",
      faq_body, ld=[crumbs_ld("/faq/", "FAQ"), faq_ld(faq_main)], og_img="datacenter"))

# ================================================================ LEGAL (values from site-config.json only; missing = visible marker)
TODO = '<span class="todo">[Nog aan te vullen door de eigenaar]</span>'


def cfg(key):
    return esc(C[key]) if C.get(key) else TODO


def hosting_html():
    h = C.get("hosting")
    if not h:
        return TODO
    return re.sub(r"(https?://\S+)", r'<a href="\1" target="_blank" rel="noopener">\1</a>', esc(h))


WA_LINK = f'<a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp</a>'
PAY_BADGES = ["Visa", "Mastercard", "CB", "American Express", "Taptap Send"]  # plain text badges, no logos (from payment_methods)
legal = {
    "/colofon/": ("Colofon", f'''<h2>Uitgever van de site</h2><p>{esc(B)}<br>Naam: {cfg("publisher_name")}<br>Adres: {cfg("publisher_address")}<br>Contact: {WA_LINK}</p>
<h2>Hosting</h2><p>{hosting_html()}</p>
<h2>Intellectueel eigendom</h2><p>De teksten op deze site zijn van {esc(B)}. Foto's: Unsplash.</p>'''),
    "/algemene-voorwaarden/": ("Algemene voorwaarden", f'''<h2>Bestellen</h2><p>Bestellingen verlopen via WhatsApp. De geldende prijzen staan op de <a href="/tarieven/">pagina tarieven</a>.</p>
<h2>Looptijd</h2><p>Het abonnement geldt voor de gekozen looptijd. Het wordt niet automatisch verlengd.</p>
<h2>Betaling</h2><p>Eenmalige betaling. Betaalmethoden: {esc(C["payment_methods"]) if C.get("payment_methods") else TODO}.</p>
<div class="dev" style="margin-top:12px" role="list" aria-label="Geaccepteerde betaalmethoden">{"".join('<span role="listitem">%s</span>' % b for b in PAY_BADGES)}</div>
<h2>Gratis proef</h2><p>Vóór de aankoop kun je een gratis proef van 24&nbsp;uur aanvragen via WhatsApp, zonder creditcard. De proef stopt vanzelf en zet geen abonnement in gang.</p>
<h2>Terugbetaling</h2><p>Zie het <a href="/restitutiebeleid/">restitutiebeleid</a>.</p>
<h2>Overige voorwaarden</h2>
<p><b>Persoonlijk gebruik</b>: het abonnement is bedoeld voor persoonlijk gebruik. De inloggegevens zijn strikt persoonlijk: delen, doorverkopen of verder verspreiden van de toegang is verboden en kan leiden tot directe opschorting van het abonnement, zonder terugbetaling.</p>
<p><b>Kwaliteit van de dienst</b>: de beeldkwaliteit en het vloeiend afspelen hangen af van de internetverbinding van de klant (minimaal 10 Mbit/s per scherm in HD, 25 Mbit/s in 4K). De aanbieder is niet aansprakelijk voor onderbrekingen door de verbinding, de apparatuur of de internetprovider van de klant.</p>
<p><b>Ondersteuning</b>: de klantenservice is bereikbaar via {WA_LINK}.</p>
<p><b>Wijziging van de voorwaarden</b>: de aanbieder kan deze voorwaarden wijzigen; klanten worden vooraf geïnformeerd voordat wijzigingen ingaan.</p>'''),
    "/privacybeleid/": ("Privacybeleid", f'''<h2>Welke gegevens we verzamelen</h2><p>Deze site heeft geen formulieren. Als je ons een bericht stuurt via WhatsApp, gebruiken we je telefoonnummer en je berichten alleen om je aanvraag of bestelling af te handelen.</p>
<h2>Cookies en externe diensten</h2><p>De site laat lettertypen laden via Google Fonts en foto's via Unsplash; die diensten ontvangen daarbij technische gegevens zoals je IP-adres. De site plaatst zelf geen trackingcookies.</p>
<h2>Jouw rechten</h2><p>{TODO}</p>'''),
    "/restitutiebeleid/": ("Restitutiebeleid", f'''<h2>Eerst testen</h2><p>Vóór elke aankoop kun je een gratis proef van 24&nbsp;uur aanvragen, zonder creditcard.</p>
<h2>Voorwaarden voor terugbetaling</h2><p>Binnen 1 maand na aankoop kun je je abonnement volledig terugbetaald krijgen. Tussen 1 en 2 maanden na aankoop krijg je 50% van het betaalde bedrag terug. Na 2 maanden is terugbetaling niet meer mogelijk.</p>
<h2>Terugbetaling aanvragen</h2><p>Stuur je verzoek via {WA_LINK}.</p>'''),
}
for path, (name, content) in legal.items():
    body = f'''<section class="sec" style="padding-top:110px"><div class="wrap prose"><nav class="crumb" aria-label="Kruimelpad"><a href="/">Home</a> › {name}</nav><h1 style="font-size:clamp(1.8rem,4vw,2.6rem);margin-bottom:.6em">{name}</h1>{content}</div></section>'''
    write(path, page(path, f"{name} | {B}", f"{name} van {B}.", body, ld=[crumbs_ld(path, name)]))

# ================================================================ 404, sitemap, robots
nf = page("/404", f"Pagina niet gevonden | {B}", "Pagina niet gevonden.",
          '<section class="sec" style="padding-top:140px"><div class="wrap"><h1>Pagina niet gevonden</h1><h2 style="font-size:1.1rem;font-weight:600;color:var(--mut);margin-top:14px;font-family:Inter,sans-serif;letter-spacing:0">Deze pagina bestaat niet.</h2><div class="btns"><a class="btn btn-p" href="/">Terug naar home</a></div></div></section>')
nf = nf.replace('<meta name="robots" content="index,follow">', '<meta name="robots" content="noindex">')
open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8").write(nf)

prio = {"/": "1.0", "/tarieven/": "0.9", "/beste-iptv-nederland/": "0.9", "/installatie/": "0.8", "/zenders/": "0.8",
        "/proefabonnement/": "0.8", "/apparaten/": "0.7", "/faq/": "0.7"}
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for pth in PAGES:
    sm.append(f"<url><loc>{BASE}{pth}</loc><lastmod>{TODAY}</lastmod><priority>{prio.get(pth, '0.3')}</priority></url>")
sm.append("</urlset>")
open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm) + "\n")
open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
print("Built %d pages:" % len(PAGES), *PAGES, sep="\n  ")
