#!/usr/bin/env python3
"""Writes the English homepage index.html (the 12-2026 redesign: cinematic hero, the 7-pack shelf, the five places with the
AP map, Ammamma's kitchen, recipes, plain facts, FAQ). Ported from docs/website/redesign-2026-12/proto_m_merged on
09-12-2026; styles in /home.css, behaviour in /home.js (both load on this page only).

Everything that can change comes from data, never typed by hand: checkout-worker/src/catalogue.json (codes, slugs, names,
MRP; the offer is cross-checked against app.js, the one place the website offer lives for the browser), app.js (AMAZON
ASINs), tools/marketplaces.json (Flipkart / Meesho / JioMart). The current index.html supplies the head metadata, the 3
JSON-LD blocks, I18N:HEAD, the LANG / CART / VOICE marker lines, the footer (PACK-LINKS, legal lines, GRANT DAY comment)
and I18N:BANNER, so this runs again on its own output without drift.

tools/build_pages.py runs write() before build_checkout / build_i18n (they rewrite CART, VOICE, LANG and I18N:HEAD) and
check() after. Run alone: python3 -I tools/build_home.py"""
import hashlib
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pages as bp  # noqa: E402  (offer words + the app.js / catalogue.json offer check)

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / "tools" / "home"
UP = "/"
IMG = "/assets/home/"
INDEX = ROOT / "index.html"
LIVE = INDEX.read_text(encoding="utf-8")
CAT = json.loads((ROOT / "checkout-worker/src/catalogue.json").read_text(encoding="utf-8"))
MKT = json.loads((ROOT / "tools/marketplaces.json").read_text(encoding="utf-8"))
APP = (ROOT / "app.js").read_text(encoding="utf-8")

AMAZON = json.loads(re.search(r"^const AMAZON = (\{.*?\});", APP, re.M).group(1))
PACKS = {p["code"]: p for p in CAT["packs"]}

e = html.escape

# ---------- pack facts used on this page (names / slugs / MRP come from catalogue.json) ----------
META = {
    "TURM": dict(te="పసుపు", tr="Pasupu", place="Palnadu · Guntur", tag="", tile="turmeric"),
    "KPAS": dict(te="కొండ పసుపు", tr="Konda Pasupu", place="Araku · Maredumilli", tag="", tile="hillhills"),
    "SANN": dict(te="సన్నం కారం", tr="Sannam Kaaram", place="Palnadu · Guntur", tag="Medium heat", tile="chillifield"),
    "TEJA": dict(te="తేజ కారం", tr="Teja Kaaram", place="Palnadu · Guntur", tag="Extra hot", tile="chilliburst"),
    "CBEL": dict(te="చెరుకు బెల్లం", tr="Cheruku Bellam", place="Chittoor · Anakapalli", tag="Dark", tile="jaggerydark"),
    "TBEL": dict(te="తాటి బెల్లం", tr="Thati Bellam", place="Godavari delta", tag="", tile="palmyra"),
    "CASH": dict(te="జీడిపప్పు", tr="Jeedipappu", place="Chirala · Bapatla", tag="Whole", tile="cashew"),
}
ORDER = ["TURM", "KPAS", "SANN", "TEJA", "CBEL", "TBEL", "CASH"]
assert set(ORDER) == set(PACKS), "catalogue.json packs changed"


def rs(n):
    return f'<span class="inr">₹</span>{n:,}'


def page(code):
    return f"{UP}{PACKS[code]['slug']}/"


def buy(code):
    return f"{UP}checkout/?buy={code}"


def add(code):
    return f"{UP}checkout/?add={code}"


PLUS = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 5v14M5 12h14"/></svg>'


def price_html(code):
    # HTML carries the M.R.P. only (always true); merged.js applies the website offer inside its dates.
    return f'<b>{rs(PACKS[code]["mrp"])}</b> <span class="mrp-l">M.R.P.</span>'


def acts(code, cls="pk-acts"):
    name = e(PACKS[code]["name"])
    return (f'<div class="{cls}">\n'
            f'                <a class="buy" href="{buy(code)}" rel="nofollow" aria-label="Buy now: {name} 540 g">Buy now</a>\n'
            f'                <a class="add" href="{add(code)}" rel="nofollow" data-cart-add="{code}" data-added="Added" '
            f'data-full="Full" aria-label="Add {name} to cart">{PLUS}</a>\n'
            f'              </div>')


