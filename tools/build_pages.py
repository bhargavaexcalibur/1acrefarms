#!/usr/bin/env python3
"""Build one static page per pack (/turmeric-powder/ etc.) and refresh sitemap.xml.

Why: the shop on index.html is drawn by app.js, so Google sees one page and ranks us only for
"1acrefarms". A crawlable page per pack, with its Telugu/Hindi names, origin, price and Product
structured data, lets people find us for "konda pasupu", "thati bellam", "palm jaggery" and so on.
Every Telugu name on the site has its Sanskrit name (sa) beside it, after the Hindi (Bhargava
05-11-2026: "wherever there is Telugu there should be Sanskrit"); the names were blind back-checked.

Facts come from app.js (names, origins, MRPs, shelf life, PACK_FACTS nutrition) and from the
approved social copy (Telugu/Hindi lines). Plain facts only: no claim words, no health claims.

Run from the repo root:  python3 tools/build_pages.py
Packs with live_from in the future are skipped until that date (IST), so re-running on or after
31 Oct 2026 adds the chilli and cashew pages by itself. Also rewrites the PACK-LINKS block in
index.html so the homepage links to every live page in plain HTML.

The same run also rebuilds the recipe pages (/recipes/ and /recipes/<slug>/) through
tools/build_recipes.py, and the buyer guides (/learn/ and /learn/<slug>/) through tools/build_guides.py.
Both reuse this file's header, footer and head links, and list their pages in sitemap.xml. So one
command regenerates the whole crawlable layer:  python3 tools/build_pages.py

Direct orders on this website: ONE switch, CHECKOUT_LIVE below (False = Amazon.in only, byte-identical to before).
The same run writes the checkout page /checkout/ (tools/build_checkout.py, hidden while the switch is off) and keeps
app.js, styles.css, index.html and policies.html in step with the switch. What can be ordered and at what price:
checkout-worker/src/catalogue.json. Switching on: python3 tools/switch_on.py (dry run first).
"""
import datetime as dt
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://1acrefarms.co.in"
WA = "917899929779"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
TODAY = dt.datetime.now(IST).date()

MAKER = {
    "mfd": "Manufactured &amp; Marketed By",
    "packed": "Packed &amp; Marketed By",
}
ADDRESS = ("1acrefarms, Flat No. 202, Prudhvi Exotica, D.No. 13-1-375/7/A, Srinivasa Nagar, "
           "Narasaraopet, Palnadu Dist., A.P. 522601")
# Footer addresses (Bhargava 09-11-2026: "lets keep adding both places wherever possible"): the walk-in shop
# (Shop 7, as on Justdial) and the registered office, each labelled. Never the flat/door number here.
# ADDRESS above is the maker address printed on the pouch ("Pack details") and stays as printed.
# build_i18n.address_line() puts in the translated labels (ui.addr_*); the addresses stay in English.
SHOP_ADDRESS = ("Shop No. 7, Ground Floor, Ponnapati&rsquo;s Hi Street, Opp. NSP Office, Near PWD Colony, "
                "Narasaraopet, Andhra Pradesh 522601")
OFFICE_ADDRESS = "Srinivasa Nagar 1st Line, Narasaraopet, Andhra Pradesh 522601"
ADDR_LABELS = {"shop": "Shop (walk in)", "hours": "Mon-Sat 9 am-7 pm", "office": "Registered office"}


def footer_addr(lab=None, en=lambda s: s):
    """The footer's two addresses; lab: the labels (English by default), en: wraps each English address."""
    lab = lab or ADDR_LABELS
    return (f'    <p class="footer-addr"><b>{lab["shop"]}:</b> {en(SHOP_ADDRESS)} &middot; '
            f'<span class="addr-hours">{lab["hours"]}</span><br>'
            f'<b>{lab["office"]}:</b> {en(OFFICE_ADDRESS)}</p>\n')


FOOTER_ADDR = footer_addr()

# FSSAI. FSSAI_REG is the packing unit's registration, printed on every pouch beside the FSSAI logo (the logo file is
# a byte copy of print/fssai-logo-official.svg, the mark on the pouch; never the PLACEHOLDER png).
# FSSAI_ECOM_LIC is the FSSAI Central licence for our own e-commerce sales. It stays EMPTY until FoSCoS shows the
# licence GRANTED; then it holds the real 14-digit number only. Never a placeholder, "applied for" or a made-up number:
# while it is empty nothing about it renders anywhere. Once set, it renders one line after Pack details on every
# product page (English and the 22 languages) and a labelled entry in the footer base, kept apart from
# "FSSAI Reg. No. (packing unit)". index.html and policies.html are hand-written: add it there by hand (see the
# GRANT DAY comments in both); main() stops the build until both carry the number.
FSSAI_REG = "20126161000590"
FSSAI_ECOM_LIC = "10126999000699"
FSSAI_ECOM_LIC_LABEL = "FSSAI Lic. No."  # final wording is set on grant day
# Owner's dated decision (Bhargava, 11-11-2026, typed to Shiva and confirmed to the SEO & Web session) to open direct
# orders BEFORE the Central licence is granted (filing 14-11). It only lets CHECKOUT_LIVE = True build without
# FSSAI_ECOM_LIC; pages keep showing "FSSAI Reg. No. 20126161000590" alone until the licence number is set. The Worker
# needs the same date in wrangler.toml [vars] PRE_GRANT_OWNER_GO. Empty it once the licence is granted and set.
PRE_GRANT_OWNER_GO = ""
if PRE_GRANT_OWNER_GO and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", PRE_GRANT_OWNER_GO):
    sys.exit(f"PRE_GRANT_OWNER_GO must be empty or YYYY-MM-DD, not {PRE_GRANT_OWNER_GO!r}")
if FSSAI_ECOM_LIC and not re.fullmatch(r"\d{14}", FSSAI_ECOM_LIC):
    sys.exit(f"FSSAI_ECOM_LIC must be empty or exactly 14 digits (the granted licence number), not {FSSAI_ECOM_LIC!r}")
FSSAI_LOGO = '<img class="fssai-logo" src="/assets/fssai-logo.svg" alt="FSSAI logo" width="41" height="20" />'
FSSAI_ROW = f"<dt>FSSAI</dt><dd>{FSSAI_LOGO} Reg. No. {FSSAI_REG}</dd>"
# The veg mark printed top right on every pouch (FSS Labelling & Display reg 5(4)): green square outline with a filled
# green circle. Shown in Pack details because FSS reg 4(2) wants the label's mandatory information in front of a buyer
# BEFORE an e-commerce or direct sale (ChittaGupta, docs/compliance/2026-11-19_voice-order-QR-sticker_on-printed-pouches.md
# item 8; Shiva 19-11). All 7 packs are plant foods; the language pages keep this block in English, as printed.
VEG_MARK = ('<svg class="veg-mark" viewBox="0 0 20 20" width="18" height="18" role="img" aria-label="Vegetarian">'
            '<title>Vegetarian</title><rect x="1" y="1" width="18" height="18" fill="#fff" stroke="#008000" stroke-width="2"/>'
            '<circle cx="10" cy="10" r="5" fill="#008000"/></svg>')
VEG_ROW = f"<dt>Veg mark</dt><dd>{VEG_MARK} Vegetarian</dd>"


def ecom_lic_line():
    """The e-commerce licence line after Pack details; nothing at all until FSSAI_ECOM_LIC is set."""
    return f'\n        <p class="pdp-lic">{FSSAI_ECOM_LIC_LABEL} {FSSAI_ECOM_LIC}</p>' if FSSAI_ECOM_LIC else ""


# =====================================================================================================================
# DIRECT ORDERS ON THIS WEBSITE: ONE SWITCH.
#   CHECKOUT_LIVE = False  Amazon.in only, exactly as before: every page is byte-identical to the Amazon-only build.
#                          The checkout page /checkout/ is still written, but hidden (noindex, not in sitemap.xml,
#                          linked from nowhere), so it can be tried against the TEST Worker.
#   CHECKOUT_LIVE = True   ONLY on the day the FSSAI Central licence is granted (with the E-commerce kind of business),
#                          and ONLY through tools/switch_on.py, which checks every gate first and then flips this line.
#                          Each pack sold here (checkout-worker/src/catalogue.json "sellable") gets "Add to cart" and
#                          "Buy now" beside its Amazon.in button, "MRP / incl. of all taxes / Free delivery on orders
#                          placed with us" and the direct-order terms; every page header gets a cart link with the item
#                          count; the home cards (app.js) get Add to cart; policies.html says direct orders are open;
#                          /checkout/ becomes indexable and goes into sitemap.xml. Amazon.in stays on every page.
#   main() refuses True while both FSSAI_ECOM_LIC and PRE_GRANT_OWNER_GO are empty. Rollback = False, run this build, push (and in the Worker,
#   GATEWAY_ORDER = "none"): see docs/marketing/checkout-plan/switch-on-runbook.md.
CHECKOUT_LIVE = True

# What can be ordered here and at what price: ONE file, shared with the checkout Worker and the checkout page.
CATALOGUE_JSON = ROOT / "checkout-worker" / "src" / "catalogue.json"


def load_catalogue():
    """{code: row} from checkout-worker/src/catalogue.json; stops the build on a malformed row (the same rules as
    catalogueProblems() in checkout-worker/src/pricing.js)."""
    if not CATALOGUE_JSON.exists():
        sys.exit("checkout-worker/src/catalogue.json is missing")
    rows = json.loads(CATALOGUE_JSON.read_text(encoding="utf-8")).get("packs") or []
    bad, out = [], {}
    for r in rows:
        code = r.get("code", "")
        ok = (re.fullmatch(r"[A-Z]{4}", code) and code not in out and r.get("sku") == f"1AF-{code}-0540"
              and r.get("grams") == 540 and isinstance(r.get("mrp"), int) and not isinstance(r.get("mrp"), bool)
              and r["mrp"] > 0 and re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", r.get("slug", ""))
              and str(r.get("name", "")).strip() and re.fullmatch(r"(\d{8})?", r.get("hsn", "x"))
              and re.fullmatch(r"[a-z0-9-]+\.jpg", r.get("image", "")) and isinstance(r.get("sellable"), bool))
        if not ok:
            bad.append(code or "?")
        out[code] = r
    if bad or not out:
        sys.exit(f"checkout-worker/src/catalogue.json: malformed pack row(s): {', '.join(bad) or 'no packs'}")
    return out


CATALOGUE = load_catalogue()


def direct(p):
    """True when this pack can be ordered on this website right now (the switch is on and the pack is sellable)."""
    return CHECKOUT_LIVE and CATALOGUE.get(p["code"], {}).get("sellable") is True


# WEBSITE OFFERS (catalogue.json "offers": a dated list; the Worker charges them, src/pricing.js, same file).
#   web9-2026       25-11 to 24-12-2026, Bhargava 25-11 via Shiva: "go 9%, except the cane jaggery".
#   sankranti-2027  01-01 to 17-01-2027, Bhargava 10-12-2026: "lets do price cuts for Sankranthi".
# A page carries one price block per offer that has not ended (plus the MRP block), each marked with its dates; OFFER_JS
# shows the one that runs now, so the pages switch at midnight IST by themselves, with no rebuild. Without JavaScript the
# block that ran at build time shows. A build after an offer's end drops its markup.
# PRIOR PRICE (E-Commerce (Amendment) Rules 2026, r.4(13), in force 01-01-2027): an announced price cut shows the prior
# price = the lowest price in the 30 days before the announcement. Offers from then on carry "prior" per pack; the Worker
# tests and check_offers() recompute it from the list. Such an offer is shown as "Sankranti price / Lowest price in the
# last 30 days / MRP" (MRP not struck, no "% off", no "Save" against the MRP).
OFFER_DOCS = json.loads(CATALOGUE_JSON.read_text(encoding="utf-8")).get("offers") or []
BUILD_NOW = dt.datetime.now(dt.timezone.utc)
PRIOR_RULE_FROM = dt.datetime.fromisoformat("2027-01-01T00:00:00+05:30")

OFFER_LABEL = "Website offer"
# Sankranti 2027. These pages say "Sankranti price / Lowest price in the 30 days before 1 Jan / MRP", never "% off" (playbook
# 8.3). The label names the date (ChittaGupta 10-12): from 2 Jan the literal "last 30 days" would include the 405 days,
# while the rule's prior price is the lowest of the 30 days before the announcement. check_offers() stops the build if an
# offer with a prior price starts on another day, so the label is updated with it.
PRIOR_LABEL = "Lowest price in the 30 days before 1 Jan"
PRIOR_LABEL_START = "2027-01-01"
SANKRANTI_LABEL = "Sankranti price"
SANKRANTI_BAR = "Sankranti prices on this website"
# "by", not "before", and not everywhere (02-01-2027): an order on 6 January ships on the 7th and takes 4-7 days outside Andhra
# Pradesh and Telangana, so it can come on the 14th itself; the North-East, hill states and islands take up to 10 days.
SANKRANTI_ORDER_BY = "Order by Wed 6 Jan for delivery by Bhogi (14 Jan) in most of India"
# 7 and 8 January only: Andhra Pradesh and Telangana take 2-4 days, so an order on Friday 8 January still comes by the 13th
# (run through the checkout's own delivery dates by Shiva, 02-01-2027); "most of", because nobody has figures for villages in
# the festival rush (Shani). It holds only if parcels leave on Saturday 9 January. From 9 January no page names Bhogi.
SANKRANTI_ORDER_BY_AP = "Order by Fri 8 Jan for delivery before Bhogi (14 Jan) in most of Andhra Pradesh and Telangana"
# How each offer is shown (prices live in catalogue.json; words live here). label/prior/tip = (i18n key, English).
# strike = the MRP shown struck through (only before the prior-price rule); tip_until = the tip's own end (exclusive).
OFFER_SHOW = {
    "web9-2026": {"label": ("ui.offer", OFFER_LABEL), "strike": True},
    "sankranti-2027": {"label": ("ui.offer_sankranti", SANKRANTI_LABEL), "prior": ("ui.prior_30", PRIOR_LABEL),
                       "tip": ("ui.sankranti_order_by", SANKRANTI_ORDER_BY), "tip_until": "2027-01-07T00:00:00+05:30",
                       "tip2": ("ui.sankranti_order_by_ap", SANKRANTI_ORDER_BY_AP), "tip2_until": "2027-01-09T00:00:00+05:30",
                       "bar": ("ui.sankranti_bar", SANKRANTI_BAR), "strike": False},
}


def _win(o):
    return dt.datetime.fromisoformat(o["start"]), dt.datetime.fromisoformat(o["end"])


def lowest_before(code, start):
    """The lowest price of `code` on this website in the 30 days before `start` (offers list + MRP): the prior price."""
    low = CATALOGUE[code]["mrp"]
    for o in OFFER_DOCS:
        s, e = _win(o)
        price = (o.get("prices") or {}).get(code)
        if s < start and e > start - dt.timedelta(days=30) and isinstance(price, int) and price < low:
            low = price
    return low


def check_offers():
    """Every offer: words in OFFER_SHOW, prices below MRP / Rule of Nine / never CBEL, no overlaps, and (from 01-01-2027)
    a prior price = the 30-day lowest. The Worker refuses the same things (offerProblems); this stops the site build too."""
    spans = []
    for o in OFFER_DOCS:
        oid = o.get("id")
        if oid not in OFFER_SHOW:
            sys.exit(f"catalogue.json offer {oid!r} has no words in build_pages.OFFER_SHOW")
        s, e = _win(o)
        if not s < e:
            sys.exit(f"offer {oid}: start must be before end")
        spans.append((s, e, oid))
        prices, prior = o.get("prices") or {}, o.get("prior")
        for code, price in prices.items():
            mrp = CATALOGUE.get(code, {}).get("mrp")
            if code == "CBEL" or not isinstance(price, int) or not mrp or not 0 < price < mrp or price % 9:
                sys.exit(f"offer {oid}: {code} {price} breaks the rules (below MRP, Rule of Nine, never CBEL)")
        if s >= PRIOR_RULE_FROM or prior is not None:
            if not isinstance(prior, dict) or set(prior) != set(prices):
                sys.exit(f"offer {oid}: 'prior' (30-day lowest price) must name every pack in 'prices' (r.4(13))")
            for code, was in prior.items():
                if was != lowest_before(code, s) or not prices[code] < was:
                    sys.exit(f"offer {oid}: prior {code} {was} != 30-day lowest {lowest_before(code, s)} (or not above the offer price)")
            if s.date().isoformat() != PRIOR_LABEL_START:
                sys.exit(f"offer {oid} starts {s.date()}: PRIOR_LABEL names {PRIOR_LABEL_START}; update the label (+ ui.prior_30, co.packPrior)")
            if OFFER_SHOW[oid].get("strike") or "prior" not in OFFER_SHOW[oid]:
                sys.exit(f"offer {oid}: from 01-01-2027 an offer shows the prior price, not a struck MRP")
    spans.sort()
    for (s1, e1, a), (s2, e2, b) in zip(spans, spans[1:]):
        if s2 < e1:
            sys.exit(f"offers {a} and {b} overlap")


def check_offer_app_js():
    """app.js's OFFERS (home page, cart) must equal catalogue.json's offers (what the Worker charges)."""
    src = (ROOT / "app.js").read_text(encoding="utf-8")
    for o in OFFER_DOCS:
        m = re.search(r'\{\s*id: "' + re.escape(o["id"]) + r'",(.*?)\n  \}', src.split("const OFFERS = [", 1)[-1], re.S)
        if not m:
            sys.exit(f"app.js OFFERS has no entry for {o['id']}")
        body = m.group(1)
        for key in ("prices", "prior"):
            got_m = re.search(key + r': \{(.*?)\}', body, re.S)
            got = {k: int(v) for k, v in re.findall(r'"([A-Z]{4})@540": (\d+)', got_m.group(1))} if got_m else None
            if got != o.get(key):
                sys.exit(f"app.js OFFERS {o['id']} {key} {got} differ from catalogue.json {o.get(key)}")
        for key in ("start", "end"):
            if f'Date.parse("{o[key]}")' not in body:
                sys.exit(f"app.js OFFERS {o['id']} {key} differs from catalogue.json {o[key]}")
    block = re.search(r"^const OFFERS = \[(.*?)^\];", src, re.S | re.M)
    ids = re.findall(r'^\s*\{\s*id: "([\w-]+)"', block.group(1), re.M) if block else []
    if sorted(ids) != sorted(o["id"] for o in OFFER_DOCS):
        sys.exit(f"app.js OFFERS ids {ids} differ from catalogue.json")


def offer_states(p):
    """[(offer, price, prior)] for every offer that has not ended at build time and covers this pack (sold here)."""
    if not direct(p):
        return []
    out = []
    for o in OFFER_DOCS:
        s, e = _win(o)
        price = (o.get("prices") or {}).get(p["code"])
        if price is None or BUILD_NOW >= e:
            continue
        out.append((o, price, (o.get("prior") or {}).get(p["code"])))
    return out


