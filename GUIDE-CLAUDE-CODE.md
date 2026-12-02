# IPTV SITE FACTORY — Fichier complet pour Claude Code

Sift had l-fichier l Claude Code (f PC dyalek) — fih kolchi: l-khatwa b khatwa, l-prompt dyal l-bina, l-config, l-prompt dyal deploy, w l-prompt dyal skill. Ma khassk t-sift lih 7ta fichier akhor ghir hadchi + `keywords.csv` dyal dawla.

## 0. Chno khassk 9bel (marra wa7da)

1. **Claude Code installé f PC:** fte7 terminal, kteb `claude --version`.
   Ila 3tak version (b7al 1.0.x) → installé, safi.
   Ila la → installih: `npm install -g @anthropic-ai/claude-code` (khass Node.js) wlla mn site claude.com.
2. **Compte GitHub** (gratuit) + **compte Vercel** (gratuit, kay-t-connecta m3a GitHub).
3. **`keywords.csv` dyal dawla** — mn Excel dyalek: File → Save As → CSV.
   Columns: page, seed keyword, related keywords, volume, KD, intent, related questions.

## 1. Dossier l kol dawla

Dossier jdid f PC (b7al `iptv-france/`, mn b3d `iptv-espana/`...). 7ot fih:

- Had l-fichier (`GUIDE-CLAUDE-CODE.md`)
- `keywords.csv` dyal dawla
- `site-config.json` — 3emro mn l-template lta7t (section 3)
- `vercel.json` — kteb fih: `{"cleanUrls": true}`

## 2. MASTER PROMPT — paste l Claude Code bach y-bni site

Fte7 terminal f dak l-dossier, kteb `claude`, w paste had l-prompt kamel (3emmer [BRACKETS] dyal dawla l-owl):

```
Build a complete static IPTV subscription website for [COUNTRY] in [LANGUAGE].

## 1. Inputs (files in this folder — read them all first)

- `site-config.json` — brand, WhatsApp number, prices, counts, trial, currency. Use these values everywhere; never invent others. Brand and domain come from this file ONLY — they are not hard-coded anywhere else, so the user can change the brand or domain at any time by editing this file and you update every occurrence on the site.
- `keywords.csv` — the keyword mapping. Columns: page, seed keyword, related keywords, volume, KD, intent, related questions.
- `inspiration-brief-3-sites.md` — structure and ideas from 3 competitor sites. Inspiration ONLY — never copy their brand, prices, counts or text.

## 2. Site structure — one page per seed keyword

- Build one HTML page per seed keyword in the mapping. The page slug, H1, title tag and meta description must target that seed keyword.
- Homepage targets the main seed keyword: [MAIN SEED KEYWORD].
- Put each related keyword ONLY on the page of its own seed keyword — never dump all keywords on the homepage.
- Add the related questions of each seed keyword as an FAQ section on that same page, with FAQ JSON-LD.

## 3. Content rules

- Write all visible text in [LANGUAGE]. Prices in [CURRENCY].
- Use the keywords naturally in H1/H2, intro, body, FAQ, image alt texts and meta. No keyword stuffing: every keyword must read naturally in a sentence. If a keyword cannot be placed naturally, leave it out and say so in your report.
- Every page: hero, trust blocks (no contract, no hidden fees, no auto-renewal), pricing (on commercial pages), devices, 3 order steps (WhatsApp → credentials → watch), reviews section (leave empty placeholders for real reviews — NEVER invent reviews, names or scores), FAQ, footer with legal links.
- Order buttons open WhatsApp with a pre-filled message naming the plan (number from `site-config.json` only).
- One consistent design: dark, cinematic, high quality.

## 4. Images

- For every section, choose a real Unsplash photo that matches what the section talks about (sport → football stadium, movies → cinema, series → TV drama, etc.). Direct `images.unsplash.com` links with `?w=1200&q=80`.
- No text, no logos, no watermarks inside any image. One consistent dark cinematic mood across the whole site.
- Every image gets an alt text in [LANGUAGE] describing it (use a related keyword where it fits naturally).

## 5. Technical

- Static site only: plain HTML + CSS + JS in this folder. No WordPress, no database, no build step.
- Mobile-first, fast, no horizontal overflow. Keep the `vercel.json` already in the folder.
- SEO per page: unique title + meta description targeting its seed keyword, one H1 per page, semantic headings, FAQ JSON-LD, `sitemap.xml`, `robots.txt`.

## 6. Deploy

- Commit everything to this repo and push to GitHub (branch `main`). Vercel auto-deploys from this repo — after pushing, verify the live URL returns 200 and report it.
- Do NOT change prices, counts, brand or WhatsApp — they come from `site-config.json` only.

## 7. Report back

When done, report: the list of pages created with the seed keyword each one targets, the live Vercel URL, and anything you could not do (e.g. a keyword you could not place naturally).
```

## 3. SITE-CONFIG.JSON — template (3emro l kol dawla)