def shelf_card(i, code):
    # The pouch photo's alt names the pack for image search (the card link itself is aria-hidden; the name is in the h3).
    # build_i18n.HOME2_ALT keeps it out of the translated pieces and writes it from the pack's translated name.
    p, mt = PACKS[code], META[code]
    lazy = "" if i < 3 else ' loading="lazy"'
    tag = f'\n            <span class="pk-tag">{e(mt["tag"])}</span>' if mt["tag"] else ""
    t = mt["tile"]
    return f'''        <li class="pk" id="{p["slug"]}" data-code="{code}" data-mrp="{p["mrp"]}" data-g="{p["grams"]}">
          <a class="pk-media" href="{page(code)}" tabindex="-1" aria-hidden="true">
            <span class="vid" data-clips="{t}" data-tile>
              <picture><source media="(min-width: 760px)" srcset="{IMG}t-{t}-land.webp" width="336" height="384" /><img class="poster" src="{IMG}t-{t}-port.webp" alt="" width="336" height="384" decoding="async"{lazy} /></picture>
              <video muted playsinline loop preload="none" aria-hidden="true" tabindex="-1" disablepictureinpicture></video>
            </span>
            <img class="pouch" src="{IMG}pouch-{code}.webp" alt="{e(p["name"])} {p["grams"]} g pouch, 1acrefarms" width="195" height="300" decoding="async"{lazy} />
            <span class="pk-save" data-save hidden></span>{tag}
            <span class="pk-place">{e(mt["place"])}</span>
          </a>
          <div class="pk-body">
            <h3 class="pk-name"><a href="{page(code)}">{e(p["name"])}</a></h3>
            <p class="pk-te"><span lang="te">{mt["te"]}</span> <span aria-hidden="true">·</span> {p["grams"]}&nbsp;g</p>
            <p class="pk-price" data-price translate="no">{price_html(code)}</p>
            {acts(code)}
          </div>
        </li>'''


def also(code):
    name = e(PACKS[code]["name"])
    links = [("Amazon", f"https://www.amazon.in/dp/{AMAZON[code]}", "Amazon.in"),
             ("Flipkart", MKT["flipkart"][code], "Flipkart"),
             ("Meesho", MKT["meesho"][code], "Meesho"),
             ("JioMart", MKT["jiomart"][code], "JioMart")]
    a = ' <span aria-hidden="true">·</span> '.join(
        f'<a href="{e(u)}" target="_blank" rel="noopener" aria-label="{name} on {lab}">{t}</a>' for t, u, lab in links)
    return f'<p class="also">Also on {a}</p>'


def mini(code):
    p, mt = PACKS[code], META[code]
    return f'''              <li class="mini" data-code="{code}" data-mrp="{p["mrp"]}" data-g="{p["grams"]}">
                <img src="{IMG}thumb-{code}.webp" alt="" width="56" height="56" loading="lazy" decoding="async" />
                <div class="mini-txt">
                  <p class="mini-name"><a href="{page(code)}">{e(p["name"])}</a></p>
                  <p class="mini-te"><span lang="te">{mt["te"]}</span> · {mt["tr"]} · {p["grams"]}&nbsp;g</p>
                  <p class="mini-price" data-price translate="no">{price_html(code)}</p>
                </div>
                {acts(code, "mini-acts")}
                {also(code)}
              </li>'''


# ---------- the five places (C) with A's two-line reel supers ----------
PIN = '<g class="mm-pin"><rect x="168.0" y="154.9" width="9" height="9" rx="1.5" transform="rotate(45 172.5 159.4)"/></g>'
CHAPTERS = [
    dict(id="palnadu", n="01", place="Palnadu &amp; Guntur", clips="chillifield,chilliburst,turmeric", poster="chillifield",
         alt="Red chillies drying in long rows on a field, seen from above",
         sup=("Chilli red,", "turmeric gold."),
         fact="Our turmeric and our Sannam and Teja chillies come from Palnadu, where we pack, and from next-door Guntur. Sun-dried, then ground.",
         dots=[(142.6, 149.8), (172.5, 159.4), (191.9, 155.7)], packs=["TURM", "SANN", "TEJA"]),
    dict(id="hills", n="02", place="Araku &amp; Maredumilli hills", clips="hillhills", poster="hillhills",
         alt="Morning mist over green hills and fields",
         sup=("Turmeric", "from the hills."),
         fact="Konda pasupu comes from the Araku and Maredumilli hills of the Eastern Ghats: whole hill turmeric fingers, ground to a fine powder.",
         dots=[(314.0, 50.6), (256.1, 88.4)], packs=["KPAS"]),
    dict(id="cane", n="03", place="Chittoor &amp; Anakapalli", clips="jaggerydark", poster="jaggerydark",
         alt="Dark reddish-brown blocks of cane jaggery on a wooden board",
         sup=("Slow-boiled", "in open pans."),
         fact="Cheruku bellam from the cane belts of Chittoor and Anakapalli. The cane juice is boiled down in open pans until it sets dark.",
         dots=[(125.1, 316.3), (320.4, 83.7)], packs=["CBEL"]),
    dict(id="delta", n="04", place="Godavari delta", clips="palmyra,palmyrasun", poster="palmyra",
         alt="Palmyra palms reflected in a village pond at dawn",
         sup=("Made from", "palmyra sap."),
         fact="Thati bellam is made from the sap of the palmyra, the tall fan palm of the Godavari delta.",
         dots=[(270.4, 141.5), (246.1, 143.5)], packs=["TBEL"]),
    dict(id="coast", n="05", place="Chirala, Bapatla &amp; Vizag coast", clips="cashew,cashewraw", poster="cashew",
         alt="Whole cashew kernels falling in slow motion",
         sup=("Whole kernels", "from the coast."),
         fact="Jeedipappu from the cashew belt along the Andhra coast. Whole kernels, plain and unsalted.",
         dots=[(187.7, 180.8), (193.4, 176.5), (331.1, 83.9)], packs=["CASH"]),
]


