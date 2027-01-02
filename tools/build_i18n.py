#!/usr/bin/env python3
"""Pages in the 22 languages of the Eighth Schedule: /<code>/ (a home per language) and
/<code>/<pack-slug>/ for every live pack, plus the language menu and hreflang links on every page.

Why: Google reads the site from outside India, so text that changes with the visitor's location is
invisible to search. One URL per language is what ranks ("ହଳଦୀ" finds /or/turmeric-powder/). The
menu lets anyone pick a language, and a small banner suggests one when the phone is set to it.
Nothing ever switches language by itself.

Source of truth: tools/i18n/source_en.json (written by `export`) holds every English string to
translate. tools/i18n/<code>.json holds, per key: src (the English it was translated from), t (the
translation) and back (a BLIND back-translation into English, made without seeing the source).
A key is used only when it passes every check:
  - src still equals today's English (otherwise it is stale and waits for re-translation);
  - every number in the English (prices, grams, days) appears unchanged in t;
  - "1acrefarms" is kept as written;
  - the back-translation passes the claim filter (build_recipes.CLAIMS + build_guides.RISKY), so
    no "natural", "pure", "fresh", health talk etc. sneaks in through a translation. Only exception: the exact sentences
    a guide lists in allow= (answer pages that explain such a word), see tools/claim_allow.py.
A page is built only when all its keys pass. A new product, or a changed English line, therefore
never breaks the build: it shows up under "PENDING" in the output until it is translated.

Labels stay in English on purpose: ingredients, net quantity, FSSAI number, maker address and the
nutrition table are printed on the pack in English, and the site must match the pack.

Run from the repo root:
  python3 tools/build_pages.py            # whole site, these pages included
  python3 tools/build_i18n.py export      # refresh tools/i18n/source_en.json for translators
  python3 tools/build_i18n.py status      # what is translated, stale or pending, per language
  python3 tools/build_i18n.py todo <code> <out.json>     # what a language still needs, for a translator
  python3 tools/build_i18n.py merge <code> <in.json>     # {key: translation} into tools/i18n/<code>.json
  python3 tools/build_i18n.py blind <code> <out.json> [--new]   # translations without English, for the back-check
  python3 tools/build_i18n.py merge-back <code> <in.json>

Recipes and guides (and their hubs) are translated whole, piece by piece: see tools/i18n_pages.py.
"""
import functools
import html
import json
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no tools/__pycache__ left in the repo
import build_pages as bp  # noqa: E402
import build_recipes as br  # noqa: E402
import build_guides as bg  # noqa: E402
import build_checkout as bc  # noqa: E402
import claim_allow as ca  # noqa: E402
import i18n_pages as ip  # noqa: E402

ca.check_lists(bg.GUIDES)
ALLOWED = ca.sentences(bg.GUIDES)  # exact English sentences that explain a claim word (answer pages); empty = no exception
ROOT = bp.ROOT
SITE = bp.SITE
I18N = ROOT / "tools" / "i18n"
e = br.e

DEVA = ("Noto Sans Devanagari", "Noto+Sans+Devanagari:wght@400;500;600")
# code (URL + lang attribute), hreflang (ISO 639-1 only; Google ignores other codes), native name,
# English name, (font family, Google Fonts spec), text direction
LANGS = [
    ("as", "as", "অসমীয়া", "Assamese", ("Noto Sans Bengali", "Noto+Sans+Bengali:wght@400;500;600"), "ltr"),
    ("bn", "bn", "বাংলা", "Bengali", ("Noto Sans Bengali", "Noto+Sans+Bengali:wght@400;500;600"), "ltr"),
    ("brx", None, "बर'", "Bodo", DEVA, "ltr"),
    ("doi", None, "डोगरी", "Dogri", DEVA, "ltr"),
    ("gu", "gu", "ગુજરાતી", "Gujarati", ("Noto Sans Gujarati", "Noto+Sans+Gujarati:wght@400;500;600"), "ltr"),
    ("hi", "hi", "हिन्दी", "Hindi", DEVA, "ltr"),
    ("kn", "kn", "ಕನ್ನಡ", "Kannada", ("Noto Sans Kannada", "Noto+Sans+Kannada:wght@400;500;600"), "ltr"),
    ("ks", "ks", "کٲشُر", "Kashmiri", ("Noto Nastaliq Urdu", "Noto+Nastaliq+Urdu:wght@400;600"), "rtl"),
    ("kok", None, "कोंकणी", "Konkani", DEVA, "ltr"),
    ("mai", None, "मैथिली", "Maithili", DEVA, "ltr"),
    ("ml", "ml", "മലയാളം", "Malayalam", ("Noto Sans Malayalam", "Noto+Sans+Malayalam:wght@400;500;600"), "ltr"),
    ("mni", None, "ꯃꯤꯇꯩꯂꯣꯟ", "Manipuri", ("Noto Sans Meetei Mayek", "Noto+Sans+Meetei+Mayek:wght@400;600"), "ltr"),
    ("mr", "mr", "मराठी", "Marathi", DEVA, "ltr"),
    ("ne", "ne", "नेपाली", "Nepali", DEVA, "ltr"),
    ("or", "or", "ଓଡ଼ିଆ", "Odia", ("Noto Sans Oriya", "Noto+Sans+Oriya:wght@400;500;600"), "ltr"),
    ("pa", "pa", "ਪੰਜਾਬੀ", "Punjabi", ("Noto Sans Gurmukhi", "Noto+Sans+Gurmukhi:wght@400;500;600"), "ltr"),
    ("sa", "sa", "संस्कृतम्", "Sanskrit", DEVA, "ltr"),
    ("sat", None, "ᱥᱟᱱᱛᱟᱲᱤ", "Santali", ("Noto Sans Ol Chiki", "Noto+Sans+Ol+Chiki:wght@400;600"), "ltr"),
    ("sd", "sd", "سنڌي", "Sindhi", ("Noto Naskh Arabic", "Noto+Naskh+Arabic:wght@400;600"), "rtl"),
    ("ta", "ta", "தமிழ்", "Tamil", ("Noto Sans Tamil", "Noto+Sans+Tamil:wght@400;500;600"), "ltr"),
    ("te", "te", "తెలుగు", "Telugu", ("Noto Sans Telugu", "Noto+Sans+Telugu:wght@400;500;600"), "ltr"),
    ("ur", "ur", "اردو", "Urdu", ("Noto Nastaliq Urdu", "Noto+Nastaliq+Urdu:wght@400;600"), "rtl"),
]
LANG = {c: dict(code=c, hreflang=h, native=n, english=en, font=f, dir=d) for c, h, n, en, f, d in LANGS}
# The rare scripts in the menu itself, so their names render on phones without those fonts.
# Google Analytics 4 (property 1acrefarms.co.in, Google tag GTM-MB6JX532 -> G-985D0EDL8E), set up 06-11-2026.
# Enhanced measurement counts page views, scrolls and outbound clicks; the second script sends the key event
# amazon_click (link_url = the Amazon listing, so the ASIN tells the pack) for every Buy on Amazon / store link.
# Bhargava asked for it; policies.html#privacy says so. Keep it inside the I18N:HEAD block (idempotent).
# Line 3 (22-12-2026, Bhargava's yes): our own checks (?probe=, ?cb=, ?ga_test) and Meta's link crawlers are marked
# traffic_type=internal before any event leaves, for GA4's "Internal Traffic" data filter. ?buy=, ?v=, ?t= and utm
# visits are never marked (they can be real buyers). The voice page (o.html) takes lines 1-3.
GA_TAG = """<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-MB6JX532"></script>
  <script>window.dataLayer = window.dataLayer || []; function gtag(){dataLayer.push(arguments);} gtag('js', new Date());</script>
  <script>if (/[?&](probe|cb)=|[?&]ga_test(=|&|$)/.test(location.search) || /facebookexternalhit|meta-externalagent|facebot/i.test(navigator.userAgent)) gtag('set', { traffic_type: 'internal' });</script>
  <script>document.addEventListener('click', function (e) { var a = e.target.closest && e.target.closest('a[href*="amazon.in"]'); if (a && window.gtag) gtag('event', 'amazon_click', { link_url: a.href, link_text: (a.textContent || '').trim().slice(0, 60) }); }, true);</script>"""

MENU_FONTS = ("https://fonts.googleapis.com/css2?family=Noto+Sans+Ol+Chiki&family=Noto+Sans+Meetei+Mayek"
              "&text=" + "".join(sorted(set("ᱥᱟᱱᱛᱟᱲᱤꯃꯤꯇꯩꯂꯣꯟ"))) + "&display=swap")