```json
{
  "brand": "REPLACE-ME",
  "channels": "REPLACE-ME (e.g. 22000+)",
  "country": "France",
  "currency": "€",
  "language": "fr",
  "plans": [
    {"months": 3, "name": "Premium", "price": 0},
    {"months": 6, "name": "Premium", "price": 0},
    {"months": 12, "name": "Premium", "price": 0},
    {"months": 6, "name": "Diamond 4K", "price": 0},
    {"months": 12, "name": "Diamond 4K", "price": 0}
  ],
  "screens": [1, 2, 3, 4],
  "tagline": "",
  "trial": "24h free, no card, via WhatsApp",
  "uptime": "99%",
  "vod": "REPLACE-ME (e.g. 50000+)",
  "whatsapp": "REPLACE-ME (digits only, e.g. 33612345678)"
}
```

## 4. DEPLOY PROMPT — fach site wajad, paste hadchi l Claude Code

```
Deploy the already-built static site in this folder to GitHub and Vercel. Do NOT rebuild or change any content, prices, brand, images or keywords.

1. This folder is the complete site: index.html at the root, one folder per page, sitemap.xml, robots.txt, vercel.json. The CSS is already inside each page — there is no separate stylesheet file.
2. Create a new GitHub repo named after the brand/country, commit everything and push to branch main. If a repo with that name already exists, use it and push to it.
3. Create a Vercel project from that repo and deploy it. The site must be live on a *.vercel.app URL.
4. Do NOT register, buy or connect any custom domain — the site stays on the Vercel URL for now.
5. Do NOT change the WhatsApp number, the prices or the channel/film counts — they are placeholders waiting for the owner's confirmation.
6. After deploying, check that all pages return 200, the CSS loads, and the sitemap is reachable. Report back the live Vercel URL and any page that failed.
```

## 5. SKILL PROMPT — prompt wa7da kamla (skill + legal + dros dyal l-youm), paste l Claude Code

```
Save this whole workflow as a reusable Claude Code skill called iptv-site-factory, so next time I only give you a country + keyword file and you build the site the same way.

Write SKILL.md in ~/.claude/skills/iptv-site-factory/ with:
- Required inputs: keywords.csv (columns: page, seed keyword, related keywords, volume, KD, intent, related questions), site-config.json (brand, WhatsApp, prices, counts, trial, currency, language, country), vercel.json.
- Rules: one seed keyword per page (each page targets one primary keyword in its title, H1 and meta); related keywords ONLY on their own seed's page, never all on the homepage; no keyword stuffing; no invented reviews, scores or counts; no competitor brand names; real Unsplash photos, one per section, chosen by what the section talks about; prices from the market research in site-config.json; WhatsApp number is a placeholder until the owner confirms it; static HTML + CSS only, no WordPress, no database; one H1 per page; FAQ JSON-LD on the FAQ page; sitemap.xml + robots.txt.
- Legal pages: build 4 legal pages for every country site — Mentions légales (or the local equivalent), CGV (conditions générales de vente), Politique de confidentialité, Politique de remboursement — all linked in the footer. Mentions légales: company name, the REAL publisher address (from site-config.json, never invented — if no real address is given, leave a clear "[À compléter]" and report it), contact as a WhatsApp link only (do not show the phone number as text), hosting provider name + full address. CGV: payment methods exactly as listed in site-config.json (e.g. card via Stripe + Taptap Send), trial terms, and an "Autres conditions" section (personal use only, no sharing/reselling, service quality depends on the customer's connection, support via WhatsApp). Confidentialité: state what data is collected (WhatsApp number + messages only — the site has no forms); the owner decides what goes in the rights section. Remboursement: refund terms exactly as in site-config.json (e.g. within 1 month full refund, 1–2 months 50%, after 2 months none, requests via WhatsApp). Never invent company details, addresses, registration numbers, emails or payment methods. Anything missing stays as a visible "[À compléter]" and is listed in your report.
- Deploy: one GitHub repo + one Vercel project per country; commit and push to main; Vercel auto-deploys; never register or connect a domain unless asked; brand and domain live only in site-config.json and can be changed anytime.
- After every push, check the live Vercel URL yourself (save it in site-config.json as "live_url") and confirm all pages return 200.
- Accessibility: all button text must have at least 4.5:1 contrast with its background; headings must not skip levels.
- Always include favicon.ico + favicon.svg, linked on every page.
- Report back: list of pages with their target seed keyword, the live Vercel URL, and any keyword you could not place naturally.
```

Skill kay-t-7et f: `~/.claude/skills/iptv-site-factory/SKILL.md` (user-level → khdama f ga3 les projets, machi ghir had l-projet).

## 6. Test l-skill (dawla jaya)

Dossier jdid + `keywords.csv` + `site-config.json` dyal dawla akhra, w ghir gol l Claude Code:

```
Use the iptv-site-factory skill to build the site for [country] with this keyword file and site-config.json.
```

W howa ghadi y-dir kolchi bo7do: mapping, pages, images, prix, deploy.
