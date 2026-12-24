# -*- coding: utf-8 -*-
"""
Static site generator for the Netherlands IPTV site (Dutch, nl).
Every brand / domain / price / count / WhatsApp / legal value comes from ../site-config.json.
Change site-config.json, then run:  python3 tools/build.py
Output: static HTML at the repo root (index.html + one folder per page).

Live site: see "live_url" in site-config.json (Vercel, auto-deploys from main). Check it after every push.
"""
import hashlib
import json, os, re, html, urllib.parse, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, "site-config.json"), encoding="utf-8"))

B = C["brand"]
# Canonical/sitemap domain = "domain" in site-config.json (custom domain nederlandiptvone.online since 2026-12-02; apex is primary).
DOMAIN = re.sub(r"^https?://", "", str(C["domain"])).strip("/")
BASE = "https://" + DOMAIN
CH = C["channels"]
VOD = C["vod"]
UP = C["uptime"]
CUR = C["currency"]
WA = "".join(ch for ch in str(C["whatsapp"]) if ch.isdigit())
LANG = C.get("language", "nl")
TODAY = datetime.date.today().isoformat()
YEAR = datetime.date.today().year
COPYRIGHT_YEAR = 2026  # owner, 2026-12-12: footer stays "© 2026" — do not change without the owner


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
# Universal pricing model (owner, 2026-12-12): Premium 1/3/6/12 (HD & Full HD) + Diamond 3/6/12 (4K only).
# Text that quotes "the" price (homepage, FAQ, guarantee) uses Premium, the entry tier.
TIER_INFO = C.get("tiers", {})
def tier_label(t): return TIER_INFO.get(t, {}).get("label", t)
def tier_quality(t): return TIER_INFO.get(t, {}).get("quality", "")
PREMIUM = TIERS[0]
LONGEST = max(plans(PREMIUM), key=lambda p: p["months"])
CHEAPEST_PM = min(plans(PREMIUM), key=lambda p: p["price"] / p["months"])
SHORTEST = min(plans(PREMIUM), key=lambda p: p["months"])
# Every subscription is for 1 screen. Paid multi-screen plans removed 2026-12-12 (owner) — never re-add them.
# Payment methods: comma-separated in site-config.json ("payment_methods"), the single source for every mention.
PAY_LIST = [x.strip() for x in str(C.get("payment_methods", "")).split(",") if x.strip()]
PAY_OR = (", ".join(PAY_LIST[:-1]) + " of " + PAY_LIST[-1]) if len(PAY_LIST) > 1 else "".join(PAY_LIST)


def wa(msg):
    return "https://wa.me/%s?text=%s" % (WA, urllib.parse.quote(msg))


def wa_plan(p):
    return wa("Hallo, ik wil het abonnement %s %s (%s) bestellen bij %s."
              % (tier_label(p["name"]), months_label(p["months"]), money_txt(p["price"]), B))


WA_TRIAL = wa("Hallo, ik wil graag de gratis proef van 24 uur van %s. Mijn apparaat: " % B)
WA_INFO = wa("Hallo, ik heb een vraag over %s." % B)
WA_LIST = wa("Hallo, kunnen jullie mij de volledige zenderlijst van %s sturen?" % B)
WA_HELP = wa("Hallo, mijn IPTV werkt niet meer. Mijn apparaat en app: ")
WA_ORDER = wa("Hallo, ik wil een abonnement bestellen bij %s. Mijn apparaat: " % B)
# WhatsApp choice popup (owner, 2026-12-14): 4 options, each with its own prefilled Dutch message
WAM_TRIAL = wa("Hallo, ik wil graag informatie over %s en de gratis proef van 24 uur. Mijn apparaat: " % B)
WAM_ORDER = wa("Hallo, ik wil een abonnement bestellen of verlengen bij %s. Mijn apparaat: " % B)
WAM_ACCESS = wa("Hallo, ik ben al klant van %s en heb hulp nodig met mijn toegang (verbindingsprobleem of codes kwijt). Mijn apparaat en app: " % B)
WAM_BUG = wa("Hallo, ik ben al klant van %s en wil een bug melden: " % B)
WA_BARE = "https://wa.me/%s" % WA


# Responsive images: same Unsplash photo at 480/800/1200 px (q=80); src stays the 1200 px URL as fallback.
# `sizes` = the real rendered width per layout (content area = 1200px wrap - 2x22px padding = 1156px).
SZ_FULL = "100vw"                                                                                  # homepage full-bleed hero
SZ_FRAME = "(max-width: 900px) calc(100vw - 62px), (max-width: 1200px) calc(37.5vw - 58px), 392px"   # subpage hero frame (.75fr col, gap 64, 18px offset)
SZ_SPLIT = "(max-width: 900px) calc(100vw - 58px), (max-width: 1200px) calc(50vw - 72px), 530px"     # text + photo split (1fr/1fr, gap 72, 14px bracket)
SZ_DEV = "(max-width: 900px) calc(100vw - 58px), (max-width: 1200px) calc(45vw - 50px), 480px"       # devices block (.9fr/1.1fr, gap 56)
SZ_FEAT = "(max-width: 1000px) calc(100vw - 44px), (max-width: 1200px) calc(33.3vw - 29px), 370px"   # homepage 3 photo cards (gap 22)
SZ_BAND = "(max-width: 900px) calc(100vw - 44px), (max-width: 1200px) calc(42.5vw - 42px), 470px"    # orange band photo (1.15fr/.85fr, gap 56)
SZ_DCARD = "(max-width: 900px) calc(100vw - 44px), (max-width: 1200px) calc(50vw - 33px), 570px"     # apparaten device cards (2 cols, gap 22)


def img(pid, alt, cls="", eager=False, sizes=SZ_FULL):
    u = "https://images.unsplash.com/photo-%s?w=%d&q=80"
    src = u % (pid, 1200)
    srcset = ", ".join("%s %dw" % (u % (pid, w), w) for w in (480, 800, 1200))
    return ('<img src="%s" srcset="%s" sizes="%s" alt="%s" width="1200" height="800"%s%s>'
            % (src, srcset, sizes, esc(alt), ' class="%s"' % cls if cls else "",
               ' fetchpriority="high"' if eager else ' loading="lazy" decoding="async"'))



# Homepage hero background: Illustrated IPTV player interface, served in responsive WebP sizes.
HERO_HOME_IMG = "/assets/hero-iptv-interface-%d.webp"
HERO_HOME_ALT = "Illustratie van een IPTV-speler met live sport, tv-kanalen en een elektronische programmagids"
HERO_HOME_MOBILE = "/assets/hero-iptv-interface-mobile-%d.webp"   # Portrait crop for phones and tablets (<=768px)
HERO_HOME_OG = "/assets/og-hero-cinematic.jpg"   # Existing social-share JPEG; kept separate from the visible homepage hero.


def hero_home_img():
    srcset = ", ".join("%s %dw" % (HERO_HOME_IMG % w, w) for w in (960, 1280, 1920))
    msrcset = ", ".join("%s %dw" % (HERO_HOME_MOBILE % w, w) for w in (720, 1080))
    # <=768px: portrait image; in a ~1000px tall hero it renders ~2/3 of the hero height wide, hence sizes=680px
    return ('<picture><source media="(max-width: 768px)" srcset="%s" sizes="680px" width="1080" height="1620">'
            '<img src="%s" srcset="%s" sizes="100vw" alt="%s" width="1920" height="1080" fetchpriority="high"></picture>'
            % (msrcset, HERO_HOME_IMG % 1920, srcset, esc(HERO_HOME_ALT)))


# Real Unsplash photos (ids found on unsplash.com search pages, 2026-12-02). Dutch themes: canals, football,
# Dutch living rooms, families watching tv. NONE of these ids is used on the France site — never reuse a France id.
I = {
    "canal_dusk":     "1759720694996-5f6b3435fe5a",  # Amsterdam canal houses at dusk (not used anymore since 2026-12-12)
    "home_hero":      "1757778796965-97bae5b4411c",  # big TV on in a dark living room, live sports match on screen (homepage hero, 2026-12-07)
    "canal_night":    "1780424589017-f31af23cca62",  # illuminated canal houses reflected in water at night
    "stadium_night":  "1762013315117-1c8005ad2b41",  # football match in a packed stadium at night
    "stadium_full":   "1473976345543-9ffc928e648d",  # packed stadium at night during a match, full stands
    "family_popcorn": "1665827491450-c6f329f2285c",  # woman and two children eating popcorn, watching a film at home
    "friends_match":  "1772724317636-d876f3986b7e",  # friends watching a football match on tv at home
    "friends_cheer":  "1772724317465-1b229eab9c07",  # friends excitedly watching a sports event at home
    "father_son":     "1758687125692-67b417688fb3",  # father and son watching tv with popcorn
    "women_popcorn":  "1758525862392-1b25015f3fe1",  # two women watching tv and eating popcorn
    "couch_stream":   "1593619491895-26ff4bd9e8ff",  # man relaxed on the couch with a cup, TV on showing a streaming grid
    "living_tv":      "1694032007593-8ead82259b11",  # living room with a large flat screen tv
    "couch_tv":       "1721733258410-35e699661ad6",  # person on a couch in front of a flat screen tv
    "women_wall_tv":  "1692188071339-2825a8a997f1",  # two women on a couch watching a film on a wall-mounted TV
    "tv_brick":       "1613280194169-6bb2f32a6bfa",  # flat screen tv switched on near a brick wall
    "remote_point":   "1522869635100-9f4c5e86aa37",  # person pointing a remote at a tv
    "remote_wood":    "1586081467622-7acbbc73da3f",  # black remote control on a wooden table
    "iphone_youtube": "1585692614093-62dab82e9d08",  # hands holding an iPhone showing YouTube with video thumbnails
    "phone_video":    "1758273706831-3df20dcfdafe",  # woman holding a smartphone horizontally, watching a video
    "men_phone":      "1551612084-0fdf19cb8f72",     # two men watching something on a smartphone
    "laptop_netflix": "1588672455574-c4d93ec7e525",  # laptop in the dark with a streaming logo on screen
    "match_dark":     "1730933900185-6bf7eeefe23f",  # two people in a dark room watching a live football match on TV
    "remote_film":    "1593784991188-c899ca07263b",  # hand holding a remote, TV on behind with a film on screen
    "living_lights":  "1641232458416-feace752b346",  # cosy living room at night with fairy lights, TV on showing a film with subtitles
}

NAV = [
    ("/", "Home"),
    ("/beste-iptv-nederland/", "Beste IPTV"),
    ("/tarieven/", "Tarieven"),
    ("/zenders/", "Zenders"),
    ("/installatie/", "Installatie"),
    ("/proefabonnement/", "Proef"),
    ("/faq/", "FAQ"),
    ("/blog/", "Blog"),
]
NOINDEX = set()
# Header menu: "Beste IPTV" intentionally left out (owner, 2026-12-14); it stays in the footer (fnav uses NAV) and is reached via body links.
NAV_HEADER = [(u, n) for u, n in NAV if u != "/beste-iptv-nederland/"]
LEGAL = [
    ("/colofon/", "Colofon"),
    ("/algemene-voorwaarden/", "Algemene voorwaarden"),
    ("/privacybeleid/", "Privacybeleid"),
    ("/restitutiebeleid/", "Restitutiebeleid"),
]