UI = {
    "ui.nav_packs": ("Our Packs", "header menu link"),
    "ui.shop_all": ("Shop all packs", "header button"),
    "ui.home": ("Home", "breadcrumb"),
    "ui.lang": ("Language", "label of the language menu"),
    "ui.read_in": ("Read this page in <this language>", "banner offering this language; write the language's own name"),
    "ui.not_now": ("Not now", "closes that banner"),
    "ui.per_g": ("per g", "after a price, e.g. '₹0.73 per g'"),
    "ui.incl_tax": ("Incl. of all taxes", "under the MRP (a legal requirement)"),
    "ui.amazon": ("Buy on Amazon", "button to our Amazon.in listing; write 'Amazon' in Latin letters exactly"),
    "ui.store": ("Our Amazon store", "button/link to our store on Amazon.in; write 'Amazon' in Latin letters exactly"),
    "ui.f_from": ("From", "label: where the product comes from"),
    "ui.f_pack": ("Pack", "label"),
    "ui.how_to_use": ("How to use", "heading"),
    "ui.pack_details": ("Pack details", "heading"),
    "ui.as_printed": ("As printed on the pack, in English.", "note above the legal pack details, which stay in English"),
    "ui.other_packs": ("Our other packs", "heading"),
    "ui.translated": ("Translated from English. Spotted a mistake?", "small note at the end of the page"),
    "ui.wa_us": ("WhatsApp us", "link after that note"),
    "ui.l_title": ("Turmeric, chilli powder, jaggery and cashew from Bharat", "browser tab title of the language home page; '| 1acrefarms' is added"),
    "ui.l_desc": ("Village desi turmeric, chilli powder, jaggery and cashew in 540 g packs, packed in Narasaraopet, "
                  "Andhra Pradesh. Our packs are sold on Amazon.in.",
                  "search result description of the language home page"),
    "ui.l_eyebrow": ("Village desi foods from Bharat", "small line above the main heading"),
    "ui.l_lede": ("Village desi turmeric, chilli powder, jaggery and cashew in 540 g packs, packed in Narasaraopet, "
                  "Andhra Pradesh. Our packs are sold on Amazon.in.", "intro paragraph"),
    "ui.l_packs": ("Our packs", "heading above the packs"),
    "ui.see_pack": ("See the pack", "link on each pack card"),
    "ui.review": ("Bought our packs? Review us on Google", "footer link to write a review of 1acrefarms on Google Maps; "
                  "write 'Google' in Latin letters exactly; plain ask, no stars, no reward"),
    "ui.addr_shop": ("Shop (walk in)", "footer label before our shop's street address (the address itself stays in "
                     "English): our shop, where customers can come in person; not an online shop, not 'buy'"),
    "ui.addr_hours": ("Mon-Sat 9 am-7 pm", "the shop's opening days and hours, after its address: Monday to Saturday, "
                      "9 in the morning to 7 in the evening (closed on Sunday); keep 9 and 7 as Western digits"),
    "ui.addr_office": ("Registered office", "footer label before our registered office address (the address itself stays "
                       "in English): the business's official registered address; not a government registration office"),
    # 11-11-2026 (compliance G01, G04): English text lives in build_pages (LEGAL_LABELS, NOT_ONLINE); all OPTIONAL.
    "ui.not_online": (bp.NOT_ONLINE, "line above the button on a product page whose pack cannot be bought online yet "
                      "(not on Amazon.in, and this website takes no orders yet); a plain fact: no urgency, no 'soon'"),
    "ui.grievance": (bp.LEGAL_LABELS["grievance"], "footer link to our grievance officer's details: under Indian consumer "
                     "law, the named person who receives and resolves customer complaints"),
    "ui.care_officer": (bp.LEGAL_LABELS["care_officer"], "footer label before the name, phone number and email of the one "
                        "person who answers customer questions and handles complaints (name, number and email stay in English)"),
    "ui.proprietor": (bp.LEGAL_LABELS["proprietor"], "job title after the owner's name: the owner of a one-person business "
                      "(sole proprietorship)"),
    "ui.call_wa": (bp.LEGAL_LABELS["call_wa"], "in brackets after a phone number: you can phone this number or message it on "
                   "WhatsApp; write 'WhatsApp' in Latin letters exactly"),
    "ui.legal_name": (bp.LEGAL_LABELS["legal_name"], "footer, the seller's legal identity: ⟦#1⟧ is the owner's name and ⟦#2⟧ "
                      "our brand name; keep both markers exactly, in the word order that reads best in this language. Meaning: the owner runs "
                      "the business alone (sole proprietor) and sells under the brand name ⟦#2⟧"),
    # Direct orders on this website (shown only while build_pages.CHECKOUT_LIVE = True); English in build_pages
    # DIRECT_LABELS; all OPTIONAL. Plain facts: no urgency, no discount.
    "ui.add_to_cart": (bp.DIRECT_LABELS["add_to_cart"], "button on a product page: put one pack in the shopping cart on this "
                       "website (the buyer stays on the page)"),
    "ui.buy_now": (bp.DIRECT_LABELS["buy_now"], "button on a product page: go straight to this website's checkout with this pack"),
    "ui.free_delivery": (bp.DIRECT_LABELS["free_delivery"], "line under the price on a product page: we charge nothing for "
                         "delivery when you order from this website"),
    "ui.cart": (bp.DIRECT_LABELS["cart"], "header link to the shopping cart / checkout of this website"),
    "ui.cart_added": (bp.DIRECT_LABELS["cart_added"], "short confirmation shown on the button after it put a pack in the cart"),
    "ui.cart_full": (bp.DIRECT_LABELS["cart_full"], "shown on the button when the cart already holds the most packs one order can "
                     "take (nothing was added)"),
    "ui.offer": (bp.OFFER_LABEL, "short label next to the offer dates on a product page: a lower price on this website for a "
                 "limited time (the dates follow in digits); plain, no urgency, no 'sale' hype"),
    # Sankranti 2027 price cut (10-12-2026; 1-17 Jan 2027), OPTIONAL. Law: show the prior (30-day lowest) price, no "% off".
    "ui.offer_sankranti": (bp.SANKRANTI_LABEL, "short label before a price on a product page: the lower price this website charges "
                           "during the Sankranti festival days (1-17 January); plain, no hype, no 'sale', no 'off'"),
    "ui.prior_30": (bp.PRIOR_LABEL, "short label before a price: the lowest price this pack sold for on this website in the 30 days "
                    "before 1 January, when the Sankranti price began (a legal disclosure; keep it exact and neutral); "
                    "keep the numbers 30 and 1"),
    "ui.sankranti_bar": (bp.SANKRANTI_BAR, "thin strip at the top of the home page: during the Sankranti festival days this "
                         "website charges lower prices (the dates follow in digits); plain, no hype, no 'sale', no 'off'"),
    "ui.sankranti_order_by": (bp.SANKRANTI_ORDER_BY, "a tip: orders placed by Wednesday 6 January reach before Bhogi, the first "
                              "day of Sankranti (14 January). Keep 'Bhogi' as the festival's name; keep the digits 6 and 14"),
    # 12-2026 home (the English home's design on every language home; home2_page). OPTIONAL: a language keeps its old
    # home until these and every piece of the English <main> (seg.*) pass. Keep every {placeholder} as it is.
    "ui.h_skip": ("Skip to the 7 packs", "link for keyboard users at the very top of the home page: jumps to the list of our 7 packs"),
    "ui.h_bar_off": ("Free delivery across India · Never above MRP", "thin strip at the top of the home page; MRP = the "
                     "maximum retail price printed on the pack (keep MRP in Latin letters)"),
    "ui.h_bar_pct": ("{pct}% off {n} packs till {until}", "thin strip at the top of the home page while a website offer runs: "
                     "{pct} = a number, {n} = how many packs, {until} = a date; keep the three {placeholders} exactly"),
    "ui.h_free": ("Free delivery", "short: we charge nothing for delivery"),
    "ui.h_nav_packs": ("Packs", "menu link to the list of our packs (one or two words)"),
    "ui.h_nav_places": ("Places", "menu link to the section about the places our packs come from (one or two words)"),
    "ui.h_nav_kitchen": ("Ammamma's kitchen", "menu link to a section of memories of grandmother's kitchen; Ammamma = "
                         "grandmother (mother's mother) in Telugu, keep Ammamma as a name"),
    "ui.h_shop": ("Shop our packs", "button in the header that scrolls to our packs"),
    "ui.h_all7": ("All 7 packs", "short button at the bottom of the phone screen that scrolls back to the 7 packs"),
    "ui.h_save": ("Save {amt}", "small tag on a pack during a website offer; {amt} = an amount in rupees, keep {amt} exactly"),
    "ui.h_offer_price": ("Offer price", "hidden label read out by screen readers before a lower website offer price"),
    "ui.h_added": ("Added", "one word shown on the + button after it put a pack in the cart"),
    "ui.h_full": ("Full", "one word shown on the + button when the cart cannot take more packs"),
    "ui.h_aria_buy": ("Buy now: {name} 540 g", "label read out by screen readers for a Buy now button; {name} = the pack "
                      "name, keep {name} and 540 g exactly"),
    "ui.h_aria_add": ("Add {name} to cart", "label read out by screen readers for a + button; {name} = the pack name, keep {name}"),
    "ui.h_aria_on": ("{name} on {market}", "label read out by screen readers for a link to a pack on a shopping website; "
                     "{name} = the pack name, {market} = Amazon.in, Flipkart, Meesho or JioMart; keep both placeholders"),
    "ui.also_on": (bp.ALSO_ON_LABEL, "short label before links to our listings on other shopping websites (Amazon.in, Meesho, "
                   "JioMart; those names stay in Latin letters and are not part of this string); keep the colon"),
    # Pack-page photo gallery (21-11-2026): English in build_pages GALLERY_LABELS; all OPTIONAL. Used as image alt text
    # "<pack name>: <label>" for photos of our pouch, read aloud by screen readers.
    "ui.g_more": (bp.GALLERY_LABELS["more"], "label (read by screen readers) for the row of small photos under the main pack photo"),
    "ui.g_back": (bp.GALLERY_LABELS["back"], "photo alt text after the pack name and a colon: the back of our pouch, where the label is printed"),
    "ui.g_closeup": (bp.GALLERY_LABELS["closeup"], "photo alt text after the pack name and a colon: a close photo of the front of the pouch"),
    "ui.g_story": (bp.GALLERY_LABELS["story"], "photo alt text after the pack name and a colon: the short paragraph on the pouch about where the food comes from"),
    "ui.g_nutrition": (bp.GALLERY_LABELS["nutrition"], "photo alt text after the pack name and a colon: the nutrition table printed on the pouch"),
    "ui.g_care": (bp.GALLERY_LABELS["care"], "photo alt text after the pack name and a colon: printed lines naming who packs it, the address and how to store it"),
    "ui.g_angle": (bp.GALLERY_LABELS["angle"], "photo alt text after the pack name and a colon: the pouch photographed at an angle, from the side"),
    "ui.g_shelf": (bp.GALLERY_LABELS["shelf"], "photo alt text after the pack name and a colon: the pouch on a shelf in our own shop"),
    "ui.g_stocked": (bp.GALLERY_LABELS["stocked"], "photo alt text after the pack name and a colon: several pouches lined up on a shelf in our own shop"),
    # Full pack label section on product pages (FSSAI query 4, 26-11-2026): English in build_pages LABEL_TEXT; OPTIONAL.
    "ui.label_title": (bp.LABEL_TEXT["title"], "heading above photos of the complete printed label on our pouch (front, back "
                       "and side); also a short link to that section"),
    "ui.label_note": (bp.LABEL_TEXT["note"], "plain fact under those photos: where the label text is and which details are "
                      "printed on each pouch when it is packed; keep 'MRP' in Latin letters"),
    "ui.g_front": (bp.LABEL_TEXT["front"], "photo caption and alt text after the pack name and a colon: the front of our pouch"),
    # Voice ordering step 1 (19-11-2026): English in build_pages VOICE_LABELS; both OPTIONAL.
    "ui.voice_order": (bp.VOICE_LABELS["voice_order"], "button on the home page and each product page: it opens WhatsApp so the "
                       "customer can order by sending us a recorded voice message instead of typing; write 'WhatsApp' in "
                       "Latin letters exactly; short, plain, no urgency"),
    "ui.voice_prefill": (bp.VOICE_LABELS["voice_prefill"], "the first WhatsApp message a customer sends us, already typed in for "
                         "them, in the customer's own voice: the polite everyday greeting of this language (Namaste where "
                         "that is what people say) and 'I want to order.' Short and plain"),
    # Caption under the finished-dish photo on a recipe page (SEO audit R4, 11-12-2026): English in
    # build_recipes.DISH_NOTE; OPTIONAL (shown in English, marked as English, until a language's line passes).
    # The menu and footer link to /history/ (24-12-2026); OPTIONAL. The pages behind it are in English.
    "ui.nav_history": ("History", "menu link: stories of old spice towns and trade (the past), not a browsing or order history; one word"),
    "ui.dish_photo": (br.DISH_NOTE,"small caption under a photo of a finished dish on a recipe page: the photo shows "
                      "what the dish looks like, it is not a photo of our own cooking (a stock photo). Use the short "
                      "caption this language's newspapers put under such a picture ('representative image'); two or three "
                      "words; no word meaning real, genuine, sample of our product, or our own"),
}
PACK_FIELDS = {
    "name": "the product name in this language (the H1 and in lists); keep it short",
    "title": "browser tab / Google title; keep '540 g' and end with ' | 1acrefarms'; at most ~60 characters",
    "lede": "intro sentence under the heading",
    "origin": "where it comes from (place names stay as names)",
    "note": "short facts line about the pack",
}


def plain(s):
    return re.sub(r"\s+", " ", bp.text_of(s)).strip()


# Pack page "In short" + three questions on the 22 language pack pages (SEO audit 11-12-2026, AI answers). A
# language-neutral subset of the English pack Q&A (build_pages.PACK_QA): the answer box, where it comes from, how to
# store it, and how it differs from its sibling pack. Left out here: the names-in-other-languages, recipes and where-to-buy
# answers (built from changing lists and links, so their translations would go stale). Keys are "qa." + a hash of the
# English, so text shared by packs is translated once. OPTIONAL as a block: shown only once every line passes.
QA_LABELS = {"ui.in_short": ("In short", "label above a short answer box on a pack page"),
             "ui.questions": ("Questions", "heading of the questions section on a pack page")}
QA_DATES = "The packed-on and use-by dates are printed on each pouch (see Pack details)."


def qa_key(text):
    return "qa." + ip.key_of(text).split(".", 1)[1]


def pack_qa_texts(p):
    """(quick, [(question, answer)]) in English for a language pack page, or None for a pack without PACK_QA."""
    qa = bp.PACK_QA.get(p["code"])
    if not qa:
        return None
    eng = qa["english"].split(" (")[0]
    verb = "do" if qa.get("it") == "them" else "does"
    quick = qa["quick"].format(TE=p["te"], HI=p["hi"], G=p["g"])
    return quick, [(f"Where {verb} our {eng} come from?", qa["origin"]),
                   (f"How should I store {eng}?", qa["store"] + " " + QA_DATES),
                   (qa["diff_q"], qa["diff_a"])]


def pack_qa_block(code, t, p):
    """(in_short_html, questions_html, faq_ld or None) for a language pack page; empty until every line is translated."""
    r = pack_qa_texts(p)
    if not r:
        return "", "", None
    quick, items = r
    texts = [quick] + [s for pair in items for s in pair]
    if not all(qa_key(s) in t for s in texts) or not all(k in t for k in QA_LABELS):
        return "", "", None
    tr = lambda s: t[qa_key(s)]  # noqa: E731
    qs = "\n".join(f"""      <div class="rcp-qa">
        <h3>{x(code, tr(q))}</h3>
        <p>{x(code, tr(a))}</p>
      </div>""" for q, a in items)
    url = f"{SITE}/{code}/{p['slug']}/"
    ld = {"@type": "FAQPage", "@id": url + "#faq", "inLanguage": code, "about": {"@id": url + "#product"},
          "mainEntity": [{"@type": "Question", "name": tr(q), "acceptedAnswer": {"@type": "Answer", "text": tr(a)}}
                         for q, a in items]}
    return (f'\n        <div class="pdp-quick">\n          <p class="eyebrow">{x(code, t["ui.in_short"])}</p>\n'
            f'          <p>{x(code, tr(quick))}</p>\n        </div>',
            f'\n\n    <section class="pdp-faq" id="faq">\n      <h2>{x(code, t["ui.questions"])}</h2>\n{qs}\n    </section>', ld)