def chapter(c):
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="15"/>' for x, y in c["dots"])
    minis = "\n".join(mini(k) for k in c["packs"])
    return f'''          <article class="ch" id="ch-{c["id"]}" data-place="{c["id"]}" aria-labelledby="ch-{c["id"]}-h">
            <div class="vid" data-clips="{c["clips"]}">
              <picture><source media="(min-width: 760px)" srcset="{IMG}p-{c["poster"]}-land.webp" width="1280" height="720" /><img class="poster" src="{IMG}p-{c["poster"]}-port.webp" alt="{c["alt"]}" width="720" height="1280" loading="lazy" decoding="async" /></picture>
              <video muted playsinline preload="none" aria-hidden="true" tabindex="-1" disablepictureinpicture></video>
            </div>
            <svg class="minimap" viewBox="0 0 420 360" aria-hidden="true" focusable="false"><use href="#ap-shape" class="mm-land"/><g class="mm-dots">{dots}</g>{PIN}</svg>
            <div class="ch-copy">
              <p class="ch-place"><span class="ch-n">{c["n"]}</span> {c["place"]}</p>
              <h3 class="ch-super" id="ch-{c["id"]}-h"><span>{c["sup"][0]}</span> <span>{c["sup"][1]}</span></h3>
              <p class="ch-fact">{c["fact"]}</p>
              <ul class="minis" role="list">
{minis}
              </ul>
            </div>
          </article>'''



# ---------- the map (stored in tools/home/: C's projected AP outline + rivers, pack names on the labels) ----------
DEFS = (HOME / "defs.svg.html").read_text(encoding="utf-8").rstrip("\n")
MAP = (HOME / "apmap.svg.html").read_text(encoding="utf-8").rstrip("\n")
SUBS = {"palnadu": "Turmeric · Sannam · Teja", "hills": "Hill turmeric", "cane": "Cane jaggery", "delta": "Palm jaggery", "coast": "Cashew kernels"}
LEGEND = "\n".join(
    f'            <li><a href="#ch-{c["id"]}" tabindex="-1" data-place-link="{c["id"]}"><span class="lg-n">{int(c["n"])}</span>'
    f'<span class="lg-t"><b>{c["place"]}</b><span>{SUBS[c["id"]]}</span></span><span class="lg-go">↓</span></a></li>'
    for c in CHAPTERS)

# ---------- recipes strip (B; facts from tools/recipes/*.json, links checked to exist) ----------
RECIPES = [
    ("bellam-pongali", "Sankranti sweet", "Bellam Pongali", "బెల్లం పొంగలి", ["CBEL", "CASH"], "45 min"),
    ("pasupu-annam", "Lunch-box rice", "Pasupu Annam", "పసుపు అన్నం", ["KPAS", "CASH"], "50 min"),
    ("gongura-pachadi", "Andhra chutney", "Gongura Pachadi", "గోంగూర పచ్చడి", ["TEJA"], "45 min"),
    ("tomato-pappu", "Everyday dal", "Tomato Pappu", "టమాటా పప్పు", ["TURM", "SANN"], "45 min"),
    ("sunnundalu", "Andhra sweet", "Sunnundalu", "సున్నుండలు", ["TBEL"], "40 min"),
    ("jeedipappu-pakodi", "Tea-time snack", "Jeedipappu Pakodi", "జీడిపప్పు పకోడీ", ["CASH", "SANN"], "35 min"),
]
for slug, *_ in RECIPES:
    assert (ROOT / "recipes" / slug / "index.html").exists(), slug


def guides_row():
    """Buyer guides under the recipe rail (SEO audit T8, 11-12-2026: the guides had almost no internal links and two had
    zero impressions). Link text = each guide's H1 (build_guides.GUIDES name), so the language homes reuse the guide
    pages' approved translations."""
    import build_guides as bg  # lazy: build_guides imports build_pages
    items = "\n".join(f'          <li><a href="{UP}learn/{g["slug"]}/">{html.escape(bg.list_name(g), quote=False)}</a></li>'
                      for g in bg.LISTED if (ROOT / "learn" / g["slug"] / "index.html").exists())
    return f'''
      <div class="gd-row">
        <p class="kicker kicker-ink">Guides</p>
        <ul class="gd-list" role="list">
{items}
        </ul>
      </div>'''


