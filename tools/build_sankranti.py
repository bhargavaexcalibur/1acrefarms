"""/sankranti/ and /sankranti/te/: the Sankranti dishes, the packs they use, and one button that fills the cart.

02-01-2027, asked for by Shiva for the Bhogi order date (Wed 6 January 2027). Until now a recipe page filled its own cart,
but nobody could buy for the whole festival at once. Runs at the END of tools/build_pages.py: head, header, menu and
footer are taken from the finished recipe list of the same language (recipes/index.html, te/recipes/index.html), so this
page never drifts from the site. The Telugu page is not under /te/ on purpose: the language builder owns those folders
and stops the build when it finds a page there that is not its own. Prices, offer dates and totals come from build_pages (checkout-worker/src/catalogue.json).

How far a pack goes, from our own recipe pages: ariselu 360 g cane jaggery + bellam pongali about 150 g = about 510 g, one
540 g pack; sunnundalu 1 cup palm jaggery; kodi kura 2 tsp Teja chilli powder and half a tsp turmeric powder.

Not written here on purpose: nothing says we cooked a dish, no health words, no "% off" (build_pages explains the price rule).
"""
import json
import re
import sys

import build_pages as bp
import build_recipes as br

e = br.e
SITE, ROOT = bp.SITE, bp.ROOT
CODES = ("CBEL", "CASH", "TBEL", "TEJA", "TURM")          # the whole festival: one of each pack
DISHES = ("ariselu", "bellam-pongali", "sunnundalu", "andhra-kodi-kura")
HOME_HELD = ("brx",)   # the Bodo home page still has the short layout (since 12-2026), so no block there
MORE = ("kajjikayalu", "nuvvula-undalu", "poornam-boorelu", "chakralu")
OFFER = "sankranti-2027"
TIP_UNTIL = bp.OFFER_SHOW[OFFER]["tip_until"]    # most of India
FAQ_UNTIL = bp.OFFER_SHOW[OFFER]["tip2_until"]   # Andhra Pradesh and Telangana
PATH = {"en": "/sankranti/", "te": "/sankranti/te/"}
FIVE_PACKS = "Our 5 packs for Sankranti cooking"         # says that packs are sold here, not cooked food
# The card above the packs on the home page (02-01-2027): four fresh viewers who came "from a reel" did not find the dish they
# had tapped for, and the first price they saw was that of five packs together.
REEL = "Came from a reel? Tap a dish to cook it"
HOME_DISHES = ("ariselu", "sunnundalu", "andhra-kodi-kura")
SHORT = {"andhra-kodi-kura": "Chicken curry"}              # a name that fits under a photo on a phone; others keep their own
WEEKS = (  # from when, which dishes: the week's reels, Google cards and WhatsApp statuses (Narada, 02-01-2027). The last row stays
    ("2027-01-18T00:00:00+05:30", ("chepala-pulusu", "kodi-vepudu", "kaju-upma")),
    ("2027-01-25T00:00:00+05:30", ("royyala-iguru", "guddu-pulusu", "tomato-pappu")),
    ("2027-02-01T00:00:00+05:30", ("gutti-vankaya-kura", "chepala-pulusu", "tomato-pachadi")),
)
OPEN_END = "2099-01-01T00:00:00+05:30"
DAILY = "Our 5 packs for daily cooking"
FIVE_NAMES = "Cane jaggery, cashew, palm jaggery, chilli, turmeric. 540\u00a0g each."     # the packs of CODES, in that order
ONE_PACK, ALL_FIVE = "One pack from", "All 5 packs"        # the price stands after each
STORIES = '<p class="sk-stories" translate="no"><a href="/history/">All stories</a></p>'  # English only, like the History pages
PHOTO = "/assets/home/sk-{}.webp"                          # 480 x 360, cut from the recipe's own dish photo