def source():
    """Every English string to translate: {key: (text, note)}."""
    out = dict(UI)
    for p in bp.PACKS:
        k = f"pack.{p['code']}"
        out[f"{k}.name"] = (f"{p['name']} ({p['local']})", PACK_FIELDS["name"] + "; the bracket is the Telugu name, keep or adapt")
        for f in ("title", "lede", "origin", "note"):
            out[f"{k}.{f}"] = (plain(p[f]), PACK_FIELDS[f])
        for i, u in enumerate(p["uses"]):
            out[f"{k}.use{i}"] = (plain(u), "one 'how to use' line")
    for base, f in content_files():
        for key, row in ip.sources(no_yt_more(f.read_text(encoding="utf-8")), base).items():
            out.setdefault(key, row)
    for key, row in home2_sources().items():  # the 12-2026 home's <main>, piece by piece (seg.*)
        out.setdefault(key, row)
    # the checkout page (/checkout/): co.<key>, all OPTIONAL; written to /checkout/i18n/<lang>.json by build_checkout
    for key, row in bc.strings_en().items():
        out.setdefault(key, row)
    # pack page In short + questions (OPTIONAL as a block; see pack_qa_block)
    out.update(QA_LABELS)
    for p in bp.PACKS:
        r = pack_qa_texts(p)
        if r:
            quick, items = r
            out.setdefault(qa_key(quick), (quick, f"short answer box on the {p['name']} pack page; keep the Telugu and Hindi words in brackets as written"))
            for q, a in items:
                out.setdefault(qa_key(q), (q, "a question on a pack page"))
                out.setdefault(qa_key(a), (a, "the answer to a question on a pack page"))
    return out


def content_files():
    """[(English path, file)] of the recipe and guide pages, hubs first."""
    out = []
    for d in ("recipes", "learn"):
        for f in sorted((ROOT / d).rglob("index.html")):
            out.append((url_of(f), f))
    return out


def no_yt_more(page):
    """An English recipe page without its "More on YouTube" row (bp.more_shorts_html: English video titles as alt
    text). The row is English-only, so it adds no pieces to translate and no language copy goes stale or shows it."""
    return bp.YT_MORE.sub("", page)


def content_keys(f):
    return list(ip.sources(no_yt_more(f.read_text(encoding="utf-8")), "").keys())


