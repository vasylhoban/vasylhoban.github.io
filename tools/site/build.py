#!/usr/bin/env python3
"""Builds the Truth or Dare promo pages: python3 tools/site/build.py

Inputs (this folder): config.json, i18n/<lang>.json, cards.json.
Outputs (repo root): truthordare/index.html (en), truthordare/<lang>/index.html,
sitemap.xml, robots.txt, llms.txt. Static HTML; no dependencies beyond the stdlib.
"""
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

CFG = json.load(open(os.path.join(HERE, "config.json"), encoding="utf-8"))
CARDS = json.load(open(os.path.join(HERE, "cards.json"), encoding="utf-8"))["cards"]
L = {l: json.load(open(os.path.join(HERE, "i18n", f"{l}.json"), encoding="utf-8")) for l in CFG["langs"]}

ORIGIN, BASE = CFG["origin"], CFG["base"]
PLAY = CFG.get("play_url")
CSS_V = JS_V = None  # filled in main() from file hashes, for cache busting


def esc(s):
    return html.escape(s, quote=True)


def page_path(lang):
    return BASE if lang == CFG["default_lang"] else f"{BASE}{lang}/"


def page_url(lang):
    return ORIGIN + page_path(lang)


def rel_assets(lang):
    return "assets/" if lang == CFG["default_lang"] else "../assets/"


def rel_root(lang):
    return "" if lang == CFG["default_lang"] else "../"


def lines(s, cls=None):
    """'A|B' -> two spans (each a line). The last line can carry a class."""
    parts = s.split("|")
    out = []
    for i, p in enumerate(parts):
        c = f' class="{cls}"' if cls and i == len(parts) - 1 and len(parts) > 1 else ""
        out.append(f"<span{c}>{esc(p)}</span>")
    return "".join(out)


def plain(s):
    return s.replace("|", " ")


MARK = ('<svg class="mark" viewBox="20 8 61 81" aria-hidden="true" focusable="false">'
        '<path d="M29 32 A15 15 0 1 1 52.5 46.5 Q46 51 46 57" stroke="#6CB8FF" stroke-width="15" fill="none" '
        'stroke-linecap="round" stroke-linejoin="round"/><path d="M72 17 L57 57" stroke="#FF8A4C" stroke-width="15" '
        'fill="none" stroke-linecap="round"/><circle cx="51" cy="78" r="9.5" class="mark-dot"/></svg>')

ARROW = '<span class="arr" aria-hidden="true">→</span>'

ICON_FLAME = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2c1 4 5 5.5 5 11a5 5 0 0 1-10 0c0-2.6 1.3-4 2.4-5.2.3 1.8 1 2.7 2 3.2C11 8 11.2 5 12 2Z" fill="currentColor"/></svg>')
ICON_HEART = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5 4.2 13A4.9 4.9 0 0 1 12 6.6 4.9 4.9 0 0 1 19.8 13Z" fill="currentColor"/></svg>')
ICON_BOLT = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 2 5 13.5h5.5L9.5 22 19 10h-5.6Z" fill="currentColor"/></svg>')
ICON_SUN = ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.5" fill="currentColor"/><g stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/></g></svg>')

LEVEL_ICON = {
    "soft": ("sun", ICON_SUN, 0), "flirt": ("heart", ICON_HEART, 1), "hot": ("flame", ICON_FLAME, 2),
    "icebreaker": ("bolt", ICON_BOLT, 1), "party": ("bolt", ICON_BOLT, 2), "extreme": ("bolt", ICON_BOLT, 3),
}


def level_meter(level):
    kind, icon, n = LEVEL_ICON[level]
    if kind == "bolt":
        return f'<span class="meter meter-bolt" data-n="{n}">' + "".join(
            f'<i class="{"on" if i < n else ""}">{icon}</i>' for i in range(3)) + "</span>"
    return f'<span class="meter meter-{kind}">{icon}</span>'