T = {
    "en": {
        "title": "Sankranti Cooking: Ariselu, Pongali, Sunnundalu | 1acrefarms",
        "og": "Sankranti cooking: our packs in one cart · 1acrefarms",
        "desc": ("Ariselu, bellam pongali, sunnundalu and a Kanuma chicken curry: the 5 packs they use, one button "
                 "fills the cart."),
        "desc_by": " Order by 6 Jan for Bhogi in most of India.",
        "crumb": "Sankranti cooking",
        "link": "All the Sankranti packs in one cart",
        "when": "Bhogi 14 · Sankranti 15 · Kanuma 16 Jan",
        "h1": "Sankranti cooking: our packs in one cart",
        "lede": "Ariselu, bellam pongali, sunnundalu and a chicken curry for Kanuma: one button puts the five packs they use in your cart.",
        "lede_some": "Ariselu, bellam pongali, sunnundalu and a chicken curry for Kanuma: one button puts our packs for them in your cart.",
        "desc_some": "Ariselu, bellam pongali, sunnundalu and a Kanuma chicken curry: our packs for them, one button fills the cart.",
        "fill": "Fill my cart",
        "fill_some": "Fill my cart",
        "note": "One 540\u00a0g pack of each. You can change or remove any pack in the cart.",
        "in_cart": "What goes in the cart",
        "dishes": "Or buy for one dish",
        "uses": "Packs",
        "recipe": "Recipe",
        "photo": "Representative photos",
        "all_in": "₹{mrp} includes tax and delivery.",  # under a pack without an offer price; the others have their lowest-price line there
        "more": "More for the Sankranti plate",
        "faq_h": "Questions",
        # "Send it home" (Narada, 02-01-2027): for children working away who order to Amma's address. No gift wrap, note or
        # hidden price is promised: the bill comes with the parcel. "Type": the "my location" button finds the buyer, not the home.
        "home": {"h": "Every festival, Amma sends. This time, you send.",
                 "packs": {"CBEL": "Cane jaggery, one pack: about 22 ariselu + pongali for 4",
                           "TBEL": "Palm jaggery, one pack: about 45 sunnundalu"},
                 "free": "Free delivery to Amma's home.",
                 "paid": "You pay online. Amma pays nothing.",  # this site is prepaid only
                 "how": "Type Amma's name, number and address in the order. Put your own e-mail. Tell Amma beforehand: the courier may phone her."},
        "faq_by": ["When should I order for Bhogi?",
             "By Wednesday 6 January; in most of Andhra Pradesh and Telangana you have until Friday 8 January. We ship on the next working day; after that it usually takes 2–4 days in Andhra Pradesh and "
             "Telangana and 4–7 days in most other states, so it comes by Bhogi, Thursday 14 January. It can take up to 10 days in "
             "the North-East, Himachal Pradesh, Uttarakhand, J&K, Ladakh and the islands, so a parcel there may arrive after Bhogi. "
             "Festival rush can add a few days, so order earlier if you can."],
        "faq_late": ["When should I order for Bhogi?",
                     "Bhogi is on Thursday 14 January. For delivery before it in most of Andhra Pradesh and Telangana, order by Friday 8 January. "
                     "In other states a parcel ordered now may arrive after Bhogi. Festival rush can add a few days."],
        "faq": [
            ["How far does one pack go?",
             "Going by our recipes, the ariselu take 360 g of cane jaggery and the pongali about 150 g, so one 540 g pack covers "
             "both. The sunnundalu take about 180 g of palm jaggery and the pongali 15 cashews, so one pack of each is enough. The "
             "curry takes 2 teaspoons of Teja chilli powder and half a teaspoon of turmeric powder, so those two packs last "
             "long after the festival. If you make kajjikayalu, nuvvula undalu or poornam boorelu as well, add one more pack of "
             "cane jaggery. Chakralu use our Sannam chilli powder, which is not in these 5 packs; add it separately if you want it."],
            ["What else do I need at home?",
             "For the sweets: raw rice (not parboiled), moong dal, urad dal, ghee, oil, sesame, cardamom and a few raisins. For the "
             "curry: chicken, curd, onions, tomatoes, green chillies, curry leaves, ginger-garlic paste, coriander powder, garam "
             "masala, cloves, cinnamon, coriander leaves, oil and salt. Each recipe page has the amounts."],
            ["Is delivery free?",
             "Yes, on every order, anywhere in India. You never pay more than the MRP printed on the pack."],
        ],
    },
    "te": {
        "title": "సంక్రాంతి వంటలు: అరిసెలు, పొంగలి, సున్నుండలు | 1acrefarms",
        "og": "సంక్రాంతి వంటలకు వాడే ప్యాక్‌లన్నీ ఒకే కార్ట్‌లో · 1acrefarms",
        "desc": ("అరిసెలు, పొంగలి, సున్నుండలు, కనుమకు కోడి కూర: వీటికి వాడే 5 ప్యాక్‌లూ ఒక్క బటన్‌తో కార్ట్‌లోకి."),
        "desc_by": " భోగికల్లా అందాలంటే జనవరి 6 లోపు ఆర్డర్ చేయండి (చాలా ప్రాంతాలకు).",
        "crumb": "సంక్రాంతి వంటలు",
        "link": "సంక్రాంతి ప్యాక్‌లన్నీ ఒకే కార్ట్‌లో",
        "when": "భోగి 14 · సంక్రాంతి 15 · కనుమ 16 జనవరి",
        "h1": "సంక్రాంతి వంటలకు వాడే ప్యాక్‌లన్నీ ఒకే కార్ట్‌లో",
        "lede": "అరిసెలు, బెల్లం పొంగలి, సున్నుండలు, కనుమ రోజు కోడి కూర: ఈ నాలుగు వంటల్లో వాడే ఐదు ప్యాక్‌లూ ఒక్క బటన్‌తో మీ కార్ట్‌లోకి.",
        "lede_some": "అరిసెలు, బెల్లం పొంగలి, సున్నుండలు, కనుమ రోజు కోడి కూర: ఈ వంటల్లో వాడే మా ప్యాక్‌లు ఒక్క బటన్‌తో మీ కార్ట్‌లోకి.",
        "desc_some": "అరిసెలు, బెల్లం పొంగలి, సున్నుండలు, కనుమ రోజు కోడి కూర: వీటికి వాడే మా ప్యాక్‌లను ఒక్క బటన్‌తో కార్ట్‌లో వేసుకోండి.",
        "fill": "5 ప్యాక్‌లూ కార్ట్‌లో వేయండి",
        "fill_some": "ప్యాక్‌లు కార్ట్‌లో వేయండి",
        "note": "ఒక్కో రకానికి ఒక 540\u00a0g ప్యాక్ చొప్పున. కార్ట్‌లో ఎన్ని కావాలో మార్చుకోవచ్చు, వద్దనుకున్నవి తీసేయవచ్చు.",
        "in_cart": "కార్ట్‌లో చేరే ప్యాక్‌లు",
        "dishes": "లేదా ఒక్కో వంటకు విడిగా కొనండి",
        "uses": "వాడే ప్యాక్‌లు",
        "recipe": "తయారీ విధానం",
        "photo": "ప్రతీకాత్మక చిత్రాలు",
        "all_in": "₹{mrp} లోనే పన్నులు, డెలివరీ అన్నీ కలిసి ఉన్నాయి.",
        "more": "సంక్రాంతికి మరికొన్ని పిండివంటలు",
        "faq_h": "ప్రశ్నలు",
        "home": {"h": "ప్రతి పండక్కీ అమ్మే పంపుతుంది. ఈసారి మీరు పంపండి.",
                 "packs": {"CBEL": "చెరుకు బెల్లం, ఒక ప్యాక్: సుమారు 22 అరిసెలు + 4 మందికి పొంగలి",
                           "TBEL": "తాటి బెల్లం, ఒక ప్యాక్: సుమారు 45 సున్నుండలు"},
                 "free": "అమ్మ ఇంటికి ఉచిత డెలివరీ.",
                 "paid": "డబ్బు మీరు ముందే ఆన్‌లైన్‌లో కడతారు. అమ్మ ఏమీ కట్టక్కర్లేదు.",
                 "how": "ఆర్డర్‌లో అమ్మ పేరు, ఫోన్ నంబర్, ఇంటి అడ్రస్ ఇవ్వండి. ఈమెయిల్ మాత్రం మీది. అమ్మకి ముందే చెప్పండి: కొరియర్ నుంచి ఫోన్ రావచ్చు."},
        "faq_by": ["భోగికి అందాలంటే ఎప్పటిలోపు ఆర్డర్ చేయాలి?",
             "భోగి జనవరి 14, గురువారం. ఆ రోజుకల్లా అందాలంటే జనవరి 6, బుధవారం లోపు ఆర్డర్ చేయండి; ఆంధ్రప్రదేశ్, తెలంగాణలో చాలా ప్రాంతాలకైతే జనవరి 8, శుక్రవారం వరకు చేయవచ్చు. పంపిన తర్వాత ఆంధ్రప్రదేశ్, "
             "తెలంగాణకు మామూలుగా 2–4 రోజులు, మిగతా చాలా రాష్ట్రాలకు 4–7 రోజులు పడుతుంది. ఈశాన్య రాష్ట్రాలు, హిమాచల్ ప్రదేశ్, ఉత్తరాఖండ్, "
             "జమ్మూ కాశ్మీర్, లద్దాఖ్, దీవులకు 10 రోజుల వరకు పట్టవచ్చు, కాబట్టి అక్కడ మీ ప్యాక్‌లు భోగి తర్వాత అందవచ్చు. పండగ రద్దీలో ఇంకొన్ని "
             "రోజులు ఆలస్యం కావచ్చు, వీలైతే ముందే ఆర్డర్ చేయండి."],
        "faq_late": ["భోగికి అందాలంటే ఎప్పటిలోపు ఆర్డర్ చేయాలి?",
                     "భోగి జనవరి 14, గురువారం. అంతకు ముందే అందాలంటే జనవరి 8, శుక్రవారం లోపు ఆర్డర్ చేయండి (ఆంధ్రప్రదేశ్, తెలంగాణలో చాలా ప్రాంతాలకు). "
                     "మిగతా రాష్ట్రాలకు ఇప్పుడు ఆర్డర్ చేస్తే భోగి తర్వాత అందవచ్చు. పండగ రద్దీలో ఇంకొన్ని రోజులు ఆలస్యం కావచ్చు."],
        "faq": [
            ["ఒక్కో ప్యాక్ ఎంతవరకు సరిపోతుంది?",
             "మా వంటకాల్లోని కొలతల ప్రకారం అరిసెలకు 360 g, పొంగలికి సుమారు 150 g చెరుకు బెల్లం కావాలి, కాబట్టి ఒక 540 g ప్యాక్ రెండింటికీ "
             "సరిపోతుంది. సున్నుండలకు సుమారు 180 g తాటి బెల్లం, పొంగలికి 15 జీడిపప్పులు కావాలి; వాటికి ఒక్కో ప్యాక్ చాలు. కోడి కూరకు 2 టీస్పూన్ల తేజ కారం, అర టీస్పూన్ పసుపు చాలు, కాబట్టి ఆ రెండు ప్యాక్‌లు పండగ తర్వాత "
             "కూడా చాలా రోజులు వస్తాయి. కజ్జికాయలు, నువ్వుల ఉండలు లేదా పూర్ణం బూరెలు కూడా చేస్తే, ఇంకో చెరుకు బెల్లం ప్యాక్ చేర్చుకోండి. "
             "చక్రాలకు వాడే సన్నం కారం ఈ 5 ప్యాక్‌లలో లేదు; కావాలంటే విడిగా చేర్చుకోండి."],
            ["ఇంట్లో ఇంకా ఏమేం ఉండాలి?",
             "తీపి వంటలకు పచ్చి బియ్యం (ఉప్పుడు బియ్యం కాదు), పెసరపప్పు, మినప్పప్పు, నెయ్యి, నూనె, నువ్వులు, యాలకులు, కొంచెం కిస్మిస్. కోడి కూరకు "
             "చికెన్, పెరుగు, ఉల్లిపాయలు, టమాటాలు, పచ్చిమిర్చి, కరివేపాకు, అల్లం వెల్లుల్లి ముద్ద, ధనియాల పొడి, గరం మసాలా, లవంగాలు, దాల్చిన చెక్క, "
             "కొత్తిమీర, ఉప్పు, నూనె. కొలతలు ప్రతి వంటకం పేజీలో ఉన్నాయి."],
            ["డెలివరీ ఉచితమేనా?",
             "అవును, భారతదేశంలో ఎక్కడికైనా, ప్రతి ఆర్డర్‌కూ ఉచితం. ప్యాక్ మీద ముద్రించిన MRP కంటే మీరు ఎప్పుడూ ఎక్కువ చెల్లించక్కర్లేదు."],
        ],
    },
}