# ---- Design: "Oranje bij nacht". Warm near-black base, Dutch orange #FF6B00 as the single accent.
# Orange behind text always takes dark text (--on-or, 6.6:1). Colours live here only.
CSS = r"""
:root{--bg:#0d0b0a;--bg2:#15110f;--card:#1b1613;--card2:#231d19;--line:#342b25;--txt:#f7f2ed;--mut:#c8bdb3;--or:#FF6B00;--or-rgb:255,107,0;--on-or:#1a0b00;--or-txt:#FF8F45;--r:6px;--fh:Archivo,"Arial Narrow",system-ui,sans-serif}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{background:var(--bg);color:var(--txt);font:16.5px/1.65 "DM Sans",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;overflow-x:hidden}
img{max-width:100%;height:auto;display:block}
a{color:var(--or-txt);text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:3px}
a:hover{color:#fff}
p{line-height:1.7}.hero-home p{line-height:1.65}
h1,h2,h3,h4{font-family:var(--fh);font-stretch:75%;line-height:1.05;letter-spacing:-.01em}
h1{font-size:clamp(2rem,6.2vw,4.6rem);font-weight:900;overflow-wrap:break-word}
h2{font-size:clamp(1.9rem,4.4vw,3rem);font-weight:800;margin-bottom:.65em}
h3{font-size:1.4rem;font-weight:800;margin-bottom:.4em;line-height:1.15}
h4{font-size:1.1rem;font-weight:700}
p+p{margin-top:.8em}
.wrap{width:100%;max-width:1200px;margin:0 auto;padding:0 22px}
@supports(padding:max(0px)){.wrap{padding-left:max(22px,env(safe-area-inset-left));padding-right:max(22px,env(safe-area-inset-right))}}
.sec{padding:104px 0}.sec.alt{background:var(--bg2)}.sec.oband{padding:88px 0}
@media(max-width:760px){.sec{padding:96px 0}.sec.oband{padding:88px 0}}
.kicker{display:flex;align-items:center;gap:12px;color:var(--or-txt);font-weight:700;font-size:.78rem;letter-spacing:.2em;text-transform:uppercase;margin-bottom:1em}
.kicker::before{content:"";width:28px;height:3px;background:var(--or);flex:none}
.lead{color:var(--mut);font-size:1.1rem;max-width:65ch}.hero-sub .lead{max-width:720px}
.mut{color:var(--mut)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:.5em;padding:.95em 1.5em;border-radius:var(--r);font-weight:700;border:2px solid transparent;transition:background .15s,color .15s,border-color .15s;text-decoration:none;text-align:center;line-height:1.2}
.btn-p,.btn-wa{background:var(--or);color:var(--on-or);border-color:var(--or)}
.btn-p:hover,.btn-wa:hover{background:#ff8126;color:var(--on-or)}
.btn-s{background:transparent;color:var(--txt);border-color:var(--txt)}
.btn-s:hover{background:var(--txt);color:var(--bg)}
.btn-g{background:var(--card2);border-color:var(--line);color:var(--txt)}
.btn-g:hover{border-color:var(--or);color:var(--txt)}
.btn-dark{background:var(--on-or);color:#fff;border-color:var(--on-or)}.btn-dark:hover{background:#000;color:#fff}
.btn-line{background:transparent;color:var(--on-or);border-color:var(--on-or)}.btn-line:hover{background:rgba(0,0,0,.08);color:var(--on-or)}
.btns{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}
/* header */
.hd{position:sticky;top:0;z-index:50;background:rgba(13,11,10,.94);border-bottom:1px solid var(--line);transition:box-shadow .25s ease,border-color .25s ease}
.hd.scrolled{box-shadow:0 10px 28px -12px rgba(0,0,0,.8);border-bottom-color:rgba(var(--or-rgb),.45)}
.hd .wrap{display:flex;align-items:center;justify-content:space-between;height:70px;gap:16px}
.logo{display:inline-flex;align-items:center;gap:10px;font-family:var(--fh);font-stretch:75%;color:var(--txt);white-space:nowrap;text-decoration:none;text-transform:uppercase;line-height:1}
.logo .lt{display:flex;flex-direction:column;gap:4px}
.logo .l1{font-weight:900;font-size:1.25rem;letter-spacing:.05em;color:#fff}
.logo .l2{font-weight:800;font-size:.9rem;letter-spacing:.58em;color:var(--or-txt)}
.logo:hover{color:var(--txt)}
.logo svg{width:40px;height:40px;flex:none;border-radius:23%;box-shadow:0 0 14px rgba(var(--or-rgb),.42),0 0 3px rgba(var(--or-rgb),.35)}
.logo{min-width:0}
.nav{display:flex;gap:4px;align-items:center;margin-left:auto}
.nav a{color:var(--mut);padding:10px 10px;font-weight:700;font-size:.8rem;letter-spacing:.09em;text-transform:uppercase;text-decoration:none}
.nav a{transition:color .15s ease}.nav a:hover{color:var(--or-txt)}
.nav a[aria-current]{color:var(--or-txt);text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:7px;text-decoration-color:var(--or)}
.hd-cta{flex:none;margin-left:10px;padding:.7em 1.1em;font-size:.8rem;font-weight:700;letter-spacing:.04em;text-transform:uppercase;border-radius:999px;gap:.45em;white-space:nowrap;color:var(--on-or);border:0;background:linear-gradient(180deg,#ff7d1f,#ff5f00);box-shadow:0 6px 18px -6px rgba(var(--or-rgb),.75),inset 0 1px 0 rgba(255,255,255,.28)}
.hd-cta:hover{color:var(--on-or);background:linear-gradient(180deg,#ff8a33,#ff6a0a)}
.hd-cta .wa-ic{width:17px;height:17px}
@media(min-width:1101px) and (max-width:1240px){.nav{gap:0}.nav a{padding:10px 7px;letter-spacing:.06em}.hd-cta{margin-left:6px;padding:.7em .85em;font-size:.76rem}}
.burger{display:none;flex:none;background:none;border:2px solid var(--line);color:var(--txt);border-radius:var(--r);width:46px;height:42px;font-size:1.2rem;cursor:pointer}
@media(max-width:1100px){.burger{display:block}.nav{position:absolute;top:71px;left:0;right:0;flex-direction:column;align-items:stretch;background:var(--bg2);border-bottom:3px solid var(--or);padding:10px 22px 22px;display:none}.nav.open{display:flex}.nav a{padding:14px 4px;border-bottom:1px solid var(--line)}.nav a[aria-current]{box-shadow:inset 3px 0 0 var(--or);padding-left:12px}.hd-cta{margin-left:auto;padding:.62em .95em;min-height:42px}.burger{margin-left:8px}}
@media(max-width:580px){.hd-cta{width:44px;height:42px;padding:0}.hd-cta-t{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.hd-cta .wa-ic{width:21px;height:21px;margin:0}.logo{gap:8px}.logo svg{width:34px;height:34px}.logo .lt{gap:3px}.logo .l1{font-size:1.06rem}.logo .l2{font-size:.763rem}.hd .wrap{gap:8px}}
@media(max-width:360px){.hd .wrap{padding:0 14px}.logo{gap:7px}.logo svg{width:30px;height:30px}.logo .l1{font-size:.96rem}.logo .l2{font-size:.691rem}.burger{margin-left:6px;width:44px}}
@media(prefers-reduced-motion:reduce){.hd,.nav a{transition:none}}
/* subpage hero: text + framed photo with an offset orange block */
.hero-sub{padding:64px 0 84px;background:radial-gradient(60% 80% at 100% 0%,rgba(var(--or-rgb),.12),transparent 60%),var(--bg)}
.hsub{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,.75fr);gap:64px;align-items:center}
.hero-sub .lead{margin-top:20px}
.frame{position:relative;margin:0 18px 18px 0;isolation:isolate}
.frame::before{content:"";position:absolute;inset:18px -18px -18px 18px;background:var(--or);z-index:-1;border-radius:var(--r)}
.frame img{width:100%;aspect-ratio:4/5;object-fit:cover;border-radius:var(--r);filter:saturate(.95) contrast(1.02)}
@media(max-width:900px){.hsub{grid-template-columns:minmax(0,1fr);gap:40px}.frame img{aspect-ratio:16/10}.hero-sub{padding:40px 0 64px}}
.crumb{font-size:.82rem;color:var(--mut);margin-bottom:18px;letter-spacing:.04em}.crumb a{color:var(--mut)}
/* homepage hero (owner-approved 2026-12-12): photo + protruding frosted-glass panel + glass scoreboard */
.hero-home{position:relative;isolation:isolate;overflow:hidden;text-align:center;padding:96px 0 64px;border-bottom:4px solid var(--or)}
.hero-home>picture>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2}
.hero-home::after{content:"";position:absolute;inset:0;z-index:-1;background:radial-gradient(50% 55% at 50% 45%,rgba(var(--or-rgb),.28),transparent 70%),linear-gradient(180deg,rgba(13,11,10,.52) 0%,rgba(13,11,10,.44) 40%,rgba(13,11,10,.64) 65%,rgba(13,11,10,.88) 85%,var(--bg) 100%)}
@media(max-width:768px){.hero-home::after{background:radial-gradient(50% 55% at 50% 45%,rgba(var(--or-rgb),.28),transparent 70%),linear-gradient(180deg,rgba(13,11,10,.64) 0%,rgba(13,11,10,.52) 30%,rgba(13,11,10,.44) 45%,rgba(13,11,10,.64) 65%,rgba(13,11,10,.88) 85%,var(--bg) 100%)}}
.hpanel{position:relative;max-width:900px;margin:0 auto;padding:44px clamp(22px,5vw,56px) 34px;border-radius:20px;background:radial-gradient(115% 46% at 50% 27%,rgba(13,11,10,.8),transparent 100%),linear-gradient(180deg,rgba(22,18,15,.06),rgba(13,11,10,.1));border:1px solid rgba(255,214,184,.32);border-top-color:rgba(255,240,226,.62);border-bottom-color:rgba(255,176,120,.2);-webkit-backdrop-filter:blur(11px) saturate(1.45);backdrop-filter:blur(11px) saturate(1.45);box-shadow:0 40px 90px -30px rgba(0,0,0,.9),0 18px 40px -20px rgba(0,0,0,.7),0 0 70px -10px rgba(var(--or-rgb),.35),inset 0 1px 0 rgba(255,246,236,.5),inset 0 22px 26px -24px rgba(255,236,218,.3),inset 1px 0 0 rgba(255,226,204,.1),inset -1px 0 0 rgba(255,226,204,.1),inset 0 -1px 0 rgba(var(--or-rgb),.12)}
.hpanel h1,.hpanel .lead,.htrust{text-shadow:0 0 2px rgba(0,0,0,.85),0 1px 3px rgba(0,0,0,.8),0 2px 22px rgba(0,0,0,.65)}
.cell b,.cell span{text-shadow:0 0 2px rgba(0,0,0,.8),0 1px 3px rgba(0,0,0,.7)}
/* glass edges + soft diagonal sheen (owner, 2026-12-14) */
.hpanel::before{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;background:linear-gradient(128deg,rgba(255,244,232,.075) 0%,rgba(255,244,232,.03) 22%,transparent 42%,transparent 70%,rgba(255,200,160,.035) 100%)}
.hero-home h1{position:relative;max-width:1000px;margin:0 auto;font-size:clamp(2rem,5.2vw,4.2rem);text-transform:uppercase;letter-spacing:0;color:#fff}
.hero-home h1 .or{color:var(--or);text-shadow:0 0 2px rgba(0,0,0,.95),0 0 5px rgba(0,0,0,.9),0 0 10px rgba(0,0,0,.8),0 1px 3px rgba(0,0,0,.85),0 2px 24px rgba(0,0,0,.7)}
.hero-home .lead{position:relative;margin:22px auto 0;color:#ece5df;max-width:680px}
.hpanel .btns{position:relative;justify-content:center;margin-top:30px}
.hpanel .btn{border-radius:999px;padding:1em 1.6em}
.hpanel .btn-wa{font-size:1.05rem;padding:1.05em 1.9em;animation:pulse 2.4s ease-out infinite}
.hpanel .btn-s{border-color:rgba(255,255,255,.75);background:rgba(13,11,10,.35)}
.hpanel .btn-s:hover{background:#fff;color:var(--bg)}
.htrust{position:relative;margin-top:18px;color:#cfc6be;font-size:.88rem;letter-spacing:.02em}
.board{position:relative;display:grid;grid-template-columns:auto repeat(4,minmax(0,1fr));margin:26px auto 0;max-width:900px;border-radius:18px;overflow:hidden;text-align:left;background:linear-gradient(180deg,rgba(22,18,15,.24),rgba(13,11,10,.3));border:1px solid rgba(255,214,184,.32);border-top-color:rgba(255,240,226,.62);border-bottom-color:rgba(255,176,120,.2);-webkit-backdrop-filter:blur(11px) saturate(1.45);backdrop-filter:blur(11px) saturate(1.45);box-shadow:0 24px 60px -28px rgba(0,0,0,.85),0 0 50px -16px rgba(var(--or-rgb),.25)}
.board::after{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;box-shadow:inset 0 1px 0 rgba(255,246,236,.5),inset 0 18px 22px -20px rgba(255,236,218,.26),inset 1px 0 0 rgba(255,226,204,.1),inset -1px 0 0 rgba(255,226,204,.1),inset 0 -1px 0 rgba(var(--or-rgb),.12);background:linear-gradient(128deg,rgba(255,244,232,.06) 0%,rgba(255,244,232,.02) 20%,transparent 36%)}
.board-live{display:flex;align-items:center;gap:8px;padding:0 22px;background:var(--or);color:var(--on-or);font-weight:800;font-size:.8rem;letter-spacing:.18em}
.board-live i{width:9px;height:9px;border-radius:50%;background:var(--on-or);animation:blink 1.4s steps(2,start) infinite}
@keyframes blink{to{visibility:hidden}}
.cell{padding:20px 22px;border-left:1px solid rgba(255,255,255,.1)}
.cell b{display:block;font-family:var(--fh);font-stretch:75%;font-size:2.3rem;font-weight:900;line-height:1;color:var(--or);font-variant-numeric:tabular-nums}
.cell span{display:block;margin-top:7px;color:#cfc6be;font-size:.76rem;letter-spacing:.12em;text-transform:uppercase;font-weight:700}
@media(max-width:760px){.cell{padding:16px 14px}.cell b{font-size:1.8rem}.board{grid-template-columns:repeat(2,minmax(0,1fr))}.board-live{grid-column:1/-1;padding:10px 18px}.cell{border-top:1px solid rgba(255,255,255,.1)}.cell:nth-child(2n){border-left:0}.hero-home{padding:64px 0 44px}}
@media(max-width:600px){.hpanel{padding:30px 20px 24px}.hpanel .btns{flex-direction:column;align-items:stretch}.hpanel .btn{width:100%}}
@media(prefers-reduced-motion:reduce){.board-live i,.hpanel .btn-wa{animation:none}}
/* split section: text + photo with an orange corner bracket */
.split{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:72px;align-items:center}
.split.rev .shot{order:-1}
.shot{position:relative;margin:14px 0 0 14px}
.shot::before{content:"";position:absolute;top:-14px;left:-14px;width:96px;height:96px;border-top:4px solid var(--or);border-left:4px solid var(--or)}
.shot img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:var(--r)}
@media(max-width:900px){.split{grid-template-columns:minmax(0,1fr);gap:36px}.split.rev .shot{order:0}}
/* feature cards (homepage) */
.feat{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px}
.fcard{background:var(--card);border:1px solid var(--line);border-radius:var(--r);overflow:hidden;display:flex;flex-direction:column}
.fcard img{width:100%;aspect-ratio:16/10;object-fit:cover}
.fcard .fb{padding:26px 24px 30px;border-top:4px solid var(--or);flex:1}
.fcard h2{font-size:1.75rem}
.fcard p,.fcard li{color:var(--mut)}
@media(max-width:1000px){.feat{grid-template-columns:minmax(0,1fr)}}
/* cards & grids */
.g4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px}
.g2c{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
@media(max-width:900px){.g4{grid-template-columns:repeat(2,minmax(0,1fr))}.g2c{grid-template-columns:minmax(0,1fr)}}
@media(max-width:480px){.g4{grid-template-columns:minmax(0,1fr)}}
.card{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:28px}
.card p{color:var(--mut)}
.cat{border-top:4px solid var(--or)}
/* /zenders/ category photos + channel chips (owner, 2026-12-14) */
.cat-pic{display:flex;flex-direction:column;overflow:hidden}
.cat-im{display:block;width:calc(100% + 56px);max-width:none;height:auto;aspect-ratio:3/2;object-fit:cover;margin:-28px -28px 22px;border-radius:calc(var(--r) - 2px) calc(var(--r) - 2px) 0 0}
.sec.sec-chan{padding-top:0}
.chips{list-style:none;display:flex;flex-wrap:wrap;gap:10px;margin:26px 0 0;padding:0}
.chips li{padding:.55em 1.05em;border-radius:999px;background:rgba(255,255,255,.05);border:1px solid rgba(var(--or-rgb),.38);color:#fff;font-weight:700;font-size:.95rem;line-height:1.2;white-space:nowrap}
.chips-end{margin-top:22px;color:var(--mut)}
.chips-end a{color:var(--or-txt);font-weight:700}
a.card{color:var(--txt);text-decoration:none;position:relative;padding-right:46px;transition:border-color .15s,background .15s}
a.card::after{content:"→";position:absolute;right:20px;top:22px;color:var(--or-txt);font-weight:800;font-size:1.2rem}
a.card:hover{border-color:var(--or);background:var(--card2);color:var(--txt)}
.list{list-style:none;margin-top:16px}
.list li{padding-left:30px;position:relative;margin:.55em 0;color:var(--mut)}
.list li::before{content:"";position:absolute;left:0;top:.45em;width:16px;height:9px;border-left:3px solid var(--or);border-bottom:3px solid var(--or);transform:rotate(-45deg)}
/* trust strip */
.tstrip{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border-top:1px solid var(--line);border-bottom:1px solid var(--line);margin-top:30px}
.ti{display:flex;gap:18px;padding:30px 28px}
.ti+.ti{border-left:1px solid var(--line)}
.ti .gl{flex:none;width:52px;height:52px;display:grid;place-items:center;background:var(--or);color:var(--on-or);font-weight:900;font-size:1.4rem;border-radius:var(--r)}
.ti p{color:var(--mut)}
@media(max-width:900px){.tstrip{grid-template-columns:minmax(0,1fr)}.ti+.ti{border-left:0;border-top:1px solid var(--line)}.ti{padding:24px 0}}
/* pricing: frosted-glass cards (owner-approved design, 2026-12-12) */
.sec.glow{background:radial-gradient(55% 60% at 50% 55%,rgba(var(--or-rgb),.20),transparent 70%),radial-gradient(35% 40% at 15% 30%,rgba(var(--or-rgb),.10),transparent 70%),var(--bg)}
.sec.alt.glow{background:radial-gradient(55% 60% at 50% 55%,rgba(var(--or-rgb),.20),transparent 70%),radial-gradient(35% 40% at 15% 30%,rgba(var(--or-rgb),.10),transparent 70%),var(--bg2)}
.tier-h{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:8px;margin:36px 0 26px;padding-bottom:12px;border-bottom:1px solid var(--line)}
.tier-h h3{font-size:1.6rem;margin:0;text-transform:uppercase;letter-spacing:.02em}
.plans{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px;align-items:stretch;padding-top:10px}
@media(min-width:1101px){.plans.n3{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:1100px){.plans{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:620px){.plans{grid-template-columns:minmax(0,1fr);gap:22px}}
.plan{position:relative;display:flex;flex-direction:column;padding:34px 28px 28px;border-radius:18px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.12);-webkit-backdrop-filter:blur(14px) saturate(1.2);backdrop-filter:blur(14px) saturate(1.2);box-shadow:0 22px 50px -26px rgba(0,0,0,.85),inset 0 1px 0 rgba(255,255,255,.06)}
.plan.hl{background:linear-gradient(180deg,rgba(var(--or-rgb),.18),rgba(var(--or-rgb),.07));border-color:rgba(var(--or-rgb),.9);box-shadow:0 0 0 1px rgba(var(--or-rgb),.35),0 26px 60px -22px rgba(var(--or-rgb),.5),inset 0 1px 0 rgba(255,255,255,.08)}
@media(min-width:1101px){.plan.hl{transform:scale(1.04);z-index:1}}
.plan .tag{position:absolute;top:-13px;left:50%;transform:translateX(-50%);background:var(--or);color:var(--on-or);font-size:.72rem;font-weight:800;padding:5px 13px;border-radius:999px;text-transform:uppercase;letter-spacing:.08em;white-space:nowrap}
.plan .dur{font-weight:700;font-size:.95rem;color:#ece5df;letter-spacing:.02em}
.plan .pmo{font-family:var(--fh);font-stretch:75%;font-weight:900;font-size:2.7rem;line-height:1;color:#fff;margin-top:14px;white-space:nowrap}
.plan .pmo small{font-size:1.15rem;font-weight:800;color:#ece5df;margin-left:2px}
.plan .tot{color:#ddd5ce;font-size:.92rem;margin-top:8px}
.plan ul{list-style:none;margin:22px 0 26px;padding-top:20px;border-top:1px solid rgba(255,255,255,.1);display:flex;flex-direction:column;gap:10px;flex:1}
.plan li{position:relative;padding-left:31px;color:#f1ebe5;font-size:.93rem;line-height:1.4}
.plan li::before{content:"✓";position:absolute;left:0;top:-1px;width:21px;height:21px;border-radius:50%;background:var(--or);color:var(--on-or);font-size:.74rem;font-weight:900;display:grid;place-items:center}
.plan .btn{width:100%;border-radius:999px;padding:.95em .45em;min-height:50px;font-size:.92rem;gap:.4em;white-space:nowrap}
@media(min-width:1101px) and (max-width:1240px){.plan .btn{font-size:.86rem}}
@media(min-width:1101px){.plans:not(.n3) .plan{padding-left:24px;padding-right:24px}}
@media(max-width:359px){.plan{padding:30px 24px 24px}}
.plan.hl .btn{animation:pulse 2.4s ease-out infinite}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(var(--or-rgb),.55)}70%{box-shadow:0 0 0 14px rgba(var(--or-rgb),0)}100%{box-shadow:0 0 0 0 rgba(var(--or-rgb),0)}}
.plan .btn{position:relative}
.plan .btn::after{content:"";position:absolute;inset:0;border-radius:inherit;z-index:-1;pointer-events:none;box-shadow:0 0 8px 0 rgba(var(--or-rgb),.28);animation:cglow 2.8s ease-in-out infinite}
@keyframes cglow{0%,100%{box-shadow:0 0 8px 0 rgba(var(--or-rgb),.28)}50%{box-shadow:0 0 26px 4px rgba(var(--or-rgb),.58)}}
@media(prefers-reduced-motion:reduce){.plan.hl .btn,.plan .btn::after{animation:none}}
.pselw{display:none}
@media(max-width:768px){.pselw{display:block;margin:4px 0 26px}
.psel-lab{display:flex;align-items:center;justify-content:center;gap:8px;margin:0 0 10px;color:#ece5df;font-weight:700;font-size:.84rem;letter-spacing:.06em;text-transform:uppercase}
.psel-lab i{font-style:normal;color:var(--or-txt);font-size:1rem;line-height:1;display:inline-block;animation:bob 1.6s ease-in-out infinite}
.psel{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:7px}
.psel button{position:relative;overflow:hidden;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;min-height:50px;padding:6px 3px;border-radius:999px;border:1px solid rgba(255,255,255,.38);background:rgba(255,255,255,.04);color:#f1ebe5;font:inherit;font-weight:700;font-size:.8rem;line-height:1.1;cursor:pointer;-webkit-tap-highlight-color:transparent}
.psel button small{display:block;font-size:.66rem;font-weight:600;color:#d6cdc5;white-space:nowrap}
.psel button[aria-pressed=true]{background:var(--or);border-color:var(--or);color:var(--on-or)}
.psel button[aria-pressed=true] small{color:var(--on-or)}
.psel button[aria-pressed=true]::after{content:"";position:absolute;top:0;bottom:0;left:0;width:45%;background:linear-gradient(105deg,transparent,rgba(255,255,255,.55),transparent);transform:translateX(-140%);animation:shine 4.5s ease-in-out 1.2s infinite;pointer-events:none}
.psel button:focus-visible{outline:2px solid #fff;outline-offset:3px}
.psel button[aria-pressed=false]{animation:seq 3.2s ease-out infinite}
.psel button:nth-child(2){animation-delay:.4s}.psel button:nth-child(3){animation-delay:.8s}.psel button:nth-child(4){animation-delay:1.2s}
.plans.js-sel{grid-template-columns:minmax(0,1fr)}
.plans.js-sel .plan{display:none}
.plans.js-sel .plan.on{display:flex;animation:pin .28s ease-out}}
@media(max-width:374px){.psel{gap:5px}.psel button{font-size:.72rem;padding:6px 2px}.psel button small{font-size:.6rem}}
@keyframes pin{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
@keyframes bob{0%,100%{transform:translateY(-2px)}50%{transform:translateY(3px)}}
@keyframes shine{0%{transform:translateX(-140%)}30%,100%{transform:translateX(330%)}}
@keyframes seq{0%{box-shadow:0 0 0 0 rgba(var(--or-rgb),.7);border-color:var(--or);transform:scale(1)}10%{transform:scale(1.06)}28%{box-shadow:0 0 0 11px rgba(var(--or-rgb),0);border-color:rgba(255,255,255,.38);transform:scale(1)}100%{box-shadow:0 0 0 0 rgba(var(--or-rgb),0);border-color:rgba(255,255,255,.38);transform:scale(1)}}
@media(prefers-reduced-motion:reduce){.plans.js-sel .plan.on,.psel-lab i,.psel button[aria-pressed],.psel button[aria-pressed=true]::after{animation:none}.psel button[aria-pressed=true]::after{display:none}}
.ptog{display:grid;grid-template-columns:1fr 1fr;gap:6px;width:100%;max-width:580px;margin:0 auto 28px;padding:6px;border-radius:999px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.14);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}
.ptog button{min-height:48px;padding:8px 14px;border-radius:999px;border:1px solid rgba(255,255,255,.25);background:transparent;color:#f1ebe5;font:inherit;font-weight:700;font-size:.95rem;line-height:1.15;cursor:pointer;-webkit-tap-highlight-color:transparent}
.ptog button[aria-pressed=true]{background:var(--or);border-color:var(--or);color:var(--on-or);animation:tglow 3.4s ease-in-out infinite}
.ptog button[aria-pressed=false]{animation:thalo 2.6s ease-out infinite}
.ptog button:focus-visible{outline:2px solid #fff;outline-offset:3px}
.tierb.off{display:none}
.ptogged{overflow-anchor:none}
.alltar{text-align:center;margin:26px 0 0}.alltar a{color:var(--or-txt);font-weight:700;text-underline-offset:3px}
@media(min-width:769px) and (max-width:1100px){.ptogged .plans.n3>.plan:nth-child(3){grid-column:1/-1;justify-self:center;width:calc(50% - 10px)}}
@media(max-width:768px){.ptog{margin-bottom:20px}.ptog button{font-size:.84rem;padding:6px 8px}}
@keyframes thalo{0%{box-shadow:0 0 0 0 rgba(var(--or-rgb),.55);border-color:rgba(var(--or-rgb),.85)}70%{box-shadow:0 0 0 9px rgba(var(--or-rgb),0);border-color:rgba(255,255,255,.25)}100%{box-shadow:0 0 0 0 rgba(var(--or-rgb),0);border-color:rgba(255,255,255,.25)}}
@keyframes tglow{0%,100%{box-shadow:0 0 10px rgba(var(--or-rgb),.25)}50%{box-shadow:0 0 24px rgba(var(--or-rgb),.55)}}
@media(prefers-reduced-motion:reduce){.ptog button{animation:none!important}}
.plan .cardpay{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:10px 13px;margin-top:15px;padding:0 2px}
.plan .cardpay img{display:block;opacity:.92;flex:none}
.plan .cardpay span{padding:2px 8px;border-radius:999px;border:1px solid rgba(255,255,255,.22);color:#ece5df;font-weight:700;font-size:.68rem;line-height:1.5;white-space:nowrap}
.btn .wa-ic{fill:currentColor;flex:none;margin-right:2px}
/* tables */
.tw{overflow-x:auto;border:1px solid var(--line);border-radius:var(--r);-webkit-overflow-scrolling:touch}
table{width:100%;border-collapse:collapse;min-width:520px}
.cmp th[scope=row]{background:var(--card2);color:var(--txt);text-transform:none;letter-spacing:0;font-size:.95rem}
.cmp td.us{color:var(--txt)}
@media(max-width:700px){.cmp table{min-width:0}.cmp thead{display:none}.cmp tr{display:block;border-bottom:1px solid var(--line)}.cmp tr:last-child{border-bottom:0}.cmp th[scope=row]{display:block;border-bottom:0;padding:16px 16px 6px}.cmp td{display:block;border-bottom:0;padding:6px 16px}.cmp td:last-child{padding-bottom:16px}.cmp td::before{content:attr(data-label);display:block;font-size:.72rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--or-txt);margin-bottom:2px}.cmp tbody tr:nth-child(even) td{background:none}}
th,td{padding:15px 18px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
th{background:var(--or);color:var(--on-or);font-size:.8rem;letter-spacing:.1em;text-transform:uppercase}
td{color:var(--mut)}tr:last-child td{border-bottom:0}
tbody tr:nth-child(even) td{background:rgba(255,255,255,.02)}
td b{color:var(--txt)}
/* steps: numbered timeline */
.tl{counter-reset:s;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:34px;position:relative;margin-top:34px}
.tl::before{content:"";position:absolute;left:0;right:0;top:34px;height:2px;background:linear-gradient(90deg,var(--or),rgba(var(--or-rgb),.15))}
.tl-step{position:relative}
.tl-step::before{counter-increment:s;content:counter(s,decimal-leading-zero);display:inline-block;font-family:var(--fh);font-stretch:75%;font-weight:900;font-size:4.2rem;line-height:1;color:var(--or);background:var(--bg2);padding-right:14px;margin-bottom:12px}
.sec:not(.alt) .tl-step::before{background:var(--bg)}
.tl-step p{color:var(--mut)}
@media(max-width:900px){.tl{grid-template-columns:minmax(0,1fr);gap:22px}.tl::before{display:none}.tl-step{border-left:3px solid var(--or);padding-left:20px}.tl-step::before{font-size:2.8rem;padding:0;background:none!important}}
/* devices tiles */
.devwrap{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:56px;align-items:center}
.devwrap .shot img{aspect-ratio:4/5}
.tiles{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:22px}
.tiles a,.tiles span{display:flex;align-items:center;justify-content:space-between;gap:10px;background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:14px 16px;font-weight:700;font-size:.95rem;color:var(--txt);text-decoration:none}
.tiles a::after{content:"→";color:var(--or-txt)}
.tiles a:hover{border-color:var(--or);color:var(--txt)}
@media(max-width:900px){.devwrap{grid-template-columns:minmax(0,1fr);gap:36px}.devwrap .shot img{aspect-ratio:16/10}}
@media(max-width:420px){.tiles{grid-template-columns:minmax(0,1fr)}}
/* pills (apps, payment badges) */
.dev{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}
.dev span,.dev a{background:var(--card2);border:1px solid var(--line);border-radius:4px;padding:7px 12px;font-weight:700;font-size:.88rem;color:var(--txt);text-decoration:none}
.dev a:hover{border-color:var(--or);color:var(--txt)}
.dev a.dl{display:inline-flex;align-items:center;gap:8px}.dev a.dl small{font-size:.66rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;color:var(--or-txt)}
.dev a.dl small::before{content:"↓ "}
.anchor{scroll-margin-top:90px}
.ol{margin:12px 0 0 1.2em;color:var(--mut)}.ol li{margin:.45em 0;padding-left:4px}
.ol li::marker{color:var(--or-txt);font-weight:800}
/* device cards (apparaten) */
.dcards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px}
.dcard{background:var(--card);border:1px solid var(--line);border-radius:var(--r);overflow:hidden}
.dcard img{width:100%;aspect-ratio:16/9;object-fit:cover}
.dcard .db{padding:26px 24px 28px;border-top:4px solid var(--or)}
.dcard .num{font-size:.75rem;letter-spacing:.16em;text-transform:uppercase;color:var(--or-txt);font-weight:700}
.dcard .lead{font-size:1rem}
@media(max-width:900px){.dcards{grid-template-columns:minmax(0,1fr)}}
/* orange band (trial) */
.oband{background:var(--or);color:var(--on-or)}
.oband .wrap{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,.85fr);gap:56px;align-items:center}
.oband .kicker{color:var(--on-or)}.oband .kicker::before{background:var(--on-or)}
.oband p{color:var(--on-or);font-size:1.08rem;max-width:600px}
.oband img{width:100%;aspect-ratio:4/3;object-fit:cover;border-radius:var(--r);border:4px solid var(--on-or)}
@media(max-width:900px){.oband .wrap{grid-template-columns:minmax(0,1fr);gap:34px}}
/* reviews */
.rvg{position:relative;isolation:isolate;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin-top:26px;align-items:stretch}
.rvg::before{content:"";position:absolute;inset:-50px 0;z-index:-1;pointer-events:none;background:radial-gradient(55% 65% at 50% 50%,rgba(var(--or-rgb),.13),transparent 72%)}
.rvc{position:relative;margin:0;display:flex;flex-direction:column;gap:18px;padding:30px 28px 26px;border-radius:18px;background:rgba(255,255,255,.05);border:1px solid rgba(var(--or-rgb),.3);-webkit-backdrop-filter:blur(14px) saturate(1.2);backdrop-filter:blur(14px) saturate(1.2);box-shadow:0 22px 50px -26px rgba(0,0,0,.85),inset 0 1px 0 rgba(255,255,255,.08)}
.rv-q{display:block;width:46px;height:35px;fill:var(--or);flex:none}
.rvc blockquote{flex:1;margin:0;font-size:1.08rem;line-height:1.6;color:var(--txt);overflow-wrap:break-word}
.rvc figcaption{display:flex;align-items:center;gap:12px;padding-top:16px;border-top:1px solid rgba(255,255,255,.1)}
.rv-av{flex:none;width:44px;height:44px;border-radius:50%;background:var(--or);color:var(--on-or);display:grid;place-items:center;font-family:var(--fh);font-stretch:75%;font-weight:900;font-size:1.35rem;line-height:1}
.rv-who{display:flex;flex-wrap:wrap;align-items:center;gap:6px 10px;min-width:0}
.rv-who b{color:var(--txt);font-size:1.02rem}
.rv-badge{display:inline-flex;align-items:center;gap:5px;padding:3px 10px 3px 6px;border-radius:12px;background:rgba(var(--or-rgb),.12);border:1px solid rgba(var(--or-rgb),.38);color:var(--or-txt);font-size:.72rem;font-weight:700;line-height:1.35}
.rv-badge svg{width:14px;height:14px;fill:currentColor;flex:none}
@media(max-width:400px),(min-width:901px) and (max-width:1100px){.rv-badge{font-size:.66rem}}
@media(max-width:900px){.rvg{grid-template-columns:minmax(0,1fr)}}
/* faq: title column + accordion */
.faq2{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.6fr);gap:56px;align-items:start}
.faq2 .fh{position:sticky;top:100px}
.faq details{border-bottom:1px solid var(--line)}
.faq details:first-child{border-top:1px solid var(--line)}
.faq summary{cursor:pointer;padding:20px 56px 20px 0;font-weight:700;font-size:1.05rem;list-style:none;position:relative}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"+";position:absolute;right:0;top:50%;transform:translateY(-50%);width:32px;height:32px;display:grid;place-items:center;background:var(--card2);border:1px solid var(--line);border-radius:4px;color:var(--or-txt);font-size:1.2rem}
.faq details[open] summary::after{content:"–";background:var(--or);color:var(--on-or);border-color:var(--or)}
.faq .ans{padding:0 0 22px;color:var(--mut);max-width:720px}
@media(max-width:900px){.faq2{grid-template-columns:minmax(0,1fr);gap:20px}.faq2 .fh{position:static}}
.prose{max-width:820px}
.prose h2{margin-top:1.4em}.prose h3{margin-top:1.3em}
.prose>h2:first-child,.prose>.kicker+h2{margin-top:0}
.prose p,.prose li{color:var(--mut)}
.prose ul,.prose ol{margin:.8em 0 .8em 1.3em}
.prose li::marker{color:var(--or-txt)}
.note{border:1px solid rgba(var(--or-rgb),.45);background:rgba(var(--or-rgb),.08);padding:16px 20px;border-radius:var(--r);color:var(--mut);margin-top:20px}
.todo{color:var(--or-txt);font-weight:700}
.legal{padding:56px 0 90px}
.legal .prose{background:var(--card);border:1px solid var(--line);border-top:4px solid var(--or);border-radius:var(--r);padding:40px clamp(22px,5vw,56px);max-width:880px}
/* footer */
.ft{padding:60px 0 30px;background:#090706;border-top:4px solid var(--or)}
.ft .cols{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr) minmax(0,1fr);gap:56px;align-items:start}
.ft h3{font-family:"DM Sans",sans-serif;font-stretch:normal;font-size:.8rem;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:var(--or-txt);line-height:1.65;margin:0 0 14px}
.ft a{display:block;color:var(--mut);padding:4px 0;text-decoration:none}
.ft a:hover{color:var(--txt)}
.ft a.logo{display:inline-flex;color:var(--txt);padding:0;gap:12px}.ft .logo svg{width:48px;height:48px}.ft .logo .l1{font-size:1.5rem}.ft .logo .l2{font-size:1.08rem}
.ft a.btn-ft{display:inline-flex;align-items:center;gap:.5em;margin-top:6px;padding:.85em 1.6em;min-height:48px;background:#25D366;color:#052e16;font-weight:700;border-radius:999px;border:0;box-shadow:0 8px 22px -10px rgba(37,211,102,.7)}
.ft a.btn-ft .wa-ic{width:19px;height:19px}
.ft a.btn-ft:hover{filter:brightness(1.06);color:#052e16}
.ft p{color:var(--mut);font-size:.94rem;max-width:460px}
.ft-pay{margin-top:44px;padding-top:26px;border-top:1px solid var(--line)}
.ft-pay .cardpay{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:12px 18px}
.ft-pay .cardpay img{display:block;opacity:.92;flex:none}
.ft-pay .cardpay span{padding:2px 9px;border-radius:999px;border:1px solid rgba(255,255,255,.22);color:#ece5df;font-weight:700;font-size:.7rem;line-height:1.5;white-space:nowrap}
.ft .bar{display:flex;flex-wrap:wrap;gap:10px 26px;border-top:1px solid var(--line);margin-top:26px;padding-top:22px;color:var(--mut);font-size:.84rem}
@media(max-width:800px){.ft .cols{grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:36px 28px}.ft .cols>div:first-child{grid-column:1/-1}}
@media(max-width:480px){.ft .cols{grid-template-columns:minmax(0,1fr);gap:30px}.ft a{padding:6px 0}.ft .bar{justify-content:center;text-align:center}}
.wa-f{position:fixed;right:18px;bottom:18px;z-index:60;width:58px;height:58px;border-radius:16px;background:#1faa59;display:grid;place-items:center;box-shadow:0 12px 30px -8px rgba(0,0,0,.7)}
.wa-f svg{width:30px;height:30px;fill:#fff}
.wa-f::before{content:"";position:absolute;inset:0;border-radius:inherit;pointer-events:none;animation:wahalo 2.6s ease-out infinite}
@keyframes wahalo{0%{box-shadow:0 0 0 0 rgba(37,211,102,.6)}70%{box-shadow:0 0 0 14px rgba(37,211,102,0)}100%{box-shadow:0 0 0 0 rgba(37,211,102,0)}}
.tbar{display:none}
@media(max-width:768px){.tbar{display:block;position:fixed;left:0;right:0;bottom:0;z-index:58;padding:10px max(14px,env(safe-area-inset-right)) calc(10px + env(safe-area-inset-bottom)) max(14px,env(safe-area-inset-left));background:rgba(13,11,10,.84);-webkit-backdrop-filter:blur(14px) saturate(1.2);backdrop-filter:blur(14px) saturate(1.2);border-top:1px solid rgba(var(--or-rgb),.35);box-shadow:0 -10px 30px -12px rgba(0,0,0,.8);transform:translateY(110%);opacity:0;visibility:hidden;transition:transform .3s ease,opacity .3s ease,visibility .3s}
.tbar.on{transform:none;opacity:1;visibility:visible}
.tbar .btn{width:100%;min-height:50px;border-radius:999px;font-size:1rem;gap:.5em}
.ft{padding-bottom:calc(102px + env(safe-area-inset-bottom))}}
@media(max-width:768px){.wa-f{display:none}}
/* WhatsApp choice popup (owner, 2026-12-14): glass dialog, centred on desktop, bottom sheet on mobile */
html.wam-on{overflow:hidden}
html.wam-on .tbar,html.wam-on .wa-f{visibility:hidden}
.wam{position:fixed;inset:0;z-index:90;display:flex;align-items:center;justify-content:center;padding:20px}
.wam[hidden]{display:none}
.wam-bd{position:absolute;inset:0;background:rgba(6,5,4,.62);-webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px);animation:wamf .22s ease both}
.wam-p{position:relative;width:100%;max-width:440px;max-height:calc(100vh - 40px);max-height:calc(100dvh - 40px);overflow:auto;overscroll-behavior:contain;padding:22px 22px 20px;border-radius:20px;color:var(--txt);
background:linear-gradient(160deg,rgba(255,244,232,.07),transparent 38%),linear-gradient(180deg,rgba(30,24,20,.86),rgba(16,13,11,.92));
border:1px solid rgba(255,214,184,.3);border-top-color:rgba(255,240,226,.6);border-bottom-color:rgba(var(--or-rgb),.28);
-webkit-backdrop-filter:blur(18px) saturate(1.4);backdrop-filter:blur(18px) saturate(1.4);
box-shadow:0 30px 80px -24px rgba(0,0,0,.9),0 0 60px -18px rgba(var(--or-rgb),.45),inset 0 1px 0 rgba(255,246,236,.45),inset 0 18px 24px -22px rgba(255,236,218,.28);animation:wamz .26s cubic-bezier(.2,.8,.2,1) both}
.wam-hd{display:flex;align-items:center;gap:12px;padding-right:44px}
.wam-hd svg{width:40px;height:40px;flex:none;border-radius:23%;box-shadow:0 0 12px rgba(var(--or-rgb),.4)}
.wam-b{display:block;font-family:var(--fh);font-stretch:75%;font-weight:900;font-size:1.08rem;letter-spacing:.02em;line-height:1.15}
.wam-s{display:flex;align-items:center;gap:7px;margin-top:3px;font-size:.82rem;color:#d9d0c8}
.wam-s i{width:8px;height:8px;border-radius:50%;background:#25D366;box-shadow:0 0 0 3px rgba(37,211,102,.22);flex:none}
.wam-x{position:absolute;top:14px;right:14px;width:40px;height:40px;border-radius:12px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.06);color:#fff;font-size:1.5rem;line-height:1;cursor:pointer;display:grid;place-items:center}
.wam-x:hover{background:rgba(255,255,255,.14)}
.wam-x:focus-visible,.wam-o:focus-visible{outline:2px solid var(--or-txt);outline-offset:2px}
.wam h2{margin:20px 0 4px;font-size:1.55rem;line-height:1.1;color:#fff}
.wam-sub{margin:0;color:#d9d0c8;font-size:.92rem;line-height:1.5}
.wam-l{margin:18px 0 8px;color:var(--or-txt);font-size:.74rem;font-weight:800;letter-spacing:.16em}
.wam-o{display:flex;align-items:center;gap:12px;padding:12px 12px;margin-top:8px;border-radius:14px;text-decoration:none;color:#fff;background:rgba(255,255,255,.045);border:1px solid rgba(255,255,255,.12);transition:border-color .15s,background .15s}
.wam-o:hover{border-color:rgba(var(--or-rgb),.7);background:rgba(var(--or-rgb),.1);color:#fff}
.wam-ic{width:38px;height:38px;flex:none;border-radius:11px;display:grid;place-items:center;background:rgba(var(--or-rgb),.14);border:1px solid rgba(var(--or-rgb),.38);color:var(--or-txt)}
.wam-ic svg{width:20px;height:20px}
.wam-t{flex:1;min-width:0;font-weight:700;font-size:.95rem;line-height:1.3}
.wam-t small{display:block;margin-top:2px;font-weight:400;font-size:.8rem;color:#cfc6be}
.wam-ar{flex:none;color:var(--or-txt);font-weight:800;font-size:1.1rem}
@keyframes wamf{from{opacity:0}}
@keyframes wamz{from{opacity:0;transform:translateY(10px) scale(.97)}}
@keyframes wamu{from{transform:translateY(100%)}}
@media(max-width:768px){.wam{align-items:flex-end;padding:0}
.wam-p{max-width:none;border-radius:20px 20px 0 0;border-bottom:0;max-height:92vh;max-height:92dvh;padding:20px max(16px,env(safe-area-inset-right)) calc(18px + env(safe-area-inset-bottom)) max(16px,env(safe-area-inset-left));animation-name:wamu}}
@media(max-width:360px){.wam h2{font-size:1.35rem}.wam-o{gap:10px;padding:11px 10px}.wam-ic{width:34px;height:34px}}
@media(prefers-reduced-motion:reduce){.wam-bd,.wam-p{animation:none}}
@media(prefers-reduced-motion:reduce){.wa-f::before{animation:none}.tbar{transition:none;transform:none}}
"""