def running(o):
    s, e = _win(o)
    return s <= BUILD_NOW < e


def offer_price(p):
    """The offer price (rupees) if a website offer runs at build time and covers this pack (sold here), else None."""
    return next((price for o, price, _ in offer_states(p) if running(o)), None)


def offer_window(p=None):
    """(start, end) of the offer running at build time (for this pack, if given), or None."""
    for o in OFFER_DOCS:
        if running(o) and (p is None or p["code"] in (o.get("prices") or {})):
            return _win(o)
    return None


def offer_dates(o):
    """'25-11-2026 – 24-12-2026' (the last day shown = the day before the exclusive end)."""
    s, e = _win(o)
    last = (e - dt.timedelta(seconds=1)).astimezone(e.tzinfo)
    return f"{s.strftime('%d-%m-%Y')} – {last.strftime('%d-%m-%Y')}"


def when(start, end):
    return f' data-from="{start}" data-to="{end}"'


# One small script per page: shows each dated block (data-from/data-to) only inside its dates and the MRP block only when
# no offer block of its group shows. ?offerpreview=<offer id> shows that offer as on its first day (checking only).
# It runs where it stands and again at DOMContentLoaded, so pack cards further down the page switch too.
OFFER_JS = ("<script>(function(){var f=function(){var n=Date.now(),m=location.search.match(/[?&]offerpreview=([\\w-]+)/),d=document;"
            "if(m){var a=d.querySelector('[data-offer=\"'+m[1]+'\"]');if(a)n=Date.parse(a.getAttribute('data-from'));}"
            "var on=function(e){return n>=Date.parse(e.getAttribute('data-from'))&&n<Date.parse(e.getAttribute('data-to'));};"
            "d.querySelectorAll('.price-states').forEach(function(g){var any=false;"
            "g.querySelectorAll('[data-offer]').forEach(function(e){var v=on(e);e.hidden=!v;any=any||v;});"
            "g.querySelectorAll('.mrp-only').forEach(function(e){e.hidden=any;});"
            "g.querySelectorAll('[data-when]').forEach(function(e){e.hidden=!on(e);});});};f();"
            "document.addEventListener('DOMContentLoaded',f);})();</script>")


def offer_js():
    return OFFER_JS


def _txt(o, part, words=None):
    """English (or the translated `words[key]`) for one part of how an offer is shown."""
    spec = OFFER_SHOW[o["id"]].get(part)
    if not spec:
        return ""
    key, en_text = spec
    return (words or {}).get(key) or en_text


def tips(o):
    """The dated lines of one offer that are not over yet: [(part, from, until, showing now)], one after the other."""
    show, start, rows = OFFER_SHOW[o["id"]], o["start"], []
    for part in ("tip", "tip2"):
        if show.get(part):
            until = show[part + "_until"]
            if BUILD_NOW < dt.datetime.fromisoformat(until):
                rows.append((part, start, until, dt.datetime.fromisoformat(start) <= BUILD_NOW))
            start = until
    return rows


def order_by_lines(p, words=None, wrap=lambda t: t):
    """The dated "order by" lines of a running offer for a pack that is not in the offer (cane jaggery, the ariselu pack, keeps
    its MRP): the dates are about delivery, not price, so its page needs them too (02-01-2027). "" when there is nothing to say."""
    if not direct(p):
        return ""
    out = "".join(f'\n        <p class="offer-tip" data-when{when(a, b)}{"" if now else " hidden"}>{wrap(_txt(o, part, words))}</p>'
                  for o in OFFER_DOCS if BUILD_NOW < _win(o)[1] for part, a, b, now in tips(o)
                  if part == "tip" or words is None or OFFER_SHOW[o["id"]][part][0] in words)
    return f'\n        <div class="price-states">{out}\n        </div>{OFFER_JS}' if out else ""


def offer_price_block(p, mrp_html, upp_for, words=None, wrap=lambda t: t):
    """The price block of a pack page: one dated block per offer not yet ended + the MRP block (mrp_html), in a
    .price-states group switched by OFFER_JS. upp_for(price) = the per-gram line; words = translated strings by key;
    wrap(text) = how a translated string is marked up (build_i18n passes its lang wrapper)."""
    states = offer_states(p)
    if not states:
        return mrp_html + order_by_lines(p, words, wrap)
    shown_offer = any(running(o) for o, _, _ in states)
    out = ['\n        <div class="price-states">']
    for o, price, prior in states:
        show = OFFER_SHOW[o["id"]]
        hid = "" if running(o) else " hidden"
        label = wrap(_txt(o, "label", words))
        dates = f'<span lang="en" dir="ltr">{offer_dates(o)}</span>'
        if show.get("strike"):
            out.append(f'\n        <div class="offer-state" data-offer="{o["id"]}"{when(o["start"], o["end"])}{hid}>'
                       f'\n        <div class="price-row">\n          <span class="mrp"><small>MRP</small> <s>₹{p["mrp"]}</s> '
                       f'<b class="offer-price">₹{price}</b></span>\n          <span class="upp">{upp_for(price)}</span>\n        </div>'
                       f'\n        <p class="offer-tag">{label} · {dates}</p>\n        </div>')
        else:
            tip = "".join(f'\n        <p class="offer-tip" data-when{when(a, b)}{"" if now else " hidden"}>{wrap(_txt(o, part, words))}</p>'
                          for part, a, b, now in tips(o) if part == "tip" or words is None or show[part][0] in words)
            out.append(f'\n        <div class="offer-state" data-offer="{o["id"]}"{when(o["start"], o["end"])}{hid}>'
                       f'\n        <div class="price-row">\n          <span class="mrp"><small>{label}</small> '
                       f'<b class="offer-price">₹{price}</b></span>\n          <span class="upp">{upp_for(price)}</span>\n        </div>'
                       f'\n        <p class="offer-prior">{wrap(_txt(o, "prior", words))} <b>₹{prior}</b> · <span lang="en">MRP</span> ₹{p["mrp"]}</p>'
                       f'\n        <p class="offer-tag">{dates}</p>{tip}\n        </div>')
    out.append(f'\n        <div class="mrp-only"{" hidden" if shown_offer else ""}>{mrp_html}\n        </div>')
    out.append("\n        </div>" + OFFER_JS)
    return "".join(out)


def offer_card_price(p, mrp_span, words=None, wrap=lambda t: t):
    """The short price line of a pack card (language homes / 'other packs'): dated spans + the MRP span, no script
    (the page adds OFFER_JS once). mrp_span = the plain MRP line."""
    states = offer_states(p)
    if not states:
        return mrp_span
    shown_offer = any(running(o) for o, _, _ in states)
    out = ['<span class="price-states">']
    for o, price, prior in states:
        hid = "" if running(o) else " hidden"
        if OFFER_SHOW[o["id"]].get("strike"):
            out.append(f'<span class="po-price" data-offer="{o["id"]}"{when(o["start"], o["end"])}{hid}>MRP <s>₹{p["mrp"]}</s> '
                       f'<b>₹{price}</b> · {p["g"]}&nbsp;g</span>')
        else:
            out.append(f'<span class="po-price" data-offer="{o["id"]}"{when(o["start"], o["end"])}{hid}>{wrap(_txt(o, "label", words))} '
                       f'<b>₹{price}</b> · {p["g"]}&nbsp;g<span class="po-prior">{wrap(_txt(o, "prior", words))} ₹{prior} · '
                       f'<span lang="en">MRP</span> ₹{p["mrp"]}</span></span>')
    out.append(mrp_span.replace('<span class="po-price">', f'<span class="po-price mrp-only"{" hidden" if shown_offer else ""}>', 1))
    out.append("</span>")
    return "".join(out)


def short_price(p):
    """Today's website price in digits only, for the phone buy bar and the recipe pack box: dated spans + the MRP, switched
    by OFFER_JS like offer_price_block. No words (translate="no"), so no language needs a new string. Only an offer shown
    with a struck MRP strikes it here; the full disclosure (label, dates, prior price) stays in the pack page's price block."""
    states = offer_states(p)
    if not states:
        return f'<span class="s-price" translate="no" dir="ltr"><b>₹{p["mrp"]}</b></span>'
    out = ['<span class="s-price price-states" translate="no" dir="ltr">']
    for o, price, _ in states:
        mrp = f'<s>₹{p["mrp"]}</s> ' if OFFER_SHOW[o["id"]].get("strike") else ""
        out.append(f'<span data-offer="{o["id"]}"{when(o["start"], o["end"])}{"" if running(o) else " hidden"}>{mrp}<b>₹{price}</b></span>')
    out.append(f'<span class="mrp-only"{" hidden" if any(running(o) for o, _, _ in states) else ""}><b>₹{p["mrp"]}</b></span></span>')
    return "".join(out)


def short_total(packs):
    """Today's website total for one of each pack, digits only, switched by OFFER_JS like short_price: per offer that has not
    ended, the sum of each pack's offer price (or its MRP when the offer leaves it out)."""
    states = {o["id"]: o for p in packs for o, _, _ in offer_states(p)}
    mrp = sum(p["mrp"] for p in packs)
    if not states:
        return f'<span class="s-price" translate="no" dir="ltr"><b>₹{mrp:,}</b></span>'
    out = ['<span class="s-price price-states" translate="no" dir="ltr">']
    for o in states.values():
        total = sum((o.get("prices") or {}).get(p["code"], p["mrp"]) for p in packs)
        out.append(f'<span data-offer="{o["id"]}"{when(o["start"], o["end"])}{"" if running(o) else " hidden"}><b>₹{total:,}</b></span>')
    out.append(f'<span class="mrp-only"{" hidden" if any(running(o) for o in states.values()) else ""}><b>₹{mrp:,}</b></span></span>')
    return "".join(out)


# The short delivery and returns terms, shared with the checkout page and the order e-mail: TERMS in
# checkout-worker/src/seller.js (one 'key: "text",' per line). Its figures = policies.html (checked by the Worker tests,
# and by main() while CHECKOUT_LIVE).
SELLER_JS = ROOT / "checkout-worker" / "src" / "seller.js"


def seller_terms():
    src = SELLER_JS.read_text(encoding="utf-8")
    m = re.search(r"^export const TERMS = Object\.freeze\(\{\n(.*?)\n\}\);", src, re.S | re.M)
    if not m:
        sys.exit("TERMS not found in checkout-worker/src/seller.js")
    out = {}
    for line in m.group(1).split("\n"):
        mm = re.fullmatch(r'\s+(\w+): ("(?:[^"\\]|\\.)*"),', line)
        if not mm:
            sys.exit(f"checkout-worker/src/seller.js TERMS: cannot read {line.strip()[:60]!r} (one 'key: \"text\",' per line)")
        out[mm.group(1)] = json.loads(mm.group(2))
    return out


# Direct-order labels. build_i18n shows them on the language pages as OPTIONAL keys ui.<key> (English, marked
# lang="en", until translated). Plain facts: no urgency, no discount, nothing pre-ticked.
DIRECT_LABELS = {"add_to_cart": "Add to cart", "buy_now": "Buy now",
                 "free_delivery": "Free delivery on orders placed with us", "cart": "Cart",
                 "cart_added": "Added to your cart", "cart_full": "Your cart already has the most we can send in one order"}
CHECKOUT_PATH = "/checkout/"


def checkout_href(lang=None, **params):
    """/checkout/ with ?lang= for a language page and ?add= / ?buy= for a pack (already escaped for an attribute)."""
    q = ([f"lang={lang}"] if lang and lang != "en" else []) + [f"{k}={v}" for k, v in params.items()]
    return CHECKOUT_PATH + ("?" + "&amp;".join(q) if q else "")


def buy_btn(p, lab=None, lang=None):
    """"Buy now": the first button on the page of a pack sold here (24-12-2026, Bhargava's yes: our own shop first, Amazon
    second). lab: label HTML per key (English by default)."""
    if not direct(p):
        return ""
    return (f'\n          <a class="btn btn-primary" href="{checkout_href(lang, buy=p["code"])}" rel="nofollow">'
            f'{(lab or DIRECT_LABELS)["buy_now"]}</a>')


def buy_bar(p, lab=None, free="Free delivery", lang=None):
    """Phones only (styles.css .pdp-bar): the price, Buy now and Amazon, fixed at the bottom of a pack page, so ordering is
    always one tap away. body carries has-bar while it is there. free: "Free delivery" as HTML in the page's language."""
    if not (direct(p) and shows_price(p)):
        return ""
    amazon = amazon_link(p)
    amz = f'\n    <a class="btn btn-wa" href="{amazon}" target="_blank" rel="noopener" lang="en">Amazon</a>' if amazon else ""
    return (f'\n  <div class="pdp-bar">\n    <p class="pdp-bar-price">{short_price(p)}'
            f'<span class="pdp-bar-note"><span dir="ltr" translate="no">{p["g"]} g</span><span>&nbsp;· {free}</span></span></p>'
            f'{buy_btn(p, lab, lang).replace(chr(10) + " " * 10, chr(10) + " " * 4)}{amz}\n  </div>\n')


def cart_btn(p, lab=None, attrs=None, lang=None):
    """"Add to cart", after Buy now and Amazon, for a pack sold here. lab: label HTML per key (English by default);
    attrs: plain (escaped) text for data-added / data-full."""
    if not direct(p):
        return ""
    lab = lab or DIRECT_LABELS
    attrs = attrs or {k: html.escape(v, quote=True) for k, v in DIRECT_LABELS.items()}
    code = p["code"]
    return (f'\n          <a class="btn btn-green" href="{checkout_href(lang, add=code)}" rel="nofollow" data-cart-add="{code}" '
            f'data-added="{attrs["cart_added"]}" data-full="{attrs["cart_full"]}">{lab["add_to_cart"]}</a>')


# Voice ordering, step 1 (Rahu's design, Bhargava's OK 19-11-2026, routed by Shiva): an EXTRA option beside the checkout,
# never a replacement for it. The button opens VOICE_PATH (o.html, written by build_i18n.voice_page): it counts the click
# in GA4 as voice_order_click {src, lang, pack} and opens our WhatsApp (WA, and only WA) with a short line typed in for
# the customer in the page's language, so they can send a voice note. ?src= is one of VOICE_SOURCES (anything else
# counts as "other"); the printed QRs (pouch, parcel, shop7, vcard, corp) use the same page. Plain words: no price,
# offer, urgency or claim. build_i18n shows the label as OPTIONAL key ui.voice_order and the line as ui.voice_prefill.
VOICE_LABELS = {"voice_order": "Order by voice on WhatsApp", "voice_prefill": "Namaste, I want to order."}
VOICE_PATH = "/o"
VOICE_SOURCES = ("web", "pouch", "parcel", "shop7", "vcard", "corp")
MIC_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="9" y="3" width="6" height="11" rx="3"/>'
            '<path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.5 21h7"/></svg>')


def voice_href(lang="en", pack=None, src="web"):
    """/o?src=web&l=<lang>[&p=<CODE>], already escaped for an attribute."""
    q = [f"src={src}", f"l={lang or 'en'}"] + ([f"p={pack}"] if pack else [])
    return VOICE_PATH + "?" + "&amp;".join(q)


def voice_btn(p=None, label=None, lang="en", cls="btn btn-voice"):
    """"Order by voice on WhatsApp": on a pack page (p) only while the pack is sold here; on a home page (p=None) always
    while CHECKOUT_LIVE. label is HTML (English by default)."""
    if (p is not None and not direct(p)) or not CHECKOUT_LIVE:
        return ""
    return (f'\n          <a class="{cls}" href="{voice_href(lang, p["code"] if p else None)}" target="_blank" '
            f'rel="nofollow noopener">{MIC_ICON}<span>{label or VOICE_LABELS["voice_order"]}</span></a>')


def free_line(p, label=None):
    """Under "Incl. of all taxes", for a pack sold here."""
    return f'\n        <p class="pdp-free">{label or DIRECT_LABELS["free_delivery"]}</p>' if direct(p) else ""


CART_ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
             'stroke-linejoin="round" aria-hidden="true"><path d="M3 4h2l2.4 10.4a1.5 1.5 0 0 0 1.5 1.1h8.3a1.5 1.5 0 0 0 '
             '1.5-1.1L20.5 8H6"/><circle cx="9.5" cy="19.5" r="1.3"/><circle cx="17" cy="19.5" r="1.3"/></svg>')


def cart_link(label=DIRECT_LABELS["cart"], href=CHECKOUT_PATH):
    """The header's cart link (count filled in by /checkout/cart.js from this browser's cart)."""
    return (f'<a class="cart-btn nav-cart" href="{href}">{CART_ICON}<span class="nav-cart-label">{label}</span>'
            f'<span class="cart-count" data-cart-count hidden></span></a><script type="module" src="/checkout/cart.js"></script>')


# Seller identity in every footer (CP (E-Commerce) Rules 2020 r.4(2), r.4(4)): the legal name, and the customer care and
# grievance officer with designation, phone and email. build_i18n.legal_lines() swaps in the translated labels (OPTIONAL
# keys ui.grievance, ui.care_officer, ui.proprietor, ui.call_wa, ui.legal_name); the name, phone, email, GSTIN and FSSAI
# numbers stay in English. In legal_name, ⟦#1⟧ is the owner's name and ⟦#2⟧ the brand (markers, so a translation can
# put them in its own word order). The address lines and their labels above are on hold: leave them as they are.
LEGAL_NAME = "Bhargava Reddy Medikonda"
# Non-breaking spaces: the number never wraps mid-number, and build_recipes.check_copy's PHONE guard (meant for recipe and
# guide body copy, "the footer's wa.me link is an href, not text") does not stop every recipe page over this footer line.
CARE_PHONE = "+91&nbsp;78999&nbsp;29779"
CARE_EMAIL = "1acrefarmsindia@gmail.com"
LEGAL_LABELS = {"grievance": "Grievance officer", "care_officer": "Customer care and grievance officer",
                "proprietor": "Proprietor", "call_wa": "call or WhatsApp",
                "legal_name": "⟦#1⟧, sole proprietor, trading as ⟦#2⟧"}


def grievance_link(label=LEGAL_LABELS["grievance"]):
    """First link of the footer's Policies column."""
    return f'        <a href="/policies.html#seller">{label}</a>\n'


def footer_care(lab=None, en=lambda s: s):
    """The footer's customer care and grievance officer line; lab: the labels, en: wraps each English value."""
    lab = lab or LEGAL_LABELS
    return (f'    <p class="footer-legal"><b>{lab["care_officer"]}:</b> {en(LEGAL_NAME)}, {lab["proprietor"]} &middot; '
            f'<a href="tel:+917899929779">{en(CARE_PHONE)}</a> ({lab["call_wa"]}) &middot; '
            f'<a href="mailto:{CARE_EMAIL}">{en(CARE_EMAIL)}</a></p>\n')


