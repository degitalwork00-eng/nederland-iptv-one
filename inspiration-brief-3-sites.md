# Inspiration Brief — 3 IPTV Sites (for Claude Code)

**Prepared:** 2026-11-30, from live fetches of the three homepages + subpages.
**Purpose:** inspiration for the France IPTV site (static site, GitHub + Vercel, built by Claude Code).
**Hard rules:**
- Inspiration ONLY. Never copy a competitor's brand name, prices, channel/VOD counts, or text.
- All figures below are the competitors' own claims — unverified. Do not present them as facts about our service.
- The France site is in **French**, prices in **EUR**, ordering via **WhatsApp** (WhatsApp-first, unlike two of these sites).
- Placeholders (brand, WhatsApp number, real prices, real counts) live in `site-config.json` — one place only. Do not hard-code them across pages.

## Cross-site patterns (all 3 do this)

1. One very long homepage that does everything: hero → stats/VOD → trust blocks → pricing → comparison → devices → 3 order steps → trial → reviews → guides hub → long FAQ.
2. Two-tier pricing (standard + 4K premium) × 3 durations, with the per-month price shown under every plan.
3. Free trial of 24h (Omni, North) or trial implied through reviews (IBO).
4. "No contract / no auto-renewal / one-time payment" used as an explicit trust argument.
5. Devices + players covered on the homepage (Samsung, LG, Fire Stick, Android, Apple TV, MAG, TiviMate, Smarters, IBO Player…).
6. Long FAQ written as search queries — doubles as SEO and objection handling.
7. Guides cluster (per device / per player / per problem) as the SEO engine + legal pages + JSON-LD Product schema.
8. Reviews/testimonials + a physical address as trust signals.

---

## 1. Omni IPTV — omniptv.com (Netherlands, Dutch, WordPress)

**Homepage sections (in order):** hero ("IPTV Kopen: Beste IPTV Aanbieders Nederland (2026)") + Google Reviews badge → new films/series poster gallery (VOD) → speed/servers → live support → offer recap (17,000+ channels, 50,000+ VOD, EPG, all devices) → 3 trust blocks (no contract citing EU Directive 2011/83, no hidden costs, no auto-renewal) → "Choose a provider that stays" (real AAPA Oct 2026 piracy data + BREIN took 200+ illegal sales sites offline in 2026) → pricing cards → Premium vs Diamond 4K chooser → competitor comparison table (Omni vs Pandora IPTV vs IPTV Dark) → "how to choose" + Trustpilot badge → devices → 3-step ordering (credentials by email in 15–30 min) → guides hub (~80 guide cards, each with a custom hero illustration) → SEO explainer blocks (what is IPTV, best player, VLC, IPTV box…) → long FAQ (~20 questions phrased as search queries).

**Pricing (EUR, 1 screen):**
- Premium (HD/FHD): €25 / 3 mo, €35 / 6 mo, €50 / 12 mo — 15,000+ channels, 50,000+ VOD.
- Diamond 4K (UHD/4K/8K): €45 / 6 mo, €75 / 12 mo, €120 / 24 mo — 17,000+ channels, 100,000+ VOD, priority servers + priority support.
- Multi-screen (1 year): 2 screens Premium €75 / Diamond €120; 3 screens €120 / €155; 4 screens €155 / €180; savings table up to 40% + per-month equivalents.
- Free trial: 24h, full access, no payment details, requested via WhatsApp (name + device).
- Payments: iDEAL, Bancontact, GiroPay, Visa, Mastercard, PayPal (via WhatsApp). One-off payment, no contract, no auto-renewal.

**Numbers (their claims):** 17,000+ channels / 50,000+ VOD in hero (Premium cards say 15,000+ — inconsistent); 99% uptime; 4.8/5, 1,843+ customers (own claim); founded 2023, Amsterdam (Stadhouderskade 125).

**Contact:** WhatsApp 24/7 (~5 min response, number masked in fetch) + email same-day + contact form forwarding to WhatsApp.

**SEO:** one long homepage for the main commercial query; ~80 guides (per device, per player, per problem); dedicated pages for trial and multi-screen (each also a guide + comparison); city pages (Amsterdam / Rotterdam / Den Haag); Product JSON-LD (€25–€180).

**Best ideas to copy:** competitor comparison table naming rivals; "provider that stays" trust section with real sourced enforcement data; multi-screen and trial as standalone landing pages; transparency (named author Martijn Verhoeven, 40+ articles; "how we test" methodology page; physical address; KvK-check advice; copycat-domain warning); per-device/per-player guide cluster.