JS_COUNT = "(function(){var h=document.querySelector('.hero-home');if(!h||!('IntersectionObserver' in window)||matchMedia('(prefers-reduced-motion: reduce)').matches)return;var e=h.querySelectorAll('[data-n]');e.forEach(function(x){x.textContent='0'+x.dataset.s});var io=new IntersectionObserver(function(en){if(!en[0].isIntersecting)return;io.disconnect();var t0=performance.now(),D=1600;function f(t){var p=Math.min((t-t0)/D,1),k=1-Math.pow(1-p,3);e.forEach(function(x){x.textContent=Math.round(k*x.dataset.n)+x.dataset.s});if(p<1)requestAnimationFrame(f)}requestAnimationFrame(f)},{threshold:.3});io.observe(h.querySelector('.board'))})();"
JS_SEL = ("document.querySelectorAll('.plans[data-tier]').forEach(function(g){var c=[].slice.call(g.querySelectorAll('.plan[data-label]'));if(c.length<2)return;"
          "var w=document.createElement('div');w.className='pselw';w.innerHTML='<p class=\"psel-lab\">Kies je looptijd <i aria-hidden=\"true\">\u2193</i></p>';"
          "var bar=document.createElement('div');bar.className='psel';bar.setAttribute('role','group');bar.setAttribute('aria-label','Kies je looptijd: '+g.dataset.tier);w.appendChild(bar);"
          "var bs=c.map(function(card,i){var b=document.createElement('button');b.type='button';b.setAttribute('aria-controls',card.id);"
          "b.innerHTML='<span></span><small></small>';b.firstChild.textContent=card.dataset.label;b.lastChild.innerHTML=card.dataset.pm+'/mnd';"
          "b.setAttribute('aria-label',card.dataset.label+', '+b.lastChild.textContent.replace('/mnd',' per maand'));"
          "b.addEventListener('click',function(){pick(i)});bar.appendChild(b);return b});"
          "function pick(i){c.forEach(function(x,j){x.classList.toggle('on',j===i)});bs.forEach(function(b,j){b.setAttribute('aria-pressed',j===i?'true':'false')})}"
          "g._months=function(){var o=g.querySelector('.plan.on');return o?o.id.split('-').pop():null};"
          "g._pickMonths=function(m){var k=c.map(function(x){return x.id.split('-').pop()}).indexOf(m);pick(k<0?0:k)};"
          "pick(0);g.parentNode.insertBefore(w,g);g.classList.add('js-sel')});")
# Homepage Premium/Diamond toggle (owner, 2026-12-13): one tier visible at a time, flipped in place.
JS_TOG = ("(function(){var bl=[].slice.call(document.querySelectorAll('.tierb'));if(bl.length<2)return;"
          "var t=document.createElement('div');t.className='ptog';t.setAttribute('role','group');t.setAttribute('aria-label','Kies je pakket');"
          "var bs=bl.map(function(x,i){var b=document.createElement('button');b.type='button';b.textContent=x.dataset.tlabel;b.setAttribute('aria-controls',x.id);"
          "b.addEventListener('click',function(){show(i,true)});t.appendChild(b);return b});"
          "function show(i,user){var y0=t.parentNode?t.getBoundingClientRect().top:0,cur=bl.filter(function(x){return !x.classList.contains('off')})[0],cg=cur&&cur.querySelector('.plans'),m=cg&&cg._months?cg._months():null;"
          "bl.forEach(function(x,j){x.classList.toggle('off',j!==i)});bs.forEach(function(b,j){b.setAttribute('aria-pressed',j===i?'true':'false')});"
          "var h=bl[i].querySelector('.tier-h');h.parentNode.insertBefore(t,h.nextSibling);"
          "var g=bl[i].querySelector('.plans');if(user&&m&&g&&g._pickMonths)g._pickMonths(m);if(user){bs[i].focus({preventScroll:true});var d=t.getBoundingClientRect().top-y0;if(Math.abs(d)>.5)window.scrollBy(0,d)}}"
          "show(0,false)})();")
# Mobile: hide the floating WhatsApp button only while it would sit on the hero CTAs/trust line or a card's Bestellen button (owner, 2026-12-13).
# Mobile (<=768px): sticky trial bar (D6). The floating WhatsApp button is desktop-only since 2026-12-13.
JS_WAF = ("(function(){var t=document.querySelector('.tbar');if(!t)return;var mq=matchMedia('(max-width:768px)'),q=0,"
          "hero=document.querySelector('.hero-home,.hero-sub'),ft=document.querySelector('.ft'),href=t.querySelector('a').getAttribute('href'),"
          "tb=[].filter.call(document.querySelectorAll('a.btn'),function(a){return a.getAttribute('href')===href&&!a.closest('.tbar')&&!a.classList.contains('hd-cta')});"
          "function vis(e){var r=e.getBoundingClientRect();return r.width>0&&r.bottom>0&&r.top<innerHeight}"
          "function chk(){q=0;var on=false;if(mq.matches){var past=hero?hero.getBoundingClientRect().bottom<80:scrollY>innerHeight*.6;"
          "on=past&&!(ft&&ft.getBoundingClientRect().top<innerHeight)&&!tb.some(vis)}t.classList.toggle('on',on)}"
          "function req(){if(!q){q=1;requestAnimationFrame(chk)}}addEventListener('scroll',req,{passive:true});addEventListener('resize',req);"
          "document.addEventListener('click',function(){setTimeout(req,350)});if(document.fonts)document.fonts.ready.then(req);chk()})();")
JS = "(function(){var h=document.querySelector('.hd');function s(){h.classList.toggle('scrolled',scrollY>8)}addEventListener('scroll',s,{passive:true});s()})();document.querySelector('.burger').addEventListener('click',function(){var n=document.querySelector('.nav');n.classList.toggle('open');this.setAttribute('aria-expanded',n.classList.contains('open'))});"

WA_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38a9.9 9.9 0 0 0 4.74 1.21h.01c5.46 0 9.91-4.45 9.91-9.91A9.85 9.85 0 0 0 12.04 2zm5.8 14.13c-.24.68-1.42 1.3-1.95 1.35-.5.05-.97.23-3.27-.68-2.77-1.09-4.52-3.92-4.66-4.1-.13-.18-1.11-1.48-1.11-2.82s.7-2 .95-2.27c.25-.27.54-.34.72-.34h.52c.17 0 .39-.06.61.47.24.56.8 1.94.87 2.08.07.14.11.3.02.48-.09.18-.14.3-.27.46-.14.16-.29.36-.41.48-.14.14-.28.29-.12.56.16.27.71 1.17 1.52 1.9 1.05.93 1.93 1.22 2.2 1.36.27.14.43.11.59-.07.16-.18.68-.79.86-1.07.18-.27.36-.23.61-.14.25.09 1.59.75 1.86.89.27.14.45.2.52.32.07.11.07.66-.17 1.34z"/></svg>')

# Logo (owner, 2026-12-14): minimal two-line logo. Mark = favicon: rounded orange-gradient tile with a dark play triangle.
# play triangle centred optically: bounding box centre 1.5/64 right of the tile centre (owner, 2026-12-14)
PLAY_PATH = "M20.6 18.6v26.8a2.2 2.2 0 0 0 3.3 1.9l21.4-13.4a2.2 2.2 0 0 0 0-3.8L23.9 16.7A2.2 2.2 0 0 0 20.6 18.6z"


MARK_BODY = ('<defs><linearGradient id="{g}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF7D1F"/><stop offset="1" stop-color="#FF5F00"/></linearGradient>'
             '<linearGradient id="{g}d" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#211a16"/><stop offset="1" stop-color="#0d0b0a"/></linearGradient></defs>'
             '<rect x="2.25" y="2.25" width="59.5" height="59.5" rx="14.5" fill="url(#{g}d)" stroke="url(#{g})" stroke-width="4.5"/>'
             '<path d="' + PLAY_PATH + '" fill="url(#{g})"/>')


def mark_svg(gid):
    # App-icon mark (owner, 2026-12-14): dark fill, orange gradient border, orange gradient play triangle.
    # gid: unique gradient id per instance (header + footer share a page). Static glow comes from CSS.
    return '<svg viewBox="0 0 64 64" aria-hidden="true" focusable="false">' + MARK_BODY.format(g=gid) + '</svg>'


def logo_html(gid):
    l1, l2 = B.split(" ", 1)   # "Nederland" / "IPTV One"
    return ('<a class="logo" href="/" aria-label="%s">%s<span class="lt"><span class="l1">%s</span><span class="l2">%s</span></span></a>'
            % (esc(B), mark_svg(gid), esc(l1), esc(l2)))


# ---------------------------------------------------------------- shared sections
def head(kicker, h2, lead=None):
    return f'<span class="kicker">{kicker}</span><h2>{h2}</h2>' + (f'<p class="lead">{lead}</p>' if lead else "")


def trust(alt=True):
    items = [("✕", "Geen contract", "Je kiest een looptijd en betaalt één keer. Er is niets om op te zeggen."),
             ("€", "Geen verborgen kosten", "De prijs die je ziet, is de prijs die je betaalt. Geen activatiekosten en geen toeslag bij het bestellen."),
             ("↻", "Geen automatische verlenging", "Aan het einde van je looptijd stopt het abonnement vanzelf. Je verlengt alleen als jij dat wilt.")]
    cells = "".join(f'<div class="ti"><div class="gl" aria-hidden="true">{g}</div><div><h3>{t}</h3><p>{d}</p></div></div>' for g, t, d in items)
    return f'<section class="sec{" alt" if alt else ""}"><div class="wrap">{head("Transparant", "Een abonnement zonder verrassingen")}<div class="tstrip">{cells}</div></div></section>'


# Card criteria (owner's universal model, 2026-12-12): exactly these 7; the quality line depends on the tier.
def plan_features(tier):
    return ["%s zenders" % CH, "%s films en series" % VOD, tier_quality(tier), "Anti-freeze servers",
            "%s uptime" % UP, "1 scherm", "Support via WhatsApp 24/7"]


PAY_ICONS = {  # file, width, height — identical to the France site
    "Visa": ("visa.svg", 43, 14), "Mastercard": ("mastercard.svg", 29, 18), "Stripe": ("stripe.svg", 13, 18),
    "PayPal": ("paypal.svg", 15, 18), "Wise": ("wise.svg", 19, 18),
}
BTN_WA_ICON = WA_SVG.replace('<svg ', '<svg class="wa-ic" width="18" height="18" ', 1)


def card_pay():
    items = []
    for m in PAY_LIST:
        if m in PAY_ICONS:
            f, w, h = PAY_ICONS[m]
            items.append(f'<img src="/assets/pay/{f}" alt="{esc(m)}" width="{w}" height="{h}" loading="lazy" decoding="async">')
        else:
            items.append(f'<span>{esc(m)}</span>')
    return '<div class="cardpay" role="group" aria-label="Betaalmethoden">' + "".join(items) + "</div>" if items else ""


def price_card(p, best=False, badge=True):
    pm = p["price"] / p["months"]
    cid = "plan-%s-%d" % (p["name"].lower(), p["months"])
    li = "".join("<li>%s</li>" % esc(f) for f in plan_features(p["name"]))
    tag = '<span class="tag">Populairste keuze</span>' if (best and badge) else ""
    pay = card_pay()
    return f'''<div class="plan{' hl' if best else ''}" id="{cid}" data-label="{months_label(p["months"])}" data-pm="{money(pm)}">{tag}
<div class="dur">{tier_label(p["name"])} · {months_label(p["months"])}</div>
<div class="pmo">{money(p["price"])}</div>
<div class="tot">{"dat is %s per maand" % money(pm) if p["months"] > 1 else "voor 1 maand"}</div>
<ul>{li}</ul>
<a class="btn btn-p" href="{wa_plan(p)}" target="_blank" rel="noopener">{BTN_WA_ICON}Bestellen via WhatsApp</a>{pay}</div>'''


def pricing(title="Onze IPTV abonnementen", intro=None, sid="prijzen", alt=False, pay_line=False, tiers=None, toggle=False):
    intro = intro or ("Twee pakketten: Premium in HD & Full HD en Diamond in 4K, elk in meerdere looptijden. Onder elke prijs zie je wat je per maand betaalt: "
                      "hoe langer de looptijd, hoe lager de prijs per maand.")
    out = [f'<section class="sec{" alt" if alt else ""} glow{" ptogged" if toggle else ""}" id="{sid}"><div class="wrap">{head("Prijzen", title, intro)}']
    for t in (tiers or TIERS):
        ps = plans(t)
        best = min(ps, key=lambda p: p["price"] / p["months"])
        wrap_id = ' class="anchor" id="%s"' % t.lower() if t != PREMIUM else ""
        if toggle:  # homepage Premium/Diamond toggle (owner, 2026-12-13): JS shows one tier at a time
            wrap_id = ' class="anchor tierb" id="%s" data-tlabel="Nederland IPTV %s"' % (t.lower(), tier_label(t))
        out.append(f'<div{wrap_id}><div class="tier-h"><h3>{tier_label(t)}</h3><span class="mut">vanaf {money(min(x["price"] for x in ps))}</span></div><div class="plans{' n3' if len(ps) == 3 else ''}" data-tier="{tier_label(t)}">')
        # longest (best value) first; only the Premium 12-month card carries the "Populairste keuze" badge
        out += [price_card(p, p is best, badge=(t == PREMIUM)) for p in reversed(ps)]
        out.append("</div></div>")
    if toggle:
        out.append('<p class="alltar"><a href="/tarieven/">Bekijk alle tarieven</a></p>')
    out.append(f'<p class="note">Eerst testen? De proef van 24&nbsp;uur is gratis en zonder creditcard, aan te vragen via WhatsApp: <a href="{WA_TRIAL}" target="_blank" rel="noopener">gratis proef aanvragen</a>.</p>')
    if pay_line and PAY_LIST:
        out.append(f'<p class="note">Betalen met {esc(PAY_OR)}. Niet tevreden? Binnen 1 maand volledige terugbetaling, tussen 1 en 2 maanden 50%. <a href="/restitutiebeleid/">Lees het restitutiebeleid</a>.</p>')
    out.append("</div></section>")
    return "".join(out)


def price_guarantee(title, lead_html="", alt=False):
    """Price + guarantee teaser for pages without plan cards (owner, 2026-12-12)."""
    pm = CHEAPEST_PM["price"] / CHEAPEST_PM["months"]
    txt = f"{lead_html}Scherpe prijzen vanaf {money(pm)} per maand, met 1 maand volledige geld-terug-garantie en 24 uur gratis testen eerst."
    return (f'<section class="sec{" alt" if alt else ""} glow"><div class="wrap">{head("Prijzen", title)}'
            f'<p class="lead">{txt}</p><div class="btns"><a class="btn btn-p" href="/tarieven/">Bekijk de tarieven</a></div></div></section>')


DEVICES = [("smart-tv-samsung", "Samsung Smart TV"), ("smart-tv-lg", "LG Smart TV"), ("android-box", "Android box"),
           ("android-tv", "Android TV"), ("fire-tv-stick", "Fire TV Stick"), ("iphone-ipad", "iPhone en iPad"),
           ("android-smartphone", "Android-smartphone"), ("pc-mac", "Windows-pc en Mac")]


def devices(pid="living_tv", alt="Woonkamer met een grote flatscreen-tv, klaar voor IPTV", links=True, alt_bg=False):
    if links:
        tiles = "".join('<a href="/apparaten/#%s">%s</a>' % (a, n) for a, n in DEVICES)
    else:
        tiles = "".join("<span>%s</span>" % n for a, n in DEVICES)
    return f'''<section class="sec{" alt" if alt_bg else ""}"><div class="wrap devwrap">
<div class="shot">{img(I[pid], alt, sizes=SZ_DEV)}</div>
<div>{head("Apparaten", "Op al je schermen", "Smart TV, Android box, Fire TV Stick, smartphone, tablet of computer: je hebt alleen een IPTV-app en je inloggegevens nodig.")}
<div class="tiles">{tiles}</div>
<div class="btns"><a class="btn btn-s" href="/installatie/">Bekijk de installatiegids</a></div></div>
</div></section>'''


def steps(alt=True):
    return f'''<section class="sec{" alt" if alt else ""}"><div class="wrap">
{head("Bestellen", "Klaar in 3 stappen")}
<div class="tl">
<div class="tl-step"><h3>Stuur ons een WhatsApp</h3><p>Kies je looptijd en klik op „Bestellen via WhatsApp”: het bericht staat al voor je klaar.</p></div>
<div class="tl-step"><h3>Ontvang je inloggegevens</h3><p>Je krijgt je gegevens via WhatsApp, met hulp om ze in je app in te voeren.</p></div>
<div class="tl-step"><h3>Kijken maar</h3><p>Open je IPTV-app, voer je gegevens in en kijk naar zenders, films en series.</p></div>
</div>
<div class="btns"><a class="btn btn-wa" href="{WA_INFO}" target="_blank" rel="noopener">Stuur een WhatsApp</a></div>
</div></section>'''


