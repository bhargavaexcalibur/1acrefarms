"""The seven 270 g packs before they are on sale (Bhargava, 02-01-2027: "add these in our website as well and say coming soon").

Three places, all from tools/packs270.json (the words printed on the pouches):
  shelf()       a second shelf on the home page, under the 540 g packs (every language; the words are ordinary home texts)
  recipe_rows() the pack in a recipe's "Made with" box, where tools/recipe_packs.json names it as a later pack
  build()       one small page per pack at its final address, in English with the Telugu name first

Until a pack is on sale NO page may show a price, a date or a month, a cart button, "order", "pre-order" or "in stock", and the
page data has no Product and no Offer. No filling is bought yet, so nobody knows a date. A pack leaves this list by itself on
the first build in which it is a pack of ours (bp.PACKS) and its live_from day has come; from then on build_pages writes its
page, and it does not come back here when it is sold out. To put a 270 g pack on sale these must be opened first: the 540 g
rule for catalogue rows in build_pages.py, and ORDER and META in build_home.py. Recipes name a later pack by its address
(tools/recipe_packs.json), so black and green raisins are never mixed up. A recipe text that still says "is coming soon" about
a pack on sale stops the build (see build()).

"Tell me when it is here" opens WhatsApp with a ready sentence that only asks to be told. It ends with a fixed tag in Latin
letters, the same in every language, for example (270-CHIA): the WhatsApp sweep lists these for Shani, who sends each person
ONE message when the pack is on sale. Do not change the tags."""
import html
import json
import re
import sys
from urllib.parse import quote

import build_pages as bp
import build_recipes as br

ROOT, SITE, e = bp.ROOT, bp.SITE, html.escape
DATA = json.loads((ROOT / "tools" / "packs270.json").read_text(encoding="utf-8"))["packs"]
WA = bp.WA
SOON = "Coming soon"
TELL = "Tell me when it is here"
KEEP = "We keep your number only to tell you once when this pack is on sale."
OPENS = "The button opens WhatsApp with the message ready. Press Send."
ASK = "Please tell me when {pack} 270 g is on sale."  # ui.soon_ask in the language files
TAGS = {"CHIA", "FLAX", "SUNF", "SABJ", "RSBK", "RSGR", "TAMR"}
if {p["tag"] for p in DATA} != TAGS:
    sys.exit("build_soon: tools/packs270.json does not hold exactly the seven packs")