def legal_name_en():
    return LEGAL_LABELS["legal_name"].replace("⟦#1⟧", LEGAL_NAME).replace("⟦#2⟧", "1acrefarms")


def footer_base(legal=None):
    """The footer's last line; legal: the legal name, already rendered (English by default)."""
    fssai = (f"FSSAI Reg. No. (packing unit) {FSSAI_REG} &middot; {FSSAI_ECOM_LIC_LABEL} {FSSAI_ECOM_LIC}"
             if FSSAI_ECOM_LIC else f"FSSAI Reg. No. {FSSAI_REG}")
    return (f'    <p class="footer-base">© {TODAY.year} {legal or legal_name_en()} &middot; 1acrefarms.co.in &middot; '
            f'<a href="https://1acrecare.com/" target="_blank" rel="noopener">1acrecare.com</a> &middot; '
            f'GSTIN 37BHKPR3386Q1Z8 &middot; {fssai} &middot; Made in India</p>\n')


GRIEVANCE_LINK = grievance_link()
FOOTER_CARE = footer_care()

# A pack that cannot be ordered online yet (not buyable on Amazon.in; the website takes no orders yet): say so plainly.
# build_i18n shows NOT_ONLINE on the language pages as the OPTIONAL key ui.not_online. The language pages have no
# "Orders, delivery and returns" section, so the two SHIP_ lines are English-page only.
NOT_ONLINE = "Not available to order online yet."
SHIP_AMAZON = ("Our packs are sold on Amazon.in. Delivery, payment and returns for those orders follow Amazon.in&rsquo;s "
               "terms, shown on each listing. For a question about the pack itself, see Customer care above.")
SHIP_NOT_ONLINE = ("This pack is not available to order online yet. Some of our other packs are sold on Amazon.in; delivery, "
                   "payment and returns for those orders follow Amazon.in&rsquo;s terms, shown on each listing. "
                   "For a question about this pack, see Customer care above.")
# While CHECKOUT_LIVE, the "Orders, delivery and returns" section of a pack page says, per pack, "Order here", "Order on
# Amazon.in" or both (from direct() and amazon_link()). The direct terms are seller.js TERMS (the checkout page and the
# order e-mail say the same), so their figures are policies.html's; main() checks that too.
SHIP_HERE_INTRO = ("You never pay more than the MRP printed on the pack, which includes GST; delivery is free anywhere in India. "
                   "Prepaid only: UPI, debit or credit card, net banking or wallet; no cash on delivery.")
SHIP_HERE_LINKS = ('Full terms: <a href="/policies.html#shipping">shipping and delivery</a>, '
                   '<a href="/policies.html#returns">cancellation, returns and refunds</a>.')
SHIP_AMAZON_TOO = ("This pack is also sold on Amazon.in. Delivery, payment and returns for orders placed there follow "
                   "Amazon.in&rsquo;s terms, shown on the listing.")
SHIP_AMAZON_ONLY = ("This pack can be ordered on Amazon.in only for now. Delivery, payment and returns for those orders follow "
                    "Amazon.in&rsquo;s terms, shown on the listing. For a question about the pack itself, see Customer care above.")
SHIP_NOT_ONLINE_LIVE = "This pack is not available to order online yet. For a question about this pack, see Customer care above."
SHIP_HEADS = {"here": "Order here", "amazon": "Order on Amazon.in"}


def ship_here():
    t = seller_terms()
    return " ".join([SHIP_HERE_INTRO, html.escape(t["delivery"], quote=False), html.escape(t["returns"], quote=False),
                     SHIP_HERE_LINKS])


def ship_html(p):
    """The inside of the "Orders, delivery and returns" section."""
    here, amz = direct(p), bool(amazon_link(p))
    if not CHECKOUT_LIVE:
        return f"      <p>{SHIP_AMAZON if amz else SHIP_NOT_ONLINE}</p>"
    parts = []
    if here:
        parts += [f"      <h3>{SHIP_HEADS['here']}</h3>", f"      <p>{ship_here()}</p>"]
    if amz:
        parts += [f"      <h3>{SHIP_HEADS['amazon']}</h3>", f"      <p>{SHIP_AMAZON_TOO if here else SHIP_AMAZON_ONLY}</p>"]
    if not parts:
        parts = [f"      <p>{SHIP_NOT_ONLINE_LIVE}</p>"]
    return "\n".join(parts)


BANNED = re.compile(r"\b(natural|pure|100%|no added|traditional|chemical[- ]free|organic|healthy|"
                    r"authentic|premium|fresh)\b", re.I)

TURMERIC_USES = [
    "A pinch in dal, sambar, rasam, curries and pulihora.",
    "Add it on a low flame so it does not burn.",
    "Use a dry spoon and keep the zip shut after use.",
]
JAGGERY_TIP = "If it sets hard, grate it."

PACKS = [
    dict(code="TURM", seo_en="Turmeric Powder (Pasupu, Haldi) 540 g", slug="turmeric-powder", section="spices", crumb="Turmeric",
         name="Turmeric Powder", local="Pasupu", te="పసుపు", hi="हल्दी", sa="हरिद्राचूर्णम्", hi_tr="Haldi",
         note="Farm-sourced · sun-dried · stone-ground", origin="Grown in Palnadu &amp; Guntur",
         pack="turmeric-540g.jpg", by="mfd", shelf=9, use_by=12, ingredients="Turmeric (Curcuma longa).",
         g=540, mrp=396, category="Spices > Turmeric powder",
         title="Turmeric Powder (Pasupu) 540 g from Palnadu &amp; Guntur | 1acrefarms",
         desc="Pasupu (haldi) from Palnadu and Guntur, sun-dried and stone-ground, in a 540 g pack. "
              "MRP ₹396 incl. of all taxes.",
         lede="Turmeric powder from Palnadu and Guntur. Sun-dried, stone-ground and packed in Narasaraopet.",
         te_line="పల్నాడు, గుంటూరు పసుపు. ఎండలో ఆరబెట్టి, రాతి తిరగలిలో పట్టిన పొడి. నరసరావుపేటలో ప్యాక్ చేసినది.",
         hi_line="पलनाडु और गुंटूर की हल्दी, धूप में सुखाकर पत्थर की चक्की में पिसी। नरसरावपेट में पैक।",
         uses=TURMERIC_USES),
    dict(code="KPAS", seo_en="Hill Turmeric Powder (Konda Pasupu, Araku) 540 g", slug="hill-turmeric-powder", section="spices", crumb="Turmeric",
         name="Hill Turmeric Powder", local="Konda Pasupu", te="కొండ పసుపు", hi="पहाड़ी हल्दी", sa="गिरिहरिद्राचूर्णम्", hi_tr="Pahadi Haldi",
         note="Whole hill turmeric fingers, packed as fine powder", origin="Araku &amp; Maredumilli hills",
         pack="hill-turmeric-540g.jpg", by="mfd", shelf=9, use_by=12, ingredients="Turmeric (Curcuma longa).",
         g=540, mrp=495, category="Spices > Turmeric powder",
         title="Hill Turmeric Powder (Konda Pasupu) 540 g from Araku | 1acrefarms",
         # 16-12-2026: Search Console showed "araku turmeric", "araku powder", "pasupu" at position 1 and price searches
         # ("turmeric powder price") far down; lead with the Araku name and keep the MRP in the snippet.
         desc="Araku turmeric powder (konda pasupu): hill turmeric from the Araku and Maredumilli hills, ground fine, "
              "540 g pack. MRP ₹495 incl. of all taxes.",
         lede="Konda pasupu: hill turmeric from the Araku and Maredumilli hills. Whole hill turmeric fingers, "
              "packed as fine powder in Narasaraopet.",
         te_line="అరకు, మారేడుమిల్లి కొండల నుంచి కొండ పసుపు. కొండ పసుపు కొమ్ములను నరసరావుపేటలో మెత్తని పొడిగా ప్యాక్ చేస్తాం.",
         hi_line="अरकू और मारेडुमिल्ली की पहाड़ियों से पहाड़ी हल्दी। साबुत पहाड़ी हल्दी, नरसरावपेट में बारीक पाउडर के रूप में पैक।",
         uses=["Use it wherever you use turmeric: dal, sambar, curries and pulihora."] + TURMERIC_USES[1:]),
    dict(code="SANN", seo_en="Sannam Chilli Powder (Sannam Kaaram) 540 g", slug="sannam-chilli-powder", section="spices", crumb="Chilli",
         live_from=dt.date(2026, 10, 31),
         name="Sannam Chilli Powder", local="Sannam Kaaram", te="సన్నం కారం", hi="सन्नम मिर्च पाउडर", sa="सन्नम-रक्तमरिचचूर्णम्", hi_tr="Lal Mirch",
         note="Whole sun-dried chillies, packed as fine powder", origin="Grown in Palnadu &amp; Guntur",
         pack="sannam-540g.jpg", by="mfd", shelf=9, use_by=12, ingredients="Sannam red chillies (Capsicum annuum).",
         g=540, mrp=495, category="Spices > Chilli powder",
         title="Sannam Chilli Powder (Sannam Kaaram) 540 g | 1acrefarms",
         desc="Sannam kaaram: red chilli powder from whole sun-dried Sannam chillies grown in Palnadu, 540 g. "
              "MRP ₹495 incl. of all taxes.",
         lede="Sannam kaaram: whole sun-dried Sannam chillies, grown in Palnadu and Guntur and packed as fine "
              "powder in Narasaraopet.",
         te_line="పల్నాడు, గుంటూరులో పండిన సన్నం మిరపకాయలు. ఎండబెట్టిన మిరపకాయలను మెత్తని కారంగా ప్యాక్ చేస్తాం.",
         hi_line="पलनाडु और गुंटूर में उगी सन्नम मिर्च। धूप में सूखी साबुत मिर्च, बारीक पाउडर के रूप में पैक।",
         uses=["Use in curries, chutneys, podis and pickles.", "Add it to hot oil on a low flame.",
               "Use a dry spoon and keep the zip shut after use."]),
    dict(code="TEJA", seo_en="Teja Chilli Powder, Extra Hot (Teja Kaaram) 540 g", slug="teja-chilli-powder", section="spices", crumb="Chilli",
         live_from=dt.date(2026, 10, 31),
         name="Teja Chilli Powder", local="Teja Kaaram", te="తేజ కారం", hi="तेजा मिर्च पाउडर", sa="तेजा-रक्तमरिचचूर्णम्", hi_tr="Lal Mirch",
         note="Extra hot · sun-dried · stone-ground", origin="Grown in Palnadu &amp; Guntur",
         pack="teja-540g.jpg", by="mfd", shelf=9, use_by=12, ingredients="Teja red chillies (Capsicum annuum).",
         g=540, mrp=495, category="Spices > Chilli powder",
         title="Teja Chilli Powder (Teja Kaaram) 540 g, extra hot | 1acrefarms",
         desc="Teja kaaram: extra hot red chilli powder, sun-dried and stone-ground, 540 g. MRP ₹495 incl. of "
              "all taxes.",
         lede="Teja kaaram: extra hot Teja chillies grown in Palnadu and Guntur, sun-dried and stone-ground, "
              "packed in Narasaraopet.",
         te_line="పల్నాడు, గుంటూరులో పండిన తేజ మిరపకాయల కారం. చాలా కారంగా ఉంటుంది. ఎండబెట్టి, రాతి తిరగలిలో పట్టినది.",
         hi_line="पलनाडु और गुंटूर की तेजा मिर्च का पाउडर। बहुत तीखा। धूप में सुखाकर पत्थर की चक्की में पिसा।",
         uses=["A little goes a long way: start with less than you would of milder chilli powder.",
               "Use in curries, chutneys, podis and pickles.", "Use a dry spoon and keep the zip shut after use."]),
    dict(code="CBEL", seo_en="Cheruku Bellam (Cane Jaggery, Gud) 540 g", slug="cane-jaggery", section="jaggery", crumb="Jaggery",
         name="Cane Jaggery", local="Cheruku Bellam", te="చెరుకు బెల్లం", hi="गन्ने का गुड़", sa="इक्षुगुडः", hi_tr="Gud",
         note="Village desi · dark · slow-boiled", origin="Chittoor &amp; Anakapalli cane belts",
         pack="cane-jaggery-540g.jpg", by="packed", shelf=9, use_by=12, ingredients="Sugarcane jaggery.",
         g=540, mrp=234, category="Sweeteners > Jaggery",
         title="Cane Jaggery (Cheruku Bellam) 540 g from Anakapalli &amp; Chittoor | 1acrefarms",
         desc="Cheruku bellam (gud): dark, slow-boiled cane jaggery from the Chittoor and Anakapalli cane belts, "
              "540 g. MRP ₹234 incl. of all taxes.",
         lede="Cheruku bellam: dark, slow-boiled village desi cane jaggery from the Chittoor and Anakapalli "
              "cane belts, packed in Narasaraopet.",
         te_line="చిత్తూరు, అనకాపల్లి నుంచి చెరుకు బెల్లం. ముదురు రంగు, నెమ్మదిగా మరిగించిన పల్లె బెల్లం. నరసరావుపేటలో ప్యాక్ చేసినది.",
         hi_line="चित्तूर और अनकापल्ली का गन्ने का गुड़। गहरे रंग का, धीमी आँच पर पकाया गाँव का गुड़। नरसरावपेट में पैक।",
         uses=["Sweeten payasam, pongal, chikki and laddu.", "Stir a little into tea, coffee or panakam.",
               JAGGERY_TIP]),
    dict(code="TBEL", seo_en="Thati Bellam (Palm Jaggery, Karupatti) 540 g", slug="palm-jaggery", section="jaggery", crumb="Jaggery",
         name="Palm Jaggery", local="Thati Bellam", te="తాటి బెల్లం", hi="ताड़ का गुड़", sa="तालगुडः", hi_tr="Taad Gud",
         note="Village desi · palmyra sap", origin="From the Godavari delta",
         pack="palm-jaggery-540g.jpg", by="packed", shelf=9, use_by=12, ingredients="Palmyra palm jaggery.",
         g=540, mrp=495, category="Sweeteners > Jaggery",
         title="Palm Jaggery (Thati Bellam) 540 g from the Godavari delta | 1acrefarms",
         # 16-12-2026: "thati bellam in english" (198 impressions, position 4), "in hindi" (2.1) and "in tamil" (5.1)
         # got no clicks; the snippet now answers them in its first words.
         desc="Thati bellam in English is palm jaggery; in Hindi taad gud, in Tamil karupatti. Made from palmyra "
              "sap in the Godavari delta, 540 g pack. Free delivery on our website.",
         lede="Thati bellam: palm jaggery from the Godavari delta, made from palmyra sap. Packed in Narasaraopet.",
         te_line="గోదావరి డెల్టా నుంచి తాటి బెల్లం, తాటి నీరాతో చేసినది. నరసరావుపేటలో ప్యాక్ చేసినది.",
         hi_line="गोदावरी डेल्टा से ताड़ का गुड़, ताड़ के रस से बना। नरसरावपेट में पैक।",
         uses=["Make palm jaggery coffee or tea.", "Sweeten payasam, paramannam and sunnundalu.", JAGGERY_TIP]),
    dict(code="CASH", seo_en="Jeedipappu (Cashew Nuts, Kaju) Price · 540 g", slug="cashew-kernels", section="nuts", crumb="Nuts",
         live_from=dt.date(2026, 10, 31),
         name="Cashew Kernels", local="Jeedipappu", te="జీడిపప్పు", hi="काजू", sa="काजूतकम्", hi_tr="Kaju",
         note="Whole kernels · plain · unsalted", origin="Chirala · Bapatla · Vizag coast",
         pack="cashew-540g.jpg", by="packed", shelf=9, use_by=12, ingredients="Cashew kernels (Anacardium occidentale).",
         allergen="Contains cashew (tree nut).", g=540, mrp=891, category="Nuts > Cashew",
         title="Cashew Kernels (Jeedipappu) 540 g, whole and unsalted | 1acrefarms",
         desc="Jeedipappu (kaju): whole, plain, unsalted cashew kernels from the Chirala, Bapatla and Vizag "
              "coast, 540 g.",
         lede="Jeedipappu: whole, plain, unsalted cashew kernels from the Chirala, Bapatla and Vizag coast, "
              "packed in Narasaraopet.",
         te_line="చీరాల, బాపట్ల, విశాఖ తీరం నుంచి జీడిపప్పు. పూర్తి పప్పులు, ఉప్పు లేకుండా.",
         hi_line="चीराला, बापटला और विशाखापत्तनम तट से काजू। साबुत, सादे, बिना नमक।",
         uses=["Eat as they are, or toast lightly in a dry pan.", "Add to payasam, pulao, upma and sweets.",
               "Keep the zip shut after use."]),
]


# Our Amazon.in listings (tools/amazon.json, refreshed by tools/amazon_check.py). A pack gets a
# "Buy on Amazon" button only while a shopper can actually buy it there.
AMAZON = json.loads((ROOT / "tools" / "amazon.json").read_text(encoding="utf-8"))
# Our Amazon Brand Store (live 05-11-2026). It lists our in-stock packs straight from the catalogue, so a
# newly stocked pack shows at once; the seller search page (s?me=) waits for Amazon's search index (TURM was
# missing there for hours on 06-11) and carries other brands' sponsored results.
AMAZON_STORE = AMAZON.get("store") or f"https://www.amazon.in/s?me={AMAZON['seller']}"


def amazon_link(p):
    row = AMAZON["packs"].get(p["code"], {})
    return f"https://www.amazon.in/dp/{row['asin']}" if row.get("buyable") else None


# 08-11-2026: no price on the site until the pack is buyable on Amazon.in (or, while CHECKOUT_LIVE, orderable here)
def shows_price(p):
    return bool(amazon_link(p)) or direct(p)


def amazon_btn(p, label, lang=""):
    """The Amazon button on a pack page while the pack is buyable there: second and outlined where we sell the pack here
    (buy_btn comes first), else the main button; label is already escaped."""
    a = amazon_link(p)
    cls = "btn-wa" if direct(p) else "btn-primary"
    return f'\n          <a class="btn {cls}" href="{a}" target="_blank" rel="noopener"{lang}>{label}</a>' if a else ""


def order_btn(p, buy_label="Buy on Amazon", store_label="Our Amazon store", lang=""):
    """The one order button on a pack page (Amazon.in only, until the FSSAI central licence): the listing while
    the pack is buyable there, otherwise our Amazon store. Labels are already escaped."""
    if amazon_link(p):
        return amazon_btn(p, buy_label, lang)
    return f'\n          <a class="btn btn-primary" href="{AMAZON_STORE}" target="_blank" rel="noopener"{lang}>{store_label}</a>'