def compare_section():
    """Homepage: honest IPTV vs kabel vs satelliet comparison (owner's rows, 2026-12-12). No competitor names, no prices."""
    cols = [f"IPTV ({B})", "Kabel", "Satelliet"]
    rows = [
        ("Installatie", "App installeren, geen monteur of schotel nodig", "Aansluiting en decoder nodig", "Schotel plaatsen en uitrichten"),
        ("Apparaten", "Smart TV, Android box, telefoon en tablet", "Vooral de tv met decoder", "Tv met satellietontvanger"),
        ("Zenders en films", f"{CH} zenders en {VOD} films en series in één abonnement", "Vast zenderpakket, films vaak apart", "Vast zenderpakket, films vaak apart"),
        ("Contract", "Geen contract en geen automatische verlenging, je kiest je looptijd", "Vaak een jaarcontract", "Vaak een jaarcontract"),
        ("Eerst testen", "24 uur gratis testen via WhatsApp", "Meestal geen gratis test", "Meestal geen gratis test"),
        ("Internet nodig", "Ja, een stabiele internetverbinding (de kwaliteit hangt daarvan af)", "Nee, via de kabel", "Nee, maar vrij zicht op de lucht nodig"),
    ]
    head_ = "".join(f'<th scope="col">{esc(c)}</th>' for c in cols)
    body_ = "".join(
        f'<tr><th scope="row">{esc(r[0])}</th>'
        + "".join(f'<td data-label="{esc(cols[i])}"{" class=" + chr(34) + "us" + chr(34) if i == 0 else ""}>{esc(v)}</td>' for i, v in enumerate(r[1:]))
        + "</tr>" for r in rows)
    return (f'<section class="sec"><div class="wrap">'
            + head("Vergelijken", "IPTV, kabel of satelliet: wat is het verschil?",
                   "Zo verschilt tv kijken via internet van tv via de kabel of een schotel, punt voor punt.")
            + f'<div class="tw cmp" style="margin-top:24px"><table><thead><tr><th scope="col">Kenmerk</th>{head_}</tr></thead><tbody>{body_}</tbody></table></div>'
            + '<p style="margin-top:20px"><a href="/tarieven/">Bekijk de pakketten</a> voor IPTV Nederland en kies de looptijd die bij je past.</p>'
            + '</div></section>')


def trial_cta():
    """Compact WhatsApp free-trial call to action (installatie + apparaten)."""
    return (f'<section class="sec" style="padding:48px 0"><div class="wrap"><div class="note" style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px 24px;margin-top:0">'
            f'<p style="margin:0;font-size:1.05rem">Eerst testen op je eigen apparaat? Vraag via WhatsApp de gratis proef van 24&nbsp;uur aan, zonder creditcard.</p>'
            f'<a class="btn btn-wa" href="{WA_TRIAL}" target="_blank" rel="noopener">Vraag je proef van 24 uur aan</a></div></div></section>')


def trial(pid="canal_night", alt="Verlichte grachtenpanden die 's avonds weerspiegelen in het water",
          title="24 uur gratis testen", text=None):
    text = text or ("Proef van 24&nbsp;uur, gratis en zonder creditcard. Stuur ons via WhatsApp welk apparaat je gebruikt "
                    "en test de kwaliteit thuis, op je eigen internetverbinding.")
    return f'''<section class="sec oband"><div class="wrap">
<div><span class="kicker">Gratis proef</span><h2>{title}</h2>
<p>{text}</p>
<div class="btns"><a class="btn btn-dark" href="{WA_TRIAL}" target="_blank" rel="noopener">Vraag je proef van 24 uur aan</a><a class="btn btn-line" href="/proefabonnement/">Hoe werkt de proef?</a></div></div>
<div>{img(I[pid], alt, sizes=SZ_BAND)}</div>
</div></section>'''


# Real customer reviews ONLY. Owner confirmed 2026-12-10: these are the owner's own customers, same service and
# same provider as this site (IPTV France One / ex-brand Keen TV). Dutch text = the owner's faithful translation,
# published exactly as given. First name only: no photos, screenshots, phone numbers, stars or dates.
# "original" is kept for reference only and is never rendered.
REVIEWS = [
    {"name": "Jimmy",
     "original": ["C’est impeccable 👌 No soucis", "Merci de prendre des nouvelles"],
     "lines": ["„Het is perfect 👌 Geen probleem.”", "„Bedankt dat jullie even vragen hoe het gaat.”"]},
    {"name": "Ahmad",
     "original": ["Hi everyone, just wanted to thank you for the iptv service you have provided me",
                  "Amazing quality that i am really enjoying it",
                  "I can watch all my favorite shows and the streaming is so smooth, I appreciate that"],
     "lines": ["„Hallo allemaal, ik wilde jullie even bedanken voor de IPTV-dienst die jullie mij hebben geleverd.”",
               "„Geweldige kwaliteit, ik geniet er echt van.”",
               "„Ik kan al mijn favoriete programma’s kijken en de streaming is zo soepel, dat waardeer ik.”"]},
    {"name": "Angeline",
     "original": ["Now I can see all the channels", "The best service no doubt, thanks again"],
     "lines": ["„Nu kan ik alle zenders zien.”", "„De beste service, zonder twijfel, nogmaals bedankt.”"]},
]
# Reserve: real review, kept in the data but NOT shown.
REVIEWS_RESERVE = [
    {"name": "Oliver",
     "original": ["It works well", "Thank you very much", "As always you are the best"],
     "lines": ["„Het werkt goed.”", "„Heel erg bedankt.”", "„Zoals altijd zijn jullie de beste.”"]},
]
REVIEWS_HOME = REVIEWS


RV_QUOTE = ('<svg class="rv-q" viewBox="0 0 48 36" aria-hidden="true" focusable="false">'
            '<path d="M0 36V21C0 9.4 6.6 2.3 19 0l2.2 5.2C14 7.3 11 11 10.6 17H20v19H0zm27 0V21C27 9.4 33.6 2.3 46 0l2 5.2C41 7.3 38 11 37.6 17H47v19H27z"/></svg>')
RV_CHECK = ('<svg viewBox="0 0 16 16" aria-hidden="true" focusable="false">'
            '<path d="M8 0a8 8 0 1 0 0 16A8 8 0 0 0 8 0zm-1.2 11.6L3.4 8.2l1.3-1.3 2.1 2.1 4.5-4.5 1.3 1.3-5.8 5.8z"/></svg>')


def review_card(r):
    # D7 (owner, 2026-12-13): glass card, decorative quote mark, initial avatar, verified badge.
    # Never stars or dates: there are no real star ratings. Text and names stay word for word.
    txt = "<br>".join(esc(x) for x in r["lines"])  # lines already carry their own „…” quotes
    return ('<figure class="rvc">' + RV_QUOTE
            + '<blockquote>' + txt + '</blockquote>'
            + '<figcaption><span class="rv-av" aria-hidden="true">' + esc(r["name"][:1].upper()) + '</span>'
            + '<span class="rv-who"><b>' + esc(r["name"]) + '</b>'
            + '<span class="rv-badge">' + RV_CHECK + 'Geverifieerde klantbeoordeling</span></span></figcaption></figure>')


def reviews(h2="Ervaringen van klanten", items=None, alt=False):
    # Never invent reviews, names or scores. Every page with a reviews() call shows the real REVIEWS;
    # with no real reviews the section is not rendered at all (no empty placeholders — owner, 2026-12-02).
    items = REVIEWS if items is None else items
    if not items:
        return ""
    cards = [review_card(r) for r in list(items)[:6]]
    return (f'<section class="sec{" alt" if alt else ""}" id="reviews"><div class="wrap">\n'
            + head("Reviews", h2, "Hier publiceren we alleen reviews van echte klanten.")
            + '\n<div class="rvg">\n' + "\n".join(cards) + '\n</div></div></section>')


def faq(items, title="Veelgestelde vragen", kicker="FAQ", alt=False):
    q = "".join(f'<details><summary>{esc(a)}</summary><div class="ans">{b}</div></details>' for a, b in items)
    return (f'<section class="sec{" alt" if alt else ""}" id="faq"><div class="wrap faq2"><div class="fh">{head(kicker, title)}</div>'
            f'<div class="faq">{q}</div></div></section>')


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


def hero(pid, alt, h1, lead, crumb=None, small=True, stats=False, ctas=True, fx=False):
    bt_home = f'<a class="btn btn-wa" href="{WA_TRIAL}" target="_blank" rel="noopener">{BTN_WA_ICON}24 uur gratis testen</a><a class="btn btn-s" href="/tarieven/">Bekijk de prijzen</a>'
    if fx:  # homepage: full-bleed photo, centred title, scoreboard with the real counts
        board = (f'<div class="board"><span class="board-live"><i></i>LIVE</span>'
                 f'<div class="cell">{cu(CH)}<span>zenders</span></div><div class="cell">{cu(VOD)}<span>films en series</span></div>'
                 f'<div class="cell">{cu(UP)}<span>beschikbaarheid</span></div><div class="cell">{cu("24&nbsp;uur")}<span>gratis proef</span></div></div>') if stats else ""
        h1_html = h1.replace("IPTV Nederland", '<span class="or">IPTV Nederland</span>', 1)  # same words, brand phrase in orange
        trust = '<p class="htrust">Zonder creditcard · Direct via WhatsApp · Support 24 uur per dag</p>'
        return (f'<section class="hero-home">{hero_home_img()}<div class="wrap">'
                f'<div class="hpanel"><h1>{h1_html}</h1><p class="lead">{lead}</p>'
                f'{"<div class=" + chr(34) + "btns" + chr(34) + ">" + bt_home + "</div>" if ctas else ""}{trust}</div>{board}</div></section>')
    cr = f'<nav class="crumb" aria-label="Kruimelpad"><a href="/">Home</a> › {crumb}</nav>' if crumb else ""
    bt = f'''<div class="btns"><a class="btn btn-wa" href="{WA_TRIAL}" target="_blank" rel="noopener">24 uur gratis testen</a><a class="btn btn-s" href="{'#prijzen' if crumb == 'Tarieven' else '/tarieven/'}">Bekijk de prijzen</a></div>''' if ctas else ""
    return (f'<section class="hero-sub"><div class="wrap hsub"><div>{cr}<h1>{h1}</h1><p class="lead">{lead}</p>{bt}</div>'
            f'<figure class="frame">{img(I[pid], alt, eager=True, sizes=SZ_FRAME)}</figure></div></section>')


def page(path, title, desc, body, ld=(), og_img="home_hero"):
    nav = "".join(f'<a href="{u}"{" aria-current=\"page\"" if u == path else ""}>{n}</a>' for u, n in NAV_HEADER)
    fnav = "".join(f'<a href="{u}">{n}</a>' for u, n in NAV if u != "/")
    flegal = "".join(f'<a href="{u}">{n}</a>' for u, n in LEGAL)
    lds = "".join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in ld)
    home = 'class="hero-home' in body
    return f'''<!DOCTYPE html>
<html lang="{LANG}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}{path}">
<meta name="robots" content="{'noindex' if path in NOINDEX else 'index'},follow">
<meta property="og:type" content="website">
<meta property="og:locale" content="nl_NL">
<meta property="og:site_name" content="{esc(B)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{BASE}{path}">
<meta property="og:image" content="{BASE + og_img if og_img.startswith("/") else "https://images.unsplash.com/photo-%s?w=1200&amp;q=80" % I[og_img]}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0d0b0a">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="preconnect" href="https://images.unsplash.com">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@75,700;75,800;75,900&amp;family=DM+Sans:wght@400;500;700&amp;display=swap" rel="stylesheet">
<style>{CSS}</style>
{lds}
</head>
<body>
<header class="hd"><div class="wrap">{logo_html("lgh")}
<nav class="nav" aria-label="Hoofdmenu">{nav}</nav><a class="btn btn-p hd-cta" href="{WA_TRIAL}" target="_blank" rel="noopener">{BTN_WA_ICON}<span class="hd-cta-t">Gratis proef 24 uur</span></a>
<button class="burger" aria-label="Menu" aria-expanded="false">☰</button></div></header>
<main>
{body}
</main>
<footer class="ft"><div class="wrap"><div class="cols">
<div>{logo_html("lgf")}<p style="margin-top:16px">IPTV-abonnement voor Nederland: {CH} zenders, {VOD} films en series en een gratis proef van 24&nbsp;uur via WhatsApp. Geen contract, geen verborgen kosten, geen automatische verlenging.</p>
<div class="btns"><a class="btn btn-ft" href="{WA_TRIAL}" target="_blank" rel="noopener">{BTN_WA_ICON}WhatsApp</a></div></div>
<div><h3>De site</h3>{fnav}<a href="/apparaten/">Apparaten en IPTV box</a></div>
<div><h3>Juridisch</h3>{flegal}</div>
</div>
<div class="ft-pay">{card_pay()}</div>
<div class="bar"><span>© {COPYRIGHT_YEAR} {esc(B)}</span><span>Eenmalige betaling</span><span>Geen automatische verlenging</span><span>Beschikbaarheid {UP}</span></div>
</div></footer>
<div class="tbar"><a class="btn btn-wa" href="{WA_TRIAL}" target="_blank" rel="noopener">{BTN_WA_ICON}24 uur gratis testen</a></div>
<a class="wa-f" href="{WA_INFO}" target="_blank" rel="noopener" aria-label="Neem contact op met {esc(B)} via WhatsApp">{WA_SVG}</a>
{wam_html(path)}
<script>{JS}{JS_WAF}{JS_WAM}{JS_COUNT if home else ""}{JS_SEL if 'class="plans' in body else ""}{JS_TOG if 'class="anchor tierb"' in body else ""}</script>
</body>
</html>'''


# ---- WhatsApp choice popup (owner, 2026-12-14)
WAM_ICONS = {
    "info": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 7.5v.01"/></svg>',
    "order": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4h2l2.2 10.2a1.5 1.5 0 0 0 1.5 1.2h8.6a1.5 1.5 0 0 0 1.5-1.1L21 8H6.2"/><circle cx="9.5" cy="19.5" r="1.3"/><circle cx="17" cy="19.5" r="1.3"/></svg>',
    "access": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="8" cy="15" r="4"/><path d="M11 12l8-8M16 7l3 3M14 9l2 2"/></svg>',
    "bug": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="8" y="7" width="8" height="12" rx="4"/><path d="M9.5 7.5 8 5M14.5 7.5 16 5M12 11v8M8 11H4M16 11h4M8 15.5l-3.5 1.5M16 15.5l3.5 1.5M8.5 9 5 7.5M15.5 9 19 7.5"/></svg>',
}
WAM_OPTS = [("VOOR JE ABONNEMENT", [("info", "Informatie / Gratis proef 24 uur", "", WAM_TRIAL), ("order", "Bestellen / Verlengen", "", WAM_ORDER)]),
            ("AL KLANT", [("access", "Hulp met mijn toegang", "Verbindingsprobleem, codes kwijt...", WAM_ACCESS), ("bug", "Bug melden", "", WAM_BUG)])]
LEGAL_PATHS = {u for u, _ in LEGAL}


def wam_html(path):
    rows = ""
    for label, opts in WAM_OPTS:
        rows += f'<p class="wam-l">{label}</p>'
        for ic, t, sub, href in opts:
            rows += (f'<a class="wam-o" href="{href}" target="_blank" rel="noopener"><span class="wam-ic">{WAM_ICONS[ic]}</span>'
                     f'<span class="wam-t">{esc(t)}{"<small>" + esc(sub) + "</small>" if sub else ""}</span><span class="wam-ar" aria-hidden="true">→</span></a>')
    auto = "1" if path == "/" else "0"   # auto-open only on the homepage (owner, 2026-12-20)
    return (f'<div class="wam" id="wam" hidden data-auto="{auto}"><div class="wam-bd"></div>'
            f'<div class="wam-p" role="dialog" aria-modal="true" aria-labelledby="wam-t" aria-describedby="wam-d">'
            f'<button class="wam-x" type="button" aria-label="Sluiten">×</button>'
            f'<div class="wam-hd">{mark_svg("lgm")}<div><span class="wam-b">{esc(B)}</span><span class="wam-s"><i aria-hidden="true"></i>Support via WhatsApp 24/7</span></div></div>'
            f'<h2 id="wam-t">Hoe kunnen we je helpen?</h2><p class="wam-sub" id="wam-d">Kies een optie om direct met de juiste service te chatten.</p>'
            f'{rows}</div></div>')


# links that open the popup instead of WhatsApp (pricing-card "Bestellen via WhatsApp" links are NOT in this list and stay direct)
WAM_HREFS = [WA_TRIAL, WA_INFO, WA_BARE]
JS_WAM = ("(function(){var m=document.getElementById('wam');if(!m)return;var H=" + json.dumps(WAM_HREFS) + ",ret=null,K='nlwam';"
          "function ss(v){try{if(v)sessionStorage.setItem(K,'1');return sessionStorage.getItem(K)==='1'}catch(e){return false}}"
          "function foc(){return [].slice.call(m.querySelectorAll('a[href],button')).filter(function(e){return e.offsetParent!==null})}"
          "function open(from){if(!m.hidden)return;ret=from||document.activeElement;m.hidden=false;document.documentElement.classList.add('wam-on');var f=m.querySelector('.wam-o');f&&f.focus({preventScroll:true})}"
          "function close(){if(m.hidden)return;m.hidden=true;document.documentElement.classList.remove('wam-on');ss(1);if(ret&&ret.focus)ret.focus({preventScroll:true});ret=null}"
          "window.wamOpen=open;"
          "document.addEventListener('click',function(e){if(e.defaultPrevented||e.button!==0||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;var a=e.target.closest&&e.target.closest('a[href]');"
          "if(!a||m.contains(a)||H.indexOf(a.getAttribute('href'))<0)return;e.preventDefault();open(a)});"
          "m.querySelector('.wam-x').addEventListener('click',close);m.querySelector('.wam-bd').addEventListener('click',close);"
          "[].forEach.call(m.querySelectorAll('.wam-o'),function(o){o.addEventListener('click',function(){setTimeout(close,0)})});"
          "document.addEventListener('keydown',function(e){if(m.hidden)return;if(e.key==='Escape'){e.preventDefault();close();return}"
          "if(e.key==='Tab'){var f=foc(),a=f[0],z=f[f.length-1];if(!m.contains(document.activeElement)){e.preventDefault();a.focus();return}"
          "if(e.shiftKey&&document.activeElement===a){e.preventDefault();z.focus()}else if(!e.shiftKey&&document.activeElement===z){e.preventDefault();a.focus()}}});"
          "if(m.dataset.auto==='1'&&!ss()){var t=0;function chk(){if(t)return;var d=document.documentElement,mx=d.scrollHeight-innerHeight;"
          "if(mx>0&&scrollY/mx>=.7){t=1;removeEventListener('scroll',chk);if(!ss()&&m.hidden){ss(1);open(null)}}}addEventListener('scroll',chk,{passive:true})}"
          "})();")

PAGES = []


def write(path, html_text):
    if path in ("/installatie/", "/apparaten/"):
        html_text = html_text.replace("</main>", '<aside class="wrap card" style="margin:24px auto"><a href="/blog/iptv-kastje/" style="color:var(--or-txt)">IPTV-kastje aansluiten? Bekijk de koopgids en het stappenplan →</a></aside>\n</main>')
    d = os.path.join(ROOT, path.strip("/"))
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html_text)
    PAGES.append(path)


def section(inner, alt=False, sid=None):
    return f'<section class="sec{" alt" if alt else ""}"{" id=%s" % chr(34) + sid + chr(34) if sid else ""}><div class="wrap">{inner}</div></section>'


def split(text_html, pid, alt_txt, alt=False, img_first=False):
    a, b = f'<div class="prose">{text_html}</div>', f'<div class="shot">{img(I[pid], alt_txt, sizes=SZ_SPLIT)}</div>'
    return f'<section class="sec{" alt" if alt else ""}"><div class="wrap split{" rev" if img_first else ""}">{a + b}</div></section>'


def features(cards, alt=False):
    """Homepage: three photo-topped cards side by side. cards = [(inner_html, pid, alt_txt)]"""
    cs = "".join(f'<article class="fcard">{img(I[p], a, sizes=SZ_FEAT)}<div class="fb">{h}</div></article>' for h, p, a in cards)
    return f'<section class="sec{" alt" if alt else ""}"><div class="wrap feat">{cs}</div></section>'


L12 = LONGEST
L1 = SHORTEST

# ================================================================ HOME  (seed: iptv nederland — one generic "iptv totaal" mention, linked to /iptv-totaal/, 2026-12-02)
home_faq = [
    (f"Wat is {B}?",
     f"{B} is IPTV Nederland in één abonnement: je kijkt {CH} zenders en {VOD} films en series via je internetverbinding, op je tv, Android box, smartphone of computer."),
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
] + ([("Waar lees ik ervaringen van klanten?",
       "In het blok „Ervaringen van klanten” op deze pagina. We publiceren daar alleen echte reviews van klanten.")]
      if REVIEWS_HOME else [])  # only while the reviews block is actually on the page
home_body = (
    hero("home_hero", HERO_HOME_ALT,
         "IPTV Nederland: live tv, films en series op al je schermen",
         f"Klaar voor 2027: {B} is IPTV Nederland met {CH} zenders en {VOD} films en series via IPTV streaming. Geen contract en geen automatische verlenging. Test eerst 24&nbsp;uur gratis via WhatsApp.",
         small=False, stats=True, fx=True)
    + steps(alt=True)
    + pricing("IPTV pakketten: kies je looptijd",
              f"IPTV kopen zonder verrassingen: Premium in vier looptijden, of Diamond in 4K, en altijd zonder contract. De voordeligste keuze is {months_label(L12['months'])} voor {money(L12['price'])}, dat is {money(L12['price'] / L12['months'])} per maand.",
              pay_line=True, tiers=TIERS, toggle=True)
    + features([
        (f'''<span class="kicker">Alles in één</span><h2>Live tv, films en series in één abonnement</h2>
<p>Zoek je <a href="/iptv-totaal/">IPTV totaal</a>, dus live tv, sport, films en series in één abonnement? Met {B} kijk je {CH} zenders en {VOD} films en series op aanvraag, op het moment dat het jou uitkomt.</p>
<ul class="list"><li>Live zenders en een grote bibliotheek met films en series</li><li>Op tv, smartphone, tablet en computer</li><li>Bij elk abonnement inbegrepen</li></ul>''',
         "family_popcorn", "Moeder en twee kinderen eten popcorn terwijl ze thuis een film kijken"),
        (f'''<span class="kicker">Sport</span><h2>Sport live op je tv</h2>
<p>Sportzenders horen bij het aanbod: voetbal, autosport en andere grote wedstrijden live op je televisie. Wil je weten welke <a href="/zenders/">IPTV zenders</a> erbij zitten? Vraag de zenderlijst op via WhatsApp.</p>
<div class="btns"><a class="btn btn-g" href="/zenders/">Bekijk de zenders</a></div>''',
         "stadium_night", "Voetbalwedstrijd in een volle, verlichte stadion bij avond"),
        (f'''<span class="kicker">Beeldkwaliteit</span><h2>IPTV 4K en HD: wat heb je nodig?</h2>
<p>Of IPTV 4K bij jou thuis werkt, hangt af van drie dingen: een tv die 4K aankan, een snelle verbinding (reken op 25 Mbit/s per scherm) en het beeldformaat van de zender of film. Voor HD is 10 Mbit/s per scherm genoeg.</p>
<p>Twijfel je? Test het tijdens de gratis proef van 24&nbsp;uur, op je eigen tv en je eigen verbinding.</p>''',
         "couch_stream", "Man ontspannen op de bank met een kop koffie, televisie aan met een streamingoverzicht"),
    ], alt=True)
    + compare_section()
    + trust(alt=False)
    + devices(alt_bg=True)
    + trial()
    + section(f'''<span class="kicker">Gidsen</span><h2>Goed beginnen</h2>
<div class="g4" style="margin-top:22px">
<a class="card" href="/beste-iptv-nederland/"><h3>Beste IPTV Nederland</h3><p>De criteria om een betrouwbare aanbieder te kiezen.</p></a>
<a class="card" href="/tarieven/"><h3>Tarieven</h3><p>Alle looptijden en de prijs per maand.</p></a>
<a class="card" href="/installatie/"><h3>Installatie</h3><p>IPTV Smarters Pro, Smart IPTV en andere apps.</p></a>
<a class="card" href="/faq/"><h3>IPTV werkt niet?</h3><p>Oplossingen voor de meest voorkomende problemen.</p></a>
</div>''')
    + reviews("Ervaringen van klanten", REVIEWS_HOME, alt=True)
    + faq(home_faq, title="Veelgestelde vragen over IPTV Nederland")
)
write("/", page("/", f"IPTV Nederland 2027: 24 uur gratis testen | {B}",
                f"IPTV Nederland: {CH} zenders, {VOD} films en series, IPTV streaming op al je schermen. Geen contract, geen automatische verlenging, 24 uur gratis testen.",
                home_body, og_img=HERO_HOME_OG,
                ld=[{"@context": "https://schema.org", "@type": "Organization", "name": B, "url": BASE + "/",
                     "logo": BASE + "/favicon.svg",
                     # no sameAs / email: the brand has no social profiles or email address (owner) — never invent them
                     "contactPoint": {"@type": "ContactPoint", "telephone": "+" + WA, "contactType": "customer service"}},
                    {"@context": "https://schema.org", "@type": "WebSite", "name": B, "url": BASE + "/", "inLanguage": LANG},
                    faq_ld(home_faq)]))