# what must never stand on these pages before the sale; the claim words are checked with br.check_copy
NOT_YET = re.compile(r"₹|\bMRP\b|pre-?order|in stock|add to cart|buy now|\blaunch|\"offers\"|\"Product\"|next (?:week|month)", re.I)
MONTH = re.compile(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\b")
SLUGS = {p["slug"] for p in DATA}
# a caution beside the name, above the button: two kinds of seed must be soaked first (English, and the same in Telugu)
CARE = {t: ("Soak before eating. Never eat the seeds dry: they swell and can cause choking.",
            "నానబెట్టాకే తినండి. నానబెట్టకుండా ఈ గింజలను ఎప్పుడూ తినకండి: అవి తడికి ఉబ్బి, మింగేటప్పుడు అడ్డం పడి, ఊపిరి ఆడకపోవచ్చు.") for t in ("CHIA", "SABJ")}
# the last words of the search description, one true thing per pack, from the printed "how to use"
FOR = {"CHIA": "To soak in curd, milk or lemon water.", "FLAX": "To roast and grind into karam podi.", "SUNF": "For poha, upma, salads and curd rice.",
       "SABJ": "To soak for sharbat, falooda and lassi.", "RSBK": "For payasam and plum cake.", "RSGR": "For payasam, kesari and pongali.", "TAMR": "Deseeded, for pulusu and rasam."}


def packs():
    """Those not on sale yet."""
    selling = {p["slug"] for p in bp.PACKS if bp.is_live(p)}  # the same test as for the pack's own page
    return [p for p in DATA if p["slug"] not in selling]


def ask_href(tag, name, sentence=ASK):
    return f"https://wa.me/{WA}?text={quote(sentence.replace('{pack}', name) + f' (270-{tag})')}"


def tell(p, cls):
    return (f'<a class="{cls}" href="{ask_href(p["tag"], p["name"])}" data-tell="{p["tag"]}" target="_blank" rel="nofollow noopener">{TELL}</a>')


def shelf():
    ps = packs()
    if not ps:
        return ""
    cards = "\n".join(f"""        <li class="pk pk-soon">
          <a class="pk-pic" href="/{p['slug']}/" tabindex="-1" aria-hidden="true"><img src="/assets/home/soon-{p['tag']}.webp" alt="" width="336" height="336" loading="lazy" decoding="async" /></a>
          <div class="pk-body">
            <h3 class="pk-name"><a href="/{p['slug']}/">{e(p['name'])}</a></h3>
            <p class="pk-te"><span lang="te">{p['te']}</span> <span aria-hidden="true">·</span> 270&nbsp;g</p>
            {tell(p, "pk-tell")}
          </div>
        </li>""" for p in ps)
    return f"""
    <section class="shelf soon" id="coming-soon" aria-labelledby="soon-h">
      <div class="shelf-head">
        <h2 id="soon-h">{SOON}</h2>
      </div>
      <ul class="rail" role="list">
{cards}
      </ul>
      <p class="soon-note">{OPENS}</p>
      <p class="soon-note">{KEEP}</p>
    </section>
"""


def recipe_rows(r):
    """In the recipe's "Made with" box: picture, name, size and "Coming soon". No button, no price; not in the cart link, and
    not .rmt-need: phone.js counts those rows as what the Buy bar takes."""
    x = br.COOK[r["slug"]]
    by = {p["slug"]: p for p in packs()}
    rows = []
    for key, opt in (("later_needs", ""), ("later_optional", '\n              <span class="rmt-tag">Optional</span>')):
        for w in x.get(key, []):
            if w not in SLUGS:
                sys.exit(f"build_soon: recipe_packs.json {r['slug']}: {w!r} is not the address of a 270 g pack")
            p = by.get(w)
            if p:
                rows.append(f"""            <p class="gd-line rmt-soon">
              <a class="gd-img" href="/{p['slug']}/"><img src="/assets/packs/{p['image']}" alt="{e(p['name'])} 270 g pack" width="800" height="1122" decoding="async" /></a>
              <a class="po-name" href="/{p['slug']}/">{e(p['name'])}</a>{opt}
              <span class="gd-g"><span>270 g</span></span>
              <span class="rmt-tag rmt-when">{SOON}</span>
            </p>""")
    return rows


CSS = """  <style>
    .soon-page .pdp-te { margin: 0 0 4px; font: 600 clamp(1.5rem, 6.4vw, 2.1rem)/1.35 "Noto Sans Telugu", sans-serif; color: var(--ink); }
    .soon-page h1 { margin-bottom: 6px; }
    .soon-page .soon-tag { display: inline-block; align-self: flex-start; margin: 6px 0 12px; padding: 5px 12px; border-radius: 999px; background: var(--green); color: #fff; font-weight: 600; font-size: .95rem; }
    .soon-page .soon-box { margin: 16px 0 6px; padding: 14px 16px; border: 1px solid var(--line); border-radius: var(--radius-lg); background: #fff; max-width: 460px; }
    .soon-page .soon-box .btn { display: flex; justify-content: center; background: var(--green-deep); color: #fff; min-height: 50px; align-items: center; }
    .soon-page .soon-box p { margin: 10px 0 0; font-size: .92rem; line-height: 1.5; color: var(--ink-soft); }
    .soon-page .soon-care { margin: 10px 0 0; font-weight: 600; line-height: 1.5; color: var(--ink); }
    .soon-page .soon-box a:not(.btn) { text-decoration: underline; text-underline-offset: 3px; }
    .soon-page .pdp-media { display: block; grid-column: auto; }
    .soon-page .pdp-media .pack-media { max-width: 360px; margin: 0 auto; }
    .soon-page .soon-small { margin: 12px 0 26px; font-size: .86rem; line-height: 1.5; color: var(--ink-soft); }
    @media (max-width: 900px) { .soon-page .pdp-media { grid-column: 1 / -1; } .soon-page .pdp-media .pack-media { height: 340px; width: fit-content; } .soon-page .pdp-media .pack-media img { width: auto; } }
  </style>
"""


def recipes_for(p):
    """Recipes of ours that use it (tools/recipe_packs.json)."""
    later = lambda r: br.COOK[r["slug"]].get("later_needs", []) + br.COOK[r["slug"]].get("later_optional", [])
    return [r for r in br.RECIPES if p["slug"] in later(r)]


def page(p, shell):
    url = f"{SITE}/{p['slug']}/"
    a, b = shell.index("<main"), shell.index("</main>")
    head_end = shell.index("</head>")
    head, mid, foot = shell[:head_end], shell[head_end:a], shell[b:]

    def sub(pattern, new, s):
        out, k = re.subn(pattern, lambda _: new, s, flags=re.S)
        if k != 1:
            sys.exit(f"build_soon: {pattern[:50]!r} found {k} times in the shell page")
        return out
    title = f"{p['name']} ({p['tr']}), 270 g · Coming soon · 1acrefarms"
    desc = f"{p['name']} ({p['tr']}), 270 g, coming soon from 1acrefarms. {p['origin']}. {FOR[p['tag']]}"
    if len(desc) > 165:
        sys.exit(f"build_soon: the description of {p['tag']} has {len(desc)} characters")
    img = f"{SITE}/assets/packs/{p['image']}"
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url + "#page", "name": f"{p['name']}, 270 g", "url": url, "inLanguage": "en-IN",
         "description": desc, "primaryImageOfPage": {"@type": "ImageObject", "url": img}, "publisher": {"@id": f"{SITE}/#business"}},
        br.crumbs_ld(("Home", SITE + "/"), (SOON, SITE + "/#coming-soon"), (p["name"], url))]}, ensure_ascii=False, indent=2)
    head = sub(r"<title>.*?</title>", f"<title>{e(title, quote=False)}</title>", head)
    for attr, key, val in (("name", "description", desc), ("property", "og:url", url), ("property", "og:title", title), ("property", "og:description", desc)):
        head = sub(rf'<meta {attr}="{key}" content="[^"]*" />', f'<meta {attr}="{key}" content="{e(val)}" />', head)
    head = sub(r'<link rel="canonical" href="[^"]*" />', f'<link rel="canonical" href="{url}" />', head)
    head = sub(r'<meta property="og:image" content=.*?(?=  <meta property="og:locale")', f'<meta property="og:image" content="{img}" />\n', head)
    head = sub(r'<script type="application/ld\+json">.*?</script>', f'<script type="application/ld+json">\n{ld}\n  </script>', head)
    head = sub(r'  <link rel="alternate" hreflang="en-IN".*hreflang="[^"]*" href="[^"]*" />\n', "", head)  # English only for now
    # an English page: the language menu leads to the home page of each language
    mid = re.sub(r'(<li><a href=")(?:/(\w+))?/recipes/(" lang=)', lambda m: f"{m[1]}/{m[2] + '/' if m[2] else ''}{m[3]}", mid)
    n = p["nutr"]
    rows = "".join(f'<tr{" class=" + chr(34) + "sub" + chr(34) if re.match(r"(Total sugars|Added sugars|Saturated fat|Trans fat)$", r[0]) else ""}>'
                   f'<th scope="row">{r[0]}</th><td>{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td></tr>' for r in n["rows"])
    rec = recipes_for(p)
    rec_html = ("" if not rec else '\n        <p class="pdp-guide"><span>Recipes</span>' +
                " · ".join(f'<a href="/recipes/{r["slug"]}/">{e(r["name"])}</a>' for r in rec) + "</p>")
    story_h, story = p["story"]
    care = "".join(f'\n        <p class="soon-care"{a}>{t}</p>' for a, t in zip(("", ' lang="te"'), CARE.get(p["tag"], ())))
    note = f'\n          <dt>Note</dt><dd>{e(p["note"])}</dd>' if p.get("note") else ""
    main = f"""<main class="container soon-page">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <a href="/#coming-soon">{SOON}</a> <span aria-hidden="true">›</span> <span aria-current="page">{e(p['name'])}</span></nav>

    <section class="pdp">
      <div class="pdp-media">
        <div class="pack-media"><img src="/assets/packs/{p['image']}" alt="{e(p['name'])} ({p['tr']}) 270 g pack, front (print art)" width="800" height="1122" /></div>
      </div>
      <div class="pdp-info">
        <p class="eyebrow">{e(p['origin'])}</p>
        <p class="pdp-te" lang="te">{p['te']}</p>
        <h1>{e(p['name'])} <span class="pdp-local">({p['tr']})</span></h1>
        <p class="soon-tag">{SOON} · 270 g</p>
        <p class="pdp-lede">{e(p['front'])}.{" " + e(p["note"]) if p.get("note") else ""}</p>{care}
        <div class="soon-box">
          {tell(p, "btn btn-wa")}
          <p>{OPENS} {KEEP} <a href="/policies.html#privacy">Privacy</a></p>
        </div>
      </div>
    </section>

    <section class="pdp-more">
      <div>
        <h2>How to use</h2>
        <p>{e(p['use'])}</p>{rec_html}
      </div>
      <div>
        <h2>Pack details</h2>
        <dl class="pdp-dl">
          <dt>Ingredients</dt><dd>{e(p['ingredients'])}</dd>
          {bp.VEG_ROW}
          <dt>Net quantity</dt><dd>270 g</dd>{note}
          <dt>From</dt><dd>{e(p['origin'])}</dd>
          <dt>Storage</dt><dd>{e(p['storage'])}</dd>
          <dt>Country of origin</dt><dd>India</dd>
        </dl>
        <p class="soon-small">Images are for illustration only. Colour and texture of farm produce vary from batch to batch.</p>
        <h2>On the back of the pack</h2>
        <p><b>{e(story_h)}</b><br />{e(story)}</p>
      </div>
      <div>
        <h2>Nutritional information</h2>
        <div class="nutri">
          <p class="nutri-serve">Serving size {n['serve']} g ({n['hh']}) · Servings per pack: {n['per_pack']}</p>
          <table>
            <thead><tr><th scope="col"><span class="vh">Nutrient</span></th><th scope="col">per 100 g</th><th scope="col">per serve</th><th scope="col">%RDA</th></tr></thead>
            <tbody>{rows}</tbody>
          </table>
          <p class="nutri-note">{e(n['note'])}</p>
        </div>
      </div>
    </section>
  """
    out = head + CSS + mid + main + foot
    text = re.sub(r"<[^>]+>", " ", main)
    own = (main + ld).replace(e(story), "").replace(e(story_h), "")  # the pouch tells of a sowing month; the page names none
    for what, where in ((NOT_YET, main + ld), (MONTH, own), (br.CLAIMS, re.sub(r"Nutritional|Nutrient", "", text))):
        hit = what.search(where)
        if hit:
            sys.exit(f"build_soon: {p['tag']} page says {hit[0]!r}, which it may not before the pack is on sale")
    return out