**Do NOT copy:** its numbers (internally inconsistent), Dutch text, iDEAL/Bancontact-only payment habits.

---

## 2. IPTV North — iptvnorth.ca (Canada, English, WordPress)

**Homepage sections (in order):** hero ("Best IPTV Canada Service in 2026") + short cartoon video → stats counters (25,000 FHD channels · 3,000 active users · 120,000 movies/series · 500 reviews) → 24h trial 4-card section → interactive pricing widget → Play & Win promo (Christmas game, win a 10% coupon by email) → device-brand logos → "Get Started" pitch (streaming in 60 seconds) → server locations (10 Canadian cities) → 3 testimonials → kids/family section → 3-step setup → blog teasers → FAQ (duplicated twice on the same page — do NOT copy this duplication).

**Pricing (CAD — Canada only, do NOT reuse):** device-count selector (1–5 devices) × duration (1/3/6/12 mo). 1 device: $19 / $29 / $49 / $79. 5 devices: up to $249. Same features on all plans (4K, EPG, catch-up 7 days, 24/7 support). No contracts, no auto-renewal (service stops unless manually renewed); 48h satisfaction window; Interac e-Transfer only.

**Free trial:** 24h, $0.00, no card; form (name/email/phone/device/channels); one per customer; trial page has a "what to test" checklist (peak hours, live sports, support).

**Numbers (their claims):** 25,000 FHD channels, 120,000 movies/series, 3,000 active users; reviews page says 4.6/5 from 94 reviews while the homepage counter says 500 — inconsistent, avoid this.

**Setup:** own player app V12Mate (Downloader code 2494311, username/password only, no server URL to type); also TiviMate, OTT Navigator, Smarters Pro, GSE, Perfect Player; MAG boxes dropped. Interactive install guide with a screenshot per step + videos. Speeds quoted: SD 5 Mbps, HD 10–15, 4K 25–35 Mbps per stream.

**Reviews:** on-site moderated system (4.6/5, 94 reviews, "Verified customer" badges, negative reviews published); team replies to every review and each reply funnels the reviewer to Google with a direct review link.

**Contact:** email only (service@iptvnorth.ca) — no WhatsApp/Telegram. Support EN + FR, ~30 min replies (claimed).

**Pages:** 35 pages (pricing, trial, contact, about, reviews, install guide, reseller, Play & Win, blog) + 33 blog posts + 10 city landing pages + one full French page (Québec). Reseller program: credit packs (3 credits = 1 month; Starter 120 credits $350 CAD).

**Best ideas to copy:** pricing as a device-count selector × duration (one widget, not 20 cards); "no auto-renewal" trust pitch; Play & Win gamified coupon (email capture); on-site reviews with moderation + verified badges + published negatives + replies funneling to Google; interactive install guide (screenshot per step); city landing pages; trial "what to test" checklist; About "at a glance" facts table; kids/family section; server-locations section.

**Do NOT copy:** CAD prices, Interac-only payment, email-only contact (France site is WhatsApp-first), review-count inconsistency, "John Doe" placeholder testimonial, duplicated FAQ.

---

## 3. IBO Player Profficieel — iboplayerprofficieel.com (Netherlands, Dutch, WordPress + WooCommerce)

**Homepage sections (in order):** hero (10,000+ channels, HD/4K, one-time payment, 99% uptime, 24/7 support) → why switch from cable → channels → devices (min 6 Mbit/s) → save up to 80% vs cable (€40–70/mo quoted) → films/series (weekly updates) → pricing → EPG/catch-up/favourites → live sport (Eredivisie, Champions League, F1, NBA…; Ziggo Sport, ESPN, beIN, Eurosport, Sky, DAZN) → IBO Player app per-device install notes → guides → reviews → FAQ (16 questions) → footer trust bar.

**Pricing (EUR, 1 screen):**
- Premium: €25 / 3 mo, €35 / 6 mo, €50 / 12 mo — 10,000+ channels, 50,000+ VOD.
- Diamond 4K: €45 / 6 mo, €75 / 12 mo, €120 / 24 mo — 20,000+ channels, 80,000+ VOD.
- Per-month price shown under each plan; value labels ("Meest gekozen", "Beste prijs per maand"); Premium-vs-Diamond comparison table on the pricing page.
- **Second product — IBO Player app activation (licence only, the app is an empty player):** €7.99 / year or €14.99 lifetime, per device (tied to TV MAC address). The site stresses the player-vs-content split everywhere — it is also its legal shield.
- Free trial: no explicit subscription trial (the app itself has a ~7-day trial; reviews mention a "gratis test"). Refund: 24h. Payments: iDEAL, Bancontact, PayPal.