def export():
    I18N.mkdir(exist_ok=True)
    data = {k: {"en": t, "note": n} for k, (t, n) in source().items()}
    (I18N / "source_en.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("wrote tools/i18n/source_en.json with", len(data), "strings")


NUM = re.compile(r"\d+(?:[.,]\d+)?")
PLACEHOLDER = re.compile(r"\{\w+\}")


def problem(key, src, row):
    """Why a translated key cannot be used, or None."""
    if not isinstance(row, dict) or not row.get("t"):
        return "missing"
    if row.get("src") != src:
        return "stale"
    t, back = row["t"], row.get("back") or ""
    missing = [n for n in NUM.findall(src) if n not in NUM.findall(t)]
    if missing:
        return f"numbers changed {missing}"
    if "1acrefarms" in src and "1acrefarms" not in t:
        return "brand name changed"
    if key.startswith("ui.h_") and sorted(PLACEHOLDER.findall(src)) != sorted(PLACEHOLDER.findall(t)):
        return "placeholders changed"
    if key.startswith("co."):  # checkout page strings: shown as text (never as markup); {placeholders} must survive
        if sorted(PLACEHOLDER.findall(src)) != sorted(PLACEHOLDER.findall(t)):
            return "placeholders changed"
        if (t.count("<"), t.count(">")) != (src.count("<"), src.count(">")):
            return "markup in translation"
    elif "<" in t or ">" in t:
        return "markup in translation"
    if sorted(ip.MARK.findall(src)) != sorted(ip.MARK.findall(t)) or t.count("⟦") != len(ip.MARK.findall(t)):
        return "markers changed"
    fams = ca.families(src, ALLOWED) if ALLOWED and key.startswith("seg.") else set()  # only the guide pages' pieces
    for rx in (br.CLAIMS, bg.RISKY):
        for hit in rx.finditer(t):
            if not ca.excused(hit.group(0), fams):
                return f"claim word {hit.group(0)!r}"
    if not back.strip():
        return "no back-translation"
    if fams and ca.lost_not(src, back, ALLOWED):
        return "'not' lost in translation"
    for rx in (br.CLAIMS, bg.RISKY):
        for hit in rx.finditer(back):
            if ca.excused(hit.group(0), fams):
                continue
            if hit.group(0).lower() == "cold" and re.search(r"\b(cool|chill|cold|temperature)", src, re.I):
                continue  # "cool evening", "chilled": temperature, not the illness
            if hit.group(0).lower() == "nutri" and re.search(r"\bnutrition table\b", src, re.I) \
                    and re.search(r"\b(?:nutri(?:tion|tional|ents?)\s+(?:table|chart|facts|information|list)|(?:table|chart|list)\s+of\s+nutri(?:tion|ents?))\b", back, re.I):
                continue  # the label's "nutrition table" (a mandatory panel) read back as such: a name, not a claim
            if hit.group(0).lower() == "fresh" and re.search(r"\bfreshly (roasted|ground|made)", back, re.I) \
                    and re.search(r"\bjust[- ](roasted|ground|made)", src, re.I):
                continue  # "just-roasted masala" read back as "freshly roasted": timing, not a claim
            return f"claim word in back-translation {hit.group(0)!r}"
    return None


def load(code):
    f = I18N / f"{code}.json"
    if not f.exists():
        return {}
    return json.loads(f.read_text(encoding="utf-8")).get("strings", {})


def usable(code, src):
    rows = load(code)
    ok, bad = {}, {}
    for k, (text, _) in src.items():
        why = problem(k, text, rows.get(k))
        if why:
            bad[k] = why
        else:
            ok[k] = rows[k]["t"]
    return ok, bad


def pack_keys(p):
    k = f"pack.{p['code']}"
    return [f"{k}.{f}" for f in ("name", "title", "lede", "origin", "note")] + \
           [f"{k}.use{i}" for i in range(len(p["uses"]))]


OPTIONAL = {"ui.amazon", "ui.incl_tax", "ui.store", "ui.review", "ui.addr_shop", "ui.addr_hours", "ui.addr_office",
            "ui.not_online", "ui.grievance", "ui.care_officer", "ui.proprietor", "ui.call_wa",
            "ui.legal_name", "ui.add_to_cart", "ui.buy_now", "ui.free_delivery", "ui.cart", "ui.cart_added",
            "ui.cart_full", "ui.voice_order", "ui.voice_prefill"} | {f"ui.g_{k}" for k in bp.GALLERY_LABELS} | {"ui.also_on", "ui.offer", "ui.label_title", "ui.label_note", "ui.g_front", "ui.offer_sankranti", "ui.prior_30", "ui.sankranti_bar", "ui.sankranti_order_by", "ui.h_skip", "ui.h_bar_off", "ui.h_bar_pct", "ui.h_free", "ui.h_nav_packs",
             "ui.h_nav_places", "ui.h_nav_kitchen", "ui.h_shop", "ui.h_all7", "ui.h_save", "ui.h_offer_price", "ui.h_added",
             "ui.h_full", "ui.h_aria_buy", "ui.h_aria_add", "ui.h_aria_on", "ui.dish_photo", "ui.nav_history"}  # newer strings: English is shown until translated
OPTIONAL |= set(bc.strings_en())  # every checkout page string (co.<key>)
PAGE_UI = [k for k in UI if not k.startswith("ui.l_") and k not in OPTIONAL] + ["ui.see_pack"]
HOME_UI = [k for k in UI if k not in OPTIONAL]


def plan(live):
    """{code: {"ui": {...}, "packs": [p, ...]}} for every language with a usable home page."""
    src = source()
    content = [(base, content_keys(f)) for base, f in content_files()]
    out, pending = {}, {}
    for code in LANG:
        ok, bad = usable(code, src)
        if any(k in bad for k in HOME_UI):
            pending[code] = sorted({bad[k] for k in HOME_UI if k in bad})
            continue
        packs = [p for p in live if all(k in ok for k in pack_keys(p))]
        miss = [p["code"] for p in live if p not in packs]
        pages = [base for base, keys in content if all(k in ok for k in keys)]
        miss_pages = [base for base, _ in content if base not in pages]
        why = []
        if miss:
            why.append(f"packs not translated: {', '.join(miss)}")
        if miss_pages:
            why.append(f"{len(miss_pages)} recipe/guide pages not translated")
        if why:
            pending[code] = why
        out[code] = {"t": ok, "packs": packs, "pages": pages}
    return out, pending


# ---------- shared bits for every page ----------

def page_path(url):
    """'/hi/turmeric-powder/' -> ('hi', '/turmeric-powder/'); English paths -> ('en', path)."""
    m = re.match(r"^/([a-z]{2,3})(/.*)$", url)
    if m and m.group(1) in LANG:
        return m.group(1), m.group(2)
    return "en", url


def alternates(base, langs_for):
    """[(code, url)] for the English base path, in menu order: English first."""
    out = [("en", base)]
    for code in LANG:
        if code in langs_for:
            out.append((code, langs_for[code]))
    return out


def lang_menu(current, alts, cta):
    """The header language menu; cta = {code: 'Read this page in ...'} for the suggestion banner."""
    items = []
    for code, url in alts:
        name = "English" if code == "en" else LANG[code]["native"]
        sub = "" if code == "en" else f' <span class="lm-en">{LANG[code]["english"]}</span>'
        cur = ' aria-current="true"' if code == current else ""
        data = f' data-cta="{e(cta[code])}"' if code in cta else ""
        lang = "en" if code == "en" else code
        items.append(f'<li><a href="{url}" lang="{lang}" hreflang="{lang}"{data}{cur}>{e(name)}{sub}</a></li>')
    label = "English" if current == "en" else LANG[current]["native"]
    return (f'<details class="lang-menu"><summary aria-label="Language"><svg viewBox="0 0 24 24" aria-hidden="true">'
            f'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9M12 3C9.5 5.6 8.2 '
            f'8.6 8.2 12s1.3 6.4 3.8 9"/></svg><span>{e(label)}</span></summary>'
            f'<ul>{"".join(items)}</ul></details>')


def hreflang_links(alts):
    """Only for pages that really exist in other languages; never point at a fallback page."""
    if len(alts) < 2:
        return ""
    rows = [f'<link rel="alternate" hreflang="en-IN" href="{SITE}{alts[0][1]}" />',
            f'<link rel="alternate" hreflang="x-default" href="{SITE}{alts[0][1]}" />']
    for code, url in alts[1:]:
        if LANG[code]["hreflang"]:
            rows.append(f'<link rel="alternate" hreflang="{LANG[code]["hreflang"]}-IN" href="{SITE}{url}" />')
    return "\n  ".join(rows)


BANNER_JS = """<script>
(function () {
  var lang = document.documentElement.lang.split("-")[0], key = "lang-banner-off";
  try { if (localStorage.getItem(key)) return; } catch (e) {}
  var prefs = (navigator.languages || [navigator.language || ""]).map(function (l) { return l.toLowerCase().split("-")[0]; });
  if (prefs[0] === lang) return;
  var links = document.querySelectorAll(".lang-menu a[data-cta]"), pick = null;
  for (var i = 0; i < prefs.length && !pick; i++) {
    if (prefs[i] === "en") break;
    for (var j = 0; j < links.length; j++) if (links[j].lang === prefs[i] && prefs[i] !== lang) { pick = links[j]; break; }
  }
  if (!pick) return;
  var bar = document.createElement("div");
  bar.className = "lang-banner"; bar.lang = pick.lang;
  if (pick.lang === "ur" || pick.lang === "ks" || pick.lang === "sd") bar.dir = "rtl";
  var a = document.createElement("a"); a.href = pick.href; a.textContent = pick.getAttribute("data-cta");
  var x = document.createElement("button"); x.type = "button"; x.textContent = "×"; x.setAttribute("aria-label", "Close");
  x.onclick = function () { bar.remove(); try { localStorage.setItem(key, "1"); } catch (e) {} };
  bar.appendChild(a); bar.appendChild(x); document.body.appendChild(bar);
})();
</script>"""


HISTORY_LINK = '<a href="/history/">History</a>'


@functools.lru_cache(maxsize=None)
def history_link(code):
    """The "History" link of the menu and footer in this language; English, marked as English, until its word passes."""
    row, (en, _) = load(code).get("ui.nav_history"), UI["ui.nav_history"]
    if problem("ui.nav_history", en, row):
        return f'<a href="/history/" lang="en" dir="ltr">{en}</a>'
    return f'<a href="/history/">{x(code, row["t"])}</a>'


def inject(page, current, alts, cta, same=None):
    """Add the menu, hreflang links and banner script to a built page (idempotent).
    alts: where the menu goes per language; same: the true translations of this page (hreflang)."""
    if current != "en":
        page = page.replace(HISTORY_LINK, history_link(current))
    # Take the newline before </head> with the old block: the new block brings its own, so a page
    # re-injected in place (the hand-made English index.html) no longer gains a blank line per build.
    page = re.sub(r"\n  <!-- I18N:HEAD -->.*?<!-- /I18N:HEAD -->(\n(?=</head>))?", "", page, flags=re.S)
    page = re.sub(r"<!-- I18N:BANNER -->.*?<!-- /I18N:BANNER -->\n", "", page, flags=re.S)
    # Google reads hreflang only for ISO 639-1 codes; a page whose own language has none (brx, doi, kok,
    # mai, mni, sat) cannot list itself, so its cluster would be ignored: give it no hreflang block.
    own = current == "en" or LANG[current]["hreflang"]
    links = hreflang_links(alts if same is None else same) if own else ""
    links = f"\n  {links}" if links else ""
    # The menu font loads without blocking the page (print -> all once loaded); <noscript> for no-JS visitors.
    font = html.escape(MENU_FONTS)
    head = (f'\n  <!-- I18N:HEAD -->\n  {GA_TAG}{links}\n  <link href="{font}" rel="stylesheet" media="print" onload="this.media=\'all\'" />'
            f'\n  <noscript><link href="{font}" rel="stylesheet" /></noscript>\n  <!-- /I18N:HEAD -->')
    page = page.replace("</head>", head + "\n</head>", 1)
    menu = lang_menu(current, alts, cta)
    page, n = re.subn(r"<!--LANG-->.*?<!--/LANG-->|<!--LANG-->", f"<!--LANG-->{menu}<!--/LANG-->", page, count=1, flags=re.S)
    if n != 1:
        sys.exit("language menu marker <!--LANG--> missing")
    return page.replace("</body>", f"<!-- I18N:BANNER -->\n{BANNER_JS}\n<!-- /I18N:BANNER -->\n</body>", 1)


# ---------- language pages ----------

def og_locale(code):
    """og:locale line for a language with an ISO 639-1 code (te_IN, hi_IN ...); none for the others."""
    h = LANG[code]["hreflang"]
    return f'\n  <meta property="og:locale" content="{h}_IN" />' if h else ""


def head(code, title, desc, url, og_type, og_image, ld):
    L = LANG[code]
    json.loads(ld)
    # the brand card (language homes) with its size and alt, like the English pages (br.og_image_meta); a pack page's own
    # photo keeps the single og:image line, as on the English pack pages
    og = br.og_image_meta(og_image) if og_image == br.OG_DEFAULT else f'  <meta property="og:image" content="{og_image}" />'
    return f"""<!DOCTYPE html>
<html lang="{code}" dir="{L['dir']}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}" />
{bp.ROBOTS_META}
  <link rel="canonical" href="{SITE}{url}" />
  <meta property="og:type" content="{og_type}" />
  <meta property="og:site_name" content="1acrefarms" />
  <meta property="og:url" content="{SITE}{url}" />
  <meta property="og:title" content="{e(title)}" />
  <meta property="og:description" content="{e(desc)}" />
{og}{og_locale(code)}
  <meta name="twitter:card" content="summary_large_image" />
  <script type="application/ld+json">
{ld}
  </script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family={L['font'][1]}{'' if L['font'] == DEVA else '&family=' + DEVA[1]}&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/styles.css" />
{bp.ICON_LINKS}
  <style>html[lang="{code}"] body {{ font-family: "Inter", "{L['font'][0]}", system-ui, sans-serif; }}</style>
</head>"""


# Kept together, left to right, on the right-to-left pages (ur, sd, ks): a price (₹1,125), a grade (W240, S4), and an
# amount with its fraction (1½), its range (10–15, 2011-12) and its sign or unit (12%, 180°C, 540 g, 240 ml, 100+). Until
# 26-12-2026 only the digits were wrapped, so 1½ showed as ½1, 10–15 as 15–10, 240 ml as ml 240 and W240 as 240W.
_N = r"\d+(?:[.,]\d+)*"
_Q = rf"{_N}[½¼¾⅓⅔⅛]?"
LTR_BITS = re.compile(rf"₹\s?{_N}(?:[–-]₹?{_N})*|(?<![A-Za-z])[A-Z]{{1,2}}{_N}|"
                      rf"(?:[½¼¾⅓⅔⅛][–-])?{_Q}(?:[–-](?:{_Q}|[½¼¾⅓⅔⅛]))*\+?(?:\s?(?:kg|mg|g|ml|l|lb|km|cm|mm|m)\b|%|\s?°C)?")


def x(code, s):
    """Escaped body text; on right-to-left pages prices, weights and counts stay left-to-right. Quotes stay as they are
    (body text only): an escaped apostrophe (&#x27;) would have its digits wrapped in <bdi> on rtl pages."""
    out = html.escape(s, quote=False)
    if LANG[code]["dir"] == "rtl":
        out = LTR_BITS.sub(lambda m: f'<bdi dir="ltr">{m.group(0)}</bdi>', out)
    return out


def header(t, code):
    # the cart link (only while CHECKOUT_LIVE): this language's label, and /checkout/?lang=<code>
    return bp.HEADER.replace(bp.cart_link(), bp.cart_link(opt(code, t, "ui.cart"), bp.checkout_href(code))) \
        .replace('href="/#spices">Our Packs</a>', f'href="/{code}/#packs">{x(code, t["ui.nav_packs"])}</a>') \
        .replace('<li><a href="/#story">Our Story</a></li>\n', "") \
        .replace('href="/#spices">Shop all packs</a>', f'href="/{code}/#packs">{x(code, t["ui.shop_all"])}</a>') \
        .replace('<a href="/recipes/">Recipes</a></li>', f'<a href="/{code}/recipes/">{x(code, t[ip.key_of("Recipes")])}</a></li>') \
        .replace('<a href="/learn/">Guides</a></li>', f'<a href="/{code}/learn/">{x(code, t[ip.key_of("Guides")])}</a></li>')


def review_line(page, t, code):
    """The footer's Google review line in this language, or no line until its translation passes the back-check."""
    if bp.REVIEW_LINE not in page:
        return page
    if "ui.review" not in t:
        return page.replace(bp.REVIEW_LINE, "")
    return page.replace(bp.REVIEW_LINE, bp.REVIEW_LINE.replace("Bought our packs? Review us on Google", x(code, t["ui.review"])))


def address_line(page, t, code):
    """The footer's address labels in this language; a label whose translation has not passed stays English.
    The two addresses stay in English (marked lang="en"), like the maker address on the pack."""
    if bp.FOOTER_ADDR not in page:
        return page
    en = lambda s: f'<span lang="en" dir="ltr">{s}</span>'  # noqa: E731
    lab = {k: x(code, t[f"ui.addr_{k}"]) if f"ui.addr_{k}" in t else en(e(v)) for k, v in bp.ADDR_LABELS.items()}
    return page.replace(bp.FOOTER_ADDR, bp.footer_addr(lab, en))


def legal_lines(page, t, code):
    """The footer's seller identity in this language: the grievance-officer link, the customer care and grievance
    officer line, and the legal name in the footer base. A label whose translation has not passed stays English
    (marked lang="en"); the name, phone, email, brand, GSTIN and FSSAI numbers always stay in English."""
    en = lambda s: f'<span lang="en" dir="ltr">{s}</span>'  # noqa: E731
    lab = {k: opt(code, t, f"ui.{k}") for k in ("grievance", "care_officer", "proprietor", "call_wa")}
    page = page.replace(bp.GRIEVANCE_LINK, bp.grievance_link(lab["grievance"]))
    page = page.replace(bp.FOOTER_CARE, bp.footer_care(lab, en))
    if "ui.legal_name" in t:  # markers checked by problem(): ⟦#1⟧ the owner's name, ⟦#2⟧ the brand
        parts = {"⟦#1⟧": en(bp.LEGAL_NAME), "⟦#2⟧": en("1acrefarms")}
        legal = "".join(parts.get(s) or x(code, s) for s in re.split(r"(⟦#[12]⟧)", t["ui.legal_name"]))
    else:
        legal = en(e(bp.legal_name_en()))
    return page.replace(bp.footer_base(), bp.footer_base(legal))


def translated_note(t, code):
    return (f'<p class="i18n-note">{x(code, t["ui.translated"])} <a href="https://wa.me/{bp.WA}" target="_blank" '
            f'rel="noopener">{x(code, t["ui.wa_us"])}</a></p>')


def pack_card(code, t, p):
    k = f"pack.{p['code']}"
    # 08-11-2026: no price on the site until the pack is buyable on Amazon.in (bp.shows_price)
    if not bp.shows_price(p):
        po_price = ""
    else:  # MRP line, plus one dated line per website offer not yet ended (bp.OFFER_JS, added once per page, switches them)
        po_price = "\n          " + bp.offer_card_price(p, f"<span class=\"po-price\">MRP ₹{p['mrp']} · {p['g']}&nbsp;g</span>",
                                                       offer_words(code, t))
    return f"""        <a class="pdp-other" href="/{code}/{p['slug']}/">
          <img src="/assets/packs/{p['pack']}" alt="{e(t[k + '.name'])}, {p['g']} g" width="800" height="1122" loading="lazy" />
          <span class="po-name">{x(code, t[k + '.name'])}</span>
          <span class="po-te" lang="en">{p['name']}</span>{po_price}
        </a>"""


def opt(code, t, key):
    """A newer (OPTIONAL) string: the translation once it passes, until then the English, marked as English."""
    if key in t:
        return x(code, t[key])
    return f'<span lang="en" dir="ltr">{e(UI[key][0])}</span>'


def offer_words(code, t):
    """{i18n key: marked-up text} for how a website offer is shown (bp.OFFER_SHOW): translated once it passes, else English."""
    return {k: opt(code, t, k) for k in ("ui.offer", "ui.offer_sankranti", "ui.prior_30", "ui.sankranti_order_by")}


def direct_labels(code, t):
    """The words on "Add to cart" and "Buy now" for a pack sold on this website (only while CHECKOUT_LIVE)."""
    return {k: opt(code, t, f"ui.{k}") for k in ("add_to_cart", "buy_now")}


def buy_btn(code, t, p):
    """"Buy now" (bp.buy_btn), the first button, to /checkout/?lang=<code>&buy=<pack>."""
    return bp.buy_btn(p, direct_labels(code, t), lang=code)


def cart_btn(code, t, p):
    """"Add to cart" (bp.cart_btn), to /checkout/?lang=<code>&add=<pack>."""
    attrs = {k: e(t[f"ui.{k}"] if f"ui.{k}" in t else UI[f"ui.{k}"][0]) for k in ("cart_added", "cart_full")}
    return bp.cart_btn(p, direct_labels(code, t), attrs, lang=code)


def buy_bar(code, t, p):
    """The phone buy bar (bp.buy_bar) with this language's "Buy now" and "Free delivery"."""
    return bp.buy_bar(p, direct_labels(code, t), opt(code, t, "ui.h_free"), lang=code)


def gallery(code, t, p):
    """The pack's photo gallery (bp.gallery) with this language's back-checked labels, else the English ones."""
    labels = {k: t[f"ui.g_{k}"] for k in bp.GALLERY_LABELS if f"ui.g_{k}" in t}
    k = f"pack.{p['code']}"
    return bp.gallery(p, f"/assets/packs/{p['pack']}", f"{t[k + '.name']}, {p['g']} g", t[k + ".name"], labels)


def full_label(code, t, p):
    """The Full pack label section (bp.full_label) with this language's back-checked strings, else the English ones."""
    labels = {k: t[f"ui.g_{k}"] for k in ("front", "back", "angle") if f"ui.g_{k}" in t}
    return bp.full_label(p, t[f"pack.{p['code']}.name"], opt(code, t, "ui.label_title"), opt(code, t, "ui.label_note"), labels)


def voice_btn(code, t, p=None):
    """"Order by voice on WhatsApp" (bp.voice_btn) with the translated label, or the English one marked as English."""
    return bp.voice_btn(p, opt(code, t, "ui.voice_order"), lang=code)


def voice_row(code, t):
    """The language home page's voice button, under the intro (nothing while direct orders are off)."""
    btn = voice_btn(code, t)
    return f'\n      <div class="pdp-actions i18n-voice">{btn}\n      </div>' if btn else ""


VOICE_JS = """(function () {
  var WA = %(wa)s, SRC = %(src)s, PACKS = %(packs)s, TEXT = %(text)s;
  var has = function (o, k) { return Object.prototype.hasOwnProperty.call(o, k); };
  var q = new URLSearchParams(location.search);
  var src = q.get("src"); if (SRC.indexOf(src) < 0) src = "other";
  var pack = q.get("p"); if (PACKS.indexOf(pack) < 0) pack = "";
  var lang = q.get("l");
  if (!lang || !has(TEXT, lang)) {
    lang = "en";
    var nav = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ""];
    for (var i = 0; i < nav.length; i++) {
      var c = String(nav[i]).toLowerCase().split("-")[0];
      if (has(TEXT, c)) { lang = c; break; }
    }
  }
  var url = "https://wa.me/" + WA + "?text=" + encodeURIComponent(TEXT[lang] + " [" + src + (pack ? " " + pack : "") + "]");
  document.getElementById("go").href = url;
  var gone = false;
  function go() { if (!gone) { gone = true; location.replace(url); } }
  window.__voGo = go;  // the tag script's onerror (blocked or offline) goes straight on
  var ev = { src: src, lang: lang, pack: pack || "none", event_callback: go, event_timeout: 2000 };
  if (q.get("debug") === "1") ev.debug_mode = true;
  gtag("event", "voice_order_click", ev);
  setTimeout(go, 3500);  // a cold phone load must fetch gtm.js and then the GA tag before the event can leave
})();"""


def voice_page(langs):
    """o.html, served at /o: the one tracked door to our WhatsApp for voice orders (bp.VOICE_LABELS). It goes ONLY to
    wa.me/<bp.WA>: src, l and p are matched against fixed lists (unknown src -> "other", unknown p -> none, unknown l ->
    the browser's language or English), and only the typed-in line (ui.voice_prefill, back-checked, else English)
    depends on them. GA4 gets voice_order_click {src, lang, pack}; ?debug=1 adds debug_mode for DebugView. noindex."""
    text = {"en": bp.VOICE_LABELS["voice_prefill"]}
    for code in LANG:
        text[code] = langs.get(code, {}).get("t", {}).get("ui.voice_prefill") or bp.VOICE_LABELS["voice_prefill"]
    js = VOICE_JS % {"wa": json.dumps(bp.WA), "src": json.dumps(list(bp.VOICE_SOURCES)),
                     "packs": json.dumps([p["code"] for p in bp.PACKS]),
                     "text": json.dumps(text, ensure_ascii=False).replace("</", "<\\/")}
    ga = "\n  ".join(GA_TAG.splitlines()[:3]).replace('<script async src=', '<script async onerror="window.__voGo&&window.__voGo()" src=', 1)
    page = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="robots" content="noindex, nofollow" />
  <title>WhatsApp | 1acrefarms</title>
{bp.ICON_LINKS}
  {ga}
  <style>
    body {{ margin: 0; min-height: 100vh; display: flex; align-items: center; justify-content: center; background: #f7f4ec;
      color: #1f2419; font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif; }}
    main {{ text-align: center; padding: 24px; }}
    .wm {{ font-size: 1.6rem; font-weight: 600; margin: 0 0 22px; }} .wm b {{ color: #d9772f; }}
    a {{ display: inline-block; padding: 13px 28px; border-radius: 999px; background: #2b3d25; color: #f7f4ec;
      text-decoration: none; font-weight: 500; }}
  </style>
</head>
<body>
  <main>
    <p class="wm"><b>1</b>acrefarms</p>
    <a id="go" href="https://wa.me/{bp.WA}" rel="nofollow">WhatsApp &rarr;</a>
  </main>
  <script>
{js}
  </script>
</body>
</html>
"""
    (ROOT / "o.html").write_text(page, encoding="utf-8")
    print("wrote o.html (voice orders: /o) with", sum(1 for c in LANG if text[c] != text["en"]), "translated lines")


def order_btn(code, t, p):
    """Amazon.in only: the listing while the pack is buyable there, otherwise our Amazon store."""
    key = "ui.amazon" if bp.amazon_link(p) else "ui.store"
    if key in t:
        return bp.order_btn(p, x(code, t[key]), x(code, t[key]))
    return bp.order_btn(p, e(UI[key][0]), e(UI[key][0]), ' lang="en" dir="ltr"')


# ---------- own-language videos ----------
# Bhargava 17-11-2026 ("do both, zero spend"): a language page whose video also exists in its own language on our
# YouTube channel (tools/youtube.json name "<English video name>-<code>", e.g. recipe-chimmili-te) shows and declares
# THAT video instead of the English one: a lazy, privacy-enhanced (youtube-nocookie.com) embed where the English page
# has its <video>, the VideoObject of that YouTube video, and the "▶ YouTube" link to it. Driven by tools/youtube.json,
# so a link the nightly YouTube routine adds is picked up by the next build. Pages with no own-language video, and
# every English page, are left exactly as before. No aria-label on the embed (see bp.youtube_link); title= is fine.
YT_ID = re.compile(r"(?:youtu\.be/|/shorts/|/embed/|[?&]v=)([A-Za-z0-9_-]{11})")
YT_DATES = None


def own_video(name, code):
    """(YouTube id, is_short) of the `code` version of our video `name`: the long (16:9) video, else the Short."""
    v = bp.YT.get(f"{name}-{code}", {})
    for kind in ("video", "short"):
        m = YT_ID.search(v.get(kind) or "")
        if m:
            return m.group(1), kind == "short"
    return None


def yt_date(vid):
    """The day a YouTube id was first committed to tools/youtube.json. The YouTube routine links a video the night
    it goes public, so this is its publish day (17-11-2026: equal to the upload dates in docs/marketing/video/
    youtube_ledger.json for all 69 language videos). Read from git, not docs/ (not in git), so every checkout
    builds the same pages; an id not committed yet is dated today."""
    global YT_DATES
    if YT_DATES is None:
        import subprocess
        YT_DATES = {}
        try:
            out = subprocess.run(["git", "log", "--reverse", "--format=::%ad", "--date=short", "-p", "--unified=0",
                                  "--", "tools/youtube.json"], cwd=ROOT, capture_output=True, text=True, timeout=60).stdout
        except (OSError, subprocess.SubprocessError):
            out = ""
        day = None
        for line in out.splitlines():
            if line.startswith("::"):
                day = line[2:]
            elif line.startswith("+") and not line.startswith("+++") and day:
                for m in YT_ID.finditer(line):
                    YT_DATES.setdefault(m.group(1), day)
    return YT_DATES.get(vid, bp.TODAY.isoformat())


def yt_embed(cls, vid, short):
    """The embed that stands where the English page has <video class="cls">; a Short gets a 9:16 box (styles.css)."""
    w, h = (540, 960) if short else (960, 540)
    return (f'<iframe class="{cls} yt-embed{" yt-short" if short else ""}" src="https://www.youtube-nocookie.com/embed/{vid}" '
            f'title="1acrefarms video" width="{w}" height="{h}" loading="lazy" '
            f'allow="encrypted-media; picture-in-picture; web-share" allowfullscreen '
            f'referrerpolicy="strict-origin-when-cross-origin"></iframe>')


def own_video_ld(ld, vid, code):
    """VideoObject ld (name and description already in this language) turned into our YouTube video vid: no mp4
    contentUrl or duration of the English file; its own thumbnail, embed and watch URLs and upload date."""
    out = {k: v for k, v in ld.items() if k not in ("contentUrl", "duration")}
    out.update({"thumbnailUrl": [f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"],
                "uploadDate": yt_date(vid) + "T00:00:00+05:30",
                "embedUrl": f"https://www.youtube.com/embed/{vid}",
                "url": f"https://www.youtube.com/watch?v={vid}",
                "inLanguage": code})
    return out


VIDEO_TAG = re.compile(r'<video class="([^"]+)" src="/assets/video/([a-z0-9-]+)\.mp4"[^>]*></video>'
                       r'(?:\n<p class="yt-watch" translate="no">.*?</p>)?')


def own_videos(page, code, base=""):
    """A recipe or guide page with each English video that has a `code` version swapped for that version
    (embed + ▶ YouTube link on the page, VideoObject in the structured data). A recipe page (base '/recipes/<slug>/')
    whose English page has no video yet but whose dish has a video in this language gets that video where the
    English video would stand (after the hero, before "In short") and as Recipe.video (website_video_seo.md P0-2)."""
    swapped = {}

    def tag(m):
        cls, name = m.group(1), m.group(2)
        own = own_video(name, code)
        if not own:
            return m.group(0)
        swapped[f"{SITE}/assets/video/{name}.mp4"] = own
        return yt_embed(cls, *own) + bp.youtube_link(f"{name}-{code}")

    page = VIDEO_TAG.sub(tag, page)
    slug = re.fullmatch(r"/recipes/([a-z0-9-]+)/", base)
    added = own_video(f"recipe-{slug.group(1)}", code) if slug and 'class="rcp-video' not in page else None
    if added:
        anchor = '\n      <section class="rcp-quick"'
        if page.count(anchor) != 1:
            sys.exit(f"own_videos {code}{base}: the 'In short' section is not found exactly once")
        page = page.replace(anchor, "\n      " + yt_embed("rcp-video", *added) +
                            bp.youtube_link(f"recipe-{slug.group(1)}-{code}") + "\n" + anchor, 1)
    if not swapped and not added:
        return page
    done = set()

    def walk(o):
        if isinstance(o, dict):
            if o.get("@type") == "VideoObject" and o.get("contentUrl") in swapped:
                done.add(o["contentUrl"])
                return own_video_ld(o, swapped[o["contentUrl"]][0], code)
            return {k: walk(v) for k, v in o.items()}
        if isinstance(o, list):
            return [walk(v) for v in o]
        return o

    def ld(m):
        before = len(done)
        doc = walk(json.loads(m.group(1)))
        for node in (doc.get("@graph", [doc]) if added and isinstance(doc, dict) else []):
            if isinstance(node, dict) and node.get("@type") == "Recipe" and "video" not in node:
                node["video"] = own_video_ld({"@type": "VideoObject", "name": node["name"],
                                              "description": node["description"]}, added[0], code)
                done.add("Recipe.video")
        if len(done) == before:
            return m.group(0)
        return '<script type="application/ld+json">\n' + json.dumps(doc, ensure_ascii=False, indent=2) + "\n  </script>"

    page = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, page, flags=re.S)
    for url in sorted(set(swapped) - done):
        print(f"WARN {code}: video {url} swapped for its {code} version on the page, but no VideoObject declares it")
    if added and "Recipe.video" not in done:
        sys.exit(f"own_videos {code}{base}: the {code} video is on the page but no Recipe node takes its VideoObject")
    return page


def pack_page(code, t, p, packs, facts):
    k = f"pack.{p['code']}"
    url = f"/{code}/{p['slug']}/"
    ld = json.loads(bp.product_ld(p, facts))
    prod, crumbs = ld["@graph"]
    prod.update({"@id": SITE + url + "#product", "name": f"{t[k + '.name']} {p['g']} g", "description": t[k + ".lede"],
                 "inLanguage": code})
    crumbs["itemListElement"] = [
        {"@type": "ListItem", "position": 1, "name": t["ui.home"], "item": f"{SITE}/{code}/"},
        {"@type": "ListItem", "position": 2, "name": t[k + ".name"], "item": SITE + url}]
    # The page shows every video its Product.subjectOf declares (a VideoObject must describe a video visible on the
    # page; website_video_seo.md P0-1, 15-12-2026): the English page's mp4s (bp.pack_video_names, muted, no text) with
    # their YouTube links, named with this page's own strings as product_ld names them in English, except the pack video
    # when it exists in this language (then that YouTube video is embedded and declared in its place).
    own = own_video(f"pack-{p['slug']}", code)
    en = f"{SITE}/assets/video/pack-{p['slug']}.mp4"
    shown = bp.pack_video_names(p)
    vids = prod.get("subjectOf", [])
    vids = vids if isinstance(vids, list) else [vids]
    for v in vids:
        if v.get("contentUrl") == en:
            v.update(name=prod["name"], description=prod["description"])
        elif v.get("contentUrl"):
            v.update(name=t[k + ".name"], description=t[k + ".note"])
    media = ""
    if own:  # the pack video in this language, shown and declared in place of the English one (see own_video)
        media = "\n        " + yt_embed("pack-video", *own) + bp.youtube_link(f"pack-{p['slug']}-{code}")
        mine = own_video_ld({"@type": "VideoObject", "name": prod["name"], "description": prod["description"]}, own[0], code)
        at = next((i for i, v in enumerate(vids) if v.get("contentUrl") == en), None)
        vids = vids[:at] + [mine] + vids[at + 1:] if at is not None else [mine] + vids
        shown = [n for n in shown if n != f"pack-{p['slug']}"]
    if vids:
        prod["subjectOf"] = vids[0] if len(vids) == 1 else vids
    media += "".join("\n        " + bp.video_html(n, "pack-video") for n in shown)
    uses = "\n".join(f"          <li>{x(code, t[f'{k}.use{i}'])}</li>" for i in range(len(p["uses"])))
    allergen = f"<dt>Allergen</dt><dd>{p['allergen']}</dd>" if p.get("allergen") else ""
    row = facts.get(p["code"], {})
    storage = f"<dt>Storage</dt><dd>{row['storage']}</dd>" if row.get("storage") else ""
    others = "\n".join(pack_card(code, t, q) for q in packs if q is not p)
    # Built from strings that are already translated (the lede and the MRP), so no ordering talk is needed here.
    desc = f"{t[k + '.lede']} {p['g']} g" + (f" · MRP ₹{p['mrp']}" if bp.shows_price(p) else "")
    mrp_row = f"""
        <div class="price-row">
          <span class="mrp"><small>MRP</small> ₹{p['mrp']}</span>
          <span class="upp">{x(code, f"{p['g']} g")} · {x(code, f"₹{p['mrp'] / p['g']:.2f}")} {x(code, t['ui.per_g'])}</span>
        </div>"""
    grams = p["g"]
    upp_for = lambda price: f"{x(code, f'{grams} g')} · {x(code, f'₹{price / grams:.2f}')} {x(code, t['ui.per_g'])}"
    price = (bp.offer_price_block(p, mrp_row, upp_for, offer_words(code, t)) + f"""
        <p class="tax">{opt(code, t, 'ui.incl_tax')}</p>{bp.free_line(p, opt(code, t, 'ui.free_delivery'))}""") if bp.shows_price(p) else ""
    status = "" if bp.amazon_link(p) or bp.direct(p) else f'\n        <p class="pdp-status">{opt(code, t, "ui.not_online")}</p>'
    quick_html, faq_html, faq_ld = pack_qa_block(code, t, p)
    if faq_ld:
        ld["@graph"].append(faq_ld)
    bar = buy_bar(code, t, p)
    return head(code, t[k + ".title"], desc, url, "product", f"{SITE}/assets/packs/{p['pack']}",
                json.dumps(ld, ensure_ascii=False, indent=2)) + f"""
<body class="pdp-page i18n-page{' has-bar' if bar else ''}">
{header(t, code)}

  <main class="container">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/{code}/">{x(code, t['ui.home'])}</a> <span aria-hidden="true">›</span> <span aria-current="page">{x(code, t[k + '.name'])}</span></nav>

    <section class="pdp">
      <div class="pdp-media">
        <div class="pack-media"><img src="/assets/packs/{p['pack']}" alt="{e(t[k + '.name'])}, {p['g']} g" width="800" height="1122" /></div>{gallery(code, t, p)}{media}
      </div>
      <div class="pdp-info">
        <p class="eyebrow">{x(code, t[k + '.origin'])}</p>
        <h1>{x(code, t[k + '.name'])}</h1>
        <p class="pdp-names" lang="en">{p['name']} ({p['local']}) · <span lang="te">{p['te']}</span> · <span lang="hi">{p['hi']}</span> · <span lang="sa">{p['sa']}</span></p>
        <p class="pdp-lede">{x(code, t[k + '.lede'])}</p>{price}{status}
        <div class="pdp-actions" id="order">{buy_btn(code, t, p)}{order_btn(code, t, p)}{cart_btn(code, t, p)}{voice_btn(code, t, p)}
        </div>{bp.also_on(p, opt(code, t, 'ui.also_on'))}{bp.label_link(p, opt(code, t, 'ui.label_title'))}
        <ul class="pdp-facts">
          <li><span>{x(code, t['ui.f_from'])}</span>{x(code, t[k + '.origin'])}</li>
          <li><span>{x(code, t['ui.f_pack'])}</span>{x(code, t[k + '.note'])}</li>
        </ul>{quick_html}
      </div>
    </section>{full_label(code, t, p)}

    <section class="pdp-more">
      <div>
        <h2>{x(code, t['ui.how_to_use'])}</h2>
        <ul>
{uses}
        </ul>
      </div>
      <div lang="en" dir="ltr">
        <h2>{x(code, t['ui.pack_details'])}</h2>
        <p class="i18n-legal-note">{x(code, t['ui.as_printed'])}</p>
        <dl class="pdp-dl">
          <dt>Ingredients</dt><dd>{p['ingredients']}</dd>
          {bp.VEG_ROW}
          {allergen}
          <dt>Net quantity</dt><dd>{p['g']} g · SKU 1AF-{p['code']}-{p['g']:04d}</dd>
          <dt>Best before</dt><dd>{p['shelf']} months from packing</dd>
          {f"<dt>Use by</dt><dd>{p['use_by']} months from packing</dd>" if p.get('use_by') else ""}
          {storage}
          <dt>{bp.MAKER[p['by']]}</dt><dd>{bp.ADDRESS}</dd>
          {bp.FSSAI_ROW}
          <dt>Country of origin</dt><dd>India</dd>
          <dt>Customer care</dt><dd>WhatsApp +91 78999 29779 · 1acrefarmsindia@gmail.com · www.1acrefarms.co.in</dd>
        </dl>{bp.ecom_lic_line()}
      </div>
      <div lang="en" dir="ltr">
        <h2>Nutritional information</h2>
        {bp.nutrition(p, facts)}
      </div>
    </section>{faq_html}

    <section class="pdp-others">
      <h2>{x(code, t['ui.other_packs'])}</h2>
      <div class="pdp-other-grid">
{others}
      </div>
    </section>
    {translated_note(t, code)}
  </main>
{bar}
{bp.footer(packs)}
</body>
</html>
"""


# ---------- the 12-2026 home on every language home (same page as the English one, tools/build_home.py) ----------
# The English index.html is read back and translated: its <main> piece by piece (i18n_pages, keys seg.*, like the recipe
# pages), the parts outside <main> (skip link, offer bar, header, buy bar) and the attribute templates with ui.h_* keys.
# The AP map, the motto and the prices stay as they are (translate="no" in build_home). A language whose pieces have not
# all passed keeps the old home (home_page) until they do.
HOME2_ARIA = [
    (re.compile(r'aria-label="Buy now: ([^"]+) 540 g"'), "ui.h_aria_buy"),
    (re.compile(r'aria-label="Add ([^"]+) to cart"'), "ui.h_aria_add"),
    (re.compile(r'aria-label="([^"]+) on (Amazon\.in|Flipkart|Meesho|JioMart)"'), "ui.h_aria_on"),
]
# The pouch photo in each pack card: "<pack name> <g> g pouch, 1acrefarms" in English (build_home.shelf_card). No new string
# to translate: a language home writes "<translated pack name>, <g> g, 1acrefarms", the words of the pack photo's alt on
# that language's pack pages (pack.<code>.name), and keeps the English alt for a pack whose name is not translated.
HOME2_ALT = re.compile(r'alt="([^"]+) (\d+) g pouch, 1acrefarms"')
HOME2_UI = ["ui.h_skip", "ui.h_bar_off", "ui.h_bar_pct", "ui.h_free", "ui.h_nav_packs", "ui.h_nav_places", "ui.h_nav_kitchen",
            "ui.h_shop", "ui.h_all7", "ui.h_save", "ui.h_offer_price", "ui.h_added", "ui.h_full", "ui.h_aria_buy",
            "ui.h_aria_add", "ui.h_aria_on"]


def home2_english():
    """The English home as build_home wrote it, without the language menu / hreflang / banner."""
    return clean((ROOT / "index.html").read_text(encoding="utf-8"))


APMAP = re.compile(r'<figure class="apmap" translate="no" dir="ltr">.*?</figure>', re.S)


def home2_main_en(page=None):
    """The English <main>, with the AP map (never translated; its SVG has <circle><title> the cutter cannot read) taken
    out as <!--APMAP-->. home2_page() puts it back."""
    main = re.search(r"<main\b.*?</main>", page or home2_english(), re.S).group(0)
    if len(APMAP.findall(main)) != 1:
        sys.exit("home2: the AP map figure must appear once in the English home")
    return APMAP.sub("<!--APMAP-->", main)


def home2_sources():
    """{seg key: (english, note)} for every piece of the English home's <main> (aria templates excluded: ui.h_aria_*)."""
    main = home2_main_en()
    for rx, _ in HOME2_ARIA:
        main = rx.sub('aria-label=""', main)
    main = HOME2_ALT.sub('alt=""', main)
    out = {}
    for sg in ip.cut(main):
        note = "text on the home page"
        if sg.parts:
            note += "; keep every ⟦n⟧ ⟦/n⟧ ⟦#n⟧ marker, around the matching words"
        out[sg.key] = (sg.src, note)
    for a in re.findall(r'\b(?:alt|aria-label)="([^"]*)"', main):
        if ip.WORDS.search(a):
            text = html.unescape(a)
            out.setdefault(ip.key_of(text), (text, "image description / label on the home page"))
    return out


HOME2_KEYS = None


def home2_ready(t):
    """True when every piece of the new home passes for this language (else it keeps the old home)."""
    global HOME2_KEYS
    if HOME2_KEYS is None:
        HOME2_KEYS = list(home2_sources()) + HOME2_UI + [ip.key_of("Recipes"), ip.key_of("Guides")]
    return all(k in t for k in HOME2_KEYS)


def home2_page(code, t, packs, pages=()):
    L = LANG[code]
    page = home2_english()
    a = lambda k: html.escape(t.get(k) or UI[k][0], quote=True)  # noqa: E731  (attribute text)
    T = lambda k: x(code, t[k])  # noqa: E731
    names = {p["name"]: p["code"] for p in bp.PACKS}
    done = set()

    # <main>: attribute templates, aria templates, then every piece
    apmap = APMAP.search(page).group(0)
    main = home2_main_en(page)
    tpl = [('data-tpl-save="Save {amt}"', f'data-tpl-save="{a("ui.h_save")}"'),
           ('data-tpl-offer="Offer price"', f'data-tpl-offer="{a("ui.h_offer_price")}"'),
           (f'data-tpl-offer-sankranti-2027="{e(bp.SANKRANTI_LABEL)}"', f'data-tpl-offer-sankranti-2027="{a("ui.offer_sankranti")}"'),
           (f'data-tpl-prior="{e(bp.PRIOR_LABEL)} {{amt}}"', f'data-tpl-prior="{a("ui.prior_30")} {{amt}}"')]
    for old, new in tpl:
        if main.count(old) != 1:
            sys.exit(f"home2: {old!r} not found once in the English home")
        main = main.replace(old, new)
    main = main.replace('data-added="Added"', f'data-added="{a("ui.h_added")}"').replace('data-full="Full"', f'data-full="{a("ui.h_full")}"')

    def aria(key):
        def sub(m):
            name = t.get(f"pack.{names[m.group(1)]}.name") or m.group(1) if m.group(1) in names else m.group(1)
            v = t[key].replace("{name}", name).replace("{market}", m.group(2) if m.lastindex >= 2 else "")
            done.add(v)
            return f'aria-label="{html.escape(v, quote=True)}"'
        return sub
    for rx, key in HOME2_ARIA:
        main = rx.sub(aria(key), main)

    def pouch_alt(m):
        code_ = names.get(html.unescape(m.group(1)))
        local = t.get(f"pack.{code_}.name") if code_ else None
        v = f"{local}, {m.group(2)} g, 1acrefarms" if local else html.unescape(m.group(0)[len('alt="'):-1])
        done.add(v)
        return f'alt="{html.escape(v, quote=True)}"'
    main = HOME2_ALT.sub(pouch_alt, main)
    main = ip.translate(main, lambda src: src if src in done else t[ip.key_of(src)], lambda s_: x(code, s_))
    main = main.replace("<!--APMAP-->", apmap, 1).replace("  </main>", f"    {translated_note(t, code)}\n  </main>", 1)

    # outside <main>: skip link, offer bar, header (nav, shop button, voice, cart), buy bar
    top = re.search(r'  <a class="skip".*?</header>\n', page, re.S).group(0)
    reps = [
        ('>Skip to the 7 packs</a>', f'>{T("ui.h_skip")}</a>'),
        ('<span data-offer-off>Free delivery across India &middot; Never above MRP</span>', f'<span data-offer-off>{T("ui.h_bar_off")}</span>'),
        ('<b>Website offer</b> &middot; {pct}% off {n} packs till {until}<span class="ob-tail"> &middot; Free delivery</span>',
         f'<b>{opt(code, t, "ui.offer")}</b> &middot; {T("ui.h_bar_pct")}<span class="ob-tail"> &middot; {T("ui.h_free")}</span>'),
        (f'<b>{e(bp.SANKRANTI_BAR)}</b>', f'<b>{opt(code, t, "ui.sankranti_bar")}</b>'),
        (f'<span data-offer-tip hidden> &middot; {e(bp.SANKRANTI_ORDER_BY)}</span>', f'<span data-offer-tip hidden> &middot; {opt(code, t, "ui.sankranti_order_by")}</span>'),
        ('<a href="#spices">Packs</a>', f'<a href="#spices">{T("ui.h_nav_packs")}</a>'),
        ('<a href="#story">Places</a>', f'<a href="#story">{T("ui.h_nav_places")}</a>'),
        ('<a href="#kitchen">Ammamma&rsquo;s kitchen</a>', f'<a href="#kitchen">{T("ui.h_nav_kitchen")}</a>'),
        ('<a href="/recipes/">Recipes</a>', f'<a href="/recipes/">{x(code, t[ip.key_of("Recipes")])}</a>'),
        ('<a href="/learn/">Guides</a>', f'<a href="/learn/">{x(code, t[ip.key_of("Guides")])}</a>'),
        ('class="btn btn-primary">Shop our packs</a>', f'class="btn btn-primary">{T("ui.h_shop")}</a>'),
    ]
    for old, new in reps:
        if top.count(old) != 1:
            sys.exit(f"home2: {old!r} not found once in the English home header")
        top = top.replace(old, new)
    top = top.replace(f'<span>{bp.VOICE_LABELS["voice_order"]}</span>', f'<span>{opt(code, t, "ui.voice_order")}</span>')
    top = top.replace(f'<span class="nav-cart-label">{bp.DIRECT_LABELS["cart"]}</span>', f'<span class="nav-cart-label">{opt(code, t, "ui.cart")}</span>')
    top = top.replace('class="cart-btn nav-cart" href="/checkout/"', f'class="cart-btn nav-cart" href="{bp.checkout_href(code)}"')
    bar = re.search(r'  <div class="buybar".*?\n  </div>\n', page, re.S).group(0)
    bar = bar.replace('</span> All 7 packs</a>', f'</span> {T("ui.h_all7")}</a>') \
             .replace(f'href="/checkout/">{bp.DIRECT_LABELS["cart"]} <span', f'href="{bp.checkout_href(code)}">{opt(code, t, "ui.cart")} <span')
    defs = re.search(r'<body class="m-home">\n(.*?)  <a class="skip"', page, re.S).group(1)
    body = top + "\n" + main + "\n"
    # links: checkout with this language, voice orders in this language (pack, recipe and guide pages: build() localizes)
    body = re.sub(r'href="/checkout/\?(buy|add)=([A-Z]{4})"', lambda m: f'href="{bp.checkout_href(code, **{m.group(1): m.group(2)})}"', body)
    body = body.replace("/o?src=web&amp;l=en", f"/o?src=web&amp;l={code}")

    url = f"/{code}/"
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": SITE + url + "#page", "name": t["ui.l_title"], "url": SITE + url,
         "inLanguage": code, "publisher": {"@id": f"{SITE}/#business"},
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i, "url": f"{SITE}/{code}/{p['slug']}/",
              "name": t[f"pack.{p['code']}.name"]} for i, p in enumerate(packs, 1)]}},
    ]}, ensure_ascii=False, indent=2)
    extra = re.search(r'  <link rel="preload" as="image".*?<script src="/home\.js\?v=[0-9a-f]+" defer></script>\n', page, re.S).group(0)
    extra = extra.replace('  <link rel="stylesheet" href="/styles.css" />\n', "").replace(bp.ICON_LINKS + "\n", "")
    fonts = (f'  <style>html[lang="{code}"] {{ --sans: "Inter", "{L["font"][0]}", system-ui, sans-serif; '
             f'--serif: "DM Serif Display", "{L["font"][0]}", Georgia, serif; }}</style>\n')
    head_html = head(code, f"{t['ui.l_title']} | 1acrefarms", t["ui.l_desc"], url, "website", f"{SITE}/assets/og-image.jpg", ld)
    head_html = head_html.replace("</head>", extra + fonts + "</head>", 1)
    return head_html + f"""
<body class="m-home">
{defs}{body}
{bp.footer(packs)}

{bar}
  <script src="/app.js"></script>
</body>
</html>
"""