# ================================================================ IPTV TOTAAL  (seed: iptv totaal — added 2026-12-02)
# "iptv totaal" is used ONLY as a description of a complete package, never as a brand name; this site is not "IPTV Totaal".
# Brand queries (iptv totaal review/reviews/app/kijken, totaal iptv, iptv-totaal, iptvtotaal, ip tv totaal) stay excluded.
tot_cats = [("Nederlandse zenders", "Algemene en thematische zenders uit Nederland."),
            ("Internationale zenders", "Zenders uit andere landen en in andere talen."),
            ("Sport", "Voetbal, autosport en andere grote wedstrijden live."),
            ("Films en series", f"{VOD} films en series op aanvraag, naast de film- en seriezenders.")]
tot_cards = "".join(f'<div class="card cat"><h3>{a}</h3><p>{b}</p></div>' for a, b in tot_cats)
tot_faq = [
    ("Is IPTV totaal een merknaam?",
     f"Nee. Hier bedoelen we er een compleet pakket mee: zenders, films en series in één abonnement. {B} is geen onderdeel van een dienst met die naam."),
    ("Wat zit er in een compleet IPTV-pakket?",
     "Live Nederlandse en internationale zenders, sport, films en series op aanvraag, een tv-gids en apps voor de gangbare apparaten. Vraag altijd vooraf wat er precies inzit."),
    ("Wat kost een compleet IPTV-pakket?",
     f"Bij {B} kost een maand {money(L1['price'])} en {months_label(L12['months'])} {money(L12['price'])}, dat is {money(L12['price'] / L12['months'])} per maand. Alle prijzen staan op de <a href=\"/tarieven/\">pagina tarieven</a>."),
    ("Kan ik een totaal pakket eerst testen?",
     f"Ja. Vraag via WhatsApp de gratis proef van 24&nbsp;uur aan, zonder creditcard: <a href=\"{WA_TRIAL}\" target=\"_blank\" rel=\"noopener\">proef aanvragen</a>."),
]
tot_body = (
    hero("women_popcorn", "Twee vrouwen kijken samen tv met popcorn: IPTV totaal, alles in één abonnement",
         "IPTV totaal: zenders, films en series in één abonnement",
         f"Met IPTV totaal bedoelen we een compleet pakket: Nederlandse en internationale zenders, sport, films en series in één abonnement, op al je schermen. Bij {B} zijn dat {CH} zenders en {VOD} films en series. Hieronder lees je waar je in 2027 op let.",
         crumb="IPTV totaal")
    + f'''<section class="sec alt"><div class="wrap prose">
<span class="kicker">Uitleg</span><h2>Wat is IPTV totaal?</h2>
<p>IPTV totaal is een omschrijving, geen merknaam: het staat voor een totaal IPTV-pakket. Dat is een abonnement waarin je live tv, sport, films en series samen krijgt, in plaats van losse pakketten of meerdere abonnementen naast elkaar.</p>
<p>Een compleet pakket werkt via je internetverbinding en een IPTV-app op je tv, kastje, smartphone of computer. Je hebt dus geen schotel of kabelaansluiting nodig. Meer uitleg lees je op de pagina „<a href="/faq/">Hoe werkt IPTV</a>?”.</p>
<p class="note">Let op: {B} gebruikt deze term alleen als omschrijving van een compleet pakket. We zijn geen onderdeel van een dienst met die naam.</p>
</div></section>'''
    + section(f'''<span class="kicker">Wat zit erin</span><h2>Een totaal pakket in vier delen</h2>
<p class="lead">Dit hoort bij een compleet pakket zoals wij het bedoelen. Wil je zeker weten dat jouw zender erbij zit, vraag dan de zenderlijst op of test het tijdens de proef.</p>
<div class="g4" style="margin-top:24px">{tot_cards}</div>''')
    + split(f'''<span class="kicker">Checklist</span><h2>Waar let je op bij IPTV totaal?</h2>
<p>Een pakket is pas echt totaal als het ook thuis goed werkt. Let daarom op deze punten, of lees alle criteria op <a href="/beste-iptv-nederland/">beste IPTV Nederland</a>:</p>
<ul class="list"><li>Nederlandse én internationale zenders, niet alleen een groot aantal</li><li>Films en series op aanvraag bij hetzelfde abonnement</li><li>Een gratis proef, zodat je het pakket eerst op je eigen tv test</li><li>Geen contract en geen automatische verlenging</li></ul>
<div class="btns"><a class="btn btn-g" href="{WA_LIST}" target="_blank" rel="noopener">Zenderlijst opvragen</a></div>''',
            "family_popcorn", "Moeder en twee kinderen kijken thuis een film met popcorn", alt=True, img_first=True)
    + price_guarantee("Het complete pakket: scherpe prijs en geld-terug-garantie")
    + trust(alt=True)
    + steps(alt=False)
    + trial()
    + faq(tot_faq, alt=True)
    + reviews()
)
write("/iptv-totaal/", page("/iptv-totaal/",
      f"IPTV totaal 2027: alles in één abonnement | {B}",
      "IPTV totaal: Nederlandse en internationale zenders, sport, films en series in één abonnement. Zo herken je een compleet pakket. 24 uur gratis testen.",
      tot_body, ld=[crumbs_ld("/iptv-totaal/", "IPTV totaal"), faq_ld(tot_faq)], og_img="women_popcorn"))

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
    hero("friends_match", "Vrienden kijken thuis samen naar een voetbalwedstrijd op tv, het moment om IPTV aanbieders te vergelijken",
         "Beste IPTV Nederland: zo kies je een betrouwbare IPTV aanbieder",
         "Wat is de beste IPTV voor Nederland? Geen ranglijst kan dat voor jou beantwoorden. De beste IPTV aanbieder is de dienst die bij jou thuis stabiel blijft, op jouw tv en op de momenten dat jij kijkt. Hieronder lees je waar je op let.",
         crumb="Beste IPTV Nederland")
    + f'''<section class="sec alt"><div class="wrap prose">
<span class="kicker">Vergelijken</span>
<h2>IPTV aanbieders vergelijken: 8 criteria</h2>
<p>Of je nu IPTV vergelijken wilt op prijs of op stabiliteit: deze criteria kun je bij elke aanbieder zelf controleren. Bij IPTV abonnementen vergelijken kijk je dus niet alleen naar de prijs per maand, maar ook naar de proef, het contract, het contact en of je een compleet pakket krijgt (<a href="/iptv-totaal/">IPTV totaal</a>).</p>
</div><div class="wrap"><div class="tw" style="margin-top:22px"><table><thead><tr><th>Criterium</th><th>Waar je op let</th><th>{B}</th></tr></thead><tbody>{crit_rows}</tbody></table></div></div></section>'''
    + trust(alt=False)
    + f'''<section class="sec alt"><div class="wrap prose">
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
    + split('''<span class="kicker">Stabiliteit</span><h2>Welke IPTV is de beste voor jou?</h2>
<p>De beste IPTV is niet de dienst met het hoogste aantal zenders, maar de dienst waarvan het beeld niet bevriest tijdens een belangrijke wedstrijd. Dat ontdek je alleen door te testen op de momenten dat jij echt tv kijkt.</p>
<p>Wat is de beste IPTV in jouw situatie? Test 's avonds, op je eigen verbinding en je eigen apparaat, en kijk in de <a href="/zenders/">zenderlijst</a> of jouw zenders erbij zitten. Daarvoor is de gratis proef van 24&nbsp;uur bedoeld.</p>''',
            "match_dark", "Twee personen kijken in een donkere kamer naar een live voetbalwedstrijd op tv")
    + price_guarantee("Ons aanbod: scherpe prijs en geld-terug-garantie",
                      'Wil je een <a href="/tarieven/">IPTV abonnement kopen</a>? ', alt=True)
    + trial()
    + steps(alt=False)
    + devices(alt_bg=True)
    + faq(best_faq)
    + reviews(alt=True)
)
write("/beste-iptv-nederland/", page("/beste-iptv-nederland/",
      f"Beste IPTV Nederland 2027 vergelijken | {B}",
      "Beste IPTV Nederland: zo vergelijk je IPTV aanbieders op stabiliteit, proef, prijs en contract, en herken je een betrouwbare IPTV aanbieder.",
      best_body, ld=[crumbs_ld("/beste-iptv-nederland/", "Beste IPTV Nederland"), faq_ld(best_faq)], og_img="friends_match"))

# ================================================================ TARIEVEN  (seed: iptv abonnement kopen)
price_faq = [
    ("Is de goedkoopste IPTV ook de beste keuze?",
     "Niet altijd. De goedkoopste IPTV zonder proef en zonder bereikbaar contact kan je uiteindelijk meer kosten. Kijk naar de prijs per maand én naar wat je ervoor krijgt, en test eerst met een gratis <a href=\"/proefabonnement/\">IPTV proefabonnement</a>."),
    ("Hoe sluit ik een IPTV abonnement af?",
     "Een IPTV abonnement afsluiten gaat via WhatsApp: klik bij de gewenste looptijd op „Bestellen via WhatsApp”. Je ontvangt daarna je inloggegevens."),
    ("Welke betaalmethoden zijn er?",
     f"Een IPTV abonnement kopen kan met {esc(PAY_OR)}. De details staan in de <a href=\"/algemene-voorwaarden/\">algemene voorwaarden</a>."),
    ("Wordt mijn abonnement automatisch verlengd?",
     "Nee. Je betaalt één keer en het abonnement stopt aan het einde van de looptijd. Verlengen doe je alleen als jij dat wilt."),
    ("Kan ik mijn geld terugkrijgen?",
     "Ja, volgens ons <a href=\"/restitutiebeleid/\">restitutiebeleid</a>: binnen 1 maand na aankoop volledig, tussen 1 en 2 maanden 50%, daarna niet meer."),
]
pl = plans(TIERS[0])
offers = [{"@type": "Offer", "name": "%s %s" % (tier_label(p["name"]), months_label(p["months"])), "price": "%.2f" % p["price"],
           "priceCurrency": "EUR", "url": BASE + "/tarieven/", "availability": "https://schema.org/InStock"} for p in ALL]
product_ld = {"@context": "https://schema.org", "@type": "Product", "name": "%s IPTV-abonnement" % B,
              "description": "IPTV-abonnement met %s zenders en %s films en series, zonder contract en zonder automatische verlenging." % (CH, VOD),
              "brand": {"@type": "Brand", "name": B},
              "image": "https://images.unsplash.com/photo-%s?w=1200&q=80" % I["home_hero"],
              "url": BASE + "/tarieven/",
              "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "lowPrice": "%.2f" % MIN_PRICE,
                         "highPrice": "%.2f" % max(p["price"] for p in ALL),
                         "offerCount": len(offers), "offers": offers}}
price_body = (
    hero("remote_wood", "Zwarte afstandsbediening op een houten tafel, klaar om een IPTV abonnement te kiezen",
         "IPTV abonnement kopen: alle prijzen en looptijden",
         f"Wil je in 2027 een IPTV abonnement kopen zonder verrassingen? Twee pakketten, Premium en Diamond 4K, vanaf {money(MIN_PRICE)}. Je betaalt één keer, zonder contract en zonder automatische verlenging.",
         crumb="Tarieven")
    + pricing("IPTV abonnement kopen: prijzen per looptijd", alt=True)
    + trust(alt=False)
    + f'''<section class="sec"><div class="wrap prose">
<span class="kicker">Goedkoop</span><h2>Goedkope IPTV zonder verrassingen</h2>
<p>Wil je IPTV goedkoop houden, kies dan de langste looptijd: {months_label(L12['months'])} kost {money(L12['price'])}, dat is {money(L12['price'] / L12['months'])} per maand. Voor één maand betaal je {money(L1['price'])}.</p>
<p>Zoek je op “goedkoop IPTV”? Let dan niet alleen op de prijs. Een abonnement is pas voordelig als het beeld stabiel blijft en je iemand kunt bereiken als er iets misgaat.</p>
<h2>Zo werkt IPTV kopen</h2>
<p>Zoek je op “IPTV kopen Nederland”? Een IPTV abonnement kopen doe je bij ons via WhatsApp: je kiest je looptijd, betaalt één keer en ontvangt je inloggegevens. Er komt geen contract aan te pas.</p>
<ol><li>Klik bij de gewenste looptijd op „Bestellen via WhatsApp”.</li><li>Betaal met een van de <a href="/algemene-voorwaarden/">betaalmethoden</a>.</li><li>Ontvang je gegevens en voer ze in je IPTV-app in.</li></ol>
</div></section>'''
    + trial()
    + steps(alt=False)
    + faq(price_faq, alt=True)
    + reviews()
)
write("/tarieven/", page("/tarieven/",
      f"IPTV abonnement kopen 2027 vanaf {money_txt(MIN_PRICE)} | {B}",
      f"IPTV abonnement kopen: 1, 3, 6 of 12 maanden, vanaf {money_txt(MIN_PRICE)}. Goedkope IPTV zonder contract en zonder automatische verlenging. 24 uur gratis testen.",
      price_body, ld=[crumbs_ld("/tarieven/", "Tarieven"), product_ld, faq_ld(price_faq)], og_img="remote_wood"))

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
    ("iPhone / iPad", "Smarters Player Lite (IPTV Smarters)", 'App Store: <a href="https://apps.apple.com/nl/app/smarters-player-lite/id1628995509" target="_blank" rel="noopener">Download Smarters Player Lite (officieel)</a>'),
    ("Android-smartphone", "IPTV Smarters Pro", "Officiële downloadpagina"),
    ("Windows-pc / Mac", "IPTV Smarters Pro, VLC", "Officiële websites"),
])
inst_body = (
    hero("remote_point", "Persoon richt de afstandsbediening op een tv, klaar om IPTV Smarters Pro te installeren",
         "IPTV Smarters Pro en andere IPTV apps installeren",
         "Welke IPTV app kies je, hoe installeer je hem en waar voer je je gegevens in? De gids voor 2027, voor Smart TV, Android box, Fire TV Stick, smartphone en computer.",
         crumb="Installatie")
    + f'''<section class="sec alt"><div class="wrap">
<span class="kicker">Apps</span><h2>Wat is de beste IPTV app per apparaat?</h2>
<p class="lead">Een IPTV player, in het Nederlands ook IPTV speler genoemd, is de app die je zenders laat zien. Welke het beste werkt, hangt af van je scherm:</p>
<div class="tw" style="margin-top:22px"><table><thead><tr><th>Apparaat</th><th>Aanbevolen apps</th><th>Waar te vinden</th></tr></thead><tbody>{apps_rows}</tbody></table></div>
<p class="note">De app en de inhoud zijn twee verschillende dingen: de app speelt af, het abonnement levert de zenders. Smart IPTV en IBO Player vragen een aparte, betaalde activatie bij hun maker.</p>
</div></section>'''
    + split('''<span class="kicker">IPTV Smarters Pro</span><h2>IPTV Smarters Pro: de populairste IPTV player</h2>
<p>IPTV Smarters Pro is een gratis speler voor Android, Android TV, Fire TV Stick, Windows en Mac. De app bevat zelf geen zenders: je voert de gegevens van je abonnement in en de app speelt je zenders, films en series af.</p>
<h3>Zo installeer je IPTV Smarters Pro</h3>
<ol><li>Download de app via de <a href="https://getiptvsmarters.com/download" target="_blank" rel="noopener">officiële downloadpagina</a> (Android, Android TV, Windows, Mac).</li>
<li>Open de app en kies „Login with Xtream Codes API”.</li>
<li>Vul de gebruikersnaam, het wachtwoord en het serveradres in die je via WhatsApp kreeg.</li>
<li>Wacht tot de lijst is geladen: je zenders, films en series verschijnen.</li></ol>
<p class="note">Installeer IPTV Smarters Pro nooit via een kopie in Google Play: de officiële app staat daar niet. Op iPhone en iPad heet de officiële app Smarters Player Lite.</p>''',
            "iphone_youtube", "Handen houden een iPhone vast met YouTube open en videovoorbeelden op het scherm", img_first=True)
    + split('''<span class="kicker">Android</span><h2>IPTV Android TV en Android box</h2>
<p>Een Android IPTV app installeer je op een Android TV of Android box (wil je nog een <a href="/apparaten/">IPTV box kopen</a>, lees dan eerst onze tips). TiviMate is geliefd om zijn overzichtelijke tv-gids en werkt fijn met de afstandsbediening; IPTV Smarters Pro is eenvoudiger om mee te beginnen.</p>
<h3>TiviMate IPTV Player</h3>
<p>Installeer TiviMate IPTV Player via Google Play, kies „Xtream Codes” of „M3U playlist” en voer je gegevens in.</p>
<div class="dev"><a class="dl" href="https://play.google.com/store/apps/details?id=ar.tvplayer.tv" target="_blank" rel="noopener">Download TiviMate (officieel)</a></div>
<h3>Fire TV Stick</h3>
<p>Op de stick van Amazon installeer je je app via de Appstore, of met de app Downloader als je speler daar niet in staat.</p>
<h3>IPTV app Windows en Mac</h3>
<p>Op een computer gebruik je IPTV Smarters Pro (Windows en Mac) of VLC: open in VLC een netwerkstream en plak je M3U-link.</p>
<div class="dev"><a class="dl" href="https://www.videolan.org/vlc/" target="_blank" rel="noopener">Download VLC (officieel)</a></div>''',
            "couch_tv", "Persoon op de bank voor een flatscreen-tv met een Android IPTV app", alt=True)
    + split('''<span class="kicker">Smart TV</span><h2>IPTV Smart TV-apps: Samsung en LG</h2>
<h3>IPTV apps Samsung TV</h3>
<p>Op een Samsung Smart TV (Tizen) installeer je de app Smart IPTV of IBO Player via de app-winkel van de tv. Zoek je een “IPTV app Samsung TV”, dan zijn dit de twee bekendste IPTV Samsung apps.</p>
<ol><li>Open de Samsung Apps-winkel en zoek Smart IPTV of IBO Player.</li><li>Start de app en noteer het MAC-adres op het scherm.</li><li>Voer op de officiële website van de app het MAC-adres en je M3U-link in.</li><li>Herstart de app: je zenders verschijnen.</li></ol>
<h3>IPTV app LG</h3>
<p>Op een LG Smart TV (webOS) werkt het hetzelfde: zoek je speler in de LG Content Store, installeer hem en voer je gegevens in.</p>
<div class="dev"><a class="dl" href="https://siptv.app/" target="_blank" rel="noopener">Download Smart IPTV (officieel)</a><a class="dl" href="https://iboplayer.com/" target="_blank" rel="noopener">Download IBO Player (officieel)</a></div>
<p class="note">Smart IPTV vraagt een eenmalige activatie van ongeveer €&nbsp;5,49 per tv. Die betaal je aan de app zelf, los van je abonnement.</p>''',
            "women_wall_tv", "Twee vrouwen op de bank kijken naar een film op een televisie aan de muur", img_first=True)
    + f'''<section class="sec alt"><div class="wrap prose">
<span class="kicker">Inloggen</span><h2>M3U playlist en Xtream Codes</h2>
<p>Na je bestelling of voor de proef ontvang je via WhatsApp je gegevens, op een van deze twee manieren:</p>
<ul><li><b>M3U playlist</b>: één link, die je plakt in Smart IPTV, VLC of een andere speler.</li>
<li><b>Xtream Codes</b>: gebruikersnaam, wachtwoord en serveradres, voor IPTV Smarters Pro, TiviMate of IBO Player.</li></ul>
<p>Zoek je naar “IPTV M3U-lijsten Nederland”, “IPTV M3U lijsten Nederland” of een “M3U lijst IPTV”? Een werkende lijst krijg je alleen van je eigen aanbieder, bij je abonnement of proef. Lijsten die online rondgaan, zijn niet van ons en vaak onbetrouwbaar.</p>
<div class="btns"><a class="btn btn-wa" href="{WA_INFO}" target="_blank" rel="noopener">Hulp bij installeren</a></div>
</div></section>'''
    + trial_cta()
    + faq(inst_faq)
    + steps(alt=True)
    + trust(alt=False)
    + reviews(alt=True)
)
write("/installatie/", page("/installatie/",
      f"IPTV Smarters Pro installeren 2027 + apps | {B}",
      "IPTV Smarters Pro, Smart IPTV, TiviMate en VLC installeren op Samsung, LG, Android TV, Fire TV Stick, iPhone en Windows. Met M3U playlist en Xtream Codes.",
      inst_body, ld=[crumbs_ld("/installatie/", "Installatie"), faq_ld(inst_faq)], og_img="remote_point"))

# ================================================================ ZENDERS  (seed: IPTV Zenders)
cat = [("Nederlandse zenders", "Algemene en thematische zenders uit Nederland."),
       ("Sport", "Voetbal, autosport en andere grote wedstrijden live."),
       ("Films", "Filmzenders, naast de bibliotheek met films op aanvraag."),
       ("Series", "Seriezenders en series op aanvraag."),
       ("Nieuws", "Nieuwszenders om bij te blijven."),
       ("Kinderen", "Zenders voor kinderen en de hele familie."),
       ("Documentaires", "Natuur, geschiedenis en wetenschap."),
       ("Internationaal", "Zenders uit andere landen en in andere talen.")]
# category images (owner, 2026-12-14): self-hosted 1200x800 WebP + 480/800 variants, alt texts as given by the owner
CAT_IMG = {"Nederlandse zenders": ("nederlandse-zenders", "IPTV zenders Nederland: Nederlandse zenders kijken"),
           "Sport": ("sport", "IPTV zenders sport: voetbal live kijken"),
           "Films": ("films", "IPTV zenders films: films kijken in bioscoopsfeer"),
           "Series": ("series", "IPTV zenders series: series kijken op de bank"),
           "Nieuws": ("nieuws", "IPTV zenders nieuws: nieuws live volgen"),
           "Kinderen": ("kinderen", "IPTV zenders kinderen: kinderzenders voor het hele gezin"),
           "Documentaires": ("documentaires", "IPTV zenders documentaires: natuurdocumentaires kijken"),
           "Internationaal": ("internationaal", "IPTV zenders internationaal: zenders uit andere landen")}
SZ_CAT = "(max-width: 480px) calc(100vw - 46px), (max-width: 900px) calc(50vw - 32px), (max-width: 1200px) calc(25vw - 25px), 276px"   # /zenders/ category cards (g4, gap 16)
def cat_img(name):
    f, alt = CAT_IMG[name]
    srcset = ", ".join(["/assets/%s-%d.webp %dw" % (f, w, w) for w in (480, 800)] + ["/assets/%s.webp 1200w" % f])
    return ('<img class="cat-im" src="/assets/%s.webp" srcset="%s" sizes="%s" alt="%s" width="1200" height="800" loading="lazy" decoding="async">'
            % (f, srcset, SZ_CAT, esc(alt)))
cat_cards = "".join(f'<div class="card cat cat-pic">{cat_img(a)}<h3>{a}</h3><p>{b}</p></div>' for a, b in cat)
# channel names (owner confirmed 2026-12-14: all Dutch + international channels included; names as text only, never logos)
CHANNELS = ["NPO 1", "NPO 2", "NPO 3", "RTL 4", "RTL 5", "RTL 7", "RTL 8", "SBS6", "Net5", "Veronica",
            "Ziggo Sport", "ESPN", "Eurosport", "Discovery Channel", "National Geographic", "BBC", "CNN"]