def packs():
    """The festival's packs that are on sale here today, in cart order."""
    return [p for p in (br.PACK_BY_CODE[c] for c in CODES) if bp.direct(p) and bp.shows_price(p)]


def offer():
    return next((o for o in bp.OFFER_DOCS if o["id"] == OFFER), None)


def tip(tr=lambda s: s, sep="\n            "):
    """The order-by lines: most of India until 6 January, Andhra Pradesh and Telangana on the 7th and 8th, then none
    (OFFER_JS reads data-when inside .price-states)."""
    o = offer()
    return sep.join(f'<p class="sk-tip" data-when{bp.when(a, b)}{"" if now else " hidden"}>{e(tr(bp._txt(o, part)))}</p>'
                    for part, a, b, now in bp.tips(o)) if o else ""


def before(until):
    return bool(offer()) and bp.BUILD_NOW < bp.dt.datetime.fromisoformat(until)


def texts(lang):
    """T[lang] for today: the order-by date only until it has passed, and no "five packs" while one of them is off sale."""
    t, o = dict(T[lang]), offer()
    if len(packs()) != len(CODES):
        t.update(lede=t["lede_some"], desc=t["desc_some"], fill=t["fill_some"])
    if before(TIP_UNTIL):
        t["desc"] += t["desc_by"]
    # the answer on the order-by date changes with the date: until the 6th, on the 7th and 8th, then none. Both stand in the
    # page (OFFER_JS switches them), the one of the build day goes into the FAQ data for search engines too.
    t["faq_dated"] = ([(t["faq_by"], o["start"], TIP_UNTIL)] if before(TIP_UNTIL) else []) + ([(t["faq_late"], TIP_UNTIL, FAQ_UNTIL)] if before(FAQ_UNTIL) else [])
    t["faq_plain"], t["faq"] = t["faq"], [x[0] for x in t["faq_dated"][:1]] + t["faq"]
    if not o or bp.BUILD_NOW >= bp._win(o)[1]:
        t["when"] = ""
    return t