def seo_title(p):
    """The English pack page's <title> and og:title: English name first (what searchers type, inside the ~60 characters
    Google shows), then "Buy Online", Telugu and Sanskrit (Bhargava 05-11-2026: "wherever there is Telugu there should
    be Sanskrit"; titles past 64 characters accepted on 06-11; English-first order approved 11-12-2026, "fix the titles",
    after Search Console showed Telugu-name searches at positions 2-10 with almost no clicks).
    English pages only: the language pages keep their translated pack.<CODE>.title (p['title'])."""
    return f"{p['seo_en']} · Buy Online · {p['te']} · {p['sa']} | 1acrefarms"


def page_desc(p):
    """Meta description: plain facts, plus where to order only while the pack is buyable on Amazon.in."""
    desc = p["desc"] if shows_price(p) else re.sub(r"\s*MRP ₹[\d,]+ incl\. of all taxes\.", "", p["desc"])
    where = (" Order on 1acrefarms.co.in or Amazon.in." if amazon_link(p) else " Order on 1acrefarms.co.in.") if direct(p) \
        else (" Order on Amazon.in." if amazon_link(p) else "")
    return desc + where


def is_live(p):
    return not p.get("live_from") or TODAY >= p["live_from"]


def pack_facts():
    src = (ROOT / "app.js").read_text(encoding="utf-8")
    m = re.search(r"^const PACK_FACTS = (\{.*\});\s*$", src, re.M)
    if not m:
        sys.exit("PACK_FACTS not found in app.js")
    return json.loads(m.group(1))


def check_catalogue():
    """Stop if checkout-worker/src/catalogue.json (what the checkout sells, at what price) differs from the pack pages."""
    by_code = {p["code"]: p for p in PACKS}
    for code, r in CATALOGUE.items():
        p = by_code.get(code)
        if not p:
            sys.exit(f"catalogue.json has {code}, which has no pack in tools/build_pages.py PACKS")
        want = {"mrp": p["mrp"], "grams": p["g"], "slug": p["slug"], "image": p["pack"], "name": p["name"]}
        got = {k: r.get(k) for k in want}
        if got != want:
            sys.exit(f"catalogue.json {code} = {got}, but the pack page has {want}")
    missing = [c for c in by_code if c not in CATALOGUE]
    if missing:
        sys.exit(f"catalogue.json has no row for {', '.join(missing)}")


def check_mrps(packs):
    """Stop if an MRP here differs from app.js, so a price change can't leave pages stale."""
    src = (ROOT / "app.js").read_text(encoding="utf-8")
    for p in packs:
        m = re.search(r'code: "%s".*?skus: \[(.*?)\] \}' % p["code"], src, re.S)
        live = re.search(r"\[(\d+), (\d+), true\]", m.group(1)) if m else None
        if not live or (int(live.group(1)), int(live.group(2))) != (p["g"], p["mrp"]):
            sys.exit(f"MRP/size for {p['code']} does not match app.js live sku: {live and live.groups()}")


def text_of(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))




def nutrition(p, facts):
    f = facts.get(p["code"])
    if not f:
        return ""
    rows = []
    for label, per100, per_serve, rda in f["rows"]:
        sub = ' class="sub"' if re.match(r"^(Total sugars|Added sugars|Saturated fat|Trans fat)$", label) else ""
        rows.append(f'<tr{sub}><th scope="row">{label}</th><td>{per100}</td><td>{per_serve}</td><td>{rda}</td></tr>')
    servings = round(p["g"] / f["serve"])
    return f"""<div class="nutri">
          <p class="nutri-serve">Serving size {f['serve']} g ({f['hh']}) · Servings per pack: {servings}</p>
          <table>
            <thead><tr><th scope="col"><span class="vh">Nutrient</span></th><th scope="col">per 100 g</th><th scope="col">per serve</th><th scope="col">%RDA</th></tr></thead>
            <tbody>{''.join(rows)}</tbody>
          </table>
          <p class="nutri-note">%RDA = share of the Recommended Dietary Allowance per serve, on a 2000 kcal adult diet. {f['src']}</p>
        </div>"""


VIDEOS_JSON = ROOT / "assets" / "video" / "videos.json"  # {name: {"secs", "date"}}, from docs/marketing/video/make_videos.py --web
VIDEOS = json.loads(VIDEOS_JSON.read_text(encoding="utf-8")) if VIDEOS_JSON.exists() else {}


def video_html(name, cls, poster=None):
    """A muted, click-to-play video with its poster frame; no text, so language pages need no new strings.
    poster: another picture for the poster (a recipe's finished-dish photo, 16:9), else the video's own frame."""
    if name not in VIDEOS:
        return ""
    poster = poster or f"/assets/video/{name}.jpg"
    return (f'<video class="{cls}" src="/assets/video/{name}.mp4" poster="{poster}" '
            f'width="960" height="540" controls muted playsinline preload="none"></video>' + youtube_link(name))


def video_ld(name, title, desc, thumb=None):
    """schema.org VideoObject (title and description reuse strings the page already has); thumb: the full URL of
    another thumbnail (the same picture as video_html's poster), else the video's own frame."""
    v = VIDEOS[name]
    return {"@type": "VideoObject", "name": title, "description": desc,
            "thumbnailUrl": [thumb or f"{SITE}/assets/video/{name}.jpg"], "contentUrl": f"{SITE}/assets/video/{name}.mp4",
            "uploadDate": v["date"] + ("T00:00:00+05:30" if len(v["date"]) == 10 else ""), "duration": f"PT{round(v['secs'])}S"}


# More videos on a pack page, shown right after its pack video. Real footage only, no text on the page, and the
# VideoObject reuses strings the page already has (name + pack note), so the language pages need nothing new.
# jaggery-unit: Bhargav's own footage of the cane jaggery unit we buy from, filmed 05-10-2026
# (docs/marketing/video/make_unit_video.py); he OK'd posting it everywhere on 05-11-2026.
PACK_EXTRA_VIDEOS = {"cane-jaggery": ["jaggery-unit"]}


def pack_video_names(p):
    return [n for n in [f"pack-{p['slug']}", *PACK_EXTRA_VIDEOS.get(p["slug"], ())] if n in VIDEOS]


def pack_videos_html(p):
    return "\n        ".join(video_html(n, "pack-video") for n in pack_video_names(p))


def pack_videos_ld(p):
    """One VideoObject per video on the pack page; a single one stays a plain object, as before."""
    lds = [video_ld(n, f"{p['name']} ({p['local']}) {p['g']} g", text_of(p["lede"])) if n == f"pack-{p['slug']}"
           else video_ld(n, f"{p['name']} ({p['local']})", text_of(p["note"])) for n in pack_video_names(p)]
    return {"subjectOf": lds[0] if len(lds) == 1 else lds} if lds else {}


# Delivery and returns in the Product markup, on OUR offer only (a pack sold on this website; an Amazon.in offer follows
# Amazon's terms). The figures are policies.html#shipping / #returns = seller.js TERMS = the Merchant Center account
# settings (those win on Shopping; this markup is what Google and AI answers read from the page itself). main() stops
# the build if policies.html stops carrying them.
# shippingDetails: free (₹0), anywhere in India, handling 1 day (we ship the next working day after payment), transit
#   2-10 days. policies.html gives 2-4 days for Andhra Pradesh and Telangana, 4-7 for the rest of India and up to 10 for
#   the North-East, Himachal Pradesh, Uttarakhand, J&K, Ladakh and the islands. Merchant Center splits these by postal-code zone; Google reads
#   postal-code / region destinations in this markup for a few countries only, so one India-wide node has to cover the
#   slowest zone: 2-10, never a promise shorter than policies.html.
SHIP_TRANSIT = (2, 10)
SHIPPING_LD = {
    "@type": "OfferShippingDetails",
    "shippingRate": {"@type": "MonetaryAmount", "value": 0, "currency": "INR"},
    "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "IN"},
    "deliveryTime": {
        "@type": "ShippingDeliveryTime",
        "handlingTime": {"@type": "QuantitativeValue", "minValue": 1, "maxValue": 1, "unitCode": "DAY"},
        "transitTime": {"@type": "QuantitativeValue", "minValue": SHIP_TRANSIT[0], "maxValue": SHIP_TRANSIT[1], "unitCode": "DAY"},
    },
}
# hasMerchantReturnPolicy: policies.html#returns says food packs are not taken back and there are no change-of-mind
#   returns; a damaged, leaking, wrong, missing or faulty pack gets a free replacement or a full refund (a problem reported
#   later is still put right; quality problems up to the best-before date); usually we do not need the pack back,
#   and if we do we collect it at our cost. Merchant Center: "I accept returns for defective products only", free.
#   schema.org has no "defective only" category. Reviewer decision 11-12-2026: MerchantReturnNotPermitted, the
#   literal reading of policies.html for a food pack (no change-of-mind returns), as grocery sellers show it. The
#   free replacement / refund for a damaged or wrong pack stays on the page and in Merchant Center ("defective only",
#   which wins on Shopping). An UnlimitedWindow + FreeReturn encoding risked Google printing "Free returns", which
#   shoppers would read as change-of-mind returns.
RETURN_POLICY_LD = {
    "@type": "MerchantReturnPolicy",
    "applicableCountry": "IN",
    "returnPolicyCategory": "https://schema.org/MerchantReturnNotPermitted",
    "merchantReturnLink": f"{SITE}/policies.html#returns",
}
# the policies.html wording these two blocks rest on (checked in main() while any pack is sold here)
POLICY_FIGURES = ("Free delivery on every order, anywhere in India", "next working day after your payment", "2–4 days",
                  "4–7 days", f"up to {SHIP_TRANSIT[1]} days", "we do not take change-of-mind returns",
                  "free replacement or a full refund", "You never pay for return shipping", "Usually we do not need the pack back")


def product_ld(p, facts):
    url = f"{SITE}/{p['slug']}/"
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Product",
                "@id": url + "#product",
                "name": f"{p['name']} ({p['local']}) {p['g']} g",
                "alternateName": [p["local"], p["te"], p["hi"], p["sa"], p["hi_tr"]],
                "description": text_of(p["lede"]),
                "image": [f"{SITE}/assets/packs/{p['pack']}"] + [SITE + r["src"] for r in GALLERY.get(p["code"], [])],
                **pack_videos_ld(p),
                "sku": f"1AF-{p['code']}-{p['g']:04d}",
                **({"gtin13": GTIN[p["code"]]} if p["code"] in GTIN else {}),
                "brand": {"@type": "Brand", "name": "1acrefarms"},
                "category": p["category"],
                "countryOfOrigin": {"@type": "Country", "name": "India"},
                "weight": {"@type": "QuantitativeValue", "value": p["g"], "unitCode": "GRM"},
                # Product-snippet markup. Until 21-11-2026 the Offer was always the Amazon.in one (the site did not
                # sell); a pack sold here now gets our own Offer (below), otherwise the Amazon.in one while buyable there.
                # 21-11-2026: while the pack is sold on this website (direct(p)), the Offer is OUR offer on this page
                # (same MRP, free delivery), matching /merchant-feed.xml for Google Merchant Center.
                **({"offers": {
                    "@type": "Offer",
                    "url": url,
                    "priceCurrency": "INR",
                    "price": str(offer_price(p) or p["mrp"]),
                    **({"priceValidUntil": (offer_window(p)[1] - dt.timedelta(seconds=1)).date().isoformat()} if offer_price(p) else {}),
                    "availability": "https://schema.org/InStock",
                    "itemCondition": "https://schema.org/NewCondition",
                    "seller": {"@type": "Organization", "@id": f"{SITE}/#business", "name": "1acrefarms"},
                    "shippingDetails": SHIPPING_LD,
                    "hasMerchantReturnPolicy": RETURN_POLICY_LD,
                }} if direct(p) else {"offers": {
                    "@type": "Offer",
                    "url": amazon_link(p),
                    "priceCurrency": "INR",
                    "price": str(p["mrp"]),
                    "availability": "https://schema.org/InStock",
                    "itemCondition": "https://schema.org/NewCondition",
                    "seller": {"@type": "Organization", "@id": f"{SITE}/#business", "name": "1acrefarms"},
                }} if amazon_link(p) else {}),
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{SITE}/"},
                    {"@type": "ListItem", "position": 2, "name": p["name"], "item": url},
                ],
            },
        ],
    }
    return json.dumps(ld, ensure_ascii=False, indent=2)


HEADER_AMAZON_ONLY = """  <header class="header" id="top">
    <nav class="nav container">
      <a href="/" class="brand" aria-label="1acrefarms home">
        <svg class="logo-mark" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
          <circle cx="24" cy="24" r="20.4" stroke="currentColor" stroke-width="1.9"/>
          <path d="M19 34 H29" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>
          <path d="M24 34 V19" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"/>
          <path d="M24 20C19.741 19.592 16.842 16.137 17.251 11.957C21.438 12.281 24.337 15.735 24 20Z" fill="currentColor"/>
          <path d="M24 18.5C23.663 14.235 26.562 10.78 30.749 10.457C31.158 14.637 28.259 18.092 24 18.5Z" fill="currentColor"/>
        </svg>
        <span class="brand-text">
          <span class="brand-name"><span class="one">1</span>acrefarms<span class="tm">™</span></span>
          <span class="brand-est">Bharat</span>
        </span>
      </a>
      <details class="menu"><summary aria-label="Menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" aria-hidden="true"><path class="m-open" d="M4 7h16M4 12h16M4 17h16"/><path class="m-shut" d="M6 6l12 12M18 6L6 18"/></svg></summary></details>
      <ul class="nav-links">
        <li><a href="/#spices">Our Packs</a></li>
        <li><a href="/#story">Our Story</a></li>
        <li class="nav-more"><a href="/recipes/">Recipes</a></li>
        <li class="nav-more"><a href="/learn/">Guides</a></li>
        <li class="nav-more"><a href="/history/">History</a></li>
      </ul>
      <!--LANG-->
      <a class="btn btn-green nav-shop" href="/#spices">Shop all packs</a>
    </nav>
  </header><script src="/phone.js" defer></script>"""
# Phone menu (24-12-2026, Bhargava: "everyone looks at us on phone"): the <details class="menu"> button opens the same
# .nav-links list that laptops show in a row (styles.css PHONE block), so there is one list and its words are translated
# once. phone.js closes it on a tap outside and adds the phone Buy bar on recipe and history pages.
# While CHECKOUT_LIVE every header gets the cart link right after the language menu (build_i18n localises it).
HEADER = HEADER_AMAZON_ONLY.replace("      <!--LANG-->\n", f"      <!--LANG-->\n      {cart_link()}\n", 1) \
    if CHECKOUT_LIVE else HEADER_AMAZON_ONLY


RECIPES_LINK = '        <a href="/recipes/">Recipes</a>'
GUIDES_LINK = '        <a href="/learn/">Guides</a>'
HISTORY_LINK = '        <a href="/history/">History</a>'
# Google review line in every footer (Bhargava 06-11-2026). Our Business Profile's own write-a-review link;
# fixed wording, no stars/reward. build_i18n swaps in the translation (ui.review) or drops the line.
REVIEW_URL = "https://g.page/r/CSwkMxt_n2McEAI/review"
REVIEW_LINE = '    <p class="footer-review"><a href="https://g.page/r/CSwkMxt_n2McEAI/review" target="_blank" rel="noopener">Bought our packs? Review us on Google</a></p>\n'
STORE_LINK = f'        <a href="{AMAZON_STORE}" target="_blank" rel="noopener">Our Amazon store</a>'


# Social icons for the shared footer (06-11-2026: site <-> YouTube/Instagram linked). Instagram was removed 19-11-2026
# (account disabled by Meta) and put back 30-11-2026 (Meta restored it 29-11: "we got this wrong"). translate="no" keeps
# the icon links out of the 22-language segment translation, so no language page needs new strings.
SOCIAL = """        <div class="footer-social" translate="no">
          <a href="https://www.instagram.com/1acrefarms/" aria-label="1acrefarms on Instagram" target="_blank" rel="noopener">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="1.15" fill="currentColor" stroke="none"/></svg>
          </a>
          <a href="https://www.youtube.com/@1acrefarms" aria-label="1acrefarms on YouTube" target="_blank" rel="noopener">
            <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31.4 31.4 0 0 0 0 12a31.4 31.4 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31.4 31.4 0 0 0 24 12a31.4 31.4 0 0 0-.5-5.8zM9.6 15.6V8.4l6.3 3.6-6.3 3.6z"/></svg>
          </a>
          <a href="https://www.facebook.com/1acrefarmsindia" aria-label="1acrefarms on Facebook" target="_blank" rel="noopener">
            <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M22 12a10 10 0 1 0-11.56 9.88v-6.99H7.9V12h2.54V9.8c0-2.5 1.49-3.89 3.77-3.89 1.09 0 2.24.2 2.24.2v2.46h-1.26c-1.24 0-1.63.77-1.63 1.56V12h2.78l-.44 2.89h-2.34v6.99A10 10 0 0 0 22 12z"/></svg>
          </a>
          <a href="https://www.linkedin.com/company/1acrefarms/" aria-label="1acrefarms on LinkedIn" target="_blank" rel="noopener">
            <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>
          </a>
        </div>"""

# Our videos on YouTube (tools/youtube.json, {"videos": {name: {"video": url, "short": url}}}), written by the
# nightly YouTube routine. A page's video gets a small "▶ YouTube" link to the same video there.
# No aria-label on it: i18n_pages extracts every alt/aria-label inside <main> as a segment (translate="no" or not),
# which would make the language copies of that page stale. title= is not extracted.
# Pack-page photo galleries (Shiva 21-11-2026; Bhargava: "add more pics to website too"). tools/gallery.json is written
# by tools/gallery_prep.py from our REAL photos (studio back, crops of the printed pouch, shop photos; nothing drawn).
# The front pack photo stays the first and largest image (the page's LCP); the gallery is a row of small lazy thumbnails
# under it. Tapping one shows that photo in the same fixed-size box (no layout shift); without JS the link opens it.
# Alt text = "<pack name>: <label>"; the language pages use the OPTIONAL keys ui.g_<kind> / ui.g_more (English until
# translated and back-checked).
GALLERY_JSON = ROOT / "tools" / "gallery.json"
GALLERY = json.loads(GALLERY_JSON.read_text(encoding="utf-8")) if GALLERY_JSON.exists() else {}
GALLERY_LABELS = {"more": "More photos of this pack", "back": "back of the pack", "closeup": "front of the pack, close up",
                  "story": "the story printed on the pack", "nutrition": "nutrition table on the pack",
                  "care": "maker and storage details on the pack", "angle": "the pack seen from the side",
                  "shelf": "the pack on our shop shelf", "stocked": "packs on the shelf in our shop"}
GALLERY_JS = ("<script>(function(){var g=document.querySelector('.pdp-gallery'),box=document.querySelector('.pdp-media .pack-media'),"
              "main=box&&box.querySelector('img');if(!g||!main)return;var front=main.getAttribute('src');"
              "g.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a.pg-thumb');if(!a)return;"
              "e.preventDefault();var h=a.getAttribute('href');main.src=h;main.alt=a.querySelector('img').alt;"
              "box.classList.toggle('is-photo',h!==front);g.querySelectorAll('.pg-thumb').forEach(function(x){"
              "x.classList.toggle('is-on',x===a);x.removeAttribute('aria-current');});a.setAttribute('aria-current','true');});})();</script>")