chan_chips = "".join(f"<li>{esc(c)}</li>" for c in CHANNELS)
zen_faq = [
    ("Hoeveel IPTV zenders krijg ik?",
     f"Het abonnement geeft toegang tot {CH} zenders en {VOD} films en series."),
    ("Kan ik de volledige IPTV zenderlijst zien?",
     f"Ja. Vraag de zenderlijst op via WhatsApp, of test alles zelf met de gratis proef van 24&nbsp;uur: <a href=\"{WA_LIST}\" target=\"_blank\" rel=\"noopener\">zenderlijst opvragen</a>."),
    ("Zit een bepaalde zender of competitie erbij?",
     "Stuur ons via WhatsApp de naam van de zender of competitie. We vertellen je eerlijk of die erbij zit, en je kunt het tijdens de proef zelf nakijken."),
]
zen_body = (
    hero("stadium_full", "Vol voetbalstadion bij avond tijdens een wedstrijd, volle tribunes",
         "IPTV zenders: welke zenders en categorieën krijg je?",
         f"{CH} zenders en {VOD} films en series, ingedeeld in duidelijke categorieën. Zo weet je wat je in 2027 kunt verwachten voordat je bestelt.",
         crumb="Zenders")
    + section(f'''<span class="kicker">Categorieën</span><h2>De IPTV zenders per categorie</h2>
<p class="lead">Alle bekende Nederlandse zenders en duizenden internationale zenders, overzichtelijk ingedeeld per categorie. Wil je zeker weten dat jouw zender erbij zit, vraag het ons dan of test het tijdens de gratis proef van 24&nbsp;uur.</p>
<div class="g4" style="margin-top:24px">{cat_cards}</div>''')
    + f'''<section class="sec sec-chan"><div class="wrap"><span class="kicker">Zenders</span><h2>Nederlandse en internationale zenders</h2>
<p class="lead">Alle bekende Nederlandse zenders zitten erbij, aangevuld met duizenden internationale zenders. Een greep uit het aanbod:</p>
<ul class="chips" role="list">{chan_chips}</ul>
<p class="chips-end">… en duizenden internationale zenders uit alle landen. <a href="{WA_LIST}" target="_blank" rel="noopener">Vraag de volledige zenderlijst op via WhatsApp</a>.</p></div></section>'''
    + split('''<span class="kicker">Films en series</span><h2>Films en series op aanvraag</h2>
<p>Naast live zenders krijg je een bibliotheek met films en series die je kijkt wanneer jij wilt, op tv, smartphone, tablet of computer.</p>''',
            "living_lights", "Gezellige woonkamer bij avond met lichtslingers, televisie aan met een film met ondertiteling", alt=True)
    + trial()
    + split(f'''<span class="kicker">Zenderlijst</span><h2>De IPTV zenderlijst opvragen</h2>
<p>De volledige IPTV zenderlijst verandert regelmatig. Daarom sturen we je de actuele lijst via WhatsApp, in plaats van een lijst op de site die snel verouderd is.</p>
<div class="btns"><a class="btn btn-wa" href="{WA_LIST}" target="_blank" rel="noopener">Zenderlijst opvragen</a></div>''',
            "women_popcorn", "Twee vrouwen kijken tv met popcorn en kiezen een zender uit de IPTV zenderlijst", img_first=True)
    + price_guarantee("Scherpe prijzen, met geld-terug-garantie", alt=True)
    + devices()
    + faq(zen_faq, alt=True)
    + steps(alt=False)
    + reviews(alt=True)
)
write("/zenders/", page("/zenders/",
      f"IPTV zenders 2027: zenderlijst met {CH} | {B}",
      f"IPTV zenders per categorie: Nederlandse zenders, sport, films, series, nieuws en kinderen. {CH} zenders; vraag de volledige IPTV zenderlijst op via WhatsApp.",
      zen_body, ld=[crumbs_ld("/zenders/", "Zenders"), faq_ld(zen_faq)], og_img="stadium_full"))

# ================================================================ PROEFABONNEMENT  (seed: iptv proefabonnement)
proef_faq = [
    ("Is de IPTV proef echt gratis?",
     "Ja. De proef duurt 24&nbsp;uur, is gratis en je hebt geen creditcard nodig."),
    ("Hoe vraag ik de IPTV gratis proef aan?",
     f"Stuur ons een WhatsApp met het apparaat waarop je wilt kijken. Je ontvangt je proefgegevens en hulp bij het installeren: <a href=\"{WA_TRIAL}\" target=\"_blank\" rel=\"noopener\">proef aanvragen</a>."),
    ("Wat gebeurt er na de proefperiode?",
     "Je IPTV proefabonnement stopt vanzelf na 24&nbsp;uur. Er wordt niets in rekening gebracht en er start geen abonnement. Wil je verder kijken, dan bestel je zelf een looptijd."),
    ("Kan ik de proef op meerdere apparaten gebruiken?",
     "De proef is bedoeld om te testen op het apparaat waarop je straks wilt kijken. Vertel ons welk apparaat dat is."),
]
proef_body = (
    hero("phone_video", "Vrouw houdt een smartphone horizontaal vast en kijkt een video",
         "IPTV proefabonnement: 24 uur gratis testen",
         "Test eerst en betaal pas als het bevalt: de veiligste manier om in 2027 met IPTV te beginnen. Een IPTV proefabonnement duurt 24&nbsp;uur, is gratis en je hebt geen creditcard nodig. Aanvragen gaat via WhatsApp.",
         crumb="Proefabonnement")
    + f'''<section class="sec"><div class="wrap prose">
<span class="kicker">Zo werkt het</span><h2>IPTV test 24 uur: zo werkt het</h2>
<p>De IPTV proefperiode duurt 24&nbsp;uur. Je IPTV gratis proef vraag je aan via WhatsApp: vertel ons welk apparaat je gebruikt, dan sturen we je de proefgegevens en helpen we je met <a href="/installatie/">IPTV installeren</a>.</p>
<ol><li>Stuur ons een WhatsApp met je apparaat.</li><li>Ontvang je proefgegevens.</li><li>Kijk 24&nbsp;uur lang, gratis en zonder creditcard.</li></ol>
<div class="btns"><a class="btn btn-wa" href="{WA_TRIAL}" target="_blank" rel="noopener">Vraag je IPTV proef aan</a></div>
</div></section>'''
    + split('''<span class="kicker">Checklist</span><h2>Wat test je tijdens de IPTV test?</h2>
<p>Haal alles uit je IPTV proefabonnement van 24 uur. Controleer tijdens de IPTV test vooral:</p>
<ul><li>Het beeld 's avonds, tussen 20 en 23 uur, als iedereen kijkt.</li>
<li>Een live wedstrijd of een drukbekeken uitzending.</li>
<li>De zenders die jij echt kijkt.</li>
<li>Een film of serie op aanvraag.</li>
<li>Hoe snel je antwoord krijgt op een vraag via WhatsApp.</li></ul>''',
            "friends_cheer", "Vrienden juichen thuis voor de tv tijdens een live wedstrijd, ideaal moment voor een IPTV test", alt=True, img_first=True)
    + trust(alt=False)
    + price_guarantee("Na je IPTV proefabonnement: scherpe prijzen en geld-terug-garantie", alt=True)
    + faq(proef_faq)
    + devices(alt_bg=True)
    + reviews()
)
write("/proefabonnement/", page("/proefabonnement/",
      f"IPTV proefabonnement 2027: 24 uur gratis | {B}",
      "IPTV proefabonnement: test 24 uur gratis, zonder creditcard. IPTV proefperiode aanvragen via WhatsApp, met een checklist om alles te testen.",
      proef_body, ld=[crumbs_ld("/proefabonnement/", "Proefabonnement"), faq_ld(proef_faq)], og_img="phone_video"))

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
         img=("women_wall_tv", "Twee vrouwen op de bank kijken naar een film op een televisie aan de muur")),
    dict(id="smart-tv-lg", name="LG Smart TV", diff="Gemiddeld", apps=["Smart IPTV", "IBO Player"],
         intro="LG Smart TV's werken met webOS. Net als bij Samsung installeer je de IPTV-app direct op de tv, zonder extra apparaat.",
         steps=["Controleer of de tv met internet verbonden is.",
                "Open de LG Content Store en zoek je speler.",
                "Installeer en open de app: die toont het MAC-adres.",
                "Stuur ons via WhatsApp het model van je tv voor de volgende stap."],
         tip="Smart IPTV en IBO Player zijn spelers met een eigen, betaalde activatie bij de maker, los van je IPTV-abonnement.",
         img=("tv_brick", "Ingeschakelde flatscreen-tv bij een bakstenen muur, klaar voor een IPTV-app")),
    dict(id="android-box", name="Android box", diff="Makkelijk", apps=["TiviMate", "IPTV Smarters Pro", "VLC"],
         intro="Een Android box is een IPTV ontvanger die je via HDMI op elke tv aansluit. Zo wordt een oudere tv een Smart TV. Bijna alle IPTV-apps bestaan voor Android.",
         steps=["Sluit de box aan via HDMI en verbind hem met internet (kabel aanbevolen).",
                "Log in met je Google-account.",
                "Installeer je IPTV-app.",
                "Open de app en voer de gegevens in die je via WhatsApp kreeg."],
         tip="Ga je een IPTV box kopen, kies dan een box met officiële Android TV-certificering: die heeft Google Play. Goedkope boxen draaien soms op een onofficiële Android-versie zonder Google Play.",
         img=("couch_tv", "Persoon op de bank voor een tv met een aangesloten IPTV ontvanger")),
    dict(id="android-tv", name="Android TV", diff="Makkelijk", apps=["TiviMate", "IPTV Smarters Pro", "VLC"],
         intro="Veel tv's (onder andere Sony, Philips en TCL) hebben Android TV of Google TV ingebouwd. Dan heb je geen kastje nodig: de app staat direct op de tv.",
         steps=["Open Google Play via het menu van de tv.",
                "Zoek en installeer je speler (of download IPTV Smarters Pro via de officiële pagina).",
                "Open de app en kies inloggen met gegevens.",
                "Voer de gegevens in die je via WhatsApp kreeg."],
         tip="TiviMate is gemaakt voor de afstandsbediening en heeft een duidelijke tv-gids.",
         img=("living_tv", "Woonkamer met een grote flatscreen-tv met Android TV")),
    dict(id="fire-tv-stick", name="Fire TV Stick", diff="Gemiddeld", apps=["TiviMate", "IPTV Smarters Pro", "VLC"],
         intro="De Fire TV Stick van Amazon is een kleine HDMI-stick, ideaal voor een oudere of niet-slimme tv.",
         steps=["Steek de stick in een HDMI-poort en verbind hem met wifi.",
                "Zoek je speler in de Amazon Appstore.",
                "Staat hij er niet in, installeer dan de app Downloader en geef die toestemming om apps te installeren.",
                "Open de speler en voer je gegevens in."],
         tip="Is de wifi achter de tv zwak? Gebruik dan de ethernetadapter van Amazon voor Fire TV.",
         img=("remote_point", "Persoon richt de afstandsbediening op een tv")),
    dict(id="iphone-ipad", name="iPhone en iPad", diff="Makkelijk", apps=["IPTV Smarters Pro", "VLC"],
         intro="Op iPhone en iPad kijk je overal in huis, zonder tv. De officiële app van IPTV Smarters heet in de App Store Smarters Player Lite.",
         steps=["Open de App Store.", "Installeer Smarters Player Lite.", "Voeg je account toe met de gegevens uit WhatsApp."],
         tip="Met AirPlay stuur je het beeld naar een Apple TV of een tv die AirPlay ondersteunt, als de app dat toestaat.",
         img=("men_phone", "Twee mannen kijken samen naar een smartphone")),
    dict(id="android-smartphone", name="Android-smartphone", diff="Makkelijk", apps=["IPTV Smarters Pro", "VLC"],
         intro="Je Android-smartphone wordt een tv voor onderweg en in huis.",
         steps=["Download IPTV Smarters Pro via de officiële pagina of VLC via Google Play.", "Installeer de app.", "Voeg je account toe met de gegevens uit WhatsApp."],
         tip="Video in HD verbruikt veel mobiele data: kijk liever via wifi.",
         img=("iphone_youtube", "Handen houden een iPhone vast met YouTube open en videovoorbeelden op het scherm")),
    dict(id="pc-mac", name="Windows-pc en Mac", diff="Makkelijk", apps=["IPTV Smarters Pro", "VLC"],
         intro="Op een computer heb je geen extra apparaat nodig. IPTV Smarters Pro bestaat voor Windows en Mac, en VLC is een gratis speler die op beide werkt.",
         steps=["Download IPTV Smarters Pro of VLC via de officiële website.", "Installeer en open de app.",
                "Log in met je gegevens, of open in VLC een netwerkstream met je M3U-link."],
         tip="Sluit de computer aan met een netwerkkabel en pauzeer grote downloads voor een vloeiender beeld.",
         img=("laptop_netflix", "Laptop in het donker met het Netflix-logo op het scherm")),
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
    dev_secs.append(f'''<article class="dcard anchor" id="{d["id"]}">{img(I[d["img"][0]], d["img"][1], sizes=SZ_DCARD)}<div class="db">
<span class="num">Apparaat {i+1} / {len(DEV)}</span><h3 style="font-size:clamp(1.5rem,3vw,2rem);margin-top:6px">{d["name"]}</h3>
<p class="lead">{d["intro"]}</p>
<h4 style="margin-top:22px">Geschikte apps</h4><div class="dev" style="margin-top:10px">{chips}</div>
<h4 style="margin-top:22px">Aan de slag</h4><ol class="ol">{stp}</ol>
<p class="note"><b>Tip:</b> {d["tip"]}</p></div></article>''')

app_faq = [
    ("Moet ik een IPTV kastje kopen?",
     "Niet als je een Samsung, LG of Android Smart TV hebt: dan installeer je de app direct op de tv. Een IPTV box kopen is handig voor een oudere tv, of als de app op je tv niet beschikbaar of traag is."),
    ("Wat is de beste IPTV-box?",
     "Een recente box met Android TV-certificering, 4K als je tv dat ondersteunt, een netwerkpoort voor een stabiele verbinding en genoeg geheugen. Een Fire TV Stick is een compact alternatief."),
    ("Kan ik hetzelfde abonnement op meerdere apparaten gebruiken?",
     "Je kunt de app op meerdere apparaten installeren, maar elk abonnement is voor 1 scherm tegelijk: je kijkt dus op één apparaat tegelijk. Alle looptijden en prijzen staan op de <a href=\"/tarieven/\">tarieven</a>."),
]
app_body = (
    hero("father_son", "Vader en zoon kijken samen tv met popcorn, met of zonder IPTV kastje",
         "IPTV box kopen? Zo kies je het juiste kastje, of helemaal geen",
         "Wil je in 2027 een IPTV box kopen? Met een Smart TV heb je vaak geen kastje nodig. Hier lees je per apparaat welke app je gebruikt, en waar je op let als je toch een IPTV kastje wilt kopen.",
         crumb="Apparaten", ctas=False)
    + f'''<section class="sec alt"><div class="wrap">
<span class="kicker">Overzicht</span><h2>Welke app op welk apparaat?</h2>
<div class="tw" style="margin-top:22px"><table><thead><tr><th>Apparaat</th><th>IPTV-apps</th><th>Moeilijkheid</th></tr></thead><tbody>{dev_rows}</tbody></table></div>
<p class="note"><b>Belangrijk:</b> download apps alleen via de officiële bronnen op deze pagina (website van de maker, Google Play of App Store): er circuleren onofficiële kopieën onder dezelfde namen. Smart IPTV en IBO Player vragen een aparte, betaalde activatie, naast je IPTV-abonnement.</p>
<p class="mut" style="margin-top:14px">De stappen per app staan in onze <a href="/installatie/">installatiegids</a>; <a href="/installatie/">IPTV Smarters Pro installeren</a> gaat bijvoorbeeld in vier stappen.</p>
<h3 style="margin-top:28px">Per apparaat</h3>
</div></section>'''
    + f'<section class="sec"><div class="wrap dcards">{"".join(dev_secs)}</div></section>'
    + f'''<section class="sec alt"><div class="wrap prose">
<span class="kicker">Kastje of niet</span><h2>IPTV met kastje of IPTV zonder kastje?</h2>
<p>IPTV kastjes, IPTV ontvangers, IPTV boxen: het zijn verschillende namen voor hetzelfde. Een IPTV ontvanger is een speler die je via HDMI op je tv aansluit. Heb je een Smart TV van Samsung, LG of met Android TV, dan kijk je IPTV zonder kastje: de app staat dan direct op de tv.</p>
<p>IPTV met kastje is handig als je tv ouder is, als de app niet in de winkel van je tv staat of als de tv traag reageert. Een IPTV box met abonnement hoef je niet als pakket te kopen: je koopt het kastje zelf in de winkel en bij ons alleen het abonnement.</p>
<h2>Het beste IPTV kastje: onze criteria</h2>
<p>Wat is de <a href="/beste-iptv-nederland/">beste IPTV-box</a>? Ga je een IPTV box kopen, dan noemen we liever criteria dan één model:</p>
<ul><li>Officiële Android TV-certificering, voor toegang tot Google Play en de beste apps.</li>
<li>4K-uitgang als je tv 4K is.</li>
<li>Een netwerkpoort: een kabel is stabieler dan wifi.</li>
<li>Genoeg geheugen, zodat de app vlot blijft.</li></ul>
<p>Een Formuler IPTV kastje is een bekend voorbeeld van een box die speciaal voor IPTV is gemaakt; mensen zoeken er ook op als “IPTV kastje Formuler”. Ook IPTV ontvangers van andere merken werken, zolang ze aan de criteria hierboven voldoen. Een IPTV kastje kopen doe je dus bij een gewone winkel; wij leveren het abonnement, en je kunt eerst <a href="/proefabonnement/">24 uur gratis testen</a>.</p>
<h2>Bestaat een tv kastje met alle zenders?</h2>
<p>Een kastje voor alle tv zenders bestaat niet: een kastje is alleen een speler en bevat zelf geen zenders. Advertenties voor een “tv kastje alle zenders” verkopen meestal een kastje dat vooraf is ingesteld met een pakket van onbekende herkomst. Het Europese Hof van Justitie oordeelde in 2017 (Filmspeler-arrest) dat de verkoop van zulke kant-en-klare kastjes met toegang tot illegaal aanbod in strijd kan zijn met het auteursrecht.</p>
</div></section>'''
    + f'''<section class="sec oband"><div class="wrap">
<div><span class="kicker">Bestellen</span><h2>Staat jouw apparaat in de lijst?</h2>
<p>Bestel via WhatsApp en vertel ons welk apparaat je gebruikt: we sturen je gegevens en helpen je de juiste app te kiezen.</p>
<div class="btns"><a class="btn btn-dark" href="{WA_ORDER}" target="_blank" rel="noopener">Bestellen via WhatsApp</a><a class="btn btn-line" href="/installatie/">Installatiegids</a><a class="btn btn-line" href="/tarieven/">Bekijk de prijzen</a></div></div>
<div>{img(I["remote_film"], "Hand houdt een afstandsbediening vast, televisie erachter aan met een film op het scherm", sizes=SZ_BAND)}</div>
</div></section>'''
    + trial_cta()
    + faq(app_faq)
    + reviews(alt=True)
)
write("/apparaten/", page("/apparaten/",
      f"IPTV box kopen 2027: beste kastje of zonder | {B}",
      "IPTV box kopen of IPTV zonder kastje? Het beste IPTV kastje kiezen, IPTV ontvangers en de juiste app voor Samsung, LG, Android TV, Fire TV Stick en meer.",
      app_body, ld=[crumbs_ld("/apparaten/", "Apparaten"), faq_ld(app_faq)], og_img="father_son"))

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
     f"Bij {B}, ons aanbod voor <a href=\"/\">IPTV Nederland</a>, kost een maand {money(L1['price'])} en {months_label(L12['months'])} {money(L12['price'])} ({money(L12['price'] / L12['months'])} per maand). Alle prijzen staan op de <a href=\"/tarieven/\">pagina tarieven</a>."),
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
    hero("remote_film", "Hand houdt een afstandsbediening vast, televisie erachter aan met een film op het scherm",
         "Hoe werkt IPTV? Antwoorden op de meestgestelde vragen",
         "Hoe werkt IPTV, wat doe je als IPTV niet meer werkt, en is IPTV legaal? Hier vind je de antwoorden, bijgewerkt voor 2027, en hulp via WhatsApp als je er niet uitkomt.",
         crumb="FAQ")
    + faq(faq_main, title="Alle vragen over IPTV", kicker="Vragen en antwoorden", alt=True)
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
    + trial()
    + reviews()
    + steps(alt=True)
)
write("/faq/", page("/faq/",
      f"Hoe werkt IPTV? Uitleg 2027 en legaliteit | {B}",
      "Hoe werkt IPTV? Wat te doen als IPTV of IPTV Smarters Pro niet meer werkt, IPTV met VPN, en wanneer is IPTV legaal? Alle antwoorden.",
      faq_body, ld=[crumbs_ld("/faq/", "FAQ"), faq_ld(faq_main)], og_img="remote_film"))

# ================================================================ BLOG
blog_body = f'''<section class="sec"><div class="wrap">
<nav class="crumb" aria-label="Kruimelpad"><a href="/">Home</a> › Blog</nav>
<h1 style="font-size:clamp(2rem,5vw,3.4rem)">De blog van {esc(B)}</h1>
<p class="lead" style="margin-top:12px">Praktische tips om IPTV in te stellen en tv te kijken op je televisie, telefoon of tablet.</p>
<img src="/blog/iptv-kijken-nederland.png" width="2172" height="724" fetchpriority="high" alt="Televisie en tablet met een zenderoverzicht, een IPTV-box en een afstandsbediening in een Amsterdamse woonkamer" style="display:block;width:100%;height:auto;border-radius:var(--r);margin-top:24px">
<div style="max-width:760px;margin-top:28px">
<p>Op deze blog schrijven we over IPTV kijken in Nederland: van het kiezen van een geschikt apparaat tot het instellen van een IPTV-app op je televisie, telefoon of tablet. De artikelen zijn praktisch en stap voor stap uitgelegd, zonder onnodig technisch jargon.</p>
<p>Zoek je direct een stappenplan? Bekijk dan de <a href="/installatie/">installatiehandleiding</a>, het overzicht van <a href="/apparaten/">geschikte apparaten</a> of de <a href="/faq/">veelgestelde vragen</a>. Nieuwe artikelen verschijnen op deze pagina zodra ze online staan.</p>
</div>
<div class="card" style="margin-top:28px;max-width:760px;border-top:4px solid var(--or)">
<h2 style="font-size:1.65rem"><a href="/blog/beste-iptv-app/">Beste IPTV-app van 2027 voor Smart TV, Android en iPhone</a></h2>
<p>Vergelijk vijf spelers en ontdek welke app bij je apparaat en afspeellijst past.</p>
<a style="color:var(--or-txt)" href="/blog/beste-iptv-app/">Bekijk de vijf IPTV-apps →</a>
</div>
<div class="card" style="margin-top:28px;max-width:760px;border-top:4px solid var(--or)">
<h2 style="font-size:1.65rem"><a href="/blog/iptv-kastje/">IPTV-kastje kopen? Zo kies je de beste IPTV-box in 2027</a></h2>
<p>Vergelijk Formuler, Google TV en Apple TV en ontdek wanneer je zonder kastje kunt kijken.</p>
<a style="color:var(--or-txt)" href="/blog/iptv-kastje/">Lees de koopgids →</a>
</div></div></section>'''
write("/blog/", page("/blog/", f"Blog met IPTV-tips | {B}",
      f"Op de blog van {B} vind je tips over de installatie van IPTV en tv-kijken op verschillende apparaten.",
      blog_body, og_img="/blog/iptv-kijken-nederland.png", ld=[crumbs_ld("/blog/", "Blog")]))

post_path = "/blog/iptv-kastje/"
with open(os.path.join(ROOT, "tools", "iptv-kastje.html"), encoding="utf-8") as src:
    post_body = src.read().replace("{{WA}}", WA).replace("Nederland IPTV One", esc(B))