def buy(lang, ps):
    return bp.checkout_href(lang, buy=",".join(p["code"] for p in ps))


# ---------------------------------------------------------------- the home page's block (called by build_home)
def short_from(ps):
    """Today's lowest website price of one pack, digits only, in the shape of bp.short_total: read from the price list, so it
    changes by itself when the Sankranti prices end."""
    states = {o["id"]: o for p in ps for o, _, _ in bp.offer_states(p)}
    low = min(p["mrp"] for p in ps)
    if not states:
        return f'<span class="s-price" translate="no" dir="ltr"><b>₹{low:,}</b></span>'
    out = ['<span class="s-price price-states" translate="no" dir="ltr">']
    for o in states.values():
        now = min((o.get("prices") or {}).get(p["code"], p["mrp"]) for p in ps)
        out.append(f'<span data-offer="{o["id"]}"{bp.when(o["start"], o["end"])}{"" if bp.running(o) else " hidden"}><b>₹{now:,}</b></span>')
    out.append(f'<span class="mrp-only"{" hidden" if any(bp.running(o) for o in states.values()) else ""}><b>₹{low:,}</b></span></span>')
    return "".join(out)


def card(dishes, kicker, tips, attrs, off):
    """One card: the reel line, three dish photos that each open their recipe, then one pack or all five. A card that does not
    show yet loads its photos only when it does."""
    ps, lazy = packs(), ' loading="lazy"' if off else ""
    sold = [p for p in bp.PACKS if bp.direct(p) and bp.shows_price(p)]
    for s in dishes:
        if not has_photo(s):
            sys.exit(f"build_sankranti: {PHOTO.format(s)} is missing (480 x 360, cut from the dish photo of {s})")
    tiles = "".join(f'<a href="/recipes/{s}/"><img src="{PHOTO.format(s)}" alt="" width="480" height="360"{lazy} decoding="async" />'
                    f'<span>{e(SHORT.get(s) or recipe(s)["name"])}</span></a>' for s in dishes)
    pouches = "".join(f'<img src="/assets/home/pouch-{p["code"]}.webp" alt="" width="195" height="300"{lazy} decoding="async" />' for p in ps)
    return f"""
        <div class="sk"{attrs}{" hidden" if off else ""}>
          <h2 class="sk-reel">{e(REEL)}</h2>
          <div class="sk-dishes">{tiles}</div>
          <div class="sk-in">
            <div class="sk-more"><p><a href="/recipes/">All recipes</a></p>{STORIES}<p class="sk-rep">Representative photo</p></div>
            <p class="sk-k">{kicker}</p>{tips}
            <div class="sk-row"><span class="sk-pouches" aria-hidden="true">{pouches}</span><p class="sk-five">{e(FIVE_NAMES)}</p></div>
            <div class="sk-two">
              <a class="sk-buy" href="#shelf-h"><span>{e(ONE_PACK)}</span> {short_from(sold)}</a>
              <a class="sk-buy sk-all" href="{buy(None, ps)}" rel="nofollow"><span>{e(ALL_FIVE)}</span> {bp.short_total(ps)}</a>
            </div>
            <p class="sk-free">Free delivery across India</p>
          </div>
        </div>"""