def gallery(p, front_src, front_alt, name, labels=None):
    """The thumbnail row under the front pack photo. labels: plain-text {kind: label} (English by default); name: the
    pack name as shown on this page (plain text). Returns "" for a pack with no gallery photos."""
    rows = GALLERY.get(p["code"]) or []
    if not rows:
        return ""
    lab = {**GALLERY_LABELS, **(labels or {})}
    esc = lambda t: html.escape(t, quote=True)
    thumbs = [f'<a class="pg-thumb is-on" href="{front_src}" aria-current="true"><img src="{front_src}" alt="{esc(front_alt)}" '
              f'width="160" height="224" loading="lazy" decoding="async" /></a>']
    for r in rows:
        thumbs.append(f'<a class="pg-thumb" href="{r["src"]}"><img src="{r["thumb"]}" alt="{esc(name + ": " + lab[r["kind"]])}" '
                      f'width="{r["tw"]}" height="{r["th"]}" loading="lazy" decoding="async" /></a>')
    return (f'\n        <div class="pdp-gallery" role="group" aria-label="{esc(lab["more"])}">\n          '
            + "\n          ".join(thumbs) + "\n        </div>" + GALLERY_JS)


# Full pack label (FSSAI Central licence query 4, 26-11-2026: the officer saw only the front). A section under the buy box
# shows the studio front photo, the PRINTED back (customer-care panel included, as on the pouch) and a side photo, each
# a display copy linking to the full-size file; a link in the buy box jumps to it. Photos: tools/label.json, written by
# tools/gallery_prep.py. English here; the language pages pass ui.label_title / ui.label_note / ui.g_front.
LABEL_JSON = ROOT / "tools" / "label.json"
LABEL_PHOTOS = json.loads(LABEL_JSON.read_text(encoding="utf-8")) if LABEL_JSON.exists() else {}
LABEL_TEXT = {"title": "Full pack label", "front": "front of the pack",
              "note": "All label text is printed on the front and back panels. MRP, unit sale price, batch number and the "
                      "packed-on, best-before and use-by dates are printed on each pouch at packing."}


def label_link(p, title=None):
    """'Full pack label ↓' in the buy box (title is HTML; English by default)."""
    if not LABEL_PHOTOS.get(p["code"]):
        return ""
    return f'\n        <p class="pdp-label-link"><a href="#full-label">{title or LABEL_TEXT["title"]} <span aria-hidden="true">↓</span></a></p>'


def full_label(p, name, title=None, note=None, labels=None):
    """The Full pack label section. title/note: HTML (English by default); labels: plain-text {front, back, angle};
    name: the pack name as shown on this page (plain text). Returns "" for a pack with no label photos."""
    ph = LABEL_PHOTOS.get(p["code"]) or {}
    if not ph.get("front") or not ph.get("back"):
        return ""
    lab = {**GALLERY_LABELS, "front": LABEL_TEXT["front"], **(labels or {})}
    esc = lambda t: html.escape(t, quote=True)
    figs = []
    for kind in ("front", "back", "angle"):
        r = ph.get(kind)
        if not r:
            continue
        cap = lab[kind][:1].upper() + lab[kind][1:]
        # a language page still showing the English caption marks it as English
        eng = ' lang="en" dir="ltr"' if labels is not None and kind not in labels else ""
        figs.append(f'<figure class="pl-{kind}"><a href="{r["src"]}" target="_blank" rel="noopener"><img src="{r["mid"]}" '
                    f'alt="{esc(name + ": " + lab[kind])}" width="{r["mw"]}" height="{r["mh"]}" decoding="async" /></a>'
                    f'<figcaption{eng}>{esc(cap)}</figcaption></figure>')
    return (f'\n\n    <section class="pdp-label" id="full-label">\n      <h2>{title or LABEL_TEXT["title"]}</h2>\n'
            f'      <p class="pl-note">{note or LABEL_TEXT["note"]}</p>\n      <div class="pl-grid">\n        '
            + "\n        ".join(figs) + "\n      </div>\n    </section>")


# Google Merchant Center free listings (Shiva 19-11; Bhargava 21-11: "now do the merchant center feed"). One RSS 2.0
# feed at /merchant-feed.xml, rebuilt with every build from the same PACKS / catalogue / gallery data, so the price,
# stock and photos Google shows can never drift from the pages. Merchant Center fetches it on a schedule (account
# setting). Shipping (free; handling + transit by region) and the return policy are ACCOUNT settings in Merchant Center,
# not feed attributes, so the delivery promise there matches policies.html region by region.
# GTINs: GS1 EANs printed on each pouch (barcode on the back), the same as the Amazon.in and Meta catalogue listings.
GTIN = {"TURM": "8908032868006", "KPAS": "8908032868013", "SANN": "8908032868020", "TEJA": "8908032868037",
        "CBEL": "8908032868044", "TBEL": "8908032868051", "CASH": "8908032868068"}
# Google product taxonomy ids (checked against taxonomy-with-ids.en-US.txt, 21-11-2026):
# 1529 Seasonings & Spices > Herbs & Spices; 503734 Cooking & Baking Ingredients > Sugar & Sweeteners; 433 Nuts & Seeds.
GOOGLE_CATEGORY = {"TURM": 1529, "KPAS": 1529, "SANN": 1529, "TEJA": 1529, "CBEL": 503734, "TBEL": 503734, "CASH": 433}
# Main feed image (11-12-2026, SEO audit M2): the photographed pouch front cut out on plain white, the same file the pack page's
# "Full pack label" section shows (tools/label.json front = /assets/packs/gallery/<slug>/00-front.jpg, square, 1537-1600 px;
# a camera photo, only the backdrop replaced, no text added). Google wants a plain background with the product filling most
# of the frame. The studio photo of the pouch (Veduka, 13-11; dark counter) and the gallery follow as additional images.
POUCH_PHOTO = {"TURM": "turmeric", "KPAS": "hill-turmeric", "SANN": "sannam-chilli", "TEJA": "teja-chilli",
               "CBEL": "cane-jaggery", "TBEL": "palm-jaggery", "CASH": "cashew"}
FEED_MAIN_MIN_PX = 800
# Shopping titles (feed only; the pages keep seo_title()). Brand + product + the common names people type (Telugu and
# Hindi, in Latin letters: Telugu is not a Merchant Center feed language) + size, inside the first ~70 characters Google
# shows, then the settled origin words. English / Latin script only; claim-filtered in merchant_feed().
FEED_TITLE = {
    "TURM": "1acrefarms Turmeric Powder (Haldi, Pasupu) 540 g – Grown in Palnadu & Guntur, Andhra Pradesh",
    "KPAS": "1acrefarms Hill Turmeric Powder (Konda Pasupu, Pahadi Haldi) 540 g – Araku & Maredumilli Hills",
    "SANN": "1acrefarms Sannam Red Chilli Powder (Sannam Kaaram, Lal Mirch) 540 g – Grown in Palnadu & Guntur",
    "TEJA": "1acrefarms Teja Red Chilli Powder (Teja Kaaram, Lal Mirch) 540 g, Extra Hot – Grown in Palnadu & Guntur",
    "CBEL": "1acrefarms Cane Jaggery (Cheruku Bellam, Gud) 540 g – Dark, Slow-Boiled, Chittoor & Anakapalli",
    "TBEL": "1acrefarms Palm Jaggery (Thati Bellam, Taad Gud) 540 g – Palmyra Jaggery, Godavari Delta",
    "CASH": "1acrefarms Cashew Kernels, Whole & Unsalted (Jeedipappu, Kaju) 540 g – Andhra Coast",
}
MERCHANT_FEED = ROOT / "merchant-feed.xml"


def feed_title(p):
    """The Shopping title; stops the build if it drifts from the pack (size, Telugu name, brand) or leaves Latin script."""
    t = FEED_TITLE.get(p["code"], "")
    size = f"{p['g']} g"
    if not t.startswith("1acrefarms ") or size not in t[:70] or p["local"].lower() not in t.lower() \
            or not re.fullmatch(r"[\x20-\x7e–]+", t) or len(t) > 150:
        sys.exit(f"merchant feed: FEED_TITLE[{p['code']}] must start with the brand, carry {p['local']!r} and {size!r} in the "
                 f"first 70 characters, stay in Latin script and under 150 characters: {t!r}")
    return t


def feed_images(p):
    """[main, additional...]: the white-background front cut-out first (when present and >= FEED_MAIN_MIN_PX), then the
    studio pouch photo and the gallery."""
    code = p["code"]
    pouch = f"{SITE}/assets/brand/br/1acrefarms-{POUCH_PHOTO[code]}-pouch.jpg"
    gal = [SITE + r["src"] for r in GALLERY.get(code, [])]
    front = (LABEL_PHOTOS.get(code) or {}).get("front") or {}
    ok = front.get("src") and (ROOT / front["src"].lstrip("/")).exists() and min(front.get("w", 0), front.get("h", 0)) >= FEED_MAIN_MIN_PX
    if not ok:
        print(f"WARNING merchant feed: {code} has no front cut-out of {FEED_MAIN_MIN_PX}+ px in tools/label.json; "
              "main image = the studio pouch photo")
        return [pouch] + gal
    return [SITE + front["src"], pouch] + feed_gallery_order([u for u in gal if u != SITE + front["src"]])


# Shopping carousel order (Merchant audit M7, 11-12-2026): views a shopper can use first (studio angle, shelf, stocked),
# then back, nutrition and close-up. The 03-story and 05-care crops are back-of-pack text strips: left out of the feed.
FEED_GALLERY_ORDER = ["06-angle", "07-shelf", "08-stocked", "01-back", "04-nutrition", "02-closeup"]


def feed_gallery_order(urls):
    rank = lambda u: next((i for i, k in enumerate(FEED_GALLERY_ORDER) if f"/{k}." in u or u.rsplit("/", 1)[-1].startswith(k)), None)
    keep = [u for u in urls if rank(u) is not None]
    return sorted(keep, key=rank)


def gtin_ok(g):
    """GS1 check digit (EAN-13)."""
    if not re.fullmatch(r"\d{13}", g or ""):
        return False
    total = sum(int(d) * (3 if i % 2 else 1) for i, d in enumerate(g[:12]))
    return (10 - total % 10) % 10 == int(g[12])


def feed_sale(p):
    """sale_price + sale_price_effective_date for the EARLIEST website offer on this pack that has not ended (Google applies
    the dates). NOT for an offer with a prior price (from 01-01-2027): Google would show the MRP struck through next to it,
    a reduction announced against the MRP instead of the prior price (ChittaGupta 10-12). Such an offer goes into the feed
    as the plain price while it runs (feed_price), and the site is rebuilt at its start and end (crons)."""
    states = [st for st in offer_states(p) if not st[2]]
    if not states:
        return []
    o, price, _ = states[0]
    s, e = _win(o)
    iso = lambda d: d.strftime("%Y-%m-%dT%H:%M%z")
    return [f"<g:sale_price>{price}.00 INR</g:sale_price>", f"<g:sale_price_effective_date>{iso(s)}/{iso(e)}</g:sale_price_effective_date>"]


def feed_price(p):
    """The feed's plain price: the running prior-price offer's price (Sankranti) at build time, else the MRP."""
    return next((price for o, price, prior in offer_states(p) if prior and running(o)), p["mrp"])


# Feed-only text (Merchant audit M6, 11-12-2026). PACKS category and the pages stay as they are. Every name here is
# already on the pack pages (te, hi, hi_tr). No price, delivery or offer words: Google forbids promotional text here.
FEED_TYPE = {
    "TURM": "Grocery > Spices & Masalas > Turmeric Powder (Haldi, Pasupu)",
    "KPAS": "Grocery > Spices & Masalas > Turmeric Powder (Haldi, Pasupu) > Hill Turmeric (Konda Pasupu)",
    "SANN": "Grocery > Spices & Masalas > Red Chilli Powder (Lal Mirch, Kaaram) > Sannam",
    "TEJA": "Grocery > Spices & Masalas > Red Chilli Powder (Lal Mirch, Kaaram) > Teja, Extra Hot",
    "CBEL": "Grocery > Sugar & Jaggery > Jaggery (Gud, Bellam) > Cane Jaggery (Cheruku Bellam)",
    "TBEL": "Grocery > Sugar & Jaggery > Jaggery (Gud, Bellam) > Palm Jaggery (Thati Bellam)",
    "CASH": "Grocery > Dry Fruits & Nuts > Cashew Nuts (Kaju, Jeedipappu) > Whole, Unsalted",
}
FEED_ALSO = {
    "TURM": "Also called pasupu (పసుపు) in Telugu and haldi (हल्दी) in Hindi.",
    "KPAS": "Also called konda pasupu (కొండ పసుపు) in Telugu and pahadi haldi (पहाड़ी हल्दी) in Hindi.",
    "SANN": "Red chilli powder, called sannam kaaram (సన్నం కారం) in Telugu and lal mirch powder in Hindi.",
    "TEJA": "Red chilli powder, called teja kaaram (తేజ కారం) in Telugu and lal mirch powder in Hindi.",
    "CBEL": "Also called cheruku bellam (చెరుకు బెల్లం) in Telugu and gud (गन्ने का गुड़) in Hindi.",
    "TBEL": "Also called thati bellam (తాటి బెల్లం) in Telugu and taad gud (ताड़ का गुड़) in Hindi.",
    "CASH": "Also called jeedipappu (జీడిపప్పు) in Telugu and kaju (काजू) in Hindi.",
}


def feed_texts(p):
    """(product_type, highlights, [(detail name, value)]) for one pack: plain facts from PACKS."""
    note = text_of(p["note"]).replace(" · ", ", ")
    highlights = [text_of(p["origin"]), note[:1].upper() + note[1:],
                  "Ingredients: " + text_of(p["ingredients"]).rstrip("."),
                  f"{p['g']} g resealable zip pouch, packed in Narasaraopet, Andhra Pradesh"] + ([p["allergen"]] if p.get("allergen") else [])
    details = [("Origin", text_of(p["origin"])), ("Packed in", "Narasaraopet, Andhra Pradesh"),
               ("Ingredients", text_of(p["ingredients"])), ("Net quantity", f"{p['g']} g")] + \
              ([("Allergen", p["allergen"])] if p.get("allergen") else [])
    return FEED_TYPE[p["code"]], highlights, details


def feed_item(p):
    """One <item> for Merchant Center (plain facts; the claim filters run on it in merchant_feed())."""
    code = p["code"]
    x = lambda t: html.escape(str(t), quote=False)
    title = feed_title(p)
    desc = " ".join(t for t in [text_of(p["lede"]), FEED_ALSO[code], "Uses: " + " ".join(text_of(u) for u in p["uses"][:2]),
                                "Ingredients: " + text_of(p["ingredients"]), p.get("allergen", ""),
                                f"Net quantity: {p['g']} g, in a resealable zip pouch."] if t)
    ptype, highlights, details = feed_texts(p)
    imgs = feed_images(p)
    # RSS 2.0 item: title, link and description are plain RSS elements (no g: prefix); everything else is g: (Google
    # answer 160589). maximum_retail_price is India-only and shown in free listings; our price IS the MRP.
    lines = [f"<g:id>1AF-{code}-{p['g']:04d}</g:id>", f"<title>{x(title)}</title>", f"<description>{x(desc)}</description>",
             f"<link>{SITE}/{p['slug']}/</link>", f"<g:image_link>{imgs[0]}</g:image_link>"]
    lines += [f"<g:additional_image_link>{u}</g:additional_image_link>" for u in imgs[1:11]]
    lines += [f"<g:availability>{'in_stock' if direct(p) else 'out_of_stock'}</g:availability>",
              f"<g:price>{feed_price(p)}.00 INR</g:price>", f"<g:maximum_retail_price>{p['mrp']}.00 INR</g:maximum_retail_price>",
              *feed_sale(p),
              "<g:brand>1acrefarms</g:brand>", f"<g:gtin>{GTIN[code]}</g:gtin>",
              "<g:condition>new</g:condition>", f"<g:google_product_category>{GOOGLE_CATEGORY[code]}</g:google_product_category>",
              f"<g:product_type>{x(ptype)}</g:product_type>",
              f"<g:unit_pricing_measure>{p['g']} g</g:unit_pricing_measure>", "<g:unit_pricing_base_measure>1 kg</g:unit_pricing_base_measure>"]
    lines += [f"<g:product_highlight>{x(h)}</g:product_highlight>" for h in highlights]
    lines += [f"<g:product_detail><g:section_name>Pack details</g:section_name><g:attribute_name>{x(n)}</g:attribute_name>"
              f"<g:attribute_value>{x(v)}</g:attribute_value></g:product_detail>" for n, v in details]
    every_text = " ".join([title, desc, ptype] + highlights + [v for _, v in details])
    return title, every_text, "    <item>\n      " + "\n      ".join(lines) + "\n    </item>"


def merchant_feed(live):
    """Write /merchant-feed.xml: every live pack sold on this website (none while CHECKOUT_LIVE is off)."""
    import build_recipes as br  # same claim filters as the language pages (build_i18n.problem)
    import build_guides as bg
    items = []
    for p in live:
        if p["code"] not in GTIN or not gtin_ok(GTIN[p["code"]]):
            sys.exit(f"merchant feed: {p['code']} has no valid GTIN in build_pages.GTIN")
        if not direct(p):
            continue
        title, desc, item = feed_item(p)
        for rx in (BANNED, br.CLAIMS, bg.RISKY):
            hit = rx.search(title + " " + desc)  # desc = every text field of the item (title, description, type, highlights, details)
            if hit:
                sys.exit(f"merchant feed: claim word {hit.group(0)!r} in {p['code']} feed text")
        items.append(item)
    MERCHANT_FEED.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0">\n'
                             f"  <channel>\n    <title>1acrefarms</title>\n    <link>{SITE}/</link>\n"
                             "    <description>1acrefarms packs sold on 1acrefarms.co.in</description>\n"
                             + "\n".join(items) + "\n  </channel>\n</rss>\n", encoding="utf-8")
    print(f"wrote merchant-feed.xml with {len(items)} items")


# /llms.txt (llmstxt.org; AI search audit 11-12-2026): a plain-fact map of the site for AI assistants and agent tools.
# Generated with every build from the same PACKS / catalogue / marketplace / footer / policy data as the pages, so it
# cannot drift from them. No prices (they change by date with the website offers). The merchant feed's claim filters run
# on the whole file and stop the build on a hit. English only; not listed in sitemap.xml.
LLMS_TXT = ROOT / "llms.txt"