post_body = post_body.replace("Probeer dan eerst een geschikte applicatie", 'Bekijk onze <a href="/blog/beste-iptv-app/">vergelijking van IPTV-apps</a> en probeer eerst een geschikte applicatie')
post_ld = json.loads(r'''[{"@context":"https://schema.org","@type":"Article","headline":"IPTV-kastje kopen? Zo kies je de beste IPTV-box in 2027","description":"Een IPTV-kastje kopen? Vergelijk de beste IPTV-boxen voor 2027, ontdek welke functies belangrijk zijn en lees hoe je IPTV met of zonder kastje kijkt.","datePublished":"2026-12-19","mainEntityOfPage":"https://nederlandiptvone.online/blog/iptv-kastje/","image":"https://nederlandiptvone.online/blog/iptv-kastje/aansluiten.svg","author":{"@type":"Organization","name":"Nederland IPTV One","url":"https://nederlandiptvone.online/"}},{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"Home","item":"https://nederlandiptvone.online/"},{"@type":"ListItem","position":2,"name":"Blog","item":"https://nederlandiptvone.online/blog/"},{"@type":"ListItem","position":3,"name":"IPTV-kastje","item":"https://nederlandiptvone.online/blog/iptv-kastje/"}]},{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":"Wat is het beste IPTV-kastje voor Nederland?","acceptedAnswer":{"@type":"Answer","text":"Dat hangt af van je kijkgedrag. Een Formuler-ontvanger kan interessant zijn voor live televisie, terwijl de Google TV Streamer en Apple TV 4K geschikt kunnen zijn voor verschillende streamingdiensten."}},{"@type":"Question","name":"Heb je een speciaal kastje nodig voor IPTV?","acceptedAnswer":{"@type":"Answer","text":"Nee. Wanneer je televisie een geschikte IPTV-app ondersteunt, kun je rechtstreeks via je Smart TV kijken."}},{"@type":"Question","name":"Kan ik een IPTV-kastje kopen bij MediaMarkt of bol?","acceptedAnswer":{"@type":"Answer","text":"Bij elektronicawinkels en webwinkels kun je zoeken naar mediaspelers en Android TV-boxen. Controleer de actuele beschikbaarheid, fabrikant, softwareondersteuning en compatibiliteit voordat je bestelt."}},{"@type":"Question","name":"Kan ik IPTV kijken zonder abonnement?","acceptedAnswer":{"@type":"Answer","text":"Je kunt zonder betaald televisieabonnement gebruikmaken van beschikbare gratis en legaal aangeboden streams. Voor betaalde televisiepakketten heb je de bijbehorende toegangsrechten nodig."}},{"@type":"Question","name":"Werkt een IPTV-box op iedere televisie?","acceptedAnswer":{"@type":"Answer","text":"De meeste moderne mediaspelers werken met televisies die over een geschikte HDMI-aansluiting beschikken. Controleer bij oudere televisies ook de ondersteunde beeldresoluties."}},{"@type":"Question","name":"Kan ik mijn IPTV-kastje via wifi gebruiken?","acceptedAnswer":{"@type":"Answer","text":"Ja, wanneer het apparaat wifi ondersteunt. Bij regelmatige onderbrekingen kun je testen of een ethernetverbinding betere resultaten geeft."}},{"@type":"Question","name":"Kan ik met één IPTV-kastje op meerdere televisies kijken?","acceptedAnswer":{"@type":"Answer","text":"Een kastje is doorgaans aangesloten op één televisie. Voor onafhankelijk kijken op meerdere schermen heb je meestal extra apparatuur of apps nodig. Ook je abonnement moet gelijktijdige streams toestaan."}},{"@type":"Question","name":"Kan ik programma’s opnemen met een IPTV-kastje?","acceptedAnswer":{"@type":"Answer","text":"Dat is mogelijk wanneer de ontvanger, applicatie en televisiedienst opname ondersteunen. Sommige apparaten vereisen hiervoor externe opslag."}},{"@type":"Question","name":"Wat is beter voor IPTV, een Smart TV of Android-box?","acceptedAnswer":{"@type":"Answer","text":"Een Smart TV is praktisch wanneer de gewenste app beschikbaar is. Een Android-box biedt extra mogelijkheden wanneer je televisie bepaalde applicaties of functies mist."}},{"@type":"Question","name":"Heeft een IPTV-kastje een schotel nodig?","acceptedAnswer":{"@type":"Answer","text":"Nee. IPTV gebruikt een internetverbinding voor de ontvangst van televisieprogramma’s. Voor deze ontvangsttechniek heb je geen satellietschotel nodig."}},{"@type":"Question","name":"Kan ik mijn bestaande IPTV-kastje blijven gebruiken bij een andere aanbieder?","acceptedAnswer":{"@type":"Answer","text":"Dat kan wanneer het apparaat niet aan één leverancier is gekoppeld en de nieuwe aanbieder dezelfde software of toegangsmethode ondersteunt."}},{"@type":"Question","name":"Verbetert een duurder IPTV-kastje de beeldkwaliteit?","acceptedAnswer":{"@type":"Answer","text":"Niet automatisch. Een krachtiger apparaat kan bepaalde videoformaten beter verwerken, maar de oorspronkelijke kwaliteit van de uitzending blijft bepalend."}}]}]'''.replace("https://nederlandiptvone.online", BASE).replace("Nederland IPTV One", B))
post_html = page(post_path, "IPTV Kastje Kopen? Beste IPTV Boxen & Tips 2027", "Een IPTV-kastje kopen? Vergelijk de beste IPTV-boxen voor 2027, ontdek welke functies belangrijk zijn en lees hoe je IPTV met of zonder kastje kijkt.", post_body, ld=post_ld, og_img="/blog/iptv-kastje/aansluiten.svg")
guide_css = """<style>.wrap.guide{max-width:880px;line-height:1.75;overflow-wrap:anywhere}.guide h2{font-size:clamp(1.55rem,4vw,2.25rem);margin:2em 0 .6em;scroll-margin-top:110px}.guide h3{font-size:1.28rem;margin:1.5em 0 .5em}.guide p,.guide li{margin:.8em 0;color:var(--mut)}.guide a:not(.btn){color:var(--or-txt);text-decoration:underline}.guide ul,.guide ol{padding-left:1.4em;list-style:disc}.guide ol{list-style:decimal}.guide li::marker{color:var(--or)}.guide .card,.guide .scrollbox{margin:24px 0;border:1px solid var(--line);border-radius:16px;overflow:auto}.guide table{border-collapse:collapse;width:100%;font-size:.96rem}.guide td,.guide th{padding:13px;text-align:left;border-bottom:1px solid var(--line);min-width:132px;vertical-align:top;overflow-wrap:normal}.guide th{background:var(--card2);color:var(--or-txt)}.guide tr:nth-child(odd){background:var(--card)}.guide details{padding:16px 0;border-bottom:1px solid var(--line)}.guide summary{cursor:pointer;font-weight:700}.guide summary::marker{color:var(--or)}.guide .btn:not(.btn-p){border:1px solid var(--or);color:var(--txt);white-space:normal}</style>"""
write(post_path, post_html.replace('property="og:type" content="website"', 'property="og:type" content="article"').replace("</head>", guide_css + "</head>"))