def home_block():
    """Above the shelf. Until the Sankranti prices end: three Sankranti dishes and the order-by dates; from then on the dishes
    of WEEKS. Both are on the page and change by their dates, also without a new build. Every text is in the language files."""
    o, ps = offer(), packs()
    if len(ps) != len(CODES) or not bp.CHECKOUT_LIVE:
        return ""
    out, end = [], WEEKS[0][0]
    if o and bp.BUILD_NOW < bp._win(o)[1]:
        end = o["end"]
        out.append(card(HOME_DISHES, f'<a href="/sankranti/">{e(FIVE_PACKS)}</a>', f"\n            {tip()}",
                        f' data-offer="{OFFER}"{bp.when(o["start"], o["end"])}', not bp.running(o)))
    day = bp.dt.datetime.fromisoformat
    rows = [(max(a, end, key=day), b, d) for (a, d), b in zip(WEEKS, [w[0] for w in WEEKS[1:]] + [OPEN_END])]
    rows = [r for r in rows if day(r[1]) > max(bp.BUILD_NOW, day(r[0]))][:2 - len(out)]   # this week's card and the next one
    for start, until, dishes in rows:
        out.append(card(dishes, e(DAILY), "", f' data-when{bp.when(start, OPEN_END if dishes is rows[-1][2] else until)}',
                        not day(start) <= bp.BUILD_NOW))
    return f"""
      <div class="sk-wrap price-states">{"".join(out)}
      </div>"""


def recipe(slug):
    return next(r for r in br.RECIPES if r["slug"] == slug)


def has_photo(slug):
    return (ROOT / PHOTO.format(slug).lstrip("/")).exists()


# ---------------------------------------------------------------- the page
def words(lang):
    if lang == "en":
        return {}
    s = json.loads((ROOT / "tools" / "i18n" / f"{lang}.json").read_text(encoding="utf-8"))["strings"]
    return {k: v["t"] for k, v in s.items()}


def main_html(lang, shell):
    t, w, pre, ps = texts(lang), words(lang), "" if lang == "en" else f"/{lang}", packs()
    say = {v["src"]: v["t"] for v in json.loads((ROOT / "tools" / "i18n" / f"{lang}.json").read_text(encoding="utf-8"))["strings"].values()
           if v.get("src")} if lang != "en" else {}
    tr = lambda s: say.get(s, s)
    name_of = (lambda p: p["name"]) if lang == "en" else (lambda p: p["te"])

    tiles = {m[1]: m[0] for m in re.finditer(r'        <a class="rcp-tile" href="(?:/\w+)?/recipes/([a-z-]+)/">.*?</a>', shell, re.S)}
    missing = [s for s in DISHES + MORE if s not in tiles]
    if missing:
        sys.exit(f"build_sankranti: no tile for {missing} in the {lang} recipe list")
    dish_name = {s: re.search(r'<span class="rt-name">(.*?)</span>', x)[1] for s, x in tiles.items()}

    def names(slug):
        r = recipe(slug)
        sa = f'<span lang="sa">{r["sa"]}</span>'
        return sa if lang == "te" else f'<span lang="te">{r["te"]}</span> · {sa}'

    pouches = "".join(f'<img src="/assets/home/pouch-{p["code"]}.webp" alt="" width="195" height="300" decoding="async" />' for p in ps)
    def all_in(p):
        return "" if bp.offer_states(p) else f'<span class="po-prior">{e(t["all_in"].format(mrp=p["mrp"]))}</span>'
    rows = "\n".join(f"""          <li class="sk-pack">
            <a href="{pre}/{p['slug']}/"><img src="/assets/home/pouch-{p['code']}.webp" alt="{e(name_of(p))} 540 g" width="195" height="300" loading="lazy" decoding="async" /></a>
            <div><a class="po-name" href="{pre}/{p['slug']}/">{name_of(p)}</a>
              {bp.offer_card_price(p, f'<span class="po-price">MRP <b>₹{p["mrp"]}</b> · {p["g"]}&nbsp;g{all_in(p)}</span>', w)}</div>
          </li>""" for p in ps)

    cards = []
    for slug in DISHES:
        r = recipe(slug)
        needs, _ = br.cook_packs(r)
        if not needs:  # its only pack is off sale today
            continue
        pic = (f'<img src="{PHOTO.format(slug)}" alt="{dish_name[slug]}" width="480" height="360" loading="lazy" decoding="async" />'
               if has_photo(slug) else
               '<span class="sk-pair">' + "".join(f'<img src="/assets/home/pouch-{p["code"]}.webp" alt="" width="195" height="300" loading="lazy" decoding="async" />' for p in needs) + "</span>")
        uses = " + ".join(name_of(p) for p in needs)
        cards.append(f"""          <li class="sk-dish">
            <a class="sk-pic" href="{pre}/recipes/{slug}/" tabindex="-1" aria-hidden="true">{pic}</a>
            <div class="sk-txt">
              <h3><a href="{pre}/recipes/{slug}/">{dish_name[slug]}</a></h3>
              <p class="sk-names">{names(slug)}</p>
              <p class="sk-uses"><span>{t['uses']}:</span> {uses}</p>
              <p class="sk-acts"><a class="btn btn-primary" href="{buy(lang, needs)}" rel="nofollow"><span>{tr('Buy now')}</span> {bp.short_total(needs)}</a>
                <a class="sk-rec" href="{pre}/recipes/{slug}/">{t['recipe']}</a></p>
            </div>
          </li>""")
    def qa(item, attrs=""):
        return f"""          <div class="rcp-qa"{attrs}>
            <h3>{e(item[0])}</h3>
            <p>{e(item[1])}</p>
          </div>"""
    now = lambda a, b: bp.dt.datetime.fromisoformat(a) <= bp.BUILD_NOW < bp.dt.datetime.fromisoformat(b)
    faq = "\n".join([qa(x, f' data-when{bp.when(a, b)}{"" if now(a, b) else " hidden"}') for x, a, b in t["faq_dated"]] + [qa(x) for x in t["faq_plain"]])
    home = tr("Home")
    hm, gift, home_sec = t["home"], [p for p in ps if p["code"] in t["home"]["packs"]], ""
    if len(gift) == len(hm["packs"]):
        lis = "\n".join(f'          <li><img src="/assets/home/pouch-{p["code"]}.webp" alt="" width="195" height="300" loading="lazy" decoding="async" /> '
                        f'<span>{e(hm["packs"][p["code"]])}</span></li>' for p in gift)
        home_sec = f"""
    <section class="sk-sec" id="amma">
      <h2>{e(hm['h'])}</h2>
      <div class="sk-box price-states">
        <ul class="sk-gift" role="list">
{lis}
        </ul>
        {tip(tr, sep=chr(10) + "        ")}
        <a class="btn btn-primary sk-fill" href="{buy(lang, gift)}" rel="nofollow"><span>{tr('Buy now')}</span> {bp.short_total(gift)}</a>
        <p class="sk-note"><b>{e(hm['free'])}</b> {e(hm['paid'])} {e(hm['how'])}</p>
      </div>
    </section>
"""
    return f"""<main class="container sk-page">
    <nav class="crumbs" aria-label="{re.search(r'class="crumbs" aria-label="([^"]*)"', shell)[1]}"><a href="{pre}/">{home}</a> <span aria-hidden="true">›</span> <span aria-current="page">{t['crumb']}</span></nav>

    <section class="sk-top">
      {f'<p class="eyebrow">{t["when"]}</p>' if t["when"] else ""}
      <h1>{t['h1']}</h1>
      <p class="pdp-lede">{t['lede']}</p>
      <div class="sk-box price-states">
        {tip(tr, sep=chr(10) + "        ")}
        <div class="sk-pouches" aria-hidden="true">{pouches}</div>
        {f'<a class="btn btn-primary sk-fill" href="{buy(lang, ps)}" rel="nofollow"><span>{t["fill"]}</span> {bp.short_total(ps)}</a>' if ps else ""}
        <p class="sk-note"><b>{tr('Free delivery')}</b> · {t['note']}</p>
      </div>
    </section>

    <section class="sk-sec">
      <h2>{t['dishes']}</h2>
      <ul class="sk-list" role="list">
{chr(10).join(cards)}
      </ul>
      <p class="sk-photo">{t['photo']}</p>
    </section>
{home_sec}
    <section class="sk-sec">
      <h2>{t['in_cart']}</h2>
      <ul class="sk-packs" role="list">
{rows}
      </ul>
    </section>

    <section class="sk-sec">
      <h2>{t['more']}</h2>
      <div class="rcp-grid">
{chr(10).join(tiles[s] for s in MORE)}
      </div>
    </section>

    <section class="sk-sec rcp-faq price-states">
      <h2>{t['faq_h']}</h2>
{faq}
    </section>
  """