HOME_STORIES = ("narasaraopet", "nizamabad-turmeric", "rayalaseema", "nellore")


def stories_row():
    """Four History covers and "All stories" under the packs (24-12-2026). English only, like the History pages: the shape of
    bp.more_shorts_html (class yt-more, translate="no", no nested div), which the language copies leave out."""
    from history_stories import STORIES
    by = {s["slug"]: s for s in STORIES}
    items = "\n".join(f'''<li><a href="/history/{k}/"><img src="/assets/history/{by[k].get("cover", by[k]["parts"][0][0])}.webp" alt="" width="540" height="960" loading="lazy" decoding="async" /><b>{html.escape(by[k]["town"])}</b><span>{len(by[k]["parts"])} reels</span></a></li>''' for k in HOME_STORIES)
    return f'''
<div class="yt-more" translate="no"><h2 class="hr-h">The story of our towns, in short reels</h2><a class="more" href="/history/">All stories <span aria-hidden="true">&rarr;</span></a>
<ul class="hr-row">
{items}
</ul>
</div>
'''


def recipe(r):
    slug, eyebrow, name, te, packs, mins = r
    uses = " + ".join(PACKS[c]["name"] for c in packs)
    thumbs = "".join(f'<img src="{IMG}pouch-{c}.webp" alt="" width="35" height="54" loading="lazy" decoding="async" />' for c in packs)
    return f'''        <li class="rc"><a href="{UP}recipes/{slug}/">
          <span class="rc-k">{eyebrow}</span>
          <h3>{name}</h3>
          <span class="rc-te" lang="te">{te}</span>
          <span class="rc-uses">With {uses}</span>
          <span class="rc-foot"><span class="rc-packs">{thumbs}</span><span class="rc-time">{mins}</span></span>
        </a></li>'''


BRAND_SVG = '''<svg class="brand-mark" viewBox="0 0 48 48" fill="none" aria-hidden="true" focusable="false">
          <circle cx="24" cy="24" r="20.4" stroke="currentColor" stroke-width="1.9"/>
          <path d="M19 34 H29" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>
          <path d="M24 34 V19" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>
          <path d="M24 20C19.741 19.592 16.842 16.137 17.251 11.957C21.438 12.281 24.337 15.735 24 20Z" fill="currentColor"/>
          <path d="M24 18.5C23.663 14.235 26.562 10.78 30.749 10.457C31.158 14.637 28.259 18.092 24 18.5Z" fill="currentColor"/>
        </svg>'''


def vid(clips, poster, alt, cls="vid", extra="", loop=True, lazy=True, eager_hero=False):
    lp = " loop" if loop else ""
    if eager_hero:
        load = ' fetchpriority="high" decoding="async"'
    else:
        load = ' loading="lazy" decoding="async"' if lazy else ' decoding="async"'
    return (f'<div class="{cls}" data-clips="{clips}"{extra}><picture><source media="(min-width: 760px)" srcset="{IMG}p-{poster}-land.webp" width="1280" height="720" />'
            f'<img class="poster" src="{IMG}p-{poster}-port.webp" alt="{alt}" width="720" height="1280"{load} /></picture>'
            f'<video muted playsinline{lp} preload="none" aria-hidden="true" tabindex="-1" disablepictureinpicture></video></div>')


FAQ = [
    ("How fast will it reach me?", "We pack and ship from Narasaraopet on the next working day after you pay (Saturday and Sunday orders ship on Monday). After dispatch it usually takes 2–4 days in Andhra Pradesh and Telangana, 4–7 days in the rest of India, and up to 10 days for the North-East, Himachal Pradesh, Uttarakhand, J&amp;K, Ladakh and the islands. You get the courier name and a tracking link on WhatsApp or by email."),
    ("Is delivery free?", "Yes, on every order, anywhere in India. You never pay more than the MRP printed on the pack, which includes GST. There are no delivery, packing or payment charges."),
    ("How do I pay? Is cash on delivery available?", "Online, on our checkout page, through Razorpay: UPI, debit or credit card, net banking or wallet. Orders here are prepaid, so there is no cash on delivery on our website for now. Our packs are also on Amazon.in, Flipkart, Meesho and JioMart, where that marketplace&rsquo;s own payment options apply."),
    ("What if a pack arrives damaged?", "Send us a photo or video on WhatsApp or by email, ideally within 48 hours of delivery. We send a free replacement or give a full refund, as you prefer."),
    ("Can I order on WhatsApp?", f'Yes, by text or a voice note. We reply with your total at MRP, with free delivery, and a link to pay on our checkout page. <a href="/o?src=web&amp;l=en" target="_blank" rel="nofollow noopener">Order by voice on WhatsApp</a>.'),
]
faq = "\n".join(f"          <details>\n            <summary>{q}</summary>\n            <p>{a}</p>\n          </details>" for q, a in FAQ)