app_path = "/blog/beste-iptv-app/"
app_title = "Beste IPTV App 2027 – Vergelijk Apps voor Smart TV & Android"
app_headline = "Beste IPTV-app van 2027: welke app past bij jouw Smart TV, Android of iPhone?"
app_desc = "Wat is de beste IPTV-app in 2027? Vergelijk IPTV-apps voor Samsung, LG, Android TV, iPhone en Windows. Ontdek gratis en betaalde mogelijkheden."
app_image = "/assets/beste-iptv-app.png"
app_body = r'''<section class="sec"><article class="wrap guide">
<nav class="crumb" aria-label="Kruimelpad"><a href="/">Home</a> › <a href="/blog/">Blog</a> › Beste IPTV-app</nav>
<h1 style="font-size:clamp(2rem,5vw,3.4rem)">{{headline}}</h1>
<p class="lead">Nederland IPTV One · <time datetime="2026-12-24">24 december 2026</time></p>
<p>Je hebt een IPTV-abonnement afgesloten, je inloggegevens ontvangen en je wilt televisie kijken. Maar zodra je de appwinkel opent, kom je tientallen verschillende IPTV-apps tegen.</p>
<p>Welke moet je installeren? Waarom kost de ene applicatie geld terwijl de andere gratis beschikbaar is? En waarom werkt een populaire IPTV-app op een Android TV wel, maar kun je deze nergens vinden op je Samsung of LG televisie?</p>
<p>Het kiezen van de juiste IPTV-speler begint bij het apparaat dat je gebruikt. Een applicatie die prettig werkt met een afstandsbediening kan minder geschikt zijn voor een smartphone. Daarnaast verschillen de mogelijkheden voor ondertiteling, programmagidsen, favorieten en het terugkijken van uitzendingen.</p>
<p>In deze gids van Nederland IPTV One ontdek je wanneer een gratis IPTV-app voldoende is en hoe je voorkomt dat je betaalt voor een applicatie die niet bij jouw televisie past.</p>
<img src="/assets/beste-iptv-app.webp" alt="Televisie, tablet en telefoon met een overzicht van streamingkanalen" width="1200" height="400" fetchpriority="high" decoding="async" style="display:block;width:100%;height:auto;border-radius:var(--r);margin:24px 0">
<nav class="card" aria-label="Inhoud"><strong>Direct naar</strong><ul><li><a href="#keuze">Keuze per apparaat</a></li><li><a href="#vergelijken">Vijf apps vergelijken</a></li><li><a href="#samsung">Samsung</a></li><li><a href="#lg">LG</a></li><li><a href="#android">Android TV</a></li><li><a href="#kosten">Gratis of betaald</a></li><li><a href="#inloggen">M3U en Xtream Codes</a></li><li><a href="#problemen">Problemen oplossen</a></li><li><a href="#vragen">Veelgestelde vragen</a></li></ul></nav>
<h2 id="keuze">Wat is de beste IPTV-app van 2027?</h2>
<p>Voor Android TV is TiviMate een interessante keuze wanneer je voornamelijk live televisie kijkt. Voor Samsung en LG Smart TV’s kun je SmartOne IPTV overwegen. Gebruik je een iPhone, iPad of Apple TV, dan is IPTVX een geschikt alternatief.</p>
<h3>De beste IPTV-apps per apparaat</h3>
<div class="scrollbox" tabindex="0" role="region" aria-label="De beste IPTV-apps per apparaat"><table><tr><th scope="col">Apparaat</th><th scope="col">Aanbevolen IPTV-app</th><th scope="col">Geschikt voor</th></tr><tr><td>Android TV</td><td>TiviMate</td><td>Live televisie en zenderbeheer</td></tr><tr><td>Google TV</td><td>TiviMate</td><td>Bediening met afstandsbediening</td></tr><tr><td>Samsung Smart TV</td><td>SmartOne IPTV</td><td>Rechtstreeks kijken op televisie</td></tr><tr><td>LG Smart TV</td><td>SmartOne IPTV</td><td>IPTV via webOS</td></tr><tr><td>Android-smartphone</td><td>Televizo</td><td>Mobiel televisie kijken</td></tr><tr><td>Android-tablet</td><td>Televizo</td><td>Bediening via touchscreen</td></tr><tr><td>iPhone en iPad</td><td>IPTVX</td><td>Gebruik binnen het Apple-ecosysteem</td></tr><tr><td>Apple TV</td><td>IPTVX</td><td>Televisie en mediabeheer</td></tr><tr><td>Windows</td><td>VLC Media Player</td><td>Eenvoudige afspeellijsten</td></tr><tr><td>Amazon Fire TV</td><td>SmartOne IPTV</td><td>Streaming via een externe mediaspeler</td></tr></table></div>
<p>Controleer altijd de beschikbaarheid van de applicatie voor jouw specifieke model en regio.</p>
<p>Deze vergelijking is gebaseerd op de gepubliceerde functies en documentatie van de ontwikkelaars. De applicaties zijn voor deze gids niet afzonderlijk op alle genoemde apparaten getest.</p>
<h2 id="werking">Wat is een IPTV-app en hoe werkt deze?</h2>
<p>Een IPTV-app is een mediaspeler waarmee je televisieprogramma’s en andere videostreams via internet kunt bekijken. De afkorting IPTV staat voor Internet Protocol Television.</p>
<p>Een traditionele televisie ontvangt bijvoorbeeld een signaal via een kabel of satelliet. Bij IPTV worden de beschikbare uitzendingen via een internetverbinding naar je apparaat gestuurd. De applicatie zorgt voor de weergave en organisatie van deze inhoud.</p>
<p>Afhankelijk van de speler en de televisiedienst kun je beschikken over live televisie, een elektronische programmagids (EPG), favorieten, films en series op aanvraag, verschillende audiotalen, ondertiteling, terugkijken, gebruikersprofielen en ouderlijk toezicht. Voor Full HD en 4K moeten ook je apparaat, verbinding en bron geschikt zijn.</p>
<h3>Wat is het verschil tussen een IPTV-app en een IPTV-abonnement?</h3>
<div class="scrollbox" tabindex="0" role="region" aria-label="Wat is het verschil tussen een IPTV-app en een IPTV-abonnement?"><table><tr><th scope="col">IPTV-app</th><th scope="col">IPTV-abonnement</th></tr><tr><td>Software voor het afspelen van streams</td><td>Toegang tot een televisieaanbod</td></tr><tr><td>Wordt geïnstalleerd op je apparaat</td><td>Wordt geleverd door een aanbieder</td></tr><tr><td>Kan gratis of betaald zijn</td><td>Heeft eigen abonnementsvoorwaarden</td></tr><tr><td>Beheert zenders en afspeellijsten</td><td>Bepaalt welke inhoud beschikbaar is</td></tr><tr><td>Kan een afzonderlijke licentie vereisen</td><td>Kan een einddatum hebben</td></tr></table></div>
<p>Wanneer je een betaalde IPTV-speler activeert, ontvang je daarmee doorgaans geen abonnement op televisiezenders. Controleer daarom altijd waarvoor je precies betaalt.</p>
<h2 id="vergelijken">Beste IPTV-apps vergelijken</h2>
<img src="/assets/iptv-apps-vergelijken.webp" alt="Twee indelingen voor zenders en een elektronische programmagids" width="1200" height="675" loading="lazy" decoding="async" style="display:block;width:100%;height:auto;border-radius:var(--r);margin:24px 0">
<div class="scrollbox" tabindex="0" role="region" aria-label="Beste IPTV-apps vergelijken"><table><tr><th scope="col">IPTV-app</th><th scope="col">Platform</th><th scope="col">Kostenmodel</th><th scope="col">Belangrijkste functie</th></tr><tr><td>TiviMate</td><td>Android TV</td><td>Gratis basis en Premium</td><td>Live televisie en EPG</td></tr><tr><td>SmartOne IPTV</td><td>Samsung, LG en andere platforms</td><td>Proefperiode en betaalde activatie</td><td>Smart TV-ondersteuning</td></tr><tr><td>Televizo</td><td>Android</td><td>Gratis en Premium</td><td>Mobiel gebruik</td></tr><tr><td>IPTVX</td><td>Apple-apparaten</td><td>Gratis download en in-app aankopen</td><td>Synchronisatie via iCloud</td></tr><tr><td>VLC Media Player</td><td>Windows en andere platforms</td><td>Gratis</td><td>Eenvoudig afspelen</td></tr></table></div>
<p>De beschikbare functies, licenties en prijzen kunnen veranderen. Controleer de actuele voorwaarden voordat je een aankoop doet.</p>
<h2 id="tivimate">1. TiviMate – Een uitgebreide IPTV-app voor Android TV</h2>
<p>TiviMate is ontwikkeld voor het bekijken van televisie op Android TV-apparaten. De interface is gericht op bediening met een afstandsbediening. Hierdoor kun je door zendergroepen bladeren, programma-informatie bekijken en tussen televisiezenders wisselen.</p>
<p>Voor gebruikers die gewend zijn aan een traditionele televisieontvanger kan dit een prettige overgang naar IPTV zijn.</p>
<h3>Belangrijkste functies van TiviMate</h3>
<ul><li>Elektronische programmagids en favorietenlijsten.</li><li>Beheer van verschillende afspeellijsten.</li><li>Zoekfunctie voor zenders en programma’s.</li><li>Ondersteuning voor meerdere schermen.</li><li>Terugkijken wanneer de televisiedienst dit ondersteunt.</li><li>Instelbare gebruikersinterface.</li></ul>
<h3>Voor wie is TiviMate geschikt?</h3>
<p>Kijk je dagelijks live televisie via een Android TV-box of Google TV? Dan zijn de bediening en het uitgebreide zenderbeheer sterke punten. Sommige functies vereisen een Premium-licentie. Er is geen rechtstreekse webOS- of Tizen-versie.</p>
<p>De ontwikkelaar vermeldt dat de toepassing niet is geoptimaliseerd voor smartphones en tablets. <a href="https://play.google.com/store/apps/details?id=ar.tvplayer.tv">Bekijk TiviMate op Google Play</a>.</p>
<h2 id="smartone">2. SmartOne IPTV – Voor Samsung en LG Smart TV</h2>
<p>Wil je IPTV kijken zonder een extra kastje aan te schaffen? SmartOne ondersteunt verschillende televisieplatforms, waaronder Samsung Tizen en LG webOS. Op geschikte modellen kun je rechtstreeks vanaf het startscherm van je televisie een IPTV-speler openen.</p>
<h3>Ondersteunde apparaten</h3>
<p>Naast Samsung en LG ondersteunt SmartOne ook Android TV, Google TV, Amazon Fire TV en bepaalde televisies met VIDAA. De beschikbaarheid verschilt per model.</p>
<h3>Hoe werkt de activatie?</h3>
<p>Na het installeren verschijnt er doorgaans een apparaatidentificatie op het scherm. Met deze gegevens kun je via de officiële beheeromgeving je M3U-afspeellijst of Xtream Codes configureren. Dit vraagt een extra stap, maar je kunt lange adressen vanaf je computer of smartphone invoeren.</p>
<p>SmartOne biedt volgens de ontwikkelaar een proefperiode van 15 dagen. Controleer in die periode of je zenders en programmagids werken voordat je een licentie koopt. <a href="https://smartone-iptv.com/">Bekijk de officiële website van SmartOne IPTV</a>.</p>
<img src="/assets/iptv-app-android-iphone.webp" alt="IPTV op een Android-telefoon en een iPhone" width="1200" height="675" loading="lazy" decoding="async" style="display:block;width:100%;height:auto;border-radius:var(--r);margin:24px 0">
<h2 id="televizo">3. Televizo – Een praktische IPTV-app voor Android-smartphones</h2>
<p>Op een klein scherm zijn duidelijke knoppen, eenvoudige navigatie en snelle toegang tot favorieten belangrijk. Televizo is beschikbaar voor Android-smartphones, tablets en televisies.</p>
<h3>Gratis of Premium?</h3>
<p>Je kunt Televizo gratis gebruiken. De betaalde versie biedt onder andere de volgende functies.</p>
<ul><li>Advertenties verwijderen.</li><li>Ouderlijk toezicht.</li><li>Back-up en herstel van instellingen.</li><li>Automatisch openen van video’s op volledig scherm.</li></ul>
<p>Volgens de ontwikkelaar kan een Premium-account op maximaal vijf apparaten worden gebruikt. Het aantal gelijktijdige televisiestreams blijft afhankelijk van je afzonderlijke televisiedienst.</p>
<p>Televizo is een praktische keuze wanneer je onderweg kijkt, regelmatig een Android-tablet gebruikt of dezelfde mediaspeler op meerdere Android-apparaten wilt gebruiken. <a href="https://televizo.net/premium-version.html">Bekijk de functies van Televizo Premium</a>.</p>
<h2 id="iptvx">4. IPTVX – Voor iPhone, iPad en Apple TV</h2>
<p>IPTVX biedt mogelijkheden om instellingen via iCloud te synchroniseren. Dit kan handig zijn wanneer je in de woonkamer een Apple TV gebruikt en op andere momenten via een iPad kijkt.</p>
<h3>Belangrijkste functies</h3>
<ul><li>Synchronisatie via iCloud.</li><li>Favorietenlijsten en verder kijken van beschikbare mediacontent.</li><li>Ondersteuning voor meerdere schermen en verschillende HDR-formaten.</li><li>Beheer van digitale afspeellijsten.</li></ul>
<p>Je hebt een iCloud-account nodig. De toepassing is gratis te downloaden, met in-app aankopen voor extra functies. Wie uitsluitend Android-apparaten gebruikt, kan beter een andere speler kiezen. <a href="https://apps.apple.com/nl/app/iptvx/id1451470024">Bekijk IPTVX in de Nederlandse App Store</a>.</p>
<h2 id="vlc">5. VLC Media Player – Gratis IPTV-speler voor Windows</h2>
<p>Wil je een afspeellijst openen op je computer zonder direct een gespecialiseerde IPTV-app aan te schaffen? VLC Media Player is een gratis mediaspeler waarmee je verschillende videoformaten en netwerkstreams kunt afspelen.</p>
<h3>M3U openen in VLC op Windows</h3>
<ol><li>Open VLC Media Player.</li><li>Klik bovenaan op <strong>Media</strong>.</li><li>Selecteer <strong>Netwerkstream openen</strong>.</li><li>Vul het adres van je eigen toegestane afspeellijst in.</li><li>Klik op <strong>Afspelen</strong>.</li><li>Open de afspeellijst om tussen beschikbare streams te navigeren.</li></ol>
<p>Heb je een lokaal M3U-bestand ontvangen? Dan kun je dit rechtstreeks met VLC openen.</p>
<h3>Wanneer kies je voor VLC?</h3>
<p>VLC is vooral geschikt voor eenvoudig afspelen en het controleren van een videostream. Wanneer je dagelijks honderden zenders wilt beheren met een uitgebreide programmagids, biedt een gespecialiseerde televisieapplicatie doorgaans meer gebruiksgemak.</p>
<p><a href="https://www.videolan.org/vlc/">Download VLC via de officiële website van VideoLAN</a>.</p>
<h2 id="samsung">Wat is de beste IPTV-app voor Samsung Smart TV?</h2>
<p>Samsung Smart TV’s maken doorgaans gebruik van Tizen. Hierdoor kun je niet iedere applicatie die beschikbaar is op Android TV rechtstreeks installeren op een Samsung-televisie. Controleer bijvoorbeeld of SmartOne IPTV beschikbaar is.</p>
<img src="/assets/iptv-app-smart-tv.webp" alt="Smart TV met apps en afstandsbediening in een woonkamer" width="1200" height="675" loading="lazy" decoding="async" style="display:block;width:100%;height:auto;border-radius:var(--r);margin:24px 0">
<h3>Zo installeer je een IPTV-app op Samsung</h3>
<ol><li>Druk op de Home-knop van je afstandsbediening.</li><li>Open Apps en selecteer de zoekfunctie.</li><li>Zoek naar de gewenste IPTV-speler.</li><li>Controleer de ontwikkelaar en compatibiliteit.</li><li>Installeer en open de toepassing.</li><li>Voeg je afspeellijst toe volgens de instructies van de ontwikkelaar.</li></ol>
<p>Kun je de gewenste applicatie nergens vinden? Controleer dan het modeljaar van je televisie en de beschikbaarheid in de Nederlandse appwinkel. Een externe mediaspeler kan een oplossing zijn wanneer je een specifieke Android TV-app wilt gebruiken.</p>
<h2 id="lg">Wat is de beste IPTV-app voor LG Smart TV?</h2>
<p>LG gebruikt bij veel Smart TV’s het webOS-besturingssysteem. SmartOne IPTV is een mogelijke keuze voor ondersteunde LG-modellen. Bij oudere LG-televisies kan de keuze uit beschikbare applicaties beperkter zijn.</p>
<h3>IPTV installeren op een LG TV</h3>
<ol><li>Open het startscherm van je televisie.</li><li>Ga naar Apps of de LG Content Store.</li><li>Zoek naar een compatibele IPTV-speler.</li><li>Installeer de gewenste applicatie.</li><li>Configureer je toegangsgegevens.</li><li>Controleer de zenderlijst en programmagids.</li></ol>
<h2 id="android">Wat is de beste IPTV-app voor Android TV?</h2>
<p>Wanneer je een Android TV of Google TV-apparaat gebruikt, hangt de juiste toepassing vooral af van de manier waarop je televisie kijkt.</p>
<div class="scrollbox" tabindex="0" role="region" aria-label="Wat is de beste IPTV-app voor Android TV?"><table><tr><th scope="col">Gebruik</th><th scope="col">Aanbevolen keuze</th></tr><tr><td>Dagelijks live televisie kijken</td><td>TiviMate</td></tr><tr><td>Uitgebreide programmagids</td><td>TiviMate</td></tr><tr><td>Android-telefoon en tablet</td><td>Televizo</td></tr><tr><td>Gratis beginnen</td><td>Televizo</td></tr><tr><td>Verschillende Smart TV-platforms</td><td>SmartOne IPTV</td></tr><tr><td>Eenvoudig een stream controleren</td><td>VLC</td></tr></table></div>
<p>Heb je nog geen geschikt apparaat? Lees dan ook onze gids over <a href="/blog/iptv-kastje/">het kiezen van een IPTV-kastje en IPTV-box</a>.</p>
<h2 id="kosten">Gratis IPTV-app of betaalde IPTV-app?</h2>
<p>Veel gebruikers zoeken naar een gratis IPTV-app omdat ze al betalen voor een televisieabonnement. Een betaalde mediaspeler heeft vooral meerwaarde wanneer je de aanvullende functies daadwerkelijk gebruikt.</p>
<h3>Wat kun je verwachten van een gratis IPTV-app?</h3>
<p>Veel gratis spelers kunnen een afspeellijst laden, zenders weergeven en verschillende videoformaten afspelen. Afhankelijk van de applicatie kun je te maken krijgen met advertenties of beperkingen in het favorietenbeheer.</p>
<h3>Wat krijg je bij een betaalde IPTV-app?</h3>
<div class="scrollbox" tabindex="0" role="region" aria-label="Wat krijg je bij een betaalde IPTV-app?"><table><tr><th scope="col">Functie</th><th scope="col">Gratis versie</th><th scope="col">Betaalde versie</th></tr><tr><td>Live televisie afspelen</td><td>Vaak beschikbaar</td><td>Doorgaans beschikbaar</td></tr><tr><td>Advertentievrij gebruik</td><td>Verschilt per app</td><td>Vaak inbegrepen</td></tr><tr><td>Meerdere afspeellijsten</td><td>Soms beperkt</td><td>Vaak uitgebreider</td></tr><tr><td>Uitgebreide EPG</td><td>Afhankelijk van de app</td><td>Regelmatig beschikbaar</td></tr><tr><td>Back-up van instellingen</td><td>Soms beperkt</td><td>Afhankelijk van de app</td></tr><tr><td>Ouderlijk toezicht</td><td>Verschilt per app</td><td>Regelmatig beschikbaar</td></tr><tr><td>Meerdere schermen</td><td>Soms beperkt</td><td>Afhankelijk van de app</td></tr></table></div>
<p>Dit zijn algemene verschillen. De ontwikkelaar bepaalt de exacte mogelijkheden.</p>
<h3>Wanneer is een betaalde applicatie de moeite waard?</h3>
<p>Kijk je dagelijks televisie, beheer je meerdere afspeellijsten of wil je advertenties verwijderen en ouderlijk toezicht instellen? Probeer eerst de gratis versie of proefperiode. Controleer daarbij of juist de functies die je nodig hebt ook op jouw apparaat werken.</p>
<h2 id="inloggen">Welke IPTV-app ondersteunt M3U en Xtream Codes?</h2>
<p>SmartOne IPTV is een voorbeeld van een speler die beide methoden ondersteunt. Kijk eerst welke gegevens je van je televisiedienst hebt ontvangen.</p>
<h3>IPTV instellen met een M3U-link</h3>
<p>Een M3U-afspeellijst bevat verwijzingen naar beschikbare mediastreams. Je ontvangt bijvoorbeeld één internetadres dat je kunt toevoegen aan een geschikte mediaspeler.</p>
<ol><li>Open de IPTV-speler.</li><li>Kies de optie om een afspeellijst toe te voegen.</li><li>Selecteer M3U of Playlist URL.</li><li>Geef de afspeellijst een herkenbare naam.</li><li>Vul de volledige link in.</li><li>Sla de instellingen op en wacht totdat de afspeellijst is geladen.</li></ol>
<h3>IPTV instellen met Xtream Codes</h3>
<p>Bij Xtream Codes maak je doorgaans gebruik van drie afzonderlijke gegevens.</p>
<div class="scrollbox" tabindex="0" role="region" aria-label="IPTV instellen met Xtream Codes"><table><tr><th scope="col">Gegeven</th><th scope="col">Fictief voorbeeld</th></tr><tr><td>Server URL</td><td>https://example.com:443</td></tr><tr><td>Gebruikersnaam</td><td>voorbeeldgebruiker</td></tr><tr><td>Wachtwoord</td><td>voorbeeldwachtwoord</td></tr></table></div>
<p>Selecteer binnen een compatibele applicatie de optie voor Xtream Codes en voer de gegevens in zoals je deze van je aanbieder hebt ontvangen.</p>
<h3>M3U of Xtream Codes – Wat is beter?</h3>
<div class="scrollbox" tabindex="0" role="region" aria-label="M3U of Xtream Codes – Wat is beter?"><table><tr><th scope="col">Eigenschap</th><th scope="col">M3U</th><th scope="col">Xtream Codes</th></tr><tr><td>Configuratie</td><td>Eén afspeellijstlink</td><td>Afzonderlijke inloggegevens</td></tr><tr><td>Invoeren met afstandsbediening</td><td>Soms omslachtig</td><td>Vaak eenvoudiger</td></tr><tr><td>Compatibiliteit</td><td>Veel mediaspelers</td><td>Specifieke ondersteuning nodig</td></tr><tr><td>Programmagids</td><td>Soms aparte EPG-link</td><td>Vaak geïntegreerd</td></tr><tr><td>Indeling van media</td><td>Afhankelijk van lijst</td><td>Afhankelijk van dienst en app</td></tr></table></div>
<p>Beide methoden kunnen geschikt zijn voor dagelijks televisiegebruik. De gekozen methode bepaalt op zichzelf niet de beeldkwaliteit.</p>
<p><strong>Let op.</strong> Een afspeellijstlink kan je gebruikersnaam en wachtwoord bevatten. Publiceer deze gegevens nooit op sociale media of openbare forums.</p>
<h2 id="functies">Welke functies moet een goede IPTV-app hebben?</h2>
<h3>1. Elektronische programmagids (EPG)</h3>
<p>Een EPG laat zien welke programma’s nu worden uitgezonden en wat er later op de dag te zien is. Controleer de Nederlandse tijdzone, automatische updates en ondersteuning voor een externe gids als je die nodig hebt.</p>
<h3>2. Favorieten en zendergroepen</h3>
<p>Met favorieten kun je een persoonlijke indeling maken voor nieuws, sport, entertainment en kinderprogramma’s. Probeer met de afstandsbediening hoe snel je vanuit een uitzending naar je favorieten komt.</p>
<h3>3. Terugkijken en pauzeren</h3>
<p>Terugkijken wordt ook wel Catch-up TV genoemd. Zowel de applicatie als de televisieaanbieder moeten deze mogelijkheid ondersteunen.</p>
<h3>4. Beeldkwaliteit en videoformaten</h3>
<p>Controleer ondersteuning voor H.264, H.265 (HEVC), Full HD, 4K, HDR en de benodigde audioformaten. Een nieuwe speler kan technische afspeelproblemen oplossen, maar kan een uitzending met een lage resolutie niet veranderen in echte 4K-content.</p>
<h3>5. Ouderlijk toezicht</h3>
<p>Gebruik je dezelfde televisie met het hele gezin? Beveilig bepaalde categorieën met een pincode. Controleer of de beveiliging na het opnieuw opstarten actief blijft.</p>
<h3>6. Ondersteuning voor meerdere apparaten</h3>
<p>Een applicatielicentie voor vijf apparaten betekent niet automatisch dat je vijf uitzendingen tegelijk kunt bekijken. Bij Nederland IPTV One kijk je per abonnement op één scherm tegelijk.</p>
<h3>7. Regelmatige software-updates</h3>
<p>Controleer vóór de installatie de ontwikkelaar, recente updates en de ondersteuning van je besturingssysteem.</p>
<h2 id="kastje">Heb je een IPTV-app of een IPTV-kastje nodig?</h2>
<p>Een IPTV-app is de software waarmee je uitzendingen afspeelt. Een IPTV-kastje is het apparaat waarop je dergelijke software kunt installeren. In veel gevallen kun je kiezen tussen rechtstreeks kijken op je Smart TV en het gebruik van een externe mediaspeler.</p>
<img src="/assets/iptv-app-of-kastje.webp" alt="Een IPTV-kastje en afstandsbediening naast een tablet" width="1200" height="675" loading="lazy" decoding="async" style="display:block;width:100%;height:auto;border-radius:var(--r);margin:24px 0">
<div class="scrollbox" tabindex="0" role="region" aria-label="Heb je een IPTV-app of een IPTV-kastje nodig?"><table><tr><th scope="col">Situatie</th><th scope="col">Praktische oplossing</th></tr><tr><td>Moderne Smart TV met geschikte speler</td><td>Rechtstreeks een app installeren</td></tr><tr><td>Oudere televisie met HDMI</td><td>Externe IPTV-box</td></tr><tr><td>Gewenste app ontbreekt op Samsung</td><td>Compatibele externe mediaspeler</td></tr><tr><td>Je wilt TiviMate gebruiken op LG</td><td>Android TV- of Google TV-apparaat</td></tr><tr><td>Je kijkt uitsluitend via je telefoon</td><td>Mobiele IPTV-app</td></tr><tr><td>Je televisie reageert traag</td><td>Externe mediaspeler overwegen</td></tr></table></div>
<p>Bekijk ook ons overzicht van <a href="/apparaten/">ondersteunde IPTV-apparaten</a> voordat je nieuwe hardware aanschaft.</p>
<h2 id="problemen">IPTV-app werkt niet? Zo los je veelvoorkomende problemen op</h2>
<p>Een applicatie die gisteren nog goed werkte, kan vandaag plotseling een foutmelding geven. De oorzaak kan bij de internetverbinding, de software, je toegangsgegevens of de televisiedienst liggen.</p>
<div class="scrollbox" tabindex="0" role="region" aria-label="IPTV-app werkt niet? Zo los je veelvoorkomende problemen op"><table><tr><th scope="col">Probleem</th><th scope="col">Mogelijke oorzaak</th><th scope="col">Oplossing</th></tr><tr><td>Invalid login</td><td>Verkeerde inloggegevens</td><td>Controleer gebruikersnaam en wachtwoord</td></tr><tr><td>Playlist failed</td><td>Onjuiste afspeellijst</td><td>Controleer de volledige URL</td></tr><tr><td>Geen zenders</td><td>Configuratieprobleem</td><td>Vernieuw de afspeellijst</td></tr><tr><td>Beeld blijft hangen</td><td>Netwerk- of bronprobleem</td><td>Test meerdere zenders en een andere verbinding</td></tr><tr><td>Zwart scherm</td><td>Videoformaat of speler</td><td>Controleer de decoderinstellingen</td></tr><tr><td>Geen geluid</td><td>Audioformaat</td><td>Probeer een andere audiotrack</td></tr><tr><td>Geen EPG</td><td>Ontbrekende gidsgegevens</td><td>Controleer de EPG-instellingen</td></tr><tr><td>App sluit vanzelf</td><td>Softwareprobleem</td><td>Update de applicatie</td></tr><tr><td>Activation expired</td><td>Verlopen applicatielicentie</td><td>Controleer de licentiestatus</td></tr></table></div>
<h3>Hoe controleer je waar het probleem zit?</h3>
<ol><li><strong>Open een andere streamingapp.</strong> Controleer of je televisie nog verbinding heeft met internet.</li><li><strong>Test meerdere televisiezenders.</strong> Werkt slechts één uitzending niet? Dan kan de oorzaak bij die specifieke stream liggen.</li><li><strong>Controleer je abonnement.</strong> Kijk of je televisiedienst en eventuele applicatielicentie nog geldig zijn.</li><li><strong>Herstart je apparaat.</strong> Sluit de applicatie volledig af en start je televisie of mediaspeler opnieuw op.</li><li><strong>Controleer beschikbare updates.</strong> Installeer de updates voor zowel je apparaat als de mediaspeler.</li><li><strong>Test een andere compatibele speler.</strong> Sluit eerst de oorspronkelijke stream. Wanneer je abonnement dit toestaat, kun je dezelfde afspeellijst in een andere speler controleren.</li></ol>
<p>Voor aanvullende uitleg kun je onze <a href="/installatie/">IPTV-installatiehandleiding</a> raadplegen.</p>
<h2 id="fouten">Vijf veelgemaakte fouten bij het kiezen van een IPTV-app</h2>
<h3>1. Een applicatie betalen voordat je deze hebt getest</h3>
<p>Gebruik eerst de beschikbare proefperiode en controleer of je zenders, programmagids en afstandsbediening goed functioneren.</p>
<h3>2. De verkeerde versie installeren</h3>
<p>Een applicatie voor Android-smartphones is niet automatisch geschikt voor Android TV. Controleer voor welk platform de speler is ontwikkeld.</p>
<h3>3. Verwachten dat een app automatisch zenders bevat</h3>
<p>Veel IPTV-spelers vereisen een eigen afspeellijst of afzonderlijke televisiedienst.</p>
<h3>4. Alleen naar de prijs kijken</h3>
<p>Een gratis applicatie kan voldoende zijn voor incidenteel gebruik. Voor dagelijks televisiegebruik kunnen favorietenbeheer en een uitgebreide EPG belangrijker zijn.</p>
<h3>5. Een onbekende kopie downloaden</h3>
<p>Verschillende mediaspelers kunnen vergelijkbare namen en pictogrammen hebben. Controleer de officiële ontwikkelaar voordat je persoonlijke inloggegevens invoert en gebruik de officiële appwinkel of website.</p>
<h2 id="vragen">Veelgestelde vragen over IPTV-apps</h2>
<details><summary>Wat is de beste IPTV-app voor Nederland?</summary><p>Voor Android TV kun je TiviMate overwegen. Voor geschikte Samsung- en LG-televisies is SmartOne IPTV een mogelijke keuze. IPTVX is interessant voor Apple-gebruikers en Televizo voor Android-smartphones.</p></details>
<details><summary>Welke IPTV-app is helemaal gratis?</summary><p>VLC Media Player is gratis en opensourcesoftware. Televizo biedt eveneens een gratis versie met aanvullende functies in de betaalde uitvoering.</p></details>
<details><summary>Wat is de beste gratis IPTV-app voor Android?</summary><p>Televizo is een praktische optie om gratis te beginnen op Android. Controleer of de functies van de basisversie voldoende zijn voor jouw gebruik.</p></details>
<details><summary>Kan ik IPTV kijken op mijn Samsung Smart TV?</summary><p>Ja, wanneer jouw televisiemodel een geschikte IPTV-app ondersteunt. Zoek in de Samsung-appwinkel naar een compatibele mediaspeler.</p></details>
<details><summary>Kan ik IPTV installeren op een LG Smart TV?</summary><p>Ja, via Apps of de LG Content Store kun je controleren welke IPTV-spelers beschikbaar zijn voor jouw webOS-versie.</p></details>
<details><summary>Welke IPTV-app werkt op een iPhone?</summary><p>IPTVX is een beschikbare optie voor iPhone-gebruikers. De applicatie ondersteunt ook andere Apple-apparaten.</p></details>
<details><summary>Wat is beter, TiviMate of Televizo?</summary><p>TiviMate is voornamelijk ontworpen voor Android TV en bediening met een afstandsbediening. Televizo ondersteunt ook smartphones en tablets, waardoor het interessant is voor mobiel gebruik.</p></details>
<details><summary>Kan ik IPTV kijken zonder een kastje?</summary><p>Ja. Met een compatibele Smart TV, smartphone, tablet of computer kun je een geschikte applicatie rechtstreeks installeren.</p></details>
<details><summary>Heb ik voor iedere televisie een aparte IPTV-app nodig?</summary><p>Je moet de speler op ieder afzonderlijk apparaat installeren. Of je hiervoor meerdere licenties nodig hebt, hangt af van de voorwaarden van de ontwikkelaar.</p></details>
<details><summary>Kan ik dezelfde IPTV-app op meerdere apparaten gebruiken?</summary><p>Dat is bij sommige applicaties mogelijk. Controleer zowel de applicatielicentie als het aantal gelijktijdige verbindingen van je televisiedienst.</p></details>
<details><summary>Waarom vraagt mijn IPTV-app om betaling?</summary><p>Sommige ontwikkelaars rekenen kosten voor de software of aanvullende functies. Deze kosten kunnen losstaan van je televisieabonnement.</p></details>
<details><summary>Welke IPTV-app ondersteunt 4K?</summary><p>Verschillende mediaspelers ondersteunen 4K-weergave op geschikte apparatuur. Je televisie, apparaat, internetverbinding en de oorspronkelijke videostream moeten hiervoor eveneens geschikt zijn.</p></details>
<details><summary>Kan ik IPTV Smarters Pro gebruiken?</summary><p>Dat hangt af van je apparaat en de beschikbaarheid van een ondersteunde versie. Raadpleeg onze <a href="/installatie/">handleiding voor IPTV Smarters Pro</a> voor de configuratiemogelijkheden.</p></details>
<details><summary>Wat moet ik doen wanneer mijn IPTV-app steeds vastloopt?</summary><p>Controleer beschikbare updates, herstart het apparaat en test meerdere zenders. Controleer vervolgens of je voldoende opslagruimte en een stabiele internetverbinding hebt.</p></details>
<h2 id="conclusie">Conclusie – Welke IPTV-app moet je kiezen?</h2>
<p>De beste IPTV-app is afhankelijk van het apparaat waarop je kijkt en de functies die je belangrijk vindt.</p>
<div class="scrollbox" tabindex="0" role="region" aria-label="Conclusie – Welke IPTV-app moet je kiezen?"><table><tr><th scope="col">Ik wil graag…</th><th scope="col">Mijn keuze</th></tr><tr><td>Live televisie kijken op Android TV</td><td>TiviMate</td></tr><tr><td>IPTV installeren op Samsung of LG</td><td>SmartOne IPTV</td></tr><tr><td>Televisie kijken op een Android-telefoon</td><td>Televizo</td></tr><tr><td>Mijn Apple-apparaten synchroniseren</td><td>IPTVX</td></tr><tr><td>Gratis een M3U-afspeellijst openen op Windows</td><td>VLC Media Player</td></tr></table></div>
<p>Start waar mogelijk met een gratis versie of proefperiode. Controleer vervolgens of de bediening, beeldkwaliteit en beschikbare functies aan je verwachtingen voldoen.</p>
<h2 id="advies">IPTV kijken met Nederland IPTV One</h2>
<p>Heb je een geschikte IPTV-app gevonden en wil je weten hoe je deze configureert? Bij Nederland IPTV One kun je informatie vinden over ondersteunde apparaten, installatiemethoden en beschikbare abonnementen. Bekijk onze mogelijkheden of vraag een proefabonnement aan om de compatibiliteit met jouw apparaat te beoordelen.</p>
<div class="btns"><a class="btn btn-p" href="/tarieven/">Bekijk IPTV-abonnementen</a><a class="btn" href="/proefabonnement/">Vraag een gratis proefabonnement aan</a></div>
</article></section>'''.replace("Nederland IPTV One", esc(B)).replace("{{headline}}", esc(app_headline))
app_crumbs = crumbs_ld("/blog/", "Blog")
app_crumbs["itemListElement"].append({"@type":"ListItem", "position":3, "name":"Beste IPTV-app", "item":BASE+app_path})
app_ld = [{"@context":"https://schema.org", "@type":"Article", "headline":app_headline, "description":app_desc, "datePublished":"2026-12-24", "author":{"@type":"Organization", "name":B, "url":BASE+"/"}, "mainEntityOfPage":BASE+app_path, "image":BASE+app_image}, app_crumbs,
          faq_ld(re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>', app_body))]
app_html = page(app_path, app_title, app_desc, app_body, ld=app_ld, og_img=app_image)
write(app_path, app_html.replace('property="og:type" content="website"', 'property="og:type" content="article"').replace("</head>", guide_css + "</head>"))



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
PAY_BADGES = PAY_LIST  # plain text badges, no logos (from payment_methods in site-config.json)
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
<h2>Cookies en externe diensten</h2><p>De site laat lettertypen laden via Google Fonts en foto's via Unsplash; die diensten ontvangen daarbij technische gegevens zoals je IP-adres. De site plaatst zelf geen trackingcookies.</p>'''),
    "/restitutiebeleid/": ("Restitutiebeleid", f'''<h2>Eerst testen</h2><p>Vóór elke aankoop kun je een gratis proef van 24&nbsp;uur aanvragen, zonder creditcard.</p>
<h2>Voorwaarden voor terugbetaling</h2><p>Binnen 1 maand na aankoop kun je je abonnement volledig terugbetaald krijgen. Tussen 1 en 2 maanden na aankoop krijg je 50% van het betaalde bedrag terug. Na 2 maanden is terugbetaling niet meer mogelijk.</p>
<p>Wordt een abonnement opgeschort omdat de toegang is gedeeld of doorverkocht, dan is terugbetaling niet mogelijk. Deze regel gaat voor op de terugbetalingsregeling hierboven.</p>
<h2>Terugbetaling aanvragen</h2><p>Stuur je verzoek via {WA_LINK}.</p>'''),
}
# Meta / og descriptions for the legal pages (owner's exact text, 2026-12-12). The payment list comes from payment_methods.
LEGAL_DESC = {
    "/colofon/": f"Colofon van {B}: wie wij zijn, ons adres, hosting en contact via WhatsApp. Alle bedrijfsgegevens van onze IPTV-dienst in Nederland.",
    "/algemene-voorwaarden/": f"Algemene voorwaarden van {B}: bestellen, betalen met {PAY_OR}, looptijd en gebruik.",
    "/privacybeleid/": f"Privacybeleid van {B}: welke gegevens wij bewaren, waarom, en hoe je contact met ons opneemt via WhatsApp over je privacy.",
    "/restitutiebeleid/": f"Restitutiebeleid van {B}: binnen 1 maand volledige terugbetaling, tussen 1 en 2 maanden 50%. Zo vraag je restitutie aan via WhatsApp.",
}
for path, (name, content) in legal.items():
    body = f'''<section class="legal"><div class="wrap"><nav class="crumb" aria-label="Kruimelpad"><a href="/">Home</a> › {name}</nav><h1 style="font-size:clamp(2.2rem,5vw,3.4rem);margin-bottom:28px;text-transform:uppercase">{name}</h1><div class="prose">{content}</div></div></section>'''
    write(path, page(path, f"{name} | {B}", LEGAL_DESC.get(path, f"{name} van {B}."), body, ld=[crumbs_ld(path, name)]))

# ================================================================ 404, sitemap, robots
nf = page("/404", f"Pagina niet gevonden | {B}", "Pagina niet gevonden.",
          '<section class="sec" style="padding-top:140px"><div class="wrap"><h1>Pagina niet gevonden</h1><h2 style="font-size:1.1rem;font-weight:600;color:var(--mut);margin-top:14px;font-family:Inter,sans-serif;letter-spacing:0">Deze pagina bestaat niet.</h2><div class="btns"><a class="btn btn-p" href="/">Terug naar home</a></div></div></section>')
nf = nf.replace('<meta name="robots" content="index,follow">', '<meta name="robots" content="noindex">')
open(os.path.join(ROOT, "404.html"), "w", encoding="utf-8").write(nf)

prio = {app_path: "0.7", "/blog/": "0.7", post_path: "0.7", "/": "1.0", "/tarieven/": "0.9", "/beste-iptv-nederland/": "0.9", "/installatie/": "0.8", "/zenders/": "0.8",
        "/proefabonnement/": "0.8", "/iptv-totaal/": "0.8", "/apparaten/": "0.7", "/faq/": "0.7"}
# Per-page lastmod (owner, 2026-12-21): a page's date only changes when ITS OWN content changes
# (title + meta description + <main>, whitespace-normalised). Shared CSS/JS/header/footer/popup changes do not touch it.
# State lives in tools/lastmod.json (committed, not published: tools/ is in .vercelignore).
LASTMOD_FILE = os.path.join(ROOT, "tools", "lastmod.json")


def content_fp(t):
    ti = re.search(r"<title>(.*?)</title>", t, re.S)
    de = re.search(r'<meta name="description" content="(.*?)"', t, re.S)
    mn = re.search(r"<main[^>]*>(.*)</main>", t, re.S)
    raw = " ".join([ti.group(1) if ti else "", de.group(1) if de else "", mn.group(1) if mn else t])
    return hashlib.sha256(re.sub(r"\s+", " ", raw).strip().encode()).hexdigest()[:16]


try:
    LASTMOD = json.load(open(LASTMOD_FILE, encoding="utf-8"))
except (OSError, ValueError):
    LASTMOD = {}
lm_changed = False
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for pth in PAGES:
    if pth in NOINDEX:
        continue
    fpath = os.path.join(ROOT, pth.strip("/"), "index.html") if pth != "/" else os.path.join(ROOT, "index.html")
    fp = content_fp(open(fpath, encoding="utf-8").read())
    rec = LASTMOD.get(pth)
    if not rec or rec.get("hash") != fp:
        LASTMOD[pth] = rec = {"hash": fp, "date": TODAY}
        lm_changed = True
    sm.append(f"<url><loc>{BASE}{pth}</loc><lastmod>{rec['date']}</lastmod><priority>{prio.get(pth, '0.3')}</priority></url>")
if lm_changed:
    json.dump(LASTMOD, open(LASTMOD_FILE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    open(LASTMOD_FILE, "a", encoding="utf-8").write("\n")
sm.append("</urlset>")
open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm) + "\n")
open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
print("Built %d pages:" % len(PAGES), *PAGES, sep="\n  ")