CSS = """  <style>
    .sk-page .sk-top { max-width: 640px; padding-top: 8px; }
    .sk-page h1 { font-size: clamp(1.75rem, 7.4vw, 2.6rem); line-height: 1.15; margin: 0 0 10px; }
    .sk-page h1:lang(te) { line-height: 1.35; font-size: clamp(1.55rem, 6.6vw, 2.3rem); }
    .sk-page .eyebrow { margin-bottom: 8px; letter-spacing: .06em; }
    .sk-page .eyebrow:lang(te) { letter-spacing: 0; }
    .sk-page .pdp-lede { margin: 0 0 14px; }
    .sk-box { padding: 14px 16px; border: 1px solid var(--line); border-radius: var(--radius-lg); background: #fff; }
    .sk-tip { margin: 0 0 10px; font-weight: 600; color: var(--green); line-height: 1.4; }
    .sk-box .sk-pouches { display: flex; justify-content: space-between; gap: 6px; max-width: 340px; margin: 0 auto 12px; }
    .sk-box .sk-pouches img { width: 17%; height: auto; }
    .sk-fill { display: flex; justify-content: center; align-items: baseline; gap: 10px; min-height: 52px; padding: 14px 20px; font-size: 1.06rem; }
    .sk-fill:lang(te) { padding: 14px 10px; font-size: 1rem; gap: 8px; white-space: nowrap; }
    .sk-page .btn .s-price b { color: inherit; }
    .sk-note { margin: 10px 0 0; font-size: .95rem; line-height: 1.5; color: var(--ink-soft); }
    .sk-note b { color: var(--green); }
    .sk-sec { margin-top: 34px; }
    .sk-sec > h2 { font-size: 1.35rem; line-height: 1.3; margin: 0 0 14px; }
    .sk-list, .sk-packs { list-style: none; margin: 0; padding: 0; display: grid; gap: 14px; }
    .sk-dish { display: grid; grid-template-columns: 112px minmax(0, 1fr); gap: 14px; align-items: start; padding-bottom: 14px; border-bottom: 1px solid var(--line); }
    .sk-pic { display: block; line-height: 0; }
    .sk-pic > img { width: 112px; height: 112px; object-fit: cover; border-radius: 10px; }
    .sk-pair { display: flex; align-items: center; justify-content: center; gap: 6px; width: 112px; height: 112px; border-radius: 10px; background: #efe9da; }
    .sk-pair img { width: 44px; height: auto; }
    .sk-txt h3 { margin: 0; font-size: 1.1rem; line-height: 1.3; }
    .sk-txt p { margin: 3px 0 0; line-height: 1.45; }
    .sk-names { color: var(--gold); font-size: .9rem; }
    .sk-names [lang="te"] { font-family: "Noto Sans Telugu", sans-serif; }
    .sk-uses { font-size: .95rem; color: var(--ink-soft); }
    .sk-txt .sk-acts { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 14px; margin-top: 10px; }
    .sk-acts .btn { min-height: 44px; padding: 10px 13px; display: inline-flex; align-items: baseline; gap: 7px; font-size: .95rem; white-space: nowrap; }
    .sk-rec { display: inline-flex; align-items: center; min-height: 44px; font-weight: 600; text-decoration: underline; text-underline-offset: 3px; }
    .sk-page #amma .sk-box { max-width: 640px; }
    .sk-gift { list-style: none; margin: 0 0 12px; padding: 0; display: grid; gap: 12px; }
    .sk-gift li { display: grid; grid-template-columns: 44px minmax(0, 1fr); gap: 14px; align-items: center; line-height: 1.45; }
    .sk-gift img { width: 44px; height: auto; }
    .sk-photo { margin: 10px 0 0; font-size: .85rem; color: var(--ink-soft); }
    .sk-pack { display: grid; grid-template-columns: 44px minmax(0, 1fr); gap: 14px; align-items: center; }
    .sk-pack img { width: 44px; height: auto; }
    .sk-pack .po-name { font-weight: 600; color: var(--ink); }
    .sk-pack [hidden], .sk-box [hidden], .rcp-qa[hidden] { display: none !important; }
    .sk-pack .po-price, .sk-pack .po-prior { display: block; font-size: .92rem; line-height: 1.5; color: var(--ink-soft); }
    @media (min-width: 760px) {
      .sk-list { grid-template-columns: 1fr 1fr; gap: 20px 32px; }
      .sk-packs { grid-template-columns: repeat(3, 1fr); gap: 20px 28px; }
    }
  </style>
"""