def home_page(code, t, packs, pages=()):
    url = f"/{code}/"
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": SITE + url + "#page", "name": t["ui.l_title"], "url": SITE + url,
         "inLanguage": code, "publisher": {"@id": f"{SITE}/#business"},
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i, "url": f"{SITE}/{code}/{p['slug']}/",
              "name": t[f"pack.{p['code']}.name"]} for i, p in enumerate(packs, 1)]}},
    ]}, ensure_ascii=False, indent=2)
    cards = "\n".join(pack_card(code, t, p) for p in packs)
    return head(code, f"{t['ui.l_title']} | 1acrefarms", t["ui.l_desc"], url, "website",
                f"{SITE}/assets/og-image.jpg", ld) + f"""
<body class="pdp-page i18n-page">
{header(t, code)}

  <main class="container">
    <section class="i18n-home">
      <h1 class="eyebrow">{x(code, t['ui.l_title'])}</h1>
      <p class="i18n-wordmark"><span class="one">1</span>acrefarms<span class="tm">™</span></p>
      <p class="i18n-motto" lang="en">Let the soil breathe again.</p>
      <p class="pdp-lede">{x(code, t['ui.l_lede'])}</p>{voice_row(code, t)}
    </section>

    <section class="pdp-others" id="packs">
      <h2>{x(code, t['ui.l_packs'])}</h2>
      <div class="pdp-other-grid">
{cards}
      </div>{bp.OFFER_JS if any(bp.offer_states(q) for q in packs) else ""}
    </section>{more_links(code, t, pages)}
    {translated_note(t, code)}
  </main>

{bp.footer(packs)}
</body>
</html>
"""