# ---------- pieces carried over from the current index.html ----------
def live(pat, flags=re.S):
    mm = re.search(pat, LIVE, flags)
    if not mm:
        sys.exit(f"build_home: {pat!r} not found in index.html")
    return mm.group(0)


head_meta = live(r'  <meta charset="UTF-8" />.*?<meta name="twitter:card"[^\n]*\n')
head_meta = head_meta.replace('content="width=device-width, initial-scale=1.0"',
                              'content="width=device-width, initial-scale=1.0, viewport-fit=cover"')
jsonld = "".join(re.findall(r'  <script type="application/ld\+json">.*?</script>\n', LIVE, re.S))
if jsonld.count("application/ld+json") != 3:
    sys.exit("build_home: expected the 3 JSON-LD blocks in index.html")
i18n_head = live(r"  <!-- I18N:HEAD -->.*?<!-- /I18N:HEAD -->")
lang_line = live(r"\n      <!--LANG-->.*?<!--/LANG-->").lstrip("\n")
cart_m = re.search(r"\n      <!--CART-->.*?<!--/CART-->", LIVE, re.S)   # absent while CHECKOUT_LIVE is off
voice_m = re.search(r"\n          <!--VOICE-->.*?<!--/VOICE-->", LIVE, re.S)
cart_line = "\n" + cart_m.group(0).lstrip("\n") if cart_m else ""
voice_line = "\n" + voice_m.group(0).lstrip("\n") if voice_m else ""
HERO_SHOP = '<a href="#spices" class="btn btn-primary">Shop our packs</a>'
footer = live(r"  <footer class=\"footer\">.*?</footer>")
if "GRANT DAY" not in footer or "PACK-LINKS:START" not in footer:
    sys.exit("build_home: the footer lost its GRANT DAY comment or PACK-LINKS block")
banner = live(r"<!-- I18N:BANNER -->.*?<!-- /I18N:BANNER -->")


BAR_IDS = ("web9-2026", "sankranti-2027")  # offers with a strip in the offer bar (page markup above)


def check_offer():
    """app.js OFFERS = catalogue.json offers (home.js reads app.js's OFFER; build_pages.check_offer_app_js checks the same),
    and every offer has its strip in the offer bar."""
    bp.check_offer_app_js()
    for o in CAT.get("offers") or []:
        if o["id"] not in BAR_IDS:
            sys.exit(f"build_home: no offer-bar text for offer {o['id']}")


TICKER = ["FSSAI Licensed &middot; Lic. No. 10126999000699", "Free delivery across India", "Never above MRP",
          "Packed in Narasaraopet, Palnadu", "Secure checkout by Razorpay", "Also on Amazon &middot; Flipkart &middot; Meesho &middot; JioMart"]
ticker = "".join(f"<li>{t}</li>" for t in TICKER)
SHOTS = ["Pasupu · Palnadu &amp; Guntur", "Kaaram · Guntur", "Jeedipappu · Chirala &amp; Bapatla",
         "Bellam · Chittoor &amp; Anakapalli", "Thati bellam · Godavari delta"]
ON = ' class="is-on"'
shots = "".join(f'<span{ON if i == 0 else ""}>{s}</span>' for i, s in enumerate(SHOTS))


def ver(name):
    """?v=<content hash> on home.css / home.js: a changed file gets a new URL, so browsers never keep a stale copy
    (GitHub Pages sends max-age=600, and Safari kept the old home.css after the 09-12 sticky-map fix)."""
    return hashlib.sha1((ROOT / name).read_bytes()).hexdigest()[:8]