def page(lang):
    shell_file = ROOT / ("" if lang == "en" else lang) / "recipes" / "index.html"
    shell = shell_file.read_text(encoding="utf-8")
    t, pre = texts(lang), "" if lang == "en" else f"/{lang}"
    url, old = SITE + PATH[lang], f"{SITE}{pre}/recipes/"
    a, b = shell.index("<main"), shell.index("</main>")
    head_end = shell.index("</head>")
    head, mid, foot = shell[:head_end], shell[head_end:a], shell[b:]

    def sub(pattern, new, s, n=1):
        out, k = re.subn(pattern, lambda _: new, s, flags=re.S)
        if k != n:
            sys.exit(f"build_sankranti: {pattern[:50]!r} found {k} times in {shell_file.name}, expected {n}")
        return out
    img = f"{SITE}/assets/recipes/ariselu-dish-16x9.jpg"
    home = re.search(r'class="crumbs"[^>]*><a href="[^"]*">(.*?)</a>', shell)[1]
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url + "#page", "name": t["crumb"], "url": url, "inLanguage": "en-IN" if lang == "en" else f"{lang}-IN",
         "publisher": {"@id": f"{SITE}/#business"},
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i, "url": f"{SITE}{pre}/recipes/{s}/",
              "name": recipe(s)["name"] if lang == "en" else recipe(s)["te"]} for i, s in enumerate(DISHES + MORE, 1)]}},
        br.faq_ld(t, url),
        br.crumbs_ld((home, f"{SITE}{pre}/"), (t["crumb"], url)),
    ]}, ensure_ascii=False, indent=2)
    head = sub(r"<title>.*?</title>", f"<title>{e(t['title'])}</title>", head)
    head = sub(r'<meta name="description" content="[^"]*" />', f'<meta name="description" content="{e(t["desc"])}" />', head)
    head = sub(r'<link rel="canonical" href="[^"]*" />', f'<link rel="canonical" href="{url}" />', head)
    head = sub(r'<meta property="og:url" content="[^"]*" />', f'<meta property="og:url" content="{url}" />', head)
    head = sub(r'<meta property="og:title" content="[^"]*" />', f'<meta property="og:title" content="{e(t["og"])}" />', head)
    head = sub(r'<meta property="og:description" content="[^"]*" />', f'<meta property="og:description" content="{e(t["desc"])}" />', head)
    head = sub(r'<meta property="og:image" content=.*?(?=  <meta property="og:locale")', br.og_image_meta(img, t["crumb"]).strip() + "\n", head)
    head = sub(r'<script type="application/ld\+json">.*?</script>', f'<script type="application/ld+json">\n{ld}\n  </script>', head)
    links = "\n".join(f'  <link rel="alternate" hreflang="{h}" href="{SITE}{PATH[p]}" />'
                      for h, p in (("en-IN", "en"), ("x-default", "en"), ("te-IN", "te")))
    head = sub(r'  <link rel="alternate" hreflang="en-IN".*hreflang="[^"]*" href="[^"]*" />', links, head)

    def menu(m):
        keep = []
        for li in re.findall(r"<li>.*?</li>", m[2], re.S):
            code = re.search(r'hreflang="([\w-]+)"', li)[1]
            if code in T:
                keep.append(re.sub(r'href="[^"]*"', f'href="{PATH[code]}"', li, count=1))
        if len(keep) != len(T):
            sys.exit("build_sankranti: the language menu has changed")
        return m[1] + "".join(keep) + m[3]
    mid, n = re.subn(r'(<details class="lang-menu">.*?<ul>)(.*?)(</ul></details>)', menu, mid, flags=re.S)
    if n != 1:
        sys.exit("build_sankranti: no language menu in the header")
    html = head + CSS + mid + main_html(lang, shell) + foot.replace("</main>", "</main>" + bp.OFFER_JS, 1)
    if f'"{old}"' in html:
        sys.exit("build_sankranti: an address of the recipe list is left on the page")
    if lang == "en":
        br.check_copy("sankranti", html)
    else:  # check_copy's rule on the description is for the English pages only
        hit = br.CLAIMS.search(html)
        if hit:
            sys.exit(f"Claim word in {lang}/sankranti: {hit.group(0)!r}")
    return html