def store_buttons(t, lang, where):
    a = CFG["app_store_url"].format(lang=f"{lang}-{where}")
    out = [f'<a class="btn btn-primary" href="{esc(a)}" rel="noopener" data-store="ios">'
           f'<span>{esc(t["cta_appstore"])}</span>{ARROW}</a>']
    if PLAY:
        out.append(f'<a class="btn btn-primary btn-play" href="{esc(PLAY)}" rel="noopener" data-store="android">'
                   f'<span>{esc(t["cta_play"])}</span>{ARROW}</a>')
    return f'<div class="stores{" stores-2" if PLAY else ""}">' + "".join(out) + "</div>"


def typo(s):
    """Display-only typography, as the app does (DS-058): straight quotes become curly ones."""
    s = re.sub(r'"([^"]+)"', "\u201c\\1\u201d", s)
    return s.replace("'", "\u2019")


def card_text(card, lang, t):
    return typo(card["text"][lang].replace("{partner}", t["names"][1]))


def sample_card(card, lang, t, i):
    kind = card["type"]
    label = t["truth"] if kind == "truth" else t["dare"]
    lvl = t["levels"][card["level"]]
    txt = card_text(card, lang, t)
    size = "s" if len(txt) > 125 else ("m" if len(txt) > 85 else "l")
    timer = f'<span class="timer-tag">{esc(t["timer"].format(s=card["timer"]))}</span>' if card.get("timer") else ""
    return (f'<li class="tcard tcard-{kind}" style="--i:{i}"><div class="tcard-in">'
            f'<span class="chip">{esc(label)} · {esc(lvl)}</span>'
            f'<p class="tcard-text sz-{size}" lang="{t["hreflang"]}">{esc(txt)}</p>{timer}'
            f'<span class="wm" aria-hidden="true">{"?" if kind == "truth" else "!"}</span></div></li>')


def demo_data(lang, t):
    deck = [{"type": c["type"], "level": t["levels"][c["level"]], "timer": c.get("timer"),
             "text": card_text(c, lang, t)} for c in CARDS]
    keys = ["truth", "dare", "fate_picked", "leadin_truth", "leadin_dare", "skip_confirmed", "timer", "demo_turn"]
    return {"names": t["names"], "deck": deck, "t": {k: t[k] for k in keys}}