def render():
    import build_sankranti  # the festival block above the shelf, gone by itself when the Sankranti prices end (02-01-2027)
    check_offer()
    festival = build_sankranti.home_block()
    import build_soon  # the seven 270 g packs that are not on sale yet (02-01-2027); each tile leaves when its pack goes on sale
    soon = build_soon.shelf()
    shelf = "\n".join(shelf_card(i, c) for i, c in enumerate(ORDER))
    chapters = "\n".join(chapter(c) for c in CHAPTERS)
    recipes = "\n".join(recipe(r) for r in RECIPES)
    out = f'''<!DOCTYPE html>
<html lang="en">
<head>
{head_meta}{jsonld}  <!-- Written by tools/build_home.py (12-2026 homepage) from catalogue.json, app.js, marketplaces.json and this file's
       own head, footer and markers. Edit the generator, not this file; prices change in catalogue.json + app.js OFFER only. -->
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link rel="preload" as="image" href="{IMG}p-hero-port.webp" media="(max-width: 759px)" fetchpriority="high" />
  <link rel="preload" as="image" href="{IMG}p-hero-land.webp" media="(min-width: 760px)" fetchpriority="high" />
  <link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&amp;family=Inter:wght@400;500;600;700&amp;display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/styles.css" />
  <link rel="stylesheet" href="/home.css?v={ver('home.css')}" />
{bp.ICON_LINKS}
  <script src="/home.js?v={ver('home.js')}" defer></script>
{i18n_head}
</head>
<body class="m-home">
{DEFS}
  <a class="skip" href="#spices">Skip to the 7 packs</a>
  <p class="offerbar" data-offer-bar><span data-offer-off>Free delivery across India &middot; Never above MRP</span><span data-offer-on="web9-2026" hidden><b>Website offer</b> &middot; {{pct}}% off {{n}} packs till {{until}}<span class="ob-tail"> &middot; Free delivery</span></span><span data-offer-on="sankranti-2027" hidden><b>{e(bp.SANKRANTI_BAR)}</b> &middot; {{from}} &ndash; {{until}}<span data-offer-tip hidden> &middot; {e(bp.SANKRANTI_ORDER_BY)}</span></span></p>

  <header class="hdr" id="top">
    <div class="hdr-in">
      <a href="#top" class="brand" aria-label="1acrefarms home">
        {BRAND_SVG}
        <span class="brand-name"><span class="one">1</span>acrefarms<span class="tm">&trade;</span></span>
      </a>
      <details class="menu"><summary aria-label="Menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" aria-hidden="true"><path class="m-open" d="M4 7h16M4 12h16M4 17h16"/><path class="m-shut" d="M6 6l12 12M18 6L6 18"/></svg></summary></details>
      <nav class="hdr-nav" aria-label="Main">
        <a href="#spices">Packs</a>
        <a href="#story">Places</a>
        <a href="#kitchen">Ammamma&rsquo;s kitchen</a>
        <a href="{UP}recipes/">Recipes</a>
        <a href="{UP}learn/">Guides</a>
        <a href="{UP}history/">History</a>
      </nav>
      <div class="hdr-tools">
        <div class="hdr-cta">
          {HERO_SHOP}{voice_line}
        </div>
{lang_line}{cart_line}
      </div>
    </div>
  </header>

  <main id="main" data-tpl-save="Save {{amt}}" data-tpl-offer="Offer price" data-tpl-offer-sankranti-2027="{e(bp.SANKRANTI_LABEL)}" data-tpl-prior="{e(bp.PRIOR_LABEL)} {{amt}}">
    <section class="cine" aria-labelledby="cine-h1">
      {vid("hero", "hero", "Turmeric powder, red chilli, cashews, dark jaggery and palmyra palms in a short loop", cls="vid", extra=" data-hero", eager_hero=True)}
      <div class="reel" aria-hidden="true">
        <div class="reel-bars"><i><b></b></i><i><b></b></i><i><b></b></i><i><b></b></i><i><b></b></i></div>
        <p class="reel-tag"><span class="reel-dot"></span><span class="reel-shots">{shots}</span></p>
      </div>
      <div class="cine-copy">
        <p class="motto" translate="no">Let the soil <em>breathe</em> again.</p>
        <h1 class="cine-h1" id="cine-h1">Turmeric, chilli, jaggery &amp; cashew from Andhra Pradesh. 7&nbsp;packs of 540&nbsp;g, packed in Narasaraopet.</h1>
      </div>
    </section>

    <section class="shelf" id="spices" aria-labelledby="shelf-h">{festival}
      <div class="shelf-head">
        <h2 id="shelf-h">All 7 packs <span aria-hidden="true">&middot;</span> <span class="fd">Free delivery</span></h2>
        <p class="shelf-note" aria-hidden="true"><span class="sn-g">540 g each &middot; </span>swipe <span class="arr">&rarr;</span></p>
      </div>
      <ul class="rail" role="list">
{shelf}
      </ul>
    </section>
{soon}
    <div class="ticker" role="region" aria-label="Facts about ordering from 1acrefarms">
      <div class="ticker-track">
        <ul class="ticker-set" role="list">{ticker}</ul>
        <ul class="ticker-set" role="list" aria-hidden="true">{ticker}</ul>
      </div>
    </div>

{stories_row()}
    <section class="places" id="story" aria-labelledby="places-h">
      <div class="places-in">
        <div class="map-col">
          <div class="map-sticky">
            <p class="kicker">Where it comes from</p>
            <h2 id="places-h">Every pack has a&nbsp;place.</h2>
            <p class="lede">Our seven 540 g packs. Five places. <em>One state.</em> All seven are packed in Narasaraopet, Palnadu.</p>
            <figure class="apmap" translate="no" dir="ltr">
{MAP}
            </figure>
            <ol class="legend" role="list" aria-hidden="true">
{LEGEND}
            </ol>
            <p class="fine">The films are representative footage of each region.</p>
          </div>
        </div>
        <div class="chapters">
{chapters}
        </div>
      </div>
    </section>

    <section class="kitchen" id="kitchen" aria-labelledby="kitchen-h">
      <div class="kitchen-in">
        <figure class="kitchen-hero">
          <picture><source media="(min-width: 760px)" srcset="{IMG}ammamma-fire-land.webp" width="1620" height="1080" /><img src="{IMG}ammamma-fire-port.webp" alt="Hands feeding firewood into a clay stove under a steel pot, lit only by the fire" width="1200" height="960" loading="lazy" decoding="async" /></picture>
          <span class="kh-fire" aria-hidden="true"></span>
        </figure>
        <div class="kitchen-copy">
          <h2 class="kicker" id="kitchen-h">Ammamma&rsquo;s kitchen <span aria-hidden="true">&middot;</span> <span lang="te">అమ్మమ్మ వంటిల్లు</span></h2>
          <p class="kitchen-lines">
            <span>The kattela poyyi, lit before dawn.</span>
            <span>The steel dabba on the shelf.</span>
            <span>A pinch of pasupu in the pappu.</span>
            <span>Bellam pongali on a banana leaf.</span>
            <span>A diya lit before we ate.</span>
          </p>
          <div class="kitchen-reels">
            <div class="vid kr"><img class="poster" src="{IMG}t-dabba-np1.webp" alt="A steel masala dabba seen from above, its spice cups open, on a wooden table" width="480" height="600" loading="lazy" decoding="async" /></div>
            {vid("kitchenleaf", "kitchenleaf", "A meal served on a banana leaf", cls="vid kr")}
            {vid("diya", "diya", "A clay diya being lit", cls="vid kr kr-diya", extra=" data-phone-still")}
          </div>
          <a class="kitchen-cta" href="#recipes">Cook it again <span aria-hidden="true">&darr;</span></a>
        </div>
      </div>
    </section>

    <section class="cook" id="recipes" aria-labelledby="cook-h">
      <div class="cook-head">
        <div>
          <p class="kicker kicker-ink">Recipes</p>
          <h2 id="cook-h">Cook it again.</h2>
        </div>
        <a class="more" href="{UP}recipes/">All recipes <span aria-hidden="true">&rarr;</span></a>
      </div>
      <ul class="rc-rail" role="list">
{recipes}
      </ul>{guides_row()}
    </section>

    <section class="plain" id="facts" aria-labelledby="plain-h">
      <div class="plain-in">
        <p class="kicker kicker-ink">Who you are buying from</p>
        <h2 id="plain-h">Plain facts.</h2>
        <ul class="plain-grid" role="list">
          <li><img class="pf-logo" src="{UP}assets/fssai-logo.svg" alt="FSSAI logo" width="56" height="28" loading="lazy" /><h3>FSSAI Licensed</h3><p>Lic. No. 10126999000699</p></li>
          <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 10l2-6h14l2 6"/><path d="M4 10v10h16V10"/><path d="M3 10h18"/><path d="M10 20v-5h4v5"/></svg><h3>Packed in Narasaraopet</h3><p>Shop 7, Ponnapati&rsquo;s Hi Street, Narasaraopet. Walk in Mon&ndash;Sat, 9 am&ndash;7 pm.</p></li>
          <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7h11v9H3z"/><path d="M14 10h4l3 3v3h-7z"/><circle cx="7" cy="17.5" r="1.6"/><circle cx="17" cy="17.5" r="1.6"/></svg><h3>Free delivery</h3><p>On every order, anywhere in India.</p></li>
          <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12.5 12.5 4H20v7.5L11.5 20z"/><circle cx="16" cy="8" r="1.4"/></svg><h3>Never above MRP</h3><p>The MRP printed on the pack includes GST. You never pay more.</p></li>
          <li><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="10" width="16" height="11" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/><circle cx="12" cy="15.5" r="1.4"/></svg><h3>Secure checkout by Razorpay</h3><p>UPI, debit or credit card, net banking or wallet.</p></li>
          <li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16l-1.5 12.5a1.5 1.5 0 0 1-1.5 1.5H7a1.5 1.5 0 0 1-1.5-1.5z"/><path d="M9 7a3 3 0 0 1 6 0"/></svg><h3>Also on marketplaces</h3><p><a href="https://www.amazon.in/stores/page/50DF04FC-8BF5-4F2F-97C2-371C2DEB0A29" target="_blank" rel="noopener">Our Amazon.in store</a>, Flipkart, Meesho and JioMart.</p></li>
        </ul>
      </div>
    </section>

    <section class="faq" id="faq" aria-labelledby="faq-h">
      <div class="faq-in">
        <div class="faq-head">
          <p class="kicker kicker-ink">Delivery &amp; payment</p>
          <h2 id="faq-h">Before you order.</h2>
          <p class="faq-lede">Buy now opens our checkout with that pack in your cart. Add more packs with <span class="plus" aria-hidden="true">+</span><span class="vh">the plus button</span> and pay once.</p>
        </div>
        <div class="faq-list">
{faq}
          <p class="faq-more"><a href="{UP}policies.html#shipping">Shipping, returns and refunds in full</a></p>
        </div>
      </div>
    </section>
  </main>{bp.OFFER_JS if festival else ""}

{footer}

  <div class="buybar" id="buybar" aria-hidden="true" inert>
    <a class="bb-shop" href="#spices"><span aria-hidden="true">&uarr;</span> All 7 packs</a>
    <a class="bb-cart" href="{UP}checkout/">Cart <span class="cart-count" data-cart-count hidden></span></a>
  </div>

  <script src="/app.js"></script>
{banner}
</body>
</html>
'''
    if out.count(HERO_SHOP) != 1:
        sys.exit("build_home: HERO_SHOP must appear exactly once (build_checkout puts VOICE after it)")
    if "\n      <!--LANG-->" not in out:
        sys.exit("build_home: the LANG marker must sit at 6 spaces")
    return out