def build(live):
    """After every other page is finished: the two pages, and the Telugu pages' links to the Telugu one."""
    for lang in T:
        f = ROOT / PATH[lang].strip("/") / "index.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(page(lang), encoding="utf-8")
        print("wrote", f.relative_to(ROOT))
    f = ROOT / "te" / "index.html"
    f.write_text(f.read_text(encoding="utf-8").replace(f'href="{PATH["en"]}"', f'href="{PATH["te"]}"'), encoding="utf-8")
    for f in homes():  # the language builder does not carry the script over from the English home
        s = f.read_text(encoding="utf-8")
        if STORIES in s:
            s = s.replace(STORIES, "")
            f.write_text(s, encoding="utf-8")
        if 'class="sk-wrap' in s and bp.OFFER_JS not in s:
            if s.count("</main>") != 1:
                sys.exit(f"build_sankranti: no single </main> in {f.relative_to(ROOT)}")
            f.write_text(s.replace("</main>", "</main>" + bp.OFFER_JS, 1), encoding="utf-8")
    # the pack pages in the other languages get the first order-by line from the language builder; the second one (7 and 8
    # January) is put after it here, in the same wrapping
    o, key = offer(), bp.OFFER_SHOW[OFFER]["tip2"][0]
    late = [(x, y, now) for part, x, y, now in bp.tips(o) if part == "tip2"] if o else []
    for f in homes() if late else []:
        said = json.loads((ROOT / "tools" / "i18n" / f"{f.parent.name}.json").read_text(encoding="utf-8"))["strings"]
        one, two = (e(said[k]["t"]) for k in (bp.OFFER_SHOW[OFFER]["tip"][0], key))
        x, y, now = late[0]
        for p in bp.PACKS:
            g = f.parent / p["slug"] / "index.html"
            s = g.read_text(encoding="utf-8") if g.exists() else ""
            m = re.search(r'\n *<p class="offer-tip" data-when[^>]*>.*?</p>', s)
            if not m or f'data-when{bp.when(x, y)}' in s:
                continue
            inner = re.search(r"data-when[^>]*>(.*)</p>$", m[0])[1]
            if re.sub(r'</?bdi[^>]*>', "", inner) != one:
                sys.exit(f"build_sankranti: the order-by line on {g.relative_to(ROOT)} is not the one in the language file")
            said2 = re.sub(r"\d+", r'<bdi dir="ltr">\g<0></bdi>', two) if "<bdi" in inner else two  # numbers in right-to-left text
            new = re.sub(r'data-when[^>]*>', f'data-when{bp.when(x, y)}{"" if now else " hidden"}>', m[0], count=1).replace(inner, said2)
            g.write_text(s[:m.end()] + new + s[m.end():], encoding="utf-8")
    # a home text without a translation makes the language homes fall back, without a word, to an old short page
    if home_block():
        short = [f.parent.name for f in homes() if f.parent.name not in HOME_HELD and 'class="sk-wrap' not in f.read_text(encoding="utf-8")]
        if short:
            sys.exit(f"build_sankranti: the home page of {short} has no Sankranti block: a text on the English home page is not translated")


def homes():
    return sorted(x / "index.html" for x in ROOT.iterdir() if x.is_dir() and re.fullmatch(r"[a-z]{2,3}", x.name)
                  and (x / "index.html").exists() and (x / "recipes").is_dir())


def recipe_links():
    """The LAST step of the build: the link from the Sankranti recipes (English and Telugu) to every pack. It must come after
    the sitemap: the language builder reads the English pages again there, and a page with a text it has no translation for
    loses its 22 language addresses in sitemap.xml."""
    rows = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    want = rows.count("/recipes/tomato-pappu/</loc>")
    lost = [s for s in br.FESTIVAL_DISHES if rows.count(f"/recipes/{s}/</loc>") != want]
    if lost:
        sys.exit(f"build_sankranti: sitemap.xml has lost language pages of {lost}")
    o = offer()
    if not o or bp.BUILD_NOW >= bp._win(o)[1]:
        return
    for lang, t in T.items():  # the Sankranti recipes of both languages: the way to every pack, under "Made with"
        pre = "" if lang == "en" else f"/{lang}"
        line = (f'\n            <p class="rmt-fest price-states"><a href="{PATH[lang]}" data-when{bp.when(o["start"], o["end"])}'
                f'{"" if bp.running(o) else " hidden"}>{t["link"]}</a></p>')
        for slug in br.FESTIVAL_DISHES:
            needs, _ = br.cook_packs(recipe(slug))
            if not needs or any(p["code"] not in CODES for p in needs):  # sold out today, or not in this cart (chakralu)
                continue
            f = ROOT / pre.lstrip("/") / "recipes" / slug / "index.html"
            s, n = re.subn(r'(<p class="gd-free">[^<]*</p>(?:\s*<p class="rmt-fest.*?</p>)?)', lambda m: m[1] + line,
                           f.read_text(encoding="utf-8"), count=1, flags=re.S)
            if n != 1:
                sys.exit(f"build_sankranti: no pack box on {f.relative_to(ROOT)}")
            if bp.OFFER_JS not in s:
                sys.exit(f"build_sankranti: {f.relative_to(ROOT)} has dated lines but not the script that ends them")
            f.write_text(s, encoding="utf-8")


def sitemap_rows():
    o = offer()  # out of the sitemap once the festival prices have ended
    return [(SITE + x, "weekly", "0.8") for x in PATH.values()] if o and bp.BUILD_NOW < bp._win(o)[1] else []