def ld_json(lang, t):
    url = page_url(lang)
    faq = []
    for f in t["faq"]:
        a = f["a_play"] if (PLAY and "a_play" in f) else f["a"]
        faq.append({"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": a}})
    os_list = "iOS 18.0 or later" + (", Android" if PLAY else "")
    app = {
        "@type": "MobileApplication",
        "@id": ORIGIN + BASE + "#app",
        "name": "Truth or Dare: Nothing to Hide",
        "alternateName": sorted({L[l]["store_name"] for l in CFG["langs"]} - {"Truth or Dare: Nothing to Hide"}),
        "description": t["meta_description"],
        "url": url,
        "image": ORIGIN + BASE + "assets/img/icon-512.png",
        "screenshot": ORIGIN + BASE + "assets/img/og.jpg",
        "operatingSystem": os_list,
        "applicationCategory": "GameApplication",
        "applicationSubCategory": t["app_category"],
        "contentRating": "18+",
        "inLanguage": ["en", "uk", "de", "fr", "it", "es", "nl", "pl", "pt", "sv", "nb", "da", "fi", "cs", "sk",
                       "sl", "hr", "ro", "hu", "el", "ru"],
        "downloadUrl": CFG["app_store_plain"],
        "installUrl": CFG["app_store_plain"],
        "sameAs": [CFG["app_store_plain"]] + ([CFG["play_plain"]] if CFG.get("play_plain") else []),
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD", "category": "free",
                   "description": "Free download; optional weekly or yearly subscription with a 3-day free trial"},
    }
    graph = [
        {"@type": "WebSite", "@id": ORIGIN + BASE + "#site", "url": ORIGIN + BASE,
         "name": "Truth or Dare: Nothing to Hide", "inLanguage": t["hreflang"]},
        {"@type": "WebPage", "@id": url + "#page", "url": url, "name": t["meta_title"],
         "description": t["meta_description"], "inLanguage": t["hreflang"], "isPartOf": {"@id": ORIGIN + BASE + "#site"},
         "about": {"@id": ORIGIN + BASE + "#app"}, "dateModified": CFG["updated"],
         "primaryImageOfPage": ORIGIN + BASE + "assets/img/og.jpg"},
        app,
        {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": t["hreflang"], "mainEntity": faq},
    ]
    s = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    return s.replace("</", "<\\/")


def head(lang, t):
    a = rel_assets(lang)
    alts = "".join(f'<link rel="alternate" hreflang="{L[l]["hreflang"]}" href="{page_url(l)}">' for l in CFG["langs"])
    alts += f'<link rel="alternate" hreflang="x-default" href="{page_url(CFG["default_lang"])}">'
    ogalt = "".join(f'<meta property="og:locale:alternate" content="{L[l]["og_locale"]}">' for l in CFG["langs"] if l != lang)
    cyr = lang == "uk"
    pre = [f'<link rel="preload" href="{a}fonts/unbounded-800-{"cyr" if cyr else "latin"}.woff2" as="font" type="font/woff2" crossorigin>',
           f'<link rel="preload" href="{a}fonts/golos-400-{"cyr" if cyr else "latin"}.woff2" as="font" type="font/woff2" crossorigin>']
    return f"""<!doctype html>
<html lang="{t['hreflang']}">
<head>
<meta charset="utf-8">
<script>document.documentElement.className="js"</script>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(t['meta_title'])}</title>
<meta name="description" content="{esc(t['meta_description'])}">
<link rel="canonical" href="{page_url(lang)}">
{alts}
<meta name="theme-color" content="#111018">
<meta name="color-scheme" content="dark light">
<meta name="apple-itunes-app" content="app-id={CFG['app_store_id']}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Truth or Dare: Nothing to Hide">
<meta property="og:title" content="{esc(t['meta_title'])}">
<meta property="og:description" content="{esc(t['meta_description'])}">
<meta property="og:url" content="{page_url(lang)}">
<meta property="og:image" content="{ORIGIN}{BASE}assets/img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Truth or Dare — Nothing to Hide">
<meta property="og:locale" content="{t['og_locale']}">
{ogalt}
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{a}img/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{a}img/apple-touch-icon.png">
{''.join(pre)}
<link rel="stylesheet" href="{a}promo.css?v={CSS_V}">
<script type="application/ld+json">{ld_json(lang, t)}</script>
</head>"""


def lang_menu(lang, t):
    items = "".join(
        f'<li><a href="{page_path(l)}" hreflang="{L[l]["hreflang"]}" lang="{L[l]["hreflang"]}"'
        f'{" aria-current=\"page\"" if l == lang else ""}>{esc(L[l]["endonym"])}</a></li>' for l in CFG["langs"])
    return (f'<details class="langs"><summary aria-label="{esc(t["lang_label"])}">'
            f'<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="1.8"/>'
            f'<path d="M3 12h18M12 3c2.6 2.6 3.8 5.6 3.8 9s-1.2 6.4-3.8 9c-2.6-2.6-3.8-5.6-3.8-9S9.4 5.6 12 3Z" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>'
            f'<span>{lang.upper()}</span></summary><ul>{items}</ul></details>')


def wordmark(cls=""):
    return (f'<span class="wordmark {cls}" aria-hidden="true"><b class="wm-t">truth</b>'
            f'<span><i>or</i> <b class="wm-d">dare</b></span></span>')


def build_page(lang):
    t = L[lang]
    a = rel_assets(lang)
    r = rel_root(lang)
    n1, n2 = t["names"]
    first = CARDS[0]
    steps = "".join(f'<li class="step reveal" style="--i:{i}"><span class="step-n">{i + 1}</span>'
                    f'<h3>{esc(s["t"])}</h3><p>{esc(s["d"])}</p></li>' for i, s in enumerate(t["steps"]))
    faq = "".join(
        f'<details class="qa"><summary><h3>{esc(f["q"])}</h3><span class="pm" aria-hidden="true"></span></summary>'
        f'<p>{esc(f["a_play"] if (PLAY and "a_play" in f) else f["a"])}</p></details>' for f in t["faq"])
    tr = [c for c in CARDS if c["type"] == "truth"]
    da = [c for c in CARDS if c["type"] == "dare"]
    mixed = [c for pair in zip(tr, da) for c in pair]
    rail = "".join(sample_card(c, lang, t, i) for i, c in enumerate(mixed))

    def levels(keys):
        return "".join(f'<li>{level_meter(k)}<div><b>{esc(t["levels"][k])}</b><span>{esc(t["level_desc"][k])}</span></div></li>'
                       for k in keys)

    langs_codes = "EN UK DE FR IT ES NL PL PT SV NB DA FI CS SK SL HR RO HU EL RU".split()
    data = json.dumps(demo_data(lang, t), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    body = f"""
<body>
<a class="skip" href="#main">{esc(t['skip_link'])}</a>
<header class="nav" id="top">
  <div class="wrap nav-in">
    <a class="brand" href="{page_path(lang)}" aria-label="Truth or Dare: Nothing to Hide">{MARK}{wordmark("wordmark-inline")}</a>
    <nav class="nav-links" aria-label="{esc(t['nav_play'])}">
      <a href="#modes">{esc(t['nav_modes'])}</a><a href="#faq">{esc(t['nav_faq'])}</a>
    </nav>
    {lang_menu(lang, t)}
    <a class="btn btn-small" href="{esc(CFG['app_store_url'].format(lang=lang + '-nav'))}" rel="noopener">{esc(t['nav_play'])}{ARROW}</a>
  </div>
</header>

<main id="main">
<section class="hero night" aria-labelledby="h1">
  <div class="sky" aria-hidden="true">
    <span class="fall f1"><i>?</i></span><span class="fall f2"><i>!</i></span><span class="fall f3"><i>?</i></span>
    <span class="fall f4"><i>!</i></span><span class="fall f5"><i>?</i></span><span class="fall f6"><i>!</i></span>
  </div>
  <svg class="dunes" viewBox="0 0 1440 260" preserveAspectRatio="none" aria-hidden="true">
    <defs><linearGradient id="dg" x1="0" x2="1"><stop offset="0" stop-color="#3B7BD0"/><stop offset=".5" stop-color="#5E5486"/><stop offset="1" stop-color="#D8703A"/></linearGradient></defs>
    <path d="M0 96C180 60 330 70 520 112s390 30 560-8 260-40 360-20V260H0Z" fill="url(#dg)" opacity=".28"/>
    <path d="M0 150c220-40 420-20 600 10s420 24 600-12 200-22 240-16V260H0Z" fill="url(#dg)" opacity=".42"/>
    <path d="M0 206c260-30 500-16 720 4s480 10 720-22V260H0Z" fill="url(#dg)" opacity=".7"/>
  </svg>
  <div class="wrap hero-in">
    <div class="hero-copy">
      <p class="overline">{esc(t['overline'])}</p>
      <h1 id="h1">{lines(t['hero_title'], 'grad')}</h1>
      <p class="lead">{esc(t['hero_sub'])}</p>
      {store_buttons(t, lang, 'hero')}
      <p class="note">{esc(t['cta_note'])}</p>
    </div>

    <div class="demo" id="play" data-state="choice" aria-label="{esc(t['demo_label'])}">
      <div class="demo-top">
        <span class="demo-label">{esc(t['demo_label'])}</span>
        <div class="score" aria-live="polite">
          <span class="pl p1 is-turn"><i></i>{esc(n1)} <b>0</b></span>
          <span class="pl p2"><i></i>{esc(n2)} <b>0</b></span>
        </div>
      </div>
      <div class="stage">
        <div class="choice" role="group">
          <p class="turn" aria-live="polite">{esc(t['demo_turn'].format(name=n1))}</p>
          <div class="tiles">
            <button class="tile tile-truth" type="button" data-pick="truth"><span class="tile-w">{esc(t['truth'])}</span><span class="tile-s">{esc(t['truth_sub'])}</span><span class="badge">{esc(t['truth_badge'])}</span><span class="wm" aria-hidden="true">?</span></button>
            <button class="tile tile-dare" type="button" data-pick="dare"><span class="tile-w">{esc(t['dare'])}</span><span class="tile-s">{esc(t['dare_sub'])}</span><span class="badge">{esc(t['dare_badge'])}</span><span class="wm" aria-hidden="true">!</span></button>
          </div>
          <button class="fate" type="button" data-fate><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8 13.9 9l6.3 1.9-6.3 1.9L12 19.2 10.1 12.8 3.8 10.9 10.1 9Z" fill="currentColor"/></svg><span>{esc(t['fate'])}</span></button>
        </div>
        <article class="qcard qcard-truth" aria-live="polite" hidden>
          <span class="chip">{esc(t['truth'])} · {esc(t['levels'][first['level']])}</span>
          <p class="leadin"><i></i><span>{esc(t['leadin_truth'].format(name=n1))}</span></p>
          <p class="qtext">{esc(card_text(first, lang, t))}</p>
          <span class="wm" aria-hidden="true">?</span>
          <div class="qactions">
            <button class="done" type="button" data-done><span>{esc(t['done'])}</span><b>+1</b></button>
            <button class="skipbtn" type="button" data-skip>{esc(t['skip'])} <span aria-hidden="true">»</span></button>
          </div>
        </article>
      </div>
    </div>
  </div>
</section>

<section class="modes sect" id="modes" aria-labelledby="h-modes">
  <div class="wrap">
    <header class="sect-head reveal"><h2 id="h-modes">{lines(t['modes_title'])}</h2><p>{esc(t['modes_sub'])}</p></header>
    <div class="mode-grid">
      <article class="mode reveal" style="--i:0">
        <div class="board board-lav"><span class="pill">{esc(t['fortwo_badge'])}</span>
          <svg class="board-art" viewBox="0 0 120 90" aria-hidden="true"><path d="M40 78 12 50a17 17 0 0 1 28-19 17 17 0 0 1 28 19Z"/><path d="M80 82 56 58a15 15 0 0 1 24-16 15 15 0 0 1 24 16Z"/></svg>
          <h3>{esc(t['fortwo_title'])}</h3><p class="board-sub">{esc(t['fortwo_sub'])}</p></div>
        <p class="mode-text">{esc(t['fortwo_text'])}</p>
        <ul class="levels">{levels(['soft', 'flirt', 'hot'])}</ul>
      </article>
      <article class="mode reveal" style="--i:1">
        <div class="board board-blu"><span class="pill">{esc(t['friends_badge'])}</span>
          <svg class="board-art" viewBox="0 0 120 90" aria-hidden="true"><circle cx="34" cy="30" r="12"/><circle cx="64" cy="22" r="15"/><circle cx="94" cy="30" r="12"/><path d="M14 80a20 20 0 0 1 40 0Z"/><path d="M38 84a26 26 0 0 1 52 0Z"/><path d="M74 80a20 20 0 0 1 40 0Z"/></svg>
          <h3>{esc(t['friends_title'])}</h3><p class="board-sub">{esc(t['friends_sub'])}</p></div>
        <p class="mode-text">{esc(t['friends_text'])}</p>
        <ul class="levels">{levels(['icebreaker', 'party', 'extreme'])}</ul>
      </article>
    </div>
  </div>
</section>

<section class="cards sect" aria-labelledby="h-cards">
  <div class="wrap">
    <header class="sect-head reveal"><h2 id="h-cards">{lines(t['cards_title'])}</h2><p>{esc(t['cards_sub'])}</p></header>
  </div>
  <div class="rail-wrap">
    <ul class="rail" tabindex="0" aria-label="{esc(plain(t['cards_title']))}">{rail}</ul>
    <div class="wrap rail-ctl"><span class="rail-hint">{esc(t['cards_hint'])}</span>
      <span class="rail-btns"><button type="button" class="rb" data-dir="-1" aria-label="←">←</button><button type="button" class="rb" data-dir="1" aria-label="→">→</button></span></div>
  </div>
</section>

<section class="feats sect" aria-label="{esc(t['f_care_title'])}">
  <div class="wrap bento">
    <article class="feat feat-points reveal" style="--i:0"><div class="viz pts"><span class="p-t">+1</span><span class="p-d">+2</span><span class="p-s">0</span></div><h3>{esc(t['f_points_title'])}</h3><p>{esc(t['f_points_text'])}</p></article>
    <article class="feat feat-skip reveal" style="--i:1"><div class="viz skipviz"><span>{esc(t['skip'])} »</span></div><h3>{esc(t['f_skip_title'])}</h3><p>{esc(t['f_skip_text'])}</p></article>
    <article class="feat reveal" style="--i:2"><div class="viz fateviz"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8 13.9 9l6.3 1.9-6.3 1.9L12 19.2 10.1 12.8 3.8 10.9 10.1 9Z" fill="currentColor"/></svg></div><h3>{esc(t['f_fate_title'])}</h3><p>{esc(t['f_fate_text'])}</p></article>
    <article class="feat reveal" style="--i:3"><div class="viz sitviz" aria-hidden="true">?!</div><h3>{esc(t['f_situations_title'])}</h3><p>{esc(t['f_situations_text'])}</p></article>
    <article class="feat reveal" style="--i:4"><div class="viz hz"><b>120</b><span>Hz</span></div><h3>{esc(t['f_care_title'])}</h3><p>{esc(t['f_care_text'])}</p></article>
    <article class="feat reveal" style="--i:5"><div class="viz codes" aria-hidden="true">{''.join(f'<span>{c}</span>' for c in langs_codes)}</div><h3>{esc(t['f_langs_title'])}</h3><p>{esc(t['f_langs_text'])}</p></article>
  </div>
</section>

<section class="steps sect" aria-labelledby="h-steps">
  <div class="wrap">
    <header class="sect-head reveal"><h2 id="h-steps">{esc(t['steps_title'])}</h2></header>
    <ol class="step-list">{steps}</ol>
  </div>
</section>

<section class="faq sect" id="faq" aria-labelledby="h-faq">
  <div class="wrap faq-in">
    <header class="sect-head reveal"><h2 id="h-faq">{esc(t['faq_title'])}</h2></header>
    <div class="qas">{faq}</div>
  </div>
</section>

<section class="final night" aria-labelledby="h-final">
  <div class="wrap final-in reveal">
    <div class="final-mark">{MARK}{wordmark("wordmark-big")}<span class="nth">NOTHING TO HIDE</span></div>
    <h2 id="h-final" class="vh">{esc(plain(t['final_title']))}</h2>
    <p class="lead">{esc(t['final_sub'])}</p>
    {store_buttons(t, lang, 'final')}
    <p class="legal">{esc(t['legal_trial'])}</p>
  </div>
</section>
</main>

<footer class="foot">
  <div class="wrap foot-in">
    <nav class="foot-links" aria-label="Legal">
      <a href="{r}privacy/">{esc(t['footer_privacy'])}</a><a href="{r}terms/">{esc(t['footer_terms'])}</a><a href="{r}support/">{esc(t['footer_support'])}</a>
    </nav>
    <ul class="foot-langs">{''.join(f'<li><a href="{page_path(l)}" hreflang="{L[l]["hreflang"]}" lang="{L[l]["hreflang"]}"{" aria-current=\"page\"" if l == lang else ""}>{esc(L[l]["endonym"])}</a></li>' for l in CFG['langs'])}</ul>
    <p class="copy">© 2026 · Truth or Dare: Nothing to Hide</p>
  </div>
</footer>
<script id="demo-data" type="application/json">{data}</script>
<script src="{a}promo.js?v={JS_V}" defer></script>
</body>
</html>
"""
    return head(lang, t) + body


def short_hash(path):
    import hashlib
    return hashlib.sha1(open(path, "rb").read()).hexdigest()[:8]


def sitemap():
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for l in CFG["langs"]:
        out.append(f"<url><loc>{page_url(l)}</loc><lastmod>{CFG['updated']}</lastmod>")
        for l2 in CFG["langs"]:
            out.append(f'<xhtml:link rel="alternate" hreflang="{L[l2]["hreflang"]}" href="{page_url(l2)}"/>')
        out.append(f'<xhtml:link rel="alternate" hreflang="x-default" href="{page_url(CFG["default_lang"])}"/>')
        out.append("</url>")
    for p in ["privacy/", "terms/", "support/"]:
        out.append(f"<url><loc>{ORIGIN}{BASE}{p}</loc></url>")
    out.append("</urlset>")
    return "\n".join(out) + "\n"


def robots():
    return f"User-agent: *\nAllow: /\n\nSitemap: {ORIGIN}/sitemap.xml\n"


def llms():
    t = L["en"]
    store = CFG["app_store_plain"]
    play = f"\n- Google Play: {CFG['play_plain']}" if CFG.get("play_plain") else ""
    faq = "\n\n".join(f"### {f['q']}\n{f['a_play'] if (PLAY and 'a_play' in f) else f['a']}" for f in t["faq"])
    pages = "\n".join(f"- [{L[l]['endonym']} — {L[l]['store_name']}]({page_url(l)})" for l in CFG["langs"])
    return f"""# Truth or Dare: Nothing to Hide

> A Truth or Dare party game for iPhone, for a first date, a couple, or a group of 2–8 friends, played on one phone. 500+ cards in every mode, levels you choose yourselves, points and a winner. Adults only (18+).

- App Store: {store}{play}
- Platforms: iPhone, iOS 18 or later{", Android" if PLAY else " (Android version in the works)"}
- Price: free download; a weekly or yearly subscription opens every level, both with a 3-day free trial (auto-renewing)
- No ads, no account
- 22 languages: English, Ukrainian, German, French, Italian, Spanish (Spain and Mexico), Dutch, Polish, Portuguese, Swedish, Norwegian, Danish, Finnish, Czech, Slovak, Slovenian, Croatian, Romanian, Hungarian, Greek, Russian
- Local App Store names: {"; ".join(sorted({L[l]['store_name'] for l in CFG['langs']}))}

## Modes and levels

- For two (2 players): asks how long you have known each other — "Just started" deals cards for first dates, "A couple" for partners already together. Levels: Warm-up, Flirt, Hot.
- With friends (2–8 players): Icebreaker, Party, Extreme.
- Levels are picked by the players and can be mixed; the game never raises the level by itself.
- Points: truth +1, dare +2, skip 0. "Let fate decide" picks truth or dare. Some dares have a timer.
- Any card can be skipped, no explanation and no penalty; before every game the players agree to play only with everyone's consent.

## Pages

{pages}
- [Privacy Policy]({ORIGIN}{BASE}privacy/)
- [Terms of Use]({ORIGIN}{BASE}terms/)
- [Support]({ORIGIN}{BASE}support/)

## FAQ

{faq}
"""


def main():
    global CSS_V, JS_V
    assets = os.path.join(ROOT, "truthordare", "assets")
    CSS_V = short_hash(os.path.join(assets, "promo.css"))
    JS_V = short_hash(os.path.join(assets, "promo.js"))
    for l in CFG["langs"]:
        d = os.path.join(ROOT, page_path(l).strip("/"))
        os.makedirs(d, exist_ok=True)
        s = build_page(l)
        s = re.sub(r"\n\s*\n", "\n", s)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(s)
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(sitemap())
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(robots())
    open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8").write(llms())
    print("built:", ", ".join(page_path(l) for l in CFG["langs"]))


if __name__ == "__main__":
    main()