def llms_txt(live):
    import build_recipes as br  # lazy, as in merchant_feed()
    import build_guides as bg
    import build_i18n as bi

    def plain(s):
        return re.sub(r"\s+", " ", text_of(s).replace("\xa0", " ")).strip()

    def md(s):  # link text: no brackets inside [ ]
        return plain(s).replace("[", "(").replace("]", ")")

    terms = seller_terms()
    grams = sorted({p["g"] for p in live})
    size = f"{grams[0]} g each" if len(grams) == 1 else "in " + ", ".join(f"{g} g" for g in grams) + " packs"
    markets = [MARKET_NAMES[m] for m in MARKET_NAMES if any(MARKETS.get(m, {}).get(p["code"]) for p in live)]
    elsewhere = (["Amazon.in"] if any(amazon_link(p) for p in live) else []) + markets
    also = ", ".join(elsewhere[:-1]) + (" and " if len(elsewhere) > 1 else "") + elsewhere[-1] if elsewhere else ""
    names = [p["name"] for p in live]
    packs_list = ", ".join(names[:-1]) + " and " + names[-1] if len(names) > 1 else names[0]
    here = any(direct(p) for p in live)
    order = ((f"Order on {SITE}/ with free delivery anywhere in India" + (f", or on {also}." if also else "."))
             if here else (f"Order on {also}." if also else ""))
    gstin = re.search(r"GSTIN (\w+)", footer_base()).group(1)
    lic = [f"FSSAI Reg. No. (packing unit) {FSSAI_REG}"] + ([f"{FSSAI_ECOM_LIC_LABEL} {FSSAI_ECOM_LIC}"] if FSSAI_ECOM_LIC else [])
    out = ["# 1acrefarms", "",
           f"> 1acrefarms is a food brand from Narasaraopet, Palnadu district, Andhra Pradesh, India. It sells {len(live)} packs, "
           f"{size}: {packs_list}, each from a named place in Andhra Pradesh and all packed in Narasaraopet. {order}", "",
           "Plain facts from the website and the printed packs (this file is written by the site build).", "",
           '- Brand name: 1acrefarms, written as one word (people also type "1 acre farms").']
    if here:
        out.append(f"- Ordering on the website: {plain(SHIP_HERE_INTRO)}")
        out.append(f"- Dispatch and delivery: {plain(terms['delivery'])}")
        out.append(f"- Cancellation, returns and refunds: {plain(terms['returns'])}")
    out += [f"- Customer care (call or WhatsApp): {plain(CARE_PHONE)}; email {CARE_EMAIL}.",
            f"- Walk-in shop: {plain(SHOP_ADDRESS)} ({ADDR_LABELS['hours']}).",
            f"- Registered office: {plain(OFFICE_ADDRESS)}.",
            f"- Licences: {'; '.join(lic)}; GSTIN {gstin}.", "",
            f"## Packs ({size})", ""]
    for p in live:
        url = f"{SITE}/{p['slug']}/"
        buy = ([f"[1acrefarms.co.in]({url})"] if direct(p) else []) + \
              ([f"[Amazon.in]({amazon_link(p)})"] if amazon_link(p) else [])
        for m, name in MARKET_NAMES.items():
            u = MARKETS.get(m, {}).get(p["code"])
            if u:
                n = re.search(r"pack-of-(\d+)", u)
                buy.append(f"[{name}{f' (pack of {n.group(1)})' if n else ''}]({u})")
        out.append(f"- [{md(p['name'])} ({md(p['local'])}, {p['te']})]({url}): {plain(p['origin'])}. {plain(p['lede'])} "
                   f"Net weight {p['g']} g." + (f" Order: {', '.join(buy)}." if buy else " Not available to order online yet."))
    out += ["", "## Buyer guides", "", f"- [All guides]({SITE}/learn/)"]
    out += [f"- [{md(bg.list_name(g))}]({SITE}/learn/{g['slug']}/)" for g in bg.LIVE]
    import build_history as bh
    out += ["", "## History (Andhra and Telangana food history: short reels with text and sources)", "", f"- [All stories]({SITE}/history/)"]
    out += [f"- [{md(s['h1'])}]({SITE}/history/{s['slug']}/)" for s in bh.STORIES]
    out += ["", "## Recipes (Andhra and Telugu home cooking with our packs)", "", f"- [All recipes]({SITE}/recipes/)"]
    out += [f"- [{md(r['name'])} ({md(r['gloss'])})]({SITE}/recipes/{r['slug']}/)" for r in br.RECIPES]
    langs, _ = bi.plan(live)
    out += ["", "## Other languages", "",
            f"The home page and pack pages are also published in {len(langs)} Indian languages, with the recipes and guides "
            "that are translated so far:", ""]
    out += [f"- [{bi.LANG[c]['english']} ({bi.LANG[c]['native']})]({SITE}/{c}/)" for c in langs]
    out += ["", "## Policies", "",
            f"- [Shipping and delivery]({SITE}/policies.html#shipping)",
            f"- [Cancellation, returns and refunds]({SITE}/policies.html#returns)",
            f"- [Payment]({SITE}/policies.html#payment)",
            f"- [Privacy]({SITE}/policies.html#privacy)",
            f"- [Terms of sale]({SITE}/policies.html#terms)",
            f"- [Seller details and grievance officer]({SITE}/policies.html#seller)",
            "", "## Optional", "", f"- [Our Amazon.in store]({AMAZON_STORE})"]
    social = re.findall(r'<a href="([^"]+)" aria-label="1acrefarms on (\w+)"', SOCIAL)  # the footer's profile links
    out += [f"- [{name}]({u})" for u, name in social]
    text = "\n".join(out) + "\n"
    for rx in (BANNED, br.CLAIMS, bg.RISKY):
        hit = rx.search(text)
        if hit:
            sys.exit(f"llms.txt: claim word {hit.group(0)!r} near {text[max(0, hit.start() - 60):hit.end() + 60]!r}")
    if "₹" in text or re.search(r"\bMRP\s*\d|\bRs\.?\s*\d|\bINR\s*\d", text):
        sys.exit("llms.txt: a price slipped in (prices change by date; keep them on the pages only)")
    LLMS_TXT.write_text(text, encoding="utf-8")
    print(f"wrote llms.txt ({len(text.encode('utf-8'))} bytes, {len(live)} packs)")


# "Also on" line under the buy buttons (Bhargava 22-11-2026: "Add JioMart and Meesho"): our listings on other
# marketplaces, for buyers who prefer them (JioMart and Meesho offer cash on delivery; this site is prepaid). Our own
# checkout stays first. Which packs are live where comes from Shiva's docs/marketing/channels_live.json (<m>_live +
# <m>_urls); the build copies it to tools/marketplaces.json so a build without docs/ uses the last known list. A new
# marketplace (Flipkart) appears the day Shiva lists it live there. Names stay in Latin letters on every page.
CHANNELS_SRC = ROOT / "docs" / "marketing" / "channels_live.json"
MARKETS_JSON = ROOT / "tools" / "marketplaces.json"
MARKET_NAMES = {"flipkart": "Flipkart", "meesho": "Meesho", "jiomart": "JioMart"}  # same order as cta.py
ALSO_ON_LABEL = "Also on:"


def load_markets():
    if CHANNELS_SRC.exists():
        src = json.loads(CHANNELS_SRC.read_text(encoding="utf-8"))
        out = {}
        for m in MARKET_NAMES:
            urls = src.get(f"{m}_urls") or {}
            live = {c: urls[c] for c in (src.get(f"{m}_live") or []) if re.fullmatch(r"https://[^\s\"<>]+", urls.get(c, ""))}
            if live:
                out[m] = dict(sorted(live.items()))
        text = json.dumps(out, indent=1) + "\n"
        if not MARKETS_JSON.exists() or MARKETS_JSON.read_text(encoding="utf-8") != text:
            MARKETS_JSON.write_text(text, encoding="utf-8")
        return out
    return json.loads(MARKETS_JSON.read_text(encoding="utf-8")) if MARKETS_JSON.exists() else {}


MARKETS = load_markets()


def also_on(p, label=None):
    """'Also on: Amazon.in · Meesho · JioMart' (only where the pack is live); label is HTML (English by default)."""
    links = []
    if amazon_link(p):
        links.append(("Amazon.in", amazon_link(p), "amazon"))
    for m, name in MARKET_NAMES.items():
        u = MARKETS.get(m, {}).get(p["code"])
        if u:
            links.append((name, u, m))
    if not links:
        return ""
    a = " · ".join(f'<a href="{html.escape(u, quote=True)}" target="_blank" rel="noopener" lang="en" dir="ltr" '
                   f'onclick="window.gtag&amp;&amp;gtag(\'event\',\'marketplace_click\',{{market:\'{m}\',pack:\'{p["code"]}\'}})">{n}</a>'
                   for n, u, m in links)
    return f'\n        <p class="pdp-also">{label or ALSO_ON_LABEL} {a}</p>'


YT_JSON = ROOT / "tools" / "youtube.json"
YT = json.loads(YT_JSON.read_text(encoding="utf-8")).get("videos", {}) if YT_JSON.exists() else {}
VIDEO_PAGES = json.loads((ROOT / "tools" / "videos.json").read_text(encoding="utf-8"))  # our own page per reel: tools/build_videos.py
VIDEO_PAGE = {v["yt"]: f"/videos/{v['slug']}/" for s in VIDEO_PAGES["shelves"] for v in s["videos"]}  # {YouTube id: its page}


def youtube_link(name):
    """'▶ YouTube' to the long video (else the Short); when both exist, a second '▶ Short' pill links the Short too,
    so every twin Short is linked from its page (website_video_seo.md P1-2, 15-12-2026). Both are product names in a
    translate="no" line: no new strings for the language pages."""
    v = YT.get(name, {})
    url = v.get("video") or v.get("short")
    short = (f' <a href="{v["short"]}" target="_blank" rel="noopener" title="Watch the Short on YouTube">&#9654; Short</a>'
             if v.get("video") and v.get("short") else "")
    return (f'\n<p class="yt-watch" translate="no"><a href="{url}" target="_blank" rel="noopener" '
            f'title="Watch on YouTube">&#9654; YouTube</a>{short}</p>') if url else ""


# Brand Shorts with no video of their own on the site (pack reels, quick recipes, nostalgia, origin, Sankranti teasers):
# a "More on YouTube" row of thumbnails links each one from the page its own order link points to
# (docs/marketing/video/yt_seo_1512/website_video_seo.md Appendix A, 15-12-2026). The URL comes from tools/youtube.json
# by name, so a name that is not linked there (not public yet; never the unlisted mkt-* cuts) is left out. alt = the
# English part of the video's YouTube title (the 15-12 standard titles). The videos are not played on the page, so no
# VideoObject. English pages only: build_i18n.no_yt_more() takes the row out of the language copies (no new pieces).
PAGE_SHORTS = {
    "/turmeric-powder/": [
        ("reel-turm-v6", "Turmeric Powder | Sun-Dried, Stone-Ground Pasupu"),
        ("nos-pasupu-paalu", "Turmeric Milk at Night | December Nights, Amma's Pasupu Palu"),
        ("rec-pasupu-annam", "Turmeric Rice Quick Recipe | Pasupu Annam, Haldi Chawal")],
    "/hill-turmeric-powder/": [
        ("reel-kpas-v7", "Konda Pasupu | Hill Turmeric Powder from Araku and Maredumilli"),
        ("origin-hill-turmeric", "Where Konda Pasupu Grows | Hill Turmeric"),
        ("nos-santha-day", "Konda Pasupu Memories | Santha Day in the Hills")],
    "/sannam-chilli-powder/": [
        ("reel-sann-v6", "Guntur Red Chilli Powder | Sannam Chilli, Medium Heat"),
        ("origin-chilli-yards", "Chilli Drying Yards from the Air | Red Chilli Drying"),
        ("nos-first-muddha", "Karam Annam | Hot Rice, Karam and Ghee"),
        ("nos-sunday-idli-mornings", "Idli Karam Podi | Sunday Idli Mornings")],
    "/teja-chilli-powder/": [
        ("reel-teja-v6", "Hot Chilli Powder | Teja Chilli, Extra Hot Guntur Red Chilli"),
        ("rec-teja-tadka", "Tadka for Dal | Teja Chilli Talimpu in 30 Seconds"),
        ("nos-rainy-evenings", "Rainy Day Snacks | Rainy Evenings, Corner Bajji Stall")],
    "/cane-jaggery/": [
        ("reel-cbel-v6", "Sugarcane Jaggery | Slow-Boiled in Open Pans"),
        ("rec-bellam-chai", "Gud Wali Chai | Bellam Tea Quick Recipe"),
        ("nos-dhanurmasam", "Dhanurmasam Mornings | Bellam Pongali on the Fire"),
        ("snk-teaser-bhogi", "Bhogi Festival 2027 | Bhogi Mantalu, Muggulu and Kites")],
    "/palm-jaggery/": [
        ("reel-tbel-v6", "Palm Jaggery from Palmyra Sap | Thati Bellam, Karupatti"),
        ("origin-palmyra-dawn", "Palmyra Palm at Dawn | Thati Chettu, Source of Thati Bellam"),
        ("nos-one-piece", "Palm Jaggery After Lunch | One Piece of Thati Bellam"),
        ("nos-evenings-at-thathas", "Palm Jaggery Coffee | Evenings at Thatha's")],
    "/cashew-kernels/": [
        ("reel-cash-v6", "Cashew Nuts | Whole Kaju, Jeedipappu"),
        ("nos-cashews", "Payasam with Cashews | Sundays at Ammamma's | Telugu Food Memories"),
        ("food-jeedipappu-festive", "Cashew Nuts on the Festive Table | Kaju, Jeedipappu"),
        ("snk-teaser-pongali", "Sweet Pongal for Sankranti 2027 | Bellam Pongali with Cashews")],
    "/recipes/pasupu-paalu/": [
        ("rec-pasupu-paalu-v4", "Turmeric Milk Quick Recipe | Warm Pasupu Palu with Pepper"),
        ("nos-pasupu-paalu", "Turmeric Milk at Night | December Nights, Amma's Pasupu Palu")],
    "/recipes/paramannam/": [("rec-bellam-paramannam-v4", "Bellam Paramannam Quick Recipe | Gud Ki Kheer")],
    "/recipes/nimmakaya-pulihora/": [("rec-nimmakaya-pulihora-v4", "Lemon Rice Quick Recipe | Nimmakaya Pulihora")],
    "/recipes/pasupu-annam/": [("rec-pasupu-annam", "Turmeric Rice Quick Recipe | Pasupu Annam, Haldi Chawal")],
    "/recipes/bellam-pongali/": [("snk-teaser-pongali", "Sweet Pongal for Sankranti 2027 | Bellam Pongali with Cashews")],
}
YT_MORE = re.compile(r'\n<div class="yt-more" translate="no">.*?</div>', re.S)  # exactly what more_shorts_html() writes


def video_title(vid, words):
    """The reel's title, linked to its own page under /videos/ when it has one (English pages only)."""
    return f'<a href="{VIDEO_PAGE[vid]}">{words}</a>' if vid in VIDEO_PAGE else words


def more_shorts_html(path):
    """The "More on YouTube" thumbnail row for the English page at path ('/turmeric-powder/'), or ''."""
    items = []
    for name, title in PAGE_SHORTS.get(path, ()):
        m = re.search(r"/shorts/([A-Za-z0-9_-]{11})$", YT.get(name, {}).get("short") or "")
        if m:
            vid = m.group(1)
            to = f'href="{VIDEO_PAGE[vid]}"' if vid in VIDEO_PAGE else f'href="https://youtube.com/shorts/{vid}" target="_blank" rel="noopener"'
            items.append(f'<a {to}>'
                         f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="{html.escape(title, quote=True)}" '
                         f'width="480" height="360" loading="lazy" /></a>')
    if not items:
        return ""
    return '\n<div class="yt-more" translate="no"><p class="yt-more-h">More videos</p>\n' + "\n".join(items) + "\n</div>"


def footer(live):
    links = "\n".join([f'        <a href="/{q["slug"]}/">{q["name"]}</a>' for q in live] + [STORE_LINK, RECIPES_LINK, GUIDES_LINK, HISTORY_LINK])
    return f"""  <footer class="footer">
    <div class="container footer-inner">
      <div class="footer-brand">
        <span class="brand-name"><span class="one">1</span>acrefarms<span class="tm">™</span></span>
        <p>Let the soil breathe again. Village desi turmeric, chilli, jaggery and cashew from Andhra Pradesh, packed in Narasaraopet.</p>
{SOCIAL}
      </div>
      <div class="footer-col">
        <h4>Shop</h4>
{links}
      </div>
      <div class="footer-col">
        <h4>Contact</h4>
        <a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp us</a>
        <a href="mailto:1acrefarmsindia@gmail.com">Email us</a>
        <a href="/#story">Our story</a>
      </div>
      <div class="footer-col">
        <h4>Policies</h4>
{GRIEVANCE_LINK}        <a href="/policies.html#shipping">Shipping &amp; delivery</a>
        <a href="/policies.html#returns">Returns &amp; refunds</a>
        <a href="/policies.html#privacy">Privacy</a>
        <a href="/policies.html#terms">Terms of sale</a>
      </div>
    </div>
{REVIEW_LINE}{FOOTER_ADDR}{FOOTER_CARE}{footer_base()}  </footer>"""


# Large image previews in Google results (and Discover) for every indexable page: the pack pages, the home (index.html,
# hand-kept head), the recipe and guide pages and their hubs (build_recipes.head) and the 22 language copies
# (build_i18n.head; the language recipe/guide pages copy the English head). Never on a noindex page (checkout, /o, 404).
ROBOTS_META = '  <meta name="robots" content="max-image-preview:large" />'

# The small picture on the browser tab and on a phone's home screen. Safari shows no SVG icon, so real .ico and .png files
# (25-12-2026): cream tile, green logo; the 16 px one has the plant alone, the ring would blur.
ICON_LINKS = """  <link rel="icon" href="/favicon.ico" sizes="48x48" />
  <link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png" />
  <link rel="icon" type="image/png" sizes="16x16" href="/favicon-16.png" />
  <link rel="apple-touch-icon" href="/apple-touch-icon.png" />"""
OLD_ICON_LINK = '  <link rel="icon" type="image/svg+xml" href="/assets/logo.svg" />'

HEAD_ASSETS = """  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;0,700;1,600&family=Noto+Sans+Telugu:wght@500;600&family=Noto+Sans+Devanagari:wght@500;600&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/styles.css" />
""" + ICON_LINKS