def clean(page):
    """An English page as its builder wrote it: no language menu, hreflang links or banner."""
    page = re.sub(r"\n  <!-- I18N:HEAD -->.*?<!-- /I18N:HEAD -->", "", page, flags=re.S)
    page = re.sub(r"<!-- I18N:BANNER -->.*?<!-- /I18N:BANNER -->\n", "", page, flags=re.S)
    return re.sub(r"<!--LANG-->.*?<!--/LANG-->", "<!--LANG-->", page, flags=re.S)


SITE_PATH = re.compile(r'(?<=")(%s)?(/(?:[a-z0-9-]+/)*)(?=["#])' % re.escape(SITE))


def localize(page, code, local):
    """Point links at this language's version of a page wherever one exists (local: English paths)."""
    def fix(m):
        site, path = m.group(1) or "", m.group(2)
        if path == "/" and page[m.end():m.end() + 1] == "#":
            return m.group(0)  # /#story etc. are sections of the English home
        return f"{site}/{code}{path}" if path in local else m.group(0)
    return SITE_PATH.sub(fix, page)


# Hand-written <title>s for the language recipe pages with the most impressions (Search Console 90 days, audit R11,
# 11-12-2026). They lead with the Latin words people type ("gongura in marathi", "chimmili recipe in telugu") and reuse
# local names from our approved translations (og:title / H1) or the recipe's hi_tr. (code, base) -> (title, English gloss);
# the gloss runs through the same claim filters as a back-translation.
TITLE_OVERRIDES = {
    ("mr", "/recipes/gongura-pachadi/"): ("Gongura in Marathi: अंबाडी · आंध्रची अंबाडीच्या पानांची चटणी | 1acrefarms",
                                          "Gongura in Marathi: ambadi · Andhra ambadi leaf chutney"),
    ("bn", "/recipes/tomato-pachadi/"): ("অন্ধ্রের টমেটোর চাটনি রেসিপি (টমেটো পাচ্চাডি) | 1acrefarms",
                                         "Andhra tomato chutney recipe (tomato pachadi)"),
    # 22-12-2026 (Bhargava: "go ahead with the Sankranti titles"): Sankranti added to the paramannam and chimmili titles in the
    # site's back-checked festival word (సంక్రాంతి, संक्रांति, ಸಂಕ್ರಾಂತಿ); the Latin searches they carried stay word for word.
    ("hi", "/recipes/paramannam/"): ("Paramannam in Hindi: संक्रांति के लिए गुड़ वाली चावल की खीर (बेल्लम परमान्नम) | 1acrefarms",
                                     "Paramannam in Hindi: rice kheer with jaggery for Sankranti (bellam paramannam)"),
    ("te", "/recipes/paramannam/"): ("సంక్రాంతి బెల్లం పరమాన్నం తయారీ విధానం · Sankranti Paramannam Recipe in Telugu | 1acrefarms",
                                     "How to make Sankranti bellam paramannam · Sankranti Paramannam Recipe in Telugu"),
    ("te", "/recipes/chimmili/"): ("సంక్రాంతి చిమ్మిలి తయారీ విధానం · Sankranti Chimmili Recipe in Telugu | 1acrefarms",
                                   "How to make Sankranti chimmili · Sankranti Chimmili Recipe in Telugu"),
    ("te", "/recipes/ragi-java/"): ("రాగి జావ తయారీ విధానం · Ragi Java, Ragi Malt Recipe in Telugu | 1acrefarms",
                                    "How to make ragi java · Ragi Java, Ragi Malt Recipe in Telugu"),
    ("te", "/recipes/palm-jaggery-coffee/"): ("తాటి బెల్లం కాఫీ తయారీ విధానం · Thati Bellam Coffee Recipe | 1acrefarms",
                                              "How to make palm jaggery coffee · Thati Bellam Coffee Recipe"),
    ("hi", "/recipes/chimmili/"): ("Chimmili in Hindi: तिल-गुड़ के लड्डू (चिम्मिली) रेसिपी | 1acrefarms",
                                   "Chimmili in Hindi: sesame-jaggery laddu (chimmili) recipe"),
    ("hi", "/recipes/ragi-java/"): ("Ragi Java in Hindi: मीठा रागी दलिया (रागी जावा) रेसिपी | 1acrefarms",
                                    "Ragi Java in Hindi: sweet ragi porridge (ragi java) recipe"),
    ("mr", "/recipes/ragi-java/"): ("Ragi Java in Marathi: नाचणीची गोड पेज (रागी जावा) पाककृती | 1acrefarms",
                                    "Ragi Java in Marathi: sweet nachni porridge (ragi java) recipe"),
    ("kn", "/recipes/ragi-java/"): ("Ragi Java in Kannada: ಸಿಹಿ ರಾಗಿ ಗಂಜಿ (ರಾಗಿ ಜಾವ) ರೆಸಿಪಿ | 1acrefarms",
                                    "Ragi Java in Kannada: sweet ragi porridge (ragi java) recipe"),
    ("kn", "/recipes/paramannam/"): ("ಬೆಲ್ಲದ ಪರಮಾನ್ನ ರೆಸಿಪಿ · Paramannam in Kannada | 1acrefarms",
                                     "Jaggery paramannam recipe · Paramannam in Kannada"),
    ("hi", "/recipes/bellam-atukulu/"): ("Bellam Atukulu in Hindi: ताड़ के गुड़ वाले मीठे पोहे रेसिपी | 1acrefarms",
                                         "Bellam Atukulu in Hindi: sweet poha with palm jaggery recipe"),
    ("hi", "/recipes/vellulli-kaaram/"): ("Vellulli Kaaram in Hindi: लहसुन की सूखी चटनी रेसिपी | 1acrefarms",
                                          "Vellulli Kaaram in Hindi: dry garlic chutney recipe"),
}