# ---------- checks (tools/build_pages.py calls check() after the whole build) ----------
CLAIMS = re.compile(r"\b(natural|pure|100%|no added|traditional|chemical[- ]free|organic|healthy|authentic|premium|fresh|"
                    r"unrefined|unpolished|single[- ]origin|home[- ]made)\b", re.I)
PALE = re.compile(r"caneboil|jaggerymelt|canefield")


def visible_text(s):
    s = re.sub(r"<(script|style)\b.*?</\1>", " ", s, flags=re.S)
    s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", s))


def check(src=None):
    src = INDEX.read_text(encoding="utf-8") if src is None else src
    problems = []
    body = src[src.index("<body"):]
    hit = CLAIMS.search(visible_text(body))
    if hit:
        problems.append(f"claim word on the homepage: {hit.group(0)!r}")
    for code, mrp in re.findall(r'data-code="([A-Z]{4})" data-mrp="(\d+)"', src):
        if code not in PACKS or int(mrp) != PACKS[code]["mrp"]:
            problems.append(f"{code} data-mrp {mrp} differs from catalogue.json")
    for slug in re.findall(r'<li class="pk" id="([a-z0-9-]+)"', src):
        if slug not in {p["slug"] for p in PACKS.values()}:
            problems.append(f"shelf card id {slug} is not a catalogue slug")
    if len(re.findall(r'<li class="pk" id=', src)) != len(PACKS):
        problems.append("the shelf does not show every catalogue pack")
    if "FSSAI Lic. No. 10126999000699" not in src:
        problems.append("FSSAI licence line missing")
    # The head (meta/og description, LocalBusiness description) is hand-kept in index.html and says "Order at
    # 1acrefarms.co.in with free delivery" (website first, 11-12-2026): only true while direct orders are open.
    if "Order at 1acrefarms.co.in" in src[:src.index("<body")] and not bp.CHECKOUT_LIVE:
        problems.append("the head says 'Order at 1acrefarms.co.in' but CHECKOUT_LIVE is off: edit index.html's head")
    if PALE.search(src) or PALE.search((ROOT / "home.js").read_text(encoding="utf-8")):
        problems.append("pale-jaggery / Punjab cane clip referenced (dark jaggery only)")
    for need in ('id="spices"', 'id="story"', 'id="footerWhatsapp"', 'id="year"', '<script src="/app.js"></script>'):
        if need not in src:
            problems.append(f"missing {need}")
    for ref in set(re.findall(r'(?:src|srcset|href)="(/assets/home/[^"]+)"', src)):
        if not (ROOT / ref.lstrip("/")).exists():
            problems.append(f"missing file {ref}")
    js = (ROOT / "home.js").read_text(encoding="utf-8")
    kit = re.search(r'var KIT = "([^"]+)"', js).group(1)
    for clips in set(re.findall(r'data-clips="([^"]+)"', src)):
        for clip in clips.split(","):
            for o in ("port", "land"):
                if not (ROOT / kit.lstrip("/") / f"{clip}_{o}.mp4").exists():
                    problems.append(f"missing loop {kit}{clip}_{o}.mp4")
    if problems:
        sys.exit("build_home check: " + "; ".join(problems))
    print("homepage check: OK (claims, MRPs, slugs, licence, dark jaggery, ids, files)")


def write():
    out = render()
    INDEX.write_text(out, encoding="utf-8")
    print("wrote index.html (homepage)", len(out.encode()), "bytes")


if __name__ == "__main__":
    write()
    check()
