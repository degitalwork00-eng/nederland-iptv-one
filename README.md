# Nederland IPTV One — static site (GitHub + Vercel)

Plain HTML, CSS and JS in Dutch. No WordPress, no database. Vercel serves the files as they are.

## Folder
- `index.html` + one folder per page (`beste-iptv-nederland/`, `tarieven/`, `installatie/`, `zenders/`, `proefabonnement/`, `apparaten/`, `faq/`, legal pages)
- `sitemap.xml`, `robots.txt`, `404.html`, `favicon.svg`, `favicon.ico`, `vercel.json` (`cleanUrls: true`)
- `site-config.json` is the ONLY place for the brand, domain, prices, counts, WhatsApp number and legal details
- `tools/build.py` regenerates every page from `site-config.json`
- `.vercelignore` keeps `tools/`, the config, `keywords.csv` and the briefs off the live site

## Change the brand, a price or the WhatsApp number
1. Edit `site-config.json`
2. Run `python3 tools/build.py`
3. Commit and push to `main`. Vercel redeploys on its own.

## Vercel (first time)
vercel.com → Add New → Project → import `degitalwork00-eng/nederland-iptv-one`. Framework preset: **Other**, no build command, output directory: root. Deploy.

## Before going live
- Privacy page: the "Jouw rechten" section shows `[Nog aan te vullen door de eigenaar]`.
- Reviews sections hold empty placeholders. Add only real customer reviews (`REVIEWS_HOME` / `REVIEW PLACEHOLDER` in `tools/build.py`).
- Canonical URLs and the sitemap use `domain` from `site-config.json`.