def homes():
    return [x / "index.html" for x in sorted(ROOT.iterdir()) if x.is_dir() and re.fullmatch(r"[a-z]{2,3}", x.name)
            and (x / "index.html").exists() and (x / "recipes").is_dir()]


def build(live):
    """After every other page: the pack pages, and on the language pages the WhatsApp sentence in that language."""
    shell = (ROOT / "recipes" / "index.html").read_text(encoding="utf-8")
    later = {p["name"] for p in packs()}
    for r in br.RECIPES:  # texts that were true before the sale
        sold = [w for k in ("later_needs", "later_optional") for w in br.COOK[r["slug"]].get(k, []) if w not in {p["slug"] for p in packs()}]
        if sold and "coming soon" in json.dumps(r, ensure_ascii=False, default=str):
            sys.exit(f"build_soon: {sold} on sale, but the text in tools/recipes/{r['slug']}.json still says coming soon")
    words = {f.parent.name: json.loads((ROOT / "tools" / "i18n" / f"{f.parent.name}.json").read_text(encoding="utf-8"))["strings"] for f in homes()}
    for lang, st in words.items():  # before the first file is written
        gone = later - {v.get("src") for v in st.values()} | {k for k in ("ui.soon_ask", "ui.soon_head") if k not in st}
        if later and gone:
            sys.exit(f"build_soon: {lang} has no words for {sorted(gone)}")
    for p in packs():
        f = ROOT / p["slug"] / "index.html"
        f.parent.mkdir(exist_ok=True)
        f.write_text(page(p, shell), encoding="utf-8")
        print("wrote", f.relative_to(ROOT))
    for f in homes():
        lang, s = f.parent.name, f.read_text(encoding="utf-8")
        if lang == "te":  # the card title is already the Telugu name: do not print it a second time under the title
            s, n = re.subn(r'(<h3 class="pk-name"><a [^>]*>)([^<]*)(</a></h3>\s*<p class="pk-te">)<span lang="te">\2</span> <span aria-hidden="true">·</span> ', r"\1\2\3", s)
            if n:
                f.write_text(s, encoding="utf-8")
        if 'data-tell="' not in s:
            print(f"NOTE build_soon: no coming-soon shelf on the {lang} home page")
            continue
        st = words[lang]
        ask = st["ui.soon_ask"]["t"]
        if "{pack}" not in ask or "270 g" not in ask:
            sys.exit(f"build_soon: ui.soon_ask in {lang} has lost {{pack}} or 270 g")
        names = {p["tag"]: next(v["t"] for v in st.values() if v.get("src") == p["name"]) for p in packs()}
        s, n = re.subn(r'href="https://wa\.me/[^"]*" data-tell="(\w+)"', lambda m: f'href="{ask_href(m[1], names[m[1]], ask)}" data-tell="{m[1]}"', s)
        if n != len(packs()):
            sys.exit(f"build_soon: {n} tell buttons on the {lang} home page, expected {len(packs())}")
        s, n = re.subn(r'(<h2 id="soon-h">)[^<]*', lambda m: m[1] + e(st["ui.soon_head"]["t"]), s)  # a heading may need more words than the label
        if n != 1:
            sys.exit(f"build_soon: the heading of the coming-soon shelf is missing on the {lang} home page")
        f.write_text(s, encoding="utf-8")


def sitemap_rows():
    return [(f"{SITE}/{p['slug']}/", "weekly", "0.6") for p in packs()]