# Pack page "In short" answer + Questions, with FAQPage JSON-LD (AI search audit 11-12-2026; Bhargava: "appear in AI or
# chatbot based searches"). ENGLISH PACK PAGES ONLY: the 22 language pack pages are built by build_i18n.pack_page from
# translated keys and do not show these, so no translation key is added. Every fact is already on the site: the pack page
# (lede, origin, uses, Pack details, the printed label), the buyer guides and the recipes; no process or health claim.
# Names in other languages: native script from the approved pack.<CODE>.name translations (tools/i18n/<lang>.json, the
# bracketed Telugu name dropped; a missing or stale one is left out); Latin spellings only for very common forms
# (haldi, gud, kaju, karupatti). In the text, {TE}/{HI} = the pack's Telugu/Hindi name as on the page, {G} = grams;
# uses = how many of the pack's "How to use" lines open the "What can I make" answer (1 by default).
# Where to buy is built from direct() / amazon_link() / marketplaces.json. pack_qa() runs the claim filters on all of it.
QA_LANGS = (("hi", "Hindi"), ("ta", "Tamil"), ("kn", "Kannada"))
POWDER_STORE = "Keep it in a cool, dry place, use a dry spoon and keep the zip shut after use."
JAGGERY_STORE = ("Jaggery takes in moisture from the air and turns sticky, so once the pack is open keep it in an airtight "
                 "jar in a cool, dry place. If it sets hard, grate it.")
TURMERIC_DIFF = ("Hill turmeric (konda pasupu) grows in hill country, such as the Eastern Ghats around Araku. Plains turmeric "
                 "grows on farmland in districts such as Guntur. Both are boiled, dried and ground, and FSSAI holds both to "
                 "the same standard. Cook with both the same way.")
CHILLI_DIFF = ("Sannam is Telugu for thin, and the chilli is traded as the S4 type; Teja (S17) is a hybrid. Both are grown "
               "around Guntur and sold at its Mirchi Yard. Use Sannam chilli powder for everyday curries, pulusu, pappu and "
               "tomato pachadi, and Teja when you want a dish extra hot; our Teja pack is marked extra hot, so start with less.")
JAGGERY_DIFF = ("Cane jaggery (cheruku bellam) is boiled-down sugarcane juice with a mellow, caramel sweetness: the one for "
                "payasam, pongal and chimmili. Palm jaggery (thati bellam) is boiled-down palmyra sap, darker and deeper in "
                "taste: a favourite in filter coffee and tea. You can swap one for the other gram for gram; start with a "
                "little less palm jaggery.")
PACK_QA = {
    "TURM": dict(english="turmeric powder", latin={"hi": "haldi powder"},
                 quick="Pasupu ({TE}) is turmeric; in Hindi, haldi ({HI}). Our turmeric powder is grown in Palnadu and "
                       "Guntur, sun-dried, stone-ground and packed in Narasaraopet, Andhra Pradesh, in {G} g packs.",
                 origin="It is grown in Palnadu and Guntur, Andhra Pradesh, then sun-dried, stone-ground and packed in "
                        "Narasaraopet.",
                 store=POWDER_STORE, recipes=("nimmakaya-pulihora", "tomato-pappu"),
                 diff_q="How is turmeric different from hill turmeric (konda pasupu)?", diff_a=TURMERIC_DIFF,
                 guide="hill-turmeric-vs-turmeric"),
    "KPAS": dict(english="hill turmeric powder",
                 quick="Konda pasupu ({TE}) is hill turmeric: konda is Telugu for hill and pasupu for turmeric. Ours comes "
                       "from the Araku and Maredumilli hills: whole hill turmeric fingers, packed as fine powder in "
                       "Narasaraopet, Andhra Pradesh, in {G} g packs.",
                 origin="From the Araku and Maredumilli hills of Andhra Pradesh. Whole hill turmeric fingers are packed as "
                        "fine powder in Narasaraopet.",
                 store=POWDER_STORE, recipes=("pasupu-annam", "royyala-iguru"),
                 diff_q="How is konda pasupu different from ordinary turmeric?", diff_a=TURMERIC_DIFF,
                 guide="hill-turmeric-vs-turmeric"),
    "SANN": dict(english="Sannam chilli powder",
                 quick="Sannam kaaram ({TE}) is Sannam chilli powder. Sannam is Telugu for thin, and the chilli is traded "
                       "as the S4 type. Ours is made from whole sun-dried Sannam chillies grown in Palnadu and Guntur, "
                       "packed as fine powder in Narasaraopet, Andhra Pradesh, in {G} g packs.",
                 origin="From whole sun-dried Sannam chillies grown in Palnadu and Guntur, Andhra Pradesh, packed as fine "
                        "powder in Narasaraopet.",
                 store=POWDER_STORE, recipes=("tomato-pachadi", "guddu-pulusu"),
                 diff_q="Sannam or Teja chilli powder: how are they different?", diff_a=CHILLI_DIFF,
                 guide="sannam-vs-teja-chilli"),
    "TEJA": dict(english="Teja chilli powder",
                 quick="Teja kaaram ({TE}) is Teja chilli powder. Teja, also known as S17, is a hybrid chilli. Ours is "
                       "extra hot: Teja chillies grown in Palnadu and Guntur, sun-dried and stone-ground, packed in "
                       "Narasaraopet, Andhra Pradesh, in {G} g packs.",
                 origin="From Teja chillies grown in Palnadu and Guntur, Andhra Pradesh, sun-dried, stone-ground and packed "
                        "in Narasaraopet.",
                 store=POWDER_STORE, recipes=("gongura-pachadi", "kodi-vepudu"), uses=2,
                 diff_q="Teja or Sannam chilli powder: how are they different?", diff_a=CHILLI_DIFF,
                 guide="sannam-vs-teja-chilli"),
    "CBEL": dict(english="cane jaggery", latin={"hi": "gud"},
                 quick="Cheruku bellam ({TE}) is cane jaggery, boiled-down sugarcane juice; in Hindi, gud ({HI}). Ours is "
                       "dark, slow-boiled village desi cane jaggery from the Chittoor and Anakapalli cane belts, packed in "
                       "Narasaraopet, Andhra Pradesh, in {G} g packs.",
                 origin="From the Chittoor and Anakapalli cane belts of Andhra Pradesh: dark, slow-boiled village desi cane "
                        "jaggery, packed in Narasaraopet.",
                 store=JAGGERY_STORE, recipes=("paramannam", "chimmili"),
                 diff_q="How is cheruku bellam different from thati bellam (palm jaggery)?", diff_a=JAGGERY_DIFF,
                 guide="cane-vs-palm-jaggery"),
    "TBEL": dict(english="palm jaggery", latin={"ta": "also called karupatti"},
                 quick="Thati bellam ({TE}) is palm jaggery, boiled-down palmyra sap; in Tamil it is also called "
                       "karupatti. Ours comes from the Godavari delta and is packed in Narasaraopet, Andhra Pradesh, in "
                       "{G} g packs.",
                 origin="From the Godavari delta, made from palmyra sap, and packed in Narasaraopet, Andhra Pradesh.",
                 store=JAGGERY_STORE, recipes=("palm-jaggery-coffee", "sunnundalu"), uses=2,
                 diff_q="How is thati bellam different from cheruku bellam (cane jaggery)?", diff_a=JAGGERY_DIFF,
                 guide="cane-vs-palm-jaggery"),
    "CASH": dict(english="cashew kernels (cashew nuts)", latin={"hi": "kaju"}, it="them",
                 quick="Jeedipappu ({TE}) is cashew kernels; in Hindi, kaju ({HI}). Ours are whole, plain, unsalted "
                       "kernels from the Chirala, Bapatla and Vizag coast, packed in Narasaraopet, Andhra Pradesh, in "
                       "{G} g packs.",
                 origin="From the Chirala, Bapatla and Vizag coast of Andhra Pradesh: whole, plain, unsalted kernels, packed "
                        "in Narasaraopet.",
                 store="Keep them in a cool, dry place and keep the zip shut after use.", recipes=("jeedipappu-pakodi", "kaju-upma"), uses=2,
                 diff_q="What do W180, W240 and W320 mean on cashews?",
                 diff_a="In a grade such as W320, W means white whole kernels and the number is how many kernels make a "
                        "pound (454 g): W320 is 300 to 320 kernels a pound. A smaller number means bigger kernels, and "
                        "W180 is the biggest grade listed.",
                 guide="cashew-grades-explained"),
}
I18N_DIR = ROOT / "tools" / "i18n"
_I18N_ROWS = {}


def other_name(p, lang):
    """The approved translation of the pack's name in `lang` (tools/i18n/<lang>.json pack.<CODE>.name) without the bracketed
    Telugu name, or None if it is missing, stale or not back-translated."""
    if lang not in _I18N_ROWS:
        f = I18N_DIR / f"{lang}.json"
        _I18N_ROWS[lang] = json.loads(f.read_text(encoding="utf-8")).get("strings", {}) if f.exists() else {}
    row = _I18N_ROWS[lang].get(f"pack.{p['code']}.name") or {}
    if not row.get("t") or not str(row.get("back") or "").strip() or row.get("src") != f"{p['name']} ({p['local']})":
        return None
    return re.sub(r"\s*\([^)]*\)\s*$", "", row["t"]).strip() or None


def and_list(xs):
    return ", ".join(xs[:-1]) + " and " + xs[-1] if len(xs) > 1 else (xs[0] if xs else "")


def where_else(p):
    """['Amazon.in', 'Flipkart', 'Meesho (as a pack of 2)', 'JioMart'] where this pack is listed now."""
    out = ["Amazon.in"] if amazon_link(p) else []
    for m, name in MARKET_NAMES.items():
        u = MARKETS.get(m, {}).get(p["code"])
        if u:
            n = re.search(r"pack-of-(\d+)", u)
            out.append(f"{name} (as a pack of {n.group(1)})" if n else name)
    return out


def pack_qa(p, facts, guides=(), recipes=()):
    """(quick_html, [(question, answer_html)], faq_ld_json) for an English pack page, or None for a pack without PACK_QA.
    guides / recipes: [(url, name)] as passed to page()."""
    qa = PACK_QA.get(p["code"])
    if not qa:
        return None
    import build_recipes as br  # lazy, as in merchant_feed(): same claim filters as the language pages
    import build_guides as bg
    span = lambda lang, t: f'<span lang="{lang}">{t}</span>'  # noqa: E731
    fill = lambda t: t.format(TE=span("te", p["te"]), HI=span("hi", p["hi"]), G=p["g"])  # noqa: E731
    local, it = p["local"].lower(), qa.get("it", "it")
    also = where_else(p)
    if direct(p):
        order = f"Order {it} on this page with free delivery anywhere in India" + (f", or on {and_list(also)}." if also else ".")
        buy = ("Right here: add it to your cart or tap Buy now on this page. Delivery is free anywhere in India, and orders "
               "here are prepaid (UPI, debit or credit card, net banking or wallet).") + \
              (f" The same {p['g']} g pack is also on {and_list(also)}." if also else "")
    elif also:
        order = f"Order {it} on {and_list(also)}."
        buy = f"On {and_list(also)}."
    else:
        order, buy = "", "It is not available to order online yet."
    quick = (fill(qa["quick"]) + (" " + order if order else "")).strip()

    names, langs = [], []
    for lang, label in QA_LANGS:
        n = other_name(p, lang)
        if n:
            lat = qa.get("latin", {}).get(lang)
            names.append(f"in {label} {span(lang, n)}" + (f" ({lat})" if lat else ""))
            langs.append(label)
    q1 = f"What is {local} called in {and_list(['English'] + langs)}?"
    a1 = f"In English it is {qa['english']}." + (f" {and_list(names)[0].upper()}{and_list(names)[1:]}." if names else "") + \
         f" {p['local'].capitalize()} ({span('te', p['te'])}) is the Telugu name."
    # the label's storage line, first sentence ("3-layer metallised pouch keeps out light, air and moisture.")
    pouch = re.split(r"(?<=\.)\s", (facts.get(p["code"]) or {}).get("storage", ""), maxsplit=1)[0]
    a3 = " ".join(s for s in ("The " + pouch if pouch else "", qa["store"],
                              "The packed-on and use-by dates are printed on each pouch (see Pack details).") if s)
    by_slug = {u.strip("/").split("/")[-1]: (u, n) for u, n in recipes}
    picks = [by_slug[s] for s in qa["recipes"] if s in by_slug] or list(recipes)[:2]
    a4 = " ".join(text_of(u) for u in p["uses"][:qa.get("uses", 1)]) + \
        (" Try our recipes for " + and_list([f'<a href="{u}">{html.escape(n, quote=False)}</a>' for u, n in picks[:2]]) + "." if picks else "")
    gname = dict(guides).get(f"/learn/{qa['guide']}/")
    a5 = qa["diff_a"] + (f' More in our guide: <a href="/learn/{qa["guide"]}/">{html.escape(gname, quote=False)}</a>.' if gname else "")
    items = [(q1, a1), (f"Where {'do' if it == 'them' else 'does'} our {qa['english'].split(' (')[0]} come from?", qa["origin"]),
             (f"How should I store {qa['english'].split(' (')[0]}?", a3), (f"What can I make with {local}?", a4),
             (qa["diff_q"], a5), (f"Where can I buy {local} online?", buy)]
    for chunk in [quick] + [t for pair in items for t in pair]:
        for rx in (BANNED, br.CLAIMS, bg.RISKY):
            hit = rx.search(text_of(chunk))
            if hit:
                sys.exit(f"{p['code']} pack Q&A: claim word {hit.group(0)!r} in {text_of(chunk)[:80]!r}")
    url = f"{SITE}/{p['slug']}/"
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "@id": url + "#faq", "inLanguage": "en-IN",
          "about": {"@id": url + "#product"},
          "mainEntity": [{"@type": "Question", "name": text_of(q), "acceptedAnswer": {"@type": "Answer", "text": text_of(a)}}
                         for q, a in items]}
    return quick, items, json.dumps(ld, ensure_ascii=False, indent=2)


def pack_qa_html(qa):
    """The two pieces of an English pack page: the In short block (end of the buy column) and the Questions section."""
    if not qa:
        return "", "", ""
    quick, items, ld = qa
    qs = "\n".join(f"""      <div class="rcp-qa">
        <h3>{q}</h3>
        <p>{a}</p>
      </div>""" for q, a in items)
    return (f'\n        <div class="pdp-quick">\n          <p class="eyebrow">In short</p>\n          <p>{quick}</p>\n        </div>',
            f'\n\n    <section class="pdp-faq" id="faq">\n      <h2>Questions</h2>\n{qs}\n    </section>',
            f'\n  <script type="application/ld+json">\n{ld}\n  </script>')


def po_price(q):
    """The MRP line of an "other packs" tile, only while that pack is buyable on Amazon.in."""
    if not shows_price(q):
        return ""
    return "\n          " + offer_card_price(q, f"<span class=\"po-price\">MRP ₹{q['mrp']} · {q['g']}&nbsp;g</span>")


