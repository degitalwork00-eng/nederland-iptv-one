# AGENTS.md — Nederland IPTV One (instructions for Codex and other agents)

All project rules live in **CLAUDE.md** in this repo. Read it fully and follow it exactly; it is the single source of the owner's decisions (pricing, design, keywords, reviews, legal, WhatsApp popup, etc.).

## Workflow (same as CLAUDE.md)
- Edit only `site-config.json` and/or `tools/build.py`, then run `python3 tools/build.py`, commit, push to `main` (Vercel auto-deploys). Never hand-edit generated HTML.
- After every push: check every page, sitemap.xml, robots.txt, favicon.ico and favicon.svg return 200 on the live site, and that site-config.json, CLAUDE.md, AGENTS.md, tools/build.py and keywords.csv return 404.

## Sitemap lastmod — per page (owner, 2026-12-21)
- `lastmod` in sitemap.xml is per page, NOT the build date.
- `tools/build.py` fingerprints each page's title + meta description + `<main>` content and stores `{hash, date}` per page in `tools/lastmod.json`.
- A page's date only moves to today when its own content changes. Shared CSS/JS/header/footer/popup changes never change any date.
- Always commit `tools/lastmod.json` together with the rebuilt site.
- Never go back to one date for all pages, and never write the build date into every `<lastmod>`.