def title_override(code, base, page):
    """page with its hand-written <title> (TITLE_OVERRIDES) when there is one; the title and its gloss pass the claim filters."""
    row = TITLE_OVERRIDES.get((code, base))
    if not row:
        return page
    title, gloss = row
    for rx in (br.CLAIMS, bg.RISKY):
        for txt in (title, gloss):
            hit = rx.search(txt)
            if hit:
                sys.exit(f"TITLE_OVERRIDES {code}{base}: claim word {hit.group(0)!r}")
    if not title.endswith(" | 1acrefarms"):
        sys.exit(f"TITLE_OVERRIDES {code}{base}: title must end with ' | 1acrefarms'")
    return re.sub(r"(<title>)(.*?)(</title>)", lambda m: m.group(1) + html.escape(title, quote=False) + m.group(3), page,
                  count=1, flags=re.S)


def content_page(code, t, base, english):
    """A recipe or guide page (or their hub) in this language, from the English page."""
    L = LANG[code]
    page = ip.translate(clean(english), lambda s: t[ip.key_of(s)], lambda s: x(code, s))
    page = title_override(code, base, page)
    # the caption under a recipe's dish photo is not one of the page's pieces (i18n_pages.SKIP_CLASSES): OPTIONAL key
    page = page.replace(br.DISH_NOTE_HTML, f'<figcaption class="rcp-dish-note">{opt(code, t, "ui.dish_photo")}</figcaption>')
    page = page.replace('<html lang="en-IN">', f'<html lang="{code}" dir="{L["dir"]}">', 1)
    page = page.replace('\n  <meta property="og:locale" content="en_IN" />', og_locale(code), 1)
    # og:image:alt is the alt of a photo on the page (a dish name, the recipe card), so its translation exists already;
    # the brand card's English motto stays as it is (no new string to translate)
    page = re.sub(r'(<meta property="og:image:alt" content=")([^"]*)"',
                  lambda m: m.group(1) + html.escape(t.get(ip.key_of(html.unescape(m.group(2))), html.unescape(m.group(2))),
                                                     quote=True) + '"', page, count=1)
    page = page.replace('"inLanguage": "en-IN"', f'"inLanguage": "{code}"')
    page = page.replace('<link rel="stylesheet" href="/styles.css" />',
                        f'<link href="https://fonts.googleapis.com/css2?family={L["font"][1]}&display=swap" rel="stylesheet" />\n'
                        f'  <link rel="stylesheet" href="/styles.css" />\n'
                        f'  <style>html[lang="{code}"] body {{ font-family: "Inter", "{L["font"][0]}", system-ui, sans-serif; }}</style>', 1)
    if page.count(bp.HEADER) != 1:
        sys.exit(f"header not found in {base}")
    page = page.replace(bp.HEADER, header(t, code))
    page = page.replace('<body class="pdp-page rcp-page', '<body class="pdp-page i18n-page rcp-page', 1)
    page = own_videos(page, code, base)
    # Buy now opens the checkout in this language (as on the language homes)
    page = re.sub(r'href="/checkout/\?buy=([A-Z]{4})"', lambda m: f'href="{bp.checkout_href(code, buy=m.group(1))}"', page)
    return page.replace("  </main>", f"    {translated_note(t, code)}\n  </main>", 1)


