This repository holds the static GitHub Pages site served at https://vasylhoban.github.io/ for the iPhone game Truth or Dare: Nothing to Hide, under `/truthordare/`.

- `/truthordare/` (English) and `/truthordare/<lang>/` (fr, de, it, es, nl, pl, uk) — the promo pages. **Generated**: edit `tools/site/` and run `python3 tools/site/build.py` (stdlib only), never the HTML by hand. The build also writes `/sitemap.xml`, `/robots.txt` and `/llms.txt`.
- `/truthordare/privacy/`, `/terms/`, `/support/` — the legal and support pages (English, hand-written, `assets/site.css`). Their URLs are linked from the app and App Store Connect and must not move.

## The promo pages

- `tools/site/config.json` — App Store link (campaign token `ct=site-<lang>-<place>`), languages, `play_url`. When Android ships, set `play_url` / `play_plain` and rebuild: the Google Play button, the FAQ answer, structured data and `llms.txt` switch over.
- `tools/site/i18n/<lang>.json` — all copy of one language. Headlines come from the approved App Store screenshot captions and the game's own strings; a new language is a new file plus an entry in `config.json › langs`.
- `tools/site/cards.json` — the sample cards, copied from the game's card base with their translations.
- `truthordare/assets/` — `promo.css`, `promo.js` (no dependencies), the game's fonts as woff2 subsets (SIL OFL: Unbounded, Golos Text, Fixel), icons and the share image.

No analytics, cookies or third-party requests.