**Numbers (their claims):** 10,000+ / 20,000+ channels, 50,000+ / 80,000+ VOD, 99% uptime, "save up to 80% vs cable"; activation page claims 15,000+ channels (conflicts — sloppy, do NOT copy).

**Reviews:** 4.8/5, "2,400+ reviews" in the section, but site-wide schema says 4.9/5 (99 reviews) — mismatch, avoid. 9 named dated reviews incl. one mild negative (channel drops fixed within an hour).

**Setup:** pay → M3U or Xtream Codes by email → enter in app → watch in minutes. App activation in 5 steps (find MAC + Device Key, pay, restart app). Per-device notes: Samsung Tizen, LG webOS, Android TV, Fire Stick sideload, iOS/Android, PC via Bluestacks, Chromecast.

**Contact:** email only (address masked in fetch), Rotterdam address, 24/7 claimed — no WhatsApp/Telegram visible. Payments iDEAL, Bancontact, PayPal.

**SEO:** title "IPTV Kopen bij Ibo player Nederland - Beste IPTV Aanbieder 2026"; heavy "IPTV kopen / IPTV Nederland" repetition; country clone page for Belgium (local ISPs Proximus/Telenet, Belgian channels VRT/VTM, Bancontact first); guide articles (e.g. best Android IPTV app, first-person tone); JSON-LD Product + rating on every page.

**Best ideas to copy:** cheap app-licence entry product next to the subscription (captures "activation" searches); two-tier comparison table + per-month price + value labels; country clone pages — directly applicable to France (French ISPs, French channels, French payment habits); "player vs content" explainer as trust/legal device; savings math with a concrete cable price (not a vague %); long objection-handling FAQ (legality, VPN, Chromecast, APK sideload, "best provider" checklist); reviews with names + dates + one mild negative; "all systems operational" status line + 24h refund in the footer trust bar; per-device install instructions on the homepage.

**Do NOT copy:** its numbers (contradictions), Dutch text, email-only contact, iDEAL/Bancontact-only payments, the 3-month product page wrongly promising "a year".

---

## Proposed structure for the France site (adapted from the 3)

**Sitemap (French):** `/` (long homepage) · `/tarifs/` (pricing + multi-screen) · `/chaines/` · `/installation/` (per-device guides) · `/essai-gratuit/` (24h trial via WhatsApp) · `/meilleur-iptv-france/` (comparison guide — keyword cluster: meilleur/meilleures/meilleurs iptv france) · `/faq/` · `/contact/` · `/blog/` (guides: installer TiviMate, Smarters, activer IBO Player, etc.) · legal pages (mentions légales, CGV, politique de confidentialité, remboursement).

**Homepage sections (in this order):** hero + stats → VOD poster gallery → 3 trust blocks (no contract, no hidden fees, no auto-renewal) → pricing cards → Premium vs 4K chooser → comparison table → devices → 3 order steps (WhatsApp → credentials → watch) → free-trial section → reviews → guides hub → FAQ as search queries.

**Pricing model:** 2 tiers (standard + 4K) × 3 durations, 1 screen base; multi-screen 2/3/4 as upsell (own page + savings table); per-month price under every plan; WhatsApp ordering; one-time payment, no auto-renewal. Real prices/counts to be confirmed by the owner — placeholders only for now.

**Trust (France-adapted):** real reviews only when they exist (never invent scores); FAQ answering real buyer questions; per-device/per-player guide cluster as the SEO engine; "provider that stays" section only with verified French sources (verify before publishing — do not invent enforcement figures).

## Design note

Colours/fonts could NOT be verified from text fetches for these three sites (Omni: dark theme with red/black illustrations per image descriptions). Do a visual check if the look — not just the structure — is to be copied. Do not invent a palette.

## Sources

- https://omniptv.com/ (+ /iptv-proefabonnement/, /iptv-meerdere-schermen/, /contact/, /over-ons/, /hoe-wij-testen/)
- https://iptvnorth.ca/ (+ /pricing-iptv/, /iptv-free-trial/, /installation-guide/, /customer-reviews/, /contact/, /about-us/, /play-and-win/, /iptv-quebec-francais/, /iptv-reseller/)
- https://iboplayerprofficieel.com/ (+ /iptv-abonnement/, /iptv-belgie/, /ibo-player-activation/, /beste-iptv-app-android/, /iptv-nieuws/)
- Full per-site notes: `hidden_files/research/omniptv.md`, `iptvnorth.md`, `iboplayerprofficieel.md` (same folder as this brief's goal workspace).