def more_links(code, t, pages):
    """Recipes and guides links for a language home, labelled with their hub headings."""
    links = []
    for base, en in (("/recipes/", "Andhra recipes with our packs"), ("/learn/", "Guides")):
        if base in pages and ip.key_of(en) in t:
            links.append(f'<a class="btn btn-wa" href="/{code}{base}">{x(code, t[ip.key_of(en)])}</a>')
    return f'\n    <section class="i18n-more">{"".join(links)}</section>' if links else ""


# ---------- build ----------

def english_files(live):
    files = [ROOT / "index.html"]  # policies.html has no header menu
    files += [ROOT / p["slug"] / "index.html" for p in live]
    for d in ("recipes", "learn"):
        files += sorted((ROOT / d).rglob("index.html"))
    return [f for f in files if f.exists()]


def url_of(path):
    rel = path.relative_to(ROOT).as_posix()
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


def sitemap_rows(live):
    langs, _ = plan(live)
    rows = []
    for code, d in langs.items():
        rows.append((f"{SITE}/{code}/", "weekly", "0.6"))
        rows += [(f"{SITE}/{code}/{p['slug']}/", "weekly", "0.7") for p in d["packs"]]
        rows += [(f"{SITE}/{code}{base}", "monthly", "0.6") for base in d["pages"]]
    return rows


def build(live):
    facts = bp.pack_facts()
    langs, pending = plan(live)
    cta = {code: d["t"]["ui.read_in"] for code, d in langs.items()}
    # language versions of each English path
    versions = {"/": {c: f"/{c}/" for c in langs}}
    for p in live:
        versions[f"/{p['slug']}/"] = {c: f"/{c}/{p['slug']}/" for c, d in langs.items() if p in d["packs"]}
    english = {base: no_yt_more(f.read_text(encoding="utf-8")) for base, f in content_files()}
    for base in english:
        versions[base] = {c: f"/{c}{base}" for c, d in langs.items() if base in d["pages"]}
    # GUARD: never delete language pages that exist now. A language whose home strings went stale (for
    # example after an English UI string was edited without its 22 translations) would otherwise lose
    # every page but its home. Pass --allow-drop (or I18N_ALLOW_DROP=1) when a drop is really meant.
    doomed = []
    for code in LANG:
        d = ROOT / code
        if not d.is_dir():
            continue
        keep = {f"/{code}/"} | {f"/{code}/{p['slug']}/" for p in langs.get(code, {}).get("packs", [])} | \
            {f"/{code}{base}" for base in langs.get(code, {}).get("pages", [])}
        doomed += [url_of(f) for f in d.rglob("index.html") if url_of(f) not in keep]
    if doomed and "--allow-drop" not in sys.argv and os.environ.get("I18N_ALLOW_DROP") != "1":
        why = "; ".join(f"{c}: {'; '.join(w)[:200]}" for c, w in pending.items())
        sys.exit(f"STOP: this build would delete {len(doomed)} language pages, e.g. {doomed[:8]}. "
                 f"Pending: {why or 'none'}. Translate (todo/merge/blind/merge-back) or remove the key instead of "
                 f"editing English; pass --allow-drop only if the drop is intended.")
    # write the language pages
    written = 0
    for code, d in langs.items():
        t, packs = d["t"], d["packs"]
        local = {"/"} | {f"/{p['slug']}/" for p in packs} | set(d["pages"])
        pages = {f"/{code}/": home2_page(code, t, packs, d["pages"]) if home2_ready(t) else home_page(code, t, packs, d["pages"])}
        for p in packs:
            pages[f"/{code}/{p['slug']}/"] = pack_page(code, t, p, packs, facts)
        for base in d["pages"]:
            pages[f"/{code}{base}"] = content_page(code, t, base, english[base])
        for url, body in pages.items():
            base = "/" if url == f"/{code}/" else url[len(code) + 1:]
            alts = alternates(base, versions.get(base, {}))
            body = inject(localize(legal_lines(address_line(review_line(body, t, code), t, code), t, code), code, local),
                          code, alts, cta)
            out = ROOT / url.strip("/") / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(body, encoding="utf-8")
            written += 1
    # remove pages of languages or packs that are no longer usable
    for code in LANG:
        d = ROOT / code
        if not d.is_dir():
            continue
        keep = {f"/{code}/"} | {f"/{code}/{p['slug']}/" for p in langs.get(code, {}).get("packs", [])} | \
            {f"/{code}{base}" for base in langs.get(code, {}).get("pages", [])}
        for f in d.rglob("index.html"):
            if url_of(f) not in keep:
                f.unlink()
    # menu + hreflang on every English page (other languages or the language home as fallback)
    homes = {c: f"/{c}/" for c in langs}
    for f in english_files(live):
        url = url_of(f)
        same = alternates(url, versions.get(url, {}))
        menu = alternates(url, {**homes, **versions.get(url, {})})
        f.write_text(inject(f.read_text(encoding="utf-8"), "en", menu, cta, same), encoding="utf-8")
    voice_page(langs)
    print(f"wrote {written} language pages in {len(langs)} languages")
    for code, why in pending.items():
        print(f"PENDING {code} ({LANG[code]['english']}): {'; '.join(why)[:160]}")


def status():
    live = [p for p in bp.PACKS if bp.is_live(p)]
    src = source()
    for code in LANG:
        ok, bad = usable(code, src)
        kinds = {}
        for why in bad.values():
            kinds[why.split(" ")[0]] = kinds.get(why.split(" ")[0], 0) + 1
        print(f"{code:4} {LANG[code]['english']:10} usable {len(ok):3}/{len(src)}  " +
              ", ".join(f"{k} {n}" for k, n in sorted(kinds.items())))
        for k, why in list(bad.items())[:3]:
            if why not in ("missing", "no back-translation"):
                print(f"       {k}: {why}")
    _ = live


def todo(code, out):
    """Write {key: {en, note}} of everything this language still needs (missing or stale)."""
    src = source()
    _, bad = usable(code, src)
    data = {k: {"en": src[k][0], "note": src[k][1]} for k, why in bad.items() if why in ("missing", "stale")}
    Path(out).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{code}: {len(data)} strings to translate -> {out}")


def merge(code, path):
    """Merge {key: translation} into tools/i18n/<code>.json, with src from today's English."""
    src = source()
    f = I18N / f"{code}.json"
    doc = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"_lang": code, "strings": {}}
    n = 0
    for k, t in json.loads(Path(path).read_text(encoding="utf-8")).items():
        if k in src and isinstance(t, str) and t.strip():
            old = doc["strings"].get(k, {})
            row = {"src": src[k][0], "t": t.strip()}
            if old.get("t") == row["t"] and old.get("src") == row["src"] and old.get("back"):
                row["back"] = old["back"]
            doc["strings"][k] = row
            n += 1
    f.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{code}: merged {n} translations")


def blind(code, out, only_new=False):
    """Write only the translations (no English) for a blind back-translation."""
    rows = load(code)
    data = {k: r["t"] for k, r in rows.items() if r.get("t") and not (only_new and r.get("back"))}
    Path(out).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {len(data)} lines to {out}")


def merge_back(code, path):
    """Merge {key: back-translation} into tools/i18n/<code>.json (only for unchanged translations)."""
    f = I18N / f"{code}.json"
    doc = json.loads(f.read_text(encoding="utf-8"))
    back = json.loads(Path(path).read_text(encoding="utf-8"))
    n = 0
    for k, b in back.items():
        if k in doc["strings"] and isinstance(b, str) and b.strip():
            doc["strings"][k]["back"] = b.strip()
            n += 1
    f.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{code}: merged {n} back-translations")


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "build"
    if cmd == "export":
        export()
    elif cmd == "blind":
        blind(sys.argv[2], sys.argv[3], "--new" in sys.argv)
    elif cmd == "todo":
        todo(sys.argv[2], sys.argv[3])
    elif cmd == "merge":
        merge(sys.argv[2], sys.argv[3])
    elif cmd == "merge-back":
        merge_back(sys.argv[2], sys.argv[3])
    elif cmd == "status":
        status()
    else:
        live = [p for p in bp.PACKS if bp.is_live(p)]
        build(live)


if __name__ == "__main__":
    main()