def page(p, live, facts, guides=(), recipes=()):
    """guides: [(url, name)] of buyer guides about this pack (build_guides.links_by_pack())."""
    url = f"{SITE}/{p['slug']}/"
    img = f"/assets/packs/{p['pack']}"
    others = [q for q in live if q is not p]
    others_html = "\n".join(f"""        <a class="pdp-other" href="/{q['slug']}/">
          <img src="/assets/packs/{q['pack']}" alt="{q['name']} {q['g']} g pack" width="800" height="1122" loading="lazy" />
          <span class="po-name">{q['name']}</span>
          <span class="po-te"><span lang="te">{q['te']}</span> · <span lang="sa">{q['sa']}</span> · {q['local']}</span>{po_price(q)}
        </a>""" for q in others)
    uses = "\n".join(f"          <li>{u}</li>" for u in p["uses"])
    # Buyer guides sit in the buy column, under the pack facts (SEO audit T8, 11-12-2026: they were low on the page and
    # two guides had zero impressions); recipe links stay under "How to use".
    guide_top = "".join(f'\n        <p class="pdp-guide"><span>Guide</span><a href="{u}">{n}</a></p>' for u, n in guides)
    guide_links = ""
    if recipes:
        label = "Recipe" if len(recipes) == 1 else "Recipes"
        guide_links += (f'\n        <p class="pdp-guide"><span>{label}</span>' +
                        " · ".join(f'<a href="{u}">{n}</a>' for u, n in recipes) + "</p>")
    allergen = f"<dt>Allergen</dt><dd>{p['allergen']}</dd>" if p.get("allergen") else ""
    facts_row = facts.get(p["code"], {})
    storage = f"<dt>Storage</dt><dd>{facts_row['storage']}</dd>" if facts_row.get("storage") else ""
    per_g = f"₹{p['mrp'] / p['g']:.2f} per g"
    mrp_row = f"""
        <div class="price-row">
          <span class="mrp"><small>MRP</small> ₹{p['mrp']}</span>
          <span class="upp">{p['g']} g · {per_g}</span>
        </div>"""
    price_block = (offer_price_block(p, mrp_row, lambda price: f"{p['g']} g · ₹{price / p['g']:.2f} per g")
                   + f"""
        <p class="tax">Incl. of all taxes</p>{free_line(p)}""") if shows_price(p) else ""
    status = "" if amazon_link(p) or direct(p) else f'\n        <p class="pdp-status">{NOT_ONLINE}</p>'
    quick_html, faq_html, faq_ld = pack_qa_html(pack_qa(p, facts, guides, recipes))  # English pack pages only
    bar = buy_bar(p)
    body = f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(seo_title(p), quote=False)}</title>
  <meta name="description" content="{html.escape(page_desc(p), quote=True)}" />
{ROBOTS_META}
  <link rel="canonical" href="{url}" />
  <meta property="og:type" content="product" />
  <meta property="og:site_name" content="1acrefarms" />
  <meta property="og:url" content="{url}" />
  <meta property="og:title" content="{html.escape(seo_title(p), quote=True)}" />
  <meta property="og:description" content="{html.escape(page_desc(p), quote=True)}" />
  <meta property="og:image" content="{SITE}{img}" />
  <meta property="og:locale" content="en_IN" />
  <meta name="twitter:card" content="summary_large_image" />
  <script type="application/ld+json">
{product_ld(p, facts)}
  </script>{faq_ld}
{HEAD_ASSETS}
</head>
<body class="pdp-page{' has-bar' if bar else ''}">
{HEADER}

  <main class="container">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <a href="/#{p['section']}">{p['crumb']}</a> <span aria-hidden="true">›</span> <span aria-current="page">{p['name']}</span></nav>

    <section class="pdp">
      <div class="pdp-media">
        <div class="pack-media"><img src="{img}" alt="{p['name']} ({p['local']}) {p['g']} g pack, front" width="800" height="1122" /></div>{gallery(p, img, f"{p['name']} ({p['local']}) {p['g']} g pack, front", p['name'])}
        {pack_videos_html(p)}{more_shorts_html(f"/{p['slug']}/")}
      </div>
      <div class="pdp-info">
        <p class="eyebrow">{p['origin']}</p>
        <h1>{p['name']} <span class="pdp-local">({p['local']})</span></h1>
        <p class="pdp-names"><span lang="te">{p['te']}</span> · <span lang="hi">{p['hi']}</span> · <span lang="sa">{p['sa']}</span> · {p['local']} · {p['hi_tr']}</p>
        <p class="pdp-lede">{p['lede']}</p>{price_block}{status}
        <div class="pdp-actions" id="order">{buy_btn(p)}{order_btn(p)}{cart_btn(p)}{voice_btn(p)}
        </div>{also_on(p)}{label_link(p)}
        <ul class="pdp-facts">
          <li><span>From</span>{p['origin']}</li>
          <li><span>Pack</span>{p['note']}</li>
        </ul>{guide_top}
        <p class="pdp-lang" lang="te">{p['te_line']}</p>
        <p class="pdp-lang" lang="hi">{p['hi_line']}</p>{quick_html}
      </div>
    </section>{full_label(p, p['name'])}

    <section class="pdp-more">
      <div>
        <h2>How to use</h2>
        <ul>
{uses}
        </ul>{guide_links}
      </div>
      <div>
        <h2>Pack details</h2>
        <dl class="pdp-dl">
          <dt>Ingredients</dt><dd>{p['ingredients']}</dd>
          {VEG_ROW}
          {allergen}
          <dt>Net quantity</dt><dd>{p['g']} g · SKU 1AF-{p['code']}-{p['g']:04d}</dd>
          <dt>Best before</dt><dd>{p['shelf']} months from packing</dd>
          {f"<dt>Use by</dt><dd>{p['use_by']} months from packing</dd>" if p.get('use_by') else ""}
          {storage}
          <dt>{MAKER[p['by']]}</dt><dd>{ADDRESS}</dd>
          {FSSAI_ROW}
          <dt>Country of origin</dt><dd>India</dd>
          <dt>Customer care</dt><dd>WhatsApp +91 78999 29779 · 1acrefarmsindia@gmail.com · www.1acrefarms.co.in</dd>
        </dl>{ecom_lic_line()}
      </div>
      <div>
        <h2>Nutritional information</h2>
        {nutrition(p, facts)}
      </div>
    </section>{faq_html}

    <section class="pdp-ship">
      <h2>Orders, delivery and returns</h2>
{ship_html(p)}
    </section>

    <section class="pdp-others">
      <h2>Our other packs</h2>
      <div class="pdp-other-grid">
{others_html}
      </div>{OFFER_JS if not offer_states(p) and any(offer_states(q) for q in others) else ""}
    </section>
  </main>
{bar}
{footer(live)}
</body>
</html>
"""
    for chunk in (p["title"], seo_title(p), page_desc(p), p["lede"], p["note"], " ".join(p["uses"]), ship_html(p)):
        if BANNED.search(text_of(chunk)):
            sys.exit(f"Banned claim word in {p['code']}: {BANNED.search(text_of(chunk)).group(0)!r}")
    return body


# Sitemap <lastmod>: a URL's date changes only when its page body changes (tools/lastmod.json: url -> {hash, date}).
# The hash skips what changes without the page changing: the I18N head/menu/banner blocks (GA tag, hreflang links, language
# menu), the shared header and footer, phone.js and the ?v= stamp of a style file. When what it skips changes, run
# tools/reset_lastmod.py <last commit with the right dates> once, so pages with the same text keep their dates. The same file keeps each recipe's datePublished (first git commit).
LASTMOD_JSON = ROOT / "tools" / "lastmod.json"
LASTMOD = json.loads(LASTMOD_JSON.read_text(encoding="utf-8")) if LASTMOD_JSON.exists() else {}
LASTMOD.setdefault("urls", {})
LASTMOD.setdefault("recipe_published", {})


def save_lastmod():
    LASTMOD_JSON.write_text(json.dumps(LASTMOD, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def page_file(url):
    path = url[len(SITE):].lstrip("/")
    return ROOT / (path + "index.html" if path == "" or path.endswith("/") else path)


# Also left out (image SEO, 22-12-2026): the og:image width / height / alt lines (share-preview data, not the page) and the
# <picture> + WebP <source> around a recipe card's unchanged <img> (build_recipes.card_picture: the same card, fewer bytes).
OG_IMAGE_META = re.compile(r'\n  <meta property="og:image:(?:width|height|alt)" content="[^"]*" />')
CARD_WEBP = re.compile(r'<picture><source type="image/webp" srcset="/assets/recipes/[a-z0-9-]+\.webp" />(<img [^>]*>)</picture>')


def body_hash(text):
    import hashlib
    text = OG_IMAGE_META.sub("", text)
    text = CARD_WEBP.sub(r"\1", text)
    text = re.sub(r"<!-- I18N:HEAD -->.*?<!-- /I18N:HEAD -->", "", text, flags=re.S)
    text = re.sub(r"<!-- I18N:BANNER -->.*?<!-- /I18N:BANNER -->", "", text, flags=re.S)
    text = re.sub(r"<!--LANG-->.*?<!--/LANG-->", "", text, flags=re.S)
    text = re.sub(r"©\s*\d{4}", "©", text)
    # the shared parts every page carries (24-12-2026): a new menu or footer word is not a new page
    text = re.sub(r'<header class="(?:header|hdr)".*?</header>|<footer\b.*?</footer>', "", text, flags=re.S)
    text = text.replace('<script src="/phone.js" defer></script>', "")
    text = re.sub(r"(\.(?:css|js))\?v=[0-9a-f]+", r"\1", text)
    # a new tab icon is not a new page either (language home pages carry both lines)
    text = text.replace(ICON_LINKS + "\n", "") if OLD_ICON_LINK in text else text.replace(ICON_LINKS, OLD_ICON_LINK)
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:16]


def lastmod(url):
    """The day this URL's page body last changed (today for a new or changed page)."""
    f = page_file(url)
    if not f.exists():
        return TODAY.isoformat()
    h = body_hash(f.read_text(encoding="utf-8"))
    row = LASTMOD["urls"].get(url)
    if not row or row.get("hash") != h:
        row = LASTMOD["urls"][url] = {"hash": h, "date": TODAY.isoformat()}
    return row["date"]


def git_first_date(*args):
    """Date (YYYY-MM-DD) of the first commit matching `git log args`, or None."""
    import subprocess
    try:
        out = subprocess.run(["git", "log", "--reverse", "--format=%ad", "--date=short", *args], cwd=ROOT,
                             capture_output=True, text=True, timeout=30).stdout.split()
    except (OSError, subprocess.SubprocessError):
        return None
    return out[0] if out else None


def pack_images(p):
    """The image sitemap's photos of a pack page (site paths): the pack photo, then the full-size gallery and label photos
    the page links to (not their -t / -m display copies)."""
    paths = [f"/assets/packs/{p['pack']}"] + [r["src"] for r in GALLERY.get(p["code"]) or []]
    paths += [r["src"] for r in (LABEL_PHOTOS.get(p["code"]) or {}).values() if isinstance(r, dict) and r.get("src")]
    return list(dict.fromkeys(paths))


def shown_images(url, prefix):
    """Site paths of the <img> files under `prefix` that the finished page at url shows, in page order."""
    f = page_file(url)
    if not f.exists():
        return []
    return list(dict.fromkeys(re.findall(r'<img src="(%s[^"]+)"' % re.escape(prefix), f.read_text(encoding="utf-8"))))


def image_tags(paths):
    """<image:image> entries for the files that exist (absolute https URLs); a missing file is left out with a warning."""
    out = []
    for path in dict.fromkeys(paths):
        if not path.startswith("/assets/") or not (ROOT / path.lstrip("/")).is_file():
            print(f"WARNING sitemap.xml: no file for image {path}; left out")
            continue
        out.append(f"\n    <image:image>\n      <image:loc>{SITE}{html.escape(path, quote=False)}</image:loc>\n    </image:image>")
    return "".join(out)


def sitemap(live, extra=()):
    """extra: (url, changefreq, priority[, image paths]) rows from other generators (the recipe, guide and language pages).
    Image paths (image SEO, 22-12-2026) become <image:image> entries; they change no <lastmod> (that follows the page)."""
    urls = [(f"{SITE}/", "weekly", "1.0")]
    urls += [(f"{SITE}/{p['slug']}/", "weekly", "0.9", pack_images(p)) for p in live]
    urls += list(extra)
    urls += [(f"{SITE}/policies.html", "monthly", "0.3")]
    # /checkout/ is never listed: noindex, follow while live, noindex, nofollow while hidden (SEO audit T5, 11-12-2026)
    rows = "\n".join(f"""  <url>
    <loc>{u}</loc>
    <lastmod>{lastmod(u)}</lastmod>
    <changefreq>{f}</changefreq>
    <priority>{pr}</priority>{image_tags(imgs[0] if imgs else ())}
  </url>""" for u, f, pr, *imgs in urls)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
{rows}
</urlset>
"""


def video_sitemap(sitemap_xml):
    """/video-sitemap.xml: one <video:video> per VideoObject in the JSON-LD of each finished page listed in sitemap.xml,
    so it lists exactly the videos each page shows and declares (website_video_seo.md P1-1, 15-12-2026)."""
    def vos(o, acc):
        if isinstance(o, dict):
            if o.get("@type") == "VideoObject":
                acc.append(o)
            for v in o.values():
                vos(v, acc)
        elif isinstance(o, list):
            for v in o:
                vos(v, acc)
        return acc

    def tag(k, v):
        return f"      <video:{k}>{html.escape(str(v), quote=False)}</video:{k}>"

    rows, n = [], 0
    for url in re.findall(r"<loc>(.*?)</loc>", sitemap_xml):
        f = page_file(url)
        if not f.exists():
            continue
        objs = []
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', f.read_text(encoding="utf-8"), re.S):
            vos(json.loads(block), objs)
        vids = []
        for o in objs:
            thumb = o.get("thumbnailUrl")
            thumb = thumb[0] if isinstance(thumb, list) else thumb
            if not (thumb and o.get("name") and o.get("description") and (o.get("contentUrl") or o.get("embedUrl"))):
                sys.exit(f"video sitemap: a VideoObject on {url} lacks thumbnailUrl, name, description or a video URL")
            lines = [tag("thumbnail_loc", thumb), tag("title", o["name"]), tag("description", o["description"][:2048])]
            if o.get("contentUrl"):
                lines.append(tag("content_loc", o["contentUrl"]))
            if o.get("embedUrl"):
                lines.append(tag("player_loc", o["embedUrl"]))
            secs = re.fullmatch(r"PT(\d+)S", o.get("duration") or "")
            if secs:
                lines.append(tag("duration", secs.group(1)))
            if o.get("uploadDate"):
                lines.append(tag("publication_date", o["uploadDate"]))
            vids.append("    <video:video>\n" + "\n".join(lines) + "\n    </video:video>")
        if vids:
            n += len(vids)
            rows.append(f"  <url>\n    <loc>{url}</loc>\n" + "\n".join(vids) + "\n  </url>")
    (ROOT / "video-sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">\n' + "\n".join(rows) + "\n</urlset>\n",
        encoding="utf-8")
    print(f"wrote video-sitemap.xml: {n} videos on {len(rows)} pages")


def phone_js():
    """phone.js: the approved "in your cart" and "cart full" words (ui.cart_added, ui.cart_full) for the recipe boxes, whose
    language copies can carry translated text but no translated data- attributes."""
    words = {"en": [DIRECT_LABELS["cart_added"], DIRECT_LABELS["cart_full"]]}
    for f in sorted((ROOT / "tools" / "i18n").glob("*.json")):
        if f.stem == "source_en":
            continue
        t = json.loads(f.read_text(encoding="utf-8")).get("strings") or {}
        pair = [(x.get("t") if isinstance(x, dict) else x) for x in (t.get("ui.cart_added"), t.get("ui.cart_full"))]
        if all(pair):
            words[f.stem] = pair
    js = ROOT / "phone.js"
    src, n = re.subn(r"^  const CART_WORDS = .*$", lambda _: f"  const CART_WORDS = {json.dumps(words, ensure_ascii=False)};",
                     js.read_text(encoding="utf-8"), count=1, flags=re.M)
    if n != 1:
        sys.exit("const CART_WORDS line not found in phone.js")
    js.write_text(src, encoding="utf-8")
    print(f"phone.js: cart words in {len(words)} languages")


def pack_links_block(live):
    links = "\n".join([f'        <a href="/{p["slug"]}/">{p["name"]}</a>' for p in live] + [STORE_LINK, RECIPES_LINK, GUIDES_LINK, HISTORY_LINK])
    return f"<!-- PACK-LINKS:START (tools/build_pages.py) -->\n{links}\n        <!-- PACK-LINKS:END -->"


def main():
    # build_recipes imports this module for HEADER/footer(); register the running script under its
    # module name first so that import reuses it instead of loading a second copy.
    sys.modules.setdefault("build_pages", sys.modules[__name__])
    sys.dont_write_bytecode = True  # no tools/__pycache__ left in the repo
    import build_recipes
    import build_guides
    import build_i18n
    import build_checkout
    import build_home
    import build_history
    import build_videos
    import build_sankranti
    import build_soon
    facts = pack_facts()
    live = [p for p in PACKS if is_live(p)]
    check_mrps(live)
    check_catalogue()
    check_offers()
    check_offer_app_js()
    if CHECKOUT_LIVE and not (FSSAI_ECOM_LIC or PRE_GRANT_OWNER_GO):
        sys.exit("CHECKOUT_LIVE = True needs the granted FSSAI Central licence in FSSAI_ECOM_LIC, or the owner's dated "
                 "PRE_GRANT_OWNER_GO decision (run tools/switch_on.py: it checks every gate)")
    for chunk in (NOT_ONLINE, SHIP_AMAZON, SHIP_NOT_ONLINE, FOOTER_CARE, footer_base(), *LEGAL_LABELS.values(),
                  *DIRECT_LABELS.values(), *VOICE_LABELS.values(), ALSO_ON_LABEL, OFFER_LABEL, PRIOR_LABEL, SANKRANTI_LABEL, SANKRANTI_BAR, SANKRANTI_ORDER_BY, SHIP_HERE_INTRO, SHIP_AMAZON_TOO, SHIP_AMAZON_ONLY, SHIP_NOT_ONLINE_LIVE,
                  *SHIP_HEADS.values(), *seller_terms().values()):
        if BANNED.search(text_of(chunk)):
            sys.exit(f"Banned claim word in the footer/order lines: {BANNED.search(text_of(chunk)).group(0)!r}")
    if CHECKOUT_LIVE:  # the direct-order terms on the pack pages must carry policies.html's own figures
        pol = text_of((ROOT / "policies.html").read_text(encoding="utf-8"))
        for fig in sorted(set(re.findall(r"\d+–\d+ (?:working )?days", ship_here()))):
            if fig not in pol:
                sys.exit(f"Direct-order terms say {fig!r} but policies.html does not: fix checkout-worker/src/seller.js TERMS")
        for fig in POLICY_FIGURES:  # the Product markup's shippingDetails / hasMerchantReturnPolicy rest on these
            if fig not in re.sub(r"\s+", " ", pol):
                sys.exit(f"policies.html no longer says {fig!r}: update SHIPPING_LD / RETURN_POLICY_LD in build_pages.py")
    if FSSAI_ECOM_LIC:  # grant day: the hand-written pages must carry the same number (see their GRANT DAY comments)
        stale = [f for f in ("index.html", "policies.html") if FSSAI_ECOM_LIC not in (ROOT / f).read_text(encoding="utf-8")]
        if stale:
            sys.exit(f"FSSAI_ECOM_LIC is set but not yet added by hand to {', '.join(stale)} (see the GRANT DAY comments)")
    build_home.write()  # the English homepage from catalogue.json + app.js + marketplaces.json (before CART/VOICE/LANG go in)
    build_checkout.hand_written()  # app.js, styles.css, index.html, policies.html follow CHECKOUT_LIVE (after every check that
    # can stop the build, so a stopped build never leaves them half switched)
    for p in live:
        out = ROOT / p["slug"] / "index.html"
        out.parent.mkdir(exist_ok=True)
        out.write_text(page(p, live, facts, build_guides.links_by_pack(early=True).get(p["slug"], ()),
                            build_recipes.links_by_pack().get(p["slug"], ())), encoding="utf-8")
        print("wrote", out.relative_to(ROOT))
    idx = ROOT / "index.html"
    src = idx.read_text(encoding="utf-8")
    new, n = re.subn(r"<!-- PACK-LINKS:START.*?PACK-LINKS:END -->", pack_links_block(live), src, flags=re.S)
    if n != 1:
        sys.exit("PACK-LINKS block not found exactly once in index.html")
    idx.write_text(new, encoding="utf-8")
    js = ROOT / "app.js"
    amz = {p["code"]: AMAZON["packs"][p["code"]]["asin"] for p in live if amazon_link(p)}
    src, n = re.subn(r"^const AMAZON = .*$", lambda _: f"const AMAZON = {json.dumps(amz)};  // buyable on Amazon.in; written by tools/build_pages.py",
                     js.read_text(encoding="utf-8"), count=1, flags=re.M)
    if n != 1:
        sys.exit("const AMAZON line not found in app.js")
    js.write_text(src, encoding="utf-8")
    print("app.js AMAZON:", ", ".join(amz) or "none")
    phone_js()
    print("refreshed PACK-LINKS in index.html:", ", ".join(p["slug"] for p in live))
    build_recipes.build(live)
    build_guides.build(live)
    build_history.build(live)  # /history/ and its stories, English only (24-12-2026)
    build_videos.build(live)  # /videos/: one page per reel, so Google can index the video, English only (02-01-2027)
    build_i18n.build(live)  # adds the language menu + hreflang to every page above
    build_sankranti.build(live)  # /sankranti/ and /sankranti/te/, from the finished recipe lists (02-01-2027)
    build_soon.build(live)  # the seven 270 g packs "coming soon": their pages, and the WhatsApp sentence on the language homes (02-01-2027)
    build_home.check()  # claim words, MRPs = catalogue.json, slugs, licence, dark jaggery only, ids, files
    build_checkout.build(live)  # /checkout/: the page, its modules (lib/) and its strings (i18n/), hidden until live
    merchant_feed(live)  # /merchant-feed.xml for Google Merchant Center (free listings)
    llms_txt(live)  # /llms.txt: the plain-fact site map for AI assistants (same data, same claim filters)
    # sitemap last: each URL's lastmod comes from its finished page (see lastmod())
    extra = build_recipes.sitemap_rows() + build_sankranti.sitemap_rows() + build_soon.sitemap_rows() + build_guides.sitemap_rows() + build_videos.sitemap_rows() + build_i18n.sitemap_rows(live)
    (ROOT / "sitemap.xml").write_text(sitemap(live, extra), encoding="utf-8")
    save_lastmod()
    print("wrote sitemap.xml with", len(live) + 2 + len(extra), "urls")
    video_sitemap((ROOT / "sitemap.xml").read_text(encoding="utf-8"))  # robots.txt lists it next to sitemap.xml
    build_guides.early_links()  # after the sitemap on purpose, see there
    build_sankranti.recipe_links()  # last on purpose, see there


if __name__ == "__main__":
    main()
