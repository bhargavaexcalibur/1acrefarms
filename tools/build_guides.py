#!/usr/bin/env python3
"""Build the buyer guides: /learn/ (a list) and /learn/<slug>/ for each guide.

Why: people search "turmeric adulteration test at home" far more than they search for a brand. A
plain, useful answer page brings them to the site, and each guide links to the packs it is about.

Facts: every test and rule on a guide comes from a source listed on that guide ("sources"), checked
on 28-10-2026: FSSAI's Manual of Methods for testing common adulterants (2019), FSSAI's turmeric
standard (free from added colouring matter incl. lead chromate, and from foreign starch) and the
Stanford-led lead chromate studies. FSSAI's manual runs the iodine starch test only on spices OTHER
than turmeric, because turmeric is starchy itself; the guide says so instead of repeating the myth.

Copy: the recipe pages' claim filter (build_recipes.CLAIMS) runs over the whole page, plus RISKY
below: no "real/genuine/fake", no "safe/toxic/harm" talk, nothing said about our own turmeric
beyond the pack facts. Adulteration is described in general, never tied to any seller.

Run from the repo root:
  python3 tools/build_pages.py     # packs, sitemap, homepage links, recipes AND these guides
  python3 tools/build_guides.py    # only the guide pages
"""
import html
import json
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # no tools/__pycache__ left in the repo
import build_pages as bp  # noqa: E402
import build_recipes as br  # noqa: E402
import claim_allow as ca  # noqa: E402
import i18n_pages as ip  # noqa: E402
from guide_answers import ANSWERS  # noqa: E402

ROOT = bp.ROOT
SITE = bp.SITE
e = br.e

RISKY = re.compile(r"\breal\b|\breally\b|genuine|\bfake|\bsafe\b|unsafe|toxic|poison|cancer|\bharm|danger|"
                   r"guarantee|certified|lab[- ]tested", re.I)
# The answer pages (tools/guide_answers.py) explain words we never use for our own goods. There these words are
# checked too, and each sentence that needs one stands in the guide's own "allow" list, letter by letter.
ASKED = re.compile(r"organic|natural|\bpure|\bpurity|original|genuine|authentic", re.I)

WATER_GLASS_SVG = """<svg class="gd-glasses" viewBox="0 0 340 236" role="img" aria-labelledby="gd-glass-title" xmlns="http://www.w3.org/2000/svg">
            <title id="gd-glass-title">Two glasses of water after the turmeric check. Left: pale yellow water with the powder settled at the bottom. Right: strong yellow water with yellow trails running down from the powder.</title>
            <defs>
              <clipPath id="gd-in-a"><path d="M33 28 H137 L127 186 Q127 192 121 192 H49 Q43 192 43 186 Z"/></clipPath>
              <clipPath id="gd-in-b"><path d="M203 28 H307 L297 186 Q297 192 291 192 H219 Q213 192 213 186 Z"/></clipPath>
            </defs>
            <g clip-path="url(#gd-in-a)">
              <rect x="30" y="52" width="110" height="142" fill="#f5e7b0"/>
              <path d="M30 170 Q55 163 85 168 T140 166 V196 H30 Z" fill="#c98a2c"/>
              <path d="M30 176 Q60 171 90 175 T140 174 V196 H30 Z" fill="#b5761f"/>
            </g>
            <g clip-path="url(#gd-in-b)">
              <rect x="200" y="52" width="110" height="142" fill="#f2c218"/>
              <path d="M232 52 C236 90 226 120 234 186" stroke="#e0a400" stroke-width="5" fill="none" stroke-linecap="round" opacity=".8"/>
              <path d="M258 52 C254 84 264 128 256 186" stroke="#e8ad00" stroke-width="4" fill="none" stroke-linecap="round" opacity=".75"/>
              <path d="M282 52 C286 96 276 136 281 186" stroke="#e0a400" stroke-width="3.5" fill="none" stroke-linecap="round" opacity=".7"/>
              <path d="M200 179 Q228 175 256 178 T310 177 V196 H200 Z" fill="#c98a2c"/>
            </g>
            <path d="M33 28 H137 L127 186 Q127 192 121 192 H49 Q43 192 43 186 Z" fill="none" stroke="#6c7060" stroke-width="1.6"/>
            <path d="M203 28 H307 L297 186 Q297 192 291 192 H219 Q213 192 213 186 Z" fill="none" stroke="#6c7060" stroke-width="1.6"/>
            <path d="M44 40 L52 172" stroke="#ffffff" stroke-width="3" stroke-linecap="round" opacity=".55"/>
            <path d="M214 40 L222 172" stroke="#ffffff" stroke-width="3" stroke-linecap="round" opacity=".45"/>
            <text x="85" y="218" text-anchor="middle" font-family="Inter, sans-serif" font-size="13" font-weight="600" fill="#1f2419">Pale yellow</text>
            <text x="255" y="218" text-anchor="middle" font-family="Inter, sans-serif" font-size="13" font-weight="600" fill="#1f2419">Strong yellow</text>
          </svg>"""

# ---------- Telugu kitchen words in five other languages (/learn/telugu-food-words-in-indian-languages/) ----------
# Bhargava approved this page on 11-12-2026. Why: Search Console (90 days) showed 164 "<Telugu word> in <language>"
# searches ("gongura in marathi", "pasupu in kannada", "thati bellam in english", "vellulli in hindi", ...) with 2,355
# impressions and 2 clicks, and no page answered them.
# Facts: every name is backed by at least two independent published sources, checked on 11-12-2026 (codes below; the
# guide's "sources" lists them). A name with fewer than two is left out, and the card's note says so where it matters.
#   IFCT  NIN (ICMR) Indian Food Composition Tables 2017, food names in Indian languages
#   SB    Spices Board India spice catalogue, "Indian Name of Spices"
#   WP    the Wikipedia article in that language (interlanguage link) · WT  English Wiktionary translation tables
#   MG    McGregor, Oxford Hindi-English Dictionary · TL  Tamil Lexicon (University of Madras) · KT  Kittel, Kannada-English
#   AL    Alar Kannada-English dictionary (V. Krishna) · GD  Gundert, Malayalam-English · MW  Molesworth, Marathi-English
#   BR    Brown, Telugu-English · VP  Vikaspedia (C-DAC, Government of India) · news: Aaj Tak, Amar Ujala, Zee News,
#         Vikatan, TV9 Kannada, Prajavani, Malayala Manorama, Kerala Kaumudi, Lokmat, eSakal, Andhra Jyothy, TV9 Telugu
# Names in other scripts sit in lang spans (lang="xx" for the script, lang="xx-Latn" for the Latin spelling), so the
# language pages (tools/i18n_pages.py) keep them as they are and translate only the English around them.
GW_LANGS = (("hi", "Hindi"), ("ta", "Tamil"), ("kn", "Kannada"), ("ml", "Malayalam"), ("mr", "Marathi"))


# 01-01-2027: amounts from our own recipe pages (Recipe data, read by Narada, compared again by ViswaKarma).
# If one of those pages changes its chilli powder, servings or milder/hotter line, change it here too.
CHILLI_AMOUNTS = [
    ("With Sannam chilli powder", [
        ("gutti-vankaya-kura", "Gutti vankaya kura", "2 tsp", "12 small brinjals, 4 servings", "Milder: 1½ tsp. Hotter: up to 1 tbsp"),
        ("tomato-pappu", "Tomato pappu", "1 tsp", "¾ cup toor dal and 3 tomatoes, 4 servings", "Hotter: up to 2 tsp"),
        ("tomato-pachadi", "Tomato pachadi", "2 tsp", "5 medium tomatoes, 4 servings", "Hotter: up to 1 tbsp"),
        ("guddu-pulusu", "Kodi guddu pulusu", "2 tsp", "6 eggs, 4 servings", "Milder: 1½ tsp"),
        ("chepala-pulusu", "Chepala pulusu", "2 tbsp", "500 g fish pieces, 4 servings", "Hot. Medium: 1½ tbsp, mild: 1 tbsp"),
        ("jeedipappu-pakodi", "Jeedipappu pakodi", "1 tsp", "1 cup cashews and ½ cup besan, 4 servings", "Hotter: 1½ tsp"),
    ]),
    ("With Teja chilli powder (our pack is marked extra hot)", [
        ("andhra-kodi-kura", "Andhra kodi kura", "2 tsp", "750 g chicken, 4 servings", "Medium: 1 tsp"),
        ("gongura-mamsam", "Gongura mamsam", "2 tsp", "750 g mutton and 4 cups gongura leaves, 4 servings", "Medium: 1 tsp"),
        ("kodi-vepudu", "Kodi vepudu", "2 tsp", "500 g boneless chicken, 4 servings", "Medium: 1 tsp"),
        ("royyala-iguru", "Royyala iguru", "1½ tsp", "500 g cleaned prawns, 4 servings", "Medium: 1 tsp. Mild: ½ tsp"),
        ("gongura-pachadi", "Gongura pachadi", "2 tsp", "4 cups gongura leaves, 6 servings", "Milder: 1 tsp"),
        ("vellulli-kaaram", "Vellulli kaaram", "¼ cup", "25 garlic cloves, makes about ¾ cup", "Medium: 2 tbsp Teja and 2 tbsp Sannam"),
    ]),
]


def chilli_amounts():
    """One small block per dish instead of a four-column table: fits 360 px in every language."""
    out = ["            <p>These are the amounts in our own recipes. Green chillies and dried red chillies, where a recipe uses them, come on top.</p>"]
    for head, rows in CHILLI_AMOUNTS:
        out.append(f'            <h3 class="gd-amt-head">{head}</h3>\n            <ul class="gd-amts">')
        for slug, name, amount, base, change in rows:
            out.append(f'              <li><div class="gd-amt-top"><p class="gd-amt-dish"><a href="/recipes/{slug}/">{name}</a></p>'
                       f'<p class="gd-amt-n">{amount}</p></div><p>{base}</p><p>{change}</p></li>')
        out.append("            </ul>")
    out.append('            <p class="gd-note">tsp is a 5 ml teaspoon, tbsp is a 15 ml tablespoon. Each dish name opens its recipe.</p>')
    return "\n".join(out)


def gw(code, native, latin=None):
    """A name in its own script, then its common Latin spelling."""
    tr = f' <span class="gw-tr" lang="{code}-Latn">{latin}</span>' if latin else ""
    return f'<span lang="{code}">{native}</span>{tr}'


# id, Telugu (script, Latin), English, {lang: [(script, Latin), ...]}, note (trusted HTML or ""), links [url, ...]
GW_GROUPS = [
    ("spices", "Spices and seasonings", [
        dict(id="pasupu", te="పసుపు", tr="pasupu", en="Turmeric",
             # hi IFCT SB WP WT MG · ta IFCT SB WP WT TL · kn ಅರಿಶಿನ WT (SB/IFCT Latin), ಅರಿಸಿನ WP KT WT · ml IFCT SB WP WT GD
             # mr IFCT SB WP WT MW
             names=dict(hi=[("हल्दी", "haldi")], ta=[("மஞ்சள்", "manjal")],
                        kn=[("ಅರಿಶಿನ", "arishina"), ("ಅರಿಸಿನ", "arisina")], ml=[("മഞ്ഞൾ", "manjal")],
                        mr=[("हळद", "halad")]),
             note="Kannada spells it both ways, " + gw("kn", "ಅರಿಶಿನ") + " and " + gw("kn", "ಅರಿಸಿನ") + ".",
             links=["/turmeric-powder/", "/recipes/pasupu-paalu/"]),
        dict(id="konda-pasupu", te="కొండ పసుపు", tr="konda pasupu", en="Hill turmeric",
             names={},
             note="Konda is Telugu for hill. We found no separate everyday word for hill turmeric in these five "
                  "languages: it is turmeric, the same plant, grown in hill country, so each language uses its word "
                  "for turmeric, above. Our pack pages in these languages say hill turmeric word for word: "
                  + gw("hi", "पहाड़ी हल्दी") + " (Hindi), " + gw("ta", "மலை மஞ்சள்") + " (Tamil), "
                  + gw("kn", "ಬೆಟ್ಟದ ಅರಿಶಿನ") + " (Kannada), " + gw("ml", "മലയോര മഞ്ഞൾ") + " (Malayalam) and "
                  + gw("mr", "डोंगरी हळद") + " (Marathi).",
             links=["/hill-turmeric-powder/", "/recipes/pasupu-annam/", "/learn/hill-turmeric-vs-turmeric/"]),
        # te కారం పొడి WP label, Andhra Jyothy, TV9 Telugu · hi Aaj Tak, Amar Ujala (मिर्च: MG SB) · ta Vikatan, TL (மிளகாய்
        # chilli + தூள் powder) · kn TV9 Kannada, Prajavani (ಮೆಣಸಿನಕಾಯಿ: AL WP SB) · ml Manorama, Kerala Kaumudi, WP label
        # · mr तिखट WP MW
        dict(id="karam", te="కారం", tr="kaaram, karam", en="Red chilli powder",
             names=dict(hi=[("लाल मिर्च पाउडर", "lal mirch powder")], ta=[("மிளகாய்த்தூள்", "milagai thool")],
                        kn=[("ಮೆಣಸಿನ ಪುಡಿ", "menasina pudi")], ml=[("മുളകുപൊടി", "mulakupodi")],
                        mr=[("तिखट", "tikhat")]),
             note="Kaaram also means a hot taste. In Tamil, " + gw("ta", "மிளகாய்ப்பொடி", "milagai podi")
                  + " is chilli powder mixed with other spices, so plain chilli powder is milagai thool. Our Marathi "
                  "pack pages say " + gw("mr", "मिरची पावडर", "mirchi powder") + ".",
             links=["/sannam-chilli-powder/", "/teja-chilli-powder/", "/recipes/andhra-kodi-kura/"]),
        # hi IFCT SB WP WT MG · ta பூண்டு IFCT WT TL, வெள்ளைப்பூண்டு WP TL SB · kn IFCT SB WP WT AL · ml WP WT · mr WP WT MW
        dict(id="vellulli", te="వెల్లుల్లి", tr="vellulli", en="Garlic",
             names=dict(hi=[("लहसुन", "lahsun")], ta=[("பூண்டு", "poondu"), ("வெள்ளைப்பூண்டு", "vellai poondu")],
                        kn=[("ಬೆಳ್ಳುಳ್ಳಿ", "bellulli")], ml=[("വെളുത്തുള്ളി", "veluthulli")], mr=[("लसूण", "lasun")]),
             note="", links=["/recipes/vellulli-kaaram/"]),
        # hi IFCT SB WP WT MG · ta IFCT SB WP WT TL · kn ಹುಣಸೆ WP WT KT AL, ಹುಣಸೆಹಣ್ಣು KT IFCT · ml പുളി IFCT SB WP WT,
        # വാളൻപുളി SB WT · mr IFCT WP WT MW
        dict(id="chintapandu", te="చింతపండు", tr="chintapandu", en="Tamarind",
             names=dict(hi=[("इमली", "imli")], ta=[("புளி", "puli")],
                        kn=[("ಹುಣಸೆಹಣ್ಣು", "hunase hannu"), ("ಹುಣಸೆ", "hunase")],
                        ml=[("പുളി", "puli"), ("വാളൻപുളി", "valanpuli")], mr=[("चिंच", "chinch")]),
             note="", links=["/recipes/chepala-pulusu/"]),
        # hi IFCT SB WP WT MG · ta IFCT SB WP WT TL · kn ಮೆಂತ್ಯ SB AL, ಮೆಂತೆ IFCT WP WT · ml IFCT SB WP WT GD
        # · mr IFCT WP WT MW · మెంతి కూర IFCT, WP alias
        dict(id="menthulu", te="మెంతులు", tr="menthulu", en="Fenugreek seeds",
             names=dict(hi=[("मेथी", "methi")], ta=[("வெந்தயம்", "vendhayam")],
                        kn=[("ಮೆಂತ್ಯ", "menthya"), ("ಮೆಂತೆ", "menthe")], ml=[("ഉലുവ", "uluva")],
                        mr=[("मेथी", "methi")]),
             note="Fenugreek leaves are " + gw("te", "మెంతి కూర", "menthi kura") + " in Telugu.",
             links=["/recipes/tomato-pachadi/"]),
        # hi राई IFCT SB WT MG, सरसों WT MG · ta IFCT SB WP WT TL · kn SB IFCT WT KT · ml IFCT SB WP WT · mr IFCT WT MW
        dict(id="avalu", te="ఆవాలు", tr="avalu", en="Mustard seeds",
             names=dict(hi=[("राई", "rai"), ("सरसों", "sarson")], ta=[("கடுகு", "kadugu")],
                        kn=[("ಸಾಸಿವೆ", "sasive")], ml=[("കടുക്", "kaduku")], mr=[("मोहरी", "mohari")]),
             note="", links=["/recipes/nimmakaya-pulihora/"]),
        # hi IFCT SB WP WT MG · ta IFCT SB WP WT TL · kn IFCT SB WP WT KT · ml IFCT SB WP WT · mr IFCT WP WT MW
        dict(id="jeelakarra", te="జీలకర్ర", tr="jeelakarra", en="Cumin seeds",
             names=dict(hi=[("जीरा", "jeera")], ta=[("சீரகம்", "seeragam")], kn=[("ಜೀರಿಗೆ", "jeerige")],
                        ml=[("ജീരകം", "jeerakam")], mr=[("जिरे", "jire")]),
             note="", links=["/recipes/kodi-vepudu/"]),
        # hi कढ़ी पत्ता WT Zee News, मीठा नीम WP SB Zee News Amar Ujala · ta IFCT SB WT TL · kn IFCT SB WT AL · ml IFCT SB WT
        # · mr कढीपत्ता Lokmat eSakal, कढीलिंब WP Lokmat
        dict(id="karivepaku", te="కరివేపాకు", tr="karivepaku", en="Curry leaves",
             names=dict(hi=[("कढ़ी पत्ता", "kadhi patta"), ("मीठा नीम", "meetha neem")],
                        ta=[("கறிவேப்பிலை", "kariveppilai")], kn=[("ಕರಿಬೇವು", "karibevu")],
                        ml=[("കറിവേപ്പില", "kariveppila")],
                        mr=[("कढीपत्ता", "kadhipatta"), ("कढीलिंब", "kadhilimb")]),
             note="", links=["/recipes/guddu-pulusu/"]),
    ]),
    ("sweet", "Jaggery, nuts, seeds and coconut", [
        # hi IFCT WP WT MG · ta WP WT TL · kn IFCT WP WT KT · ml WP WT · mr IFCT WP WT MW
        dict(id="bellam", te="బెల్లం", tr="bellam", en="Jaggery",
             names=dict(hi=[("गुड़", "gud")], ta=[("வெல்லம்", "vellam")], kn=[("ಬೆಲ್ಲ", "bella")],
                        ml=[("ശർക്കര", "sharkkara")], mr=[("गूळ", "gul")]),
             note="Two kinds follow: cheruku bellam, made from sugarcane juice, and thati bellam, made from the sap "
                  "of the palmyra palm.",
             links=["/cane-jaggery/", "/palm-jaggery/", "/recipes/bellam-pongali/"]),
        # FSSAI "cane jaggery"; plain word = cane: hi WP (गुड़ article), TL, kn WP, ml WP, MW, mr WP
        dict(id="cheruku-bellam", te="చెరుకు బెల్లం", tr="cheruku bellam", en="Cane jaggery",
             names=dict(hi=[("गुड़", "gud")], ta=[("வெல்லம்", "vellam")], kn=[("ಬೆಲ್ಲ", "bella")],
                        ml=[("ശർക്കര", "sharkkara")], mr=[("गूळ", "gul")]),
             note="In all five languages the everyday word for jaggery usually means cane jaggery, so cane jaggery "
                  "is mostly called just that. Hindi spells it out as "
                  + gw("hi", "ईख का गुड़", "eekh ka gud") + ". Our pack pages say sugarcane jaggery: "
                  + gw("hi", "गन्ने का गुड़") + " (Hindi), " + gw("ta", "கரும்பு வெல்லம்") + " (Tamil), "
                  + gw("kn", "ಕಬ್ಬಿನ ಬೆಲ್ಲ") + " (Kannada), " + gw("ml", "കരിമ്പ് ശർക്കര") + " (Malayalam) and "
                  + gw("mr", "उसाचा गूळ") + " (Marathi).",
             links=["/cane-jaggery/", "/recipes/paramannam/", "/learn/cane-vs-palm-jaggery/"]),
        # en TL AL (jaggery from palmyra sap) · hi ताड़ का गुड़ WP (गुड़ article), Tarla Dalal (ताड़ गुड़) · ta கருப்பட்டி TL WP,
        # பனை வெல்லம் TL WP · kn KT AL · ml കരിപ്പെട്ടി WP GD (കരിപ്പട്ടി, "coarse palmyra-sugar") TL · mr none found (MW, WP)
        # Refute pass: ചക്കര is palm sugar in WP and GD but plain jaggery in WT, so it moved from the cell to the note.
        dict(id="thati-bellam", te="తాటి బెల్లం", tr="thati bellam", en="Palm jaggery (palmyra jaggery)",
             names=dict(hi=[("ताड़ का गुड़", "taad ka gud")],
                        ta=[("கருப்பட்டி", "karupatti"), ("பனை வெல்லம்", "panai vellam")],
                        kn=[("ತಾಳೆ ಬೆಲ್ಲ", "taale bella")],
                        ml=[("കരിപ്പെട്ടി", "karippetti")]),
             note="Jaggery made by boiling down the sap of the palmyra palm. In Malayalam, "
                  + gw("ml", "ചക്കര", "chakkara") + " can mean palm jaggery or jaggery in general, and our Malayalam "
                  "pack page says " + gw("ml", "പനംചക്കര", "panamchakkara") + ". We found no separate Marathi name "
                  "in dictionaries; our Marathi pack page describes it as " + gw("mr", "ताडाचा गूळ", "tadacha gul")
                  + ", palmyra jaggery.",
             links=["/palm-jaggery/", "/recipes/palm-jaggery-coffee/", "/learn/cane-vs-palm-jaggery/"]),
        # te BR (pappu = kernel) IFCT · hi IFCT WP WT MG · ta முந்திரிப் பருப்பு IFCT WP alias, முந்திரி WP WT TL
        # · kn ಗೋಡಂಬಿ WP AL, ಗೇರುಬೀಜ IFCT AL · ml WP (കശുമാവ് article) IFCT · mr IFCT WP WT MW
        dict(id="jeedipappu", te="జీడిపప్పు", tr="jeedipappu", en="Cashew nuts (cashew kernels)",
             names=dict(hi=[("काजू", "kaju")], ta=[("முந்திரிப் பருப்பு", "mundiri paruppu"), ("முந்திரி", "mundiri")],
                        kn=[("ಗೋಡಂಬಿ", "godambi"), ("ಗೇರುಬೀಜ", "geru beeja")], ml=[("കശുവണ്ടി", "kashuvandi")],
                        mr=[("काजू", "kaju")]),
             note="Pappu after a nut's name means the kernel taken out of its shell.",
             links=["/cashew-kernels/", "/recipes/jeedipappu-pakodi/", "/learn/cashew-grades-explained/"]),
        # hi IFCT WP WT · ta எள் WP WT TL, எள்ளு TL IFCT · kn WP WT KT · ml IFCT WP WT · mr IFCT WP MW
        dict(id="nuvvulu", te="నువ్వులు", tr="nuvvulu", en="Sesame seeds (gingelly)",
             names=dict(hi=[("तिल", "til")], ta=[("எள்", "el"), ("எள்ளு", "ellu")], kn=[("ಎಳ್ಳು", "ellu")], ml=[("എള്ള്", "ellu")],
                        mr=[("तीळ", "teel")]),
             note="", links=["/recipes/chimmili/"]),
        # hi IFCT WP label WT MG · ta IFCT WP label WT TL · kn IFCT WP label WT · ml IFCT WP label WT · mr IFCT MW
        # · endu kobbari IFCT; கொப்பரை WP IFCT TL; ಕೊಬ್ಬರಿ = dried coconut KT AL
        dict(id="kobbari", te="కొబ్బరి", tr="kobbari", en="Coconut",
             names=dict(hi=[("नारियल", "nariyal")], ta=[("தேங்காய்", "thengai")], kn=[("ತೆಂಗಿನಕಾಯಿ", "tenginakai")],
                        ml=[("തേങ്ങ", "thenga")], mr=[("नारळ", "naral")]),
             note=gw("te", "ఎండు కొబ్బరి", "endu kobbari") + " is dried coconut (copra): "
                  + gw("ta", "கொப்பரை", "kopparai") + " in Tamil. In Kannada, " + gw("kn", "ಕೊಬ್ಬರಿ", "kobbari")
                  + " itself means dried coconut.",
             links=["/recipes/kobbari-undalu/"]),
    ]),
    ("grains", "Grains, dal, greens and vegetables", [
        # hi IFCT WT (पोहा) · ta IFCT WP TL · kn IFCT WP AL · ml IFCT WP GD · mr IFCT WP MW
        dict(id="atukulu", te="అటుకులు", tr="atukulu", en="Flattened rice (beaten rice, poha)",
             names=dict(hi=[("पोहा", "poha")], ta=[("அவல்", "aval")], kn=[("ಅವಲಕ್ಕಿ", "avalakki")],
                        ml=[("അവൽ", "aval")], mr=[("पोहे", "pohe")]),
             note="", links=["/recipes/bellam-atukulu/"]),
        # te రాగులు WP BR · hi रागी IFCT WP WT MG, मड़ुआ WT WP alias · ta கேழ்வரகு IFCT WP WT TL, கேப்பை TL WP alias
        # · kn WP WT KT · ml മുത്താറി WP WT GD, പഞ്ഞപ്പുല്ല് WT IFCT · mr WP WT MW
        dict(id="ragi", te="రాగి", tr="ragi (ragulu)", en="Finger millet",
             names=dict(hi=[("रागी", "ragi"), ("मड़ुआ", "madua")], ta=[("கேழ்வரகு", "kezhvaragu"), ("கேப்பை", "keppai")],
                        kn=[("ರಾಗಿ", "ragi")], ml=[("മുത്താറി", "muthari"), ("പഞ്ഞപ്പുല്ല്", "panjappullu")],
                        mr=[("नाचणी", "nachni")]),
             note="The grain is also called " + gw("te", "రాగులు", "ragulu") + " in Telugu.",
             links=["/recipes/ragi-java/"]),
        # hi WP WT MG · ta WP TL · kn KT AL · ml WP label WT GD · mr WT MW · kandi pappu IFCT + WP aliases
        dict(id="pappu", te="పప్పు", tr="pappu", en="Dal: split pulses, and the dish made with them",
             names=dict(hi=[("दाल", "dal")], ta=[("பருப்பு", "paruppu")], kn=[("ಬೇಳೆ", "bele")],
                        ml=[("പരിപ്പ്", "parippu")], mr=[("डाळ", "dal")]),
             note=gw("te", "కంది పప్పు", "kandi pappu") + ", the dal in tomato pappu, is toor dal: "
                  + gw("hi", "अरहर दाल", "arhar dal") + " in Hindi and " + gw("ta", "துவரம் பருப்பு", "thuvaram paruppu")
                  + " in Tamil.",
             links=["/recipes/tomato-pappu/"]),
        # en IFCT (roselle leaves), MG VP (red sorrel) · hi पटवा MG IFCT (pitwa) Flowers of India, लाल अंबाड़ी VP Flowers
        # of India · ta TL WP IFCT · kn ಪುಂಡಿ WP IFCT AL · ml പുളിവെണ്ട WP VP, മത്തിപ്പുളി WP VP · mr WP IFCT MW
        dict(id="gongura", te="గోంగూర", tr="gongura", en="Roselle or sorrel leaves",
             names=dict(hi=[("पटवा", "patwa"), ("लाल अंबाड़ी", "lal ambari")], ta=[("புளிச்சைக்கீரை", "pulichai keerai")],
                        kn=[("ಪುಂಡಿ", "pundi")], ml=[("പുളിവെണ്ട", "pulivenda"), ("മത്തിപ്പുളി", "mathippuli")],
                        mr=[("अंबाडी", "ambadi")]),
             note="Gongura comes from two related Hibiscus plants, roselle (Hibiscus sabdariffa) and kenaf "
                  "(Hibiscus cannabinus), and the names above are tied to one or both of them. Grown for fibre, "
                  "the same plants are called mesta.",
             links=["/recipes/gongura-pachadi/", "/recipes/gongura-mamsam/"]),
        # hi IFCT WP WT MG · ta IFCT WT · kn ಬದನೆಕಾಯಿ AL (IFCT ಬದನೆ), ಬದನೆ WP WT KT IFCT · ml IFCT WT · mr IFCT WP WT MW
        dict(id="vankaya", te="వంకాయ", tr="vankaya", en="Brinjal (eggplant, aubergine)",
             names=dict(hi=[("बैंगन", "baingan")], ta=[("கத்தரிக்காய்", "kathirikkai")],
                        kn=[("ಬದನೆಕಾಯಿ", "badanekai"), ("ಬದನೆ", "badane")], ml=[("വഴുതനങ്ങ", "vazhuthananga")],
                        mr=[("वांगे", "vange")]),
             note="", links=["/recipes/gutti-vankaya-kura/"]),
    ]),
]
GW_WORDS = [w for _, _, ws in GW_GROUPS for w in ws]


def gw_link(url):
    """'Pack', 'Recipe' or 'Guide' and the page's own name, for a word card's links."""
    slug = url.strip("/").split("/")[-1]
    if url.startswith("/recipes/"):
        r = next(r for r in br.RECIPES if r["slug"] == slug)
        return "Recipe", r["name"]
    if url.startswith("/learn/"):
        return "Guide", {"hill-turmeric-vs-turmeric": "Hill turmeric or turmeric",
                         "cane-vs-palm-jaggery": "Cane jaggery or palm jaggery",
                         "cashew-grades-explained": "Cashew grades explained"}[slug]
    p = next(p for p in bp.PACKS if p["slug"] == slug)
    return "Pack", p["name"]


def gw_card(w):
    rows = "\n".join(f"""                <div class="gw-row"><dt>{label}</dt><dd>{' · '.join(f'<span class="gw-name">{gw(code, n, t)}</span>' for n, t in w['names'][code])}</dd></div>"""
                     for code, label in GW_LANGS if w["names"].get(code))
    langs = f"""
              <dl class="gw-langs">
{rows}
              </dl>""" if rows else ""
    note = f"""
              <p class="gw-note">{w['note']}</p>""" if w["note"] else ""
    links = " ".join(f'<span class="gw-link"><span class="gw-kind">{kind}</span> <a href="{u}">{name}</a></span>'
                     for u in w["links"] for kind, name in [gw_link(u)])
    return f"""            <article class="gw-card" id="{w['id']}">
              <h3 class="gw-head">{gw('te', w['te'], w['tr'])}</h3>
              <p class="gw-en">{e(w['en'])}</p>{langs}{note}
              <p class="gw-links">{links}</p>
            </article>"""


def gw_section(words):
    return '            <div class="gw-list">\n' + "\n".join(gw_card(w) for w in words) + "\n            </div>"


def gw_index():
    chips = "\n".join(f'              <a href="#{w["id"]}"><span lang="te-Latn">{w["tr"].split(" (")[0].split(",")[0]}</span></a>'
                      for w in GW_WORDS)
    return f"""            <nav class="gw-index" aria-label="Words on this page">
{chips}
            </nav>
            <p>Each card gives the word in Telugu script and in Latin letters, then its English name and its names in Hindi, Tamil, Kannada, Malayalam and Marathi, each in its own script with a common Latin spelling. Where a language has more than one common name, the card gives the main ones.</p>"""


# Fields
#   packs     the pack box (packs_label, packs_note) and the pack pages that link back to this guide
#   figure    svg (inline drawing) or packs (the pack photos, side by side), with label + caption
#   sections  [(id, heading, html)] in order; html is written here (trusted), text inside is checked
#   faq       [(question, answer)] plain text · sources [(label, url)]
GUIDES = [
    dict(
        slug="turmeric-adulteration-test",
        name="How to check turmeric powder at home",
        short="How to check turmeric powder at home",
        names='<span lang="te">పసుపు</span> · <span lang="hi">हल्दी</span> · <span lang="sa">हरिद्रा</span> · Pasupu · Haldi',
        eyebrow="Guide · turmeric",
        title="Turmeric Adulteration Test at Home (Haldi, Pasupu) | 1acrefarms",
        desc="How to check turmeric powder (haldi, pasupu) at home: the water check, what it misses, "
             "why the iodine test does not work on turmeric, and when you need a lab.",
        published="2026-10-28",
        tile_line="The water check, two tests to skip, and when you need a lab.",
        intro=[
            "FSSAI's standard says turmeric powder must be free from added colouring matter, including "
            "lead chromate, and from foreign starch. Its testing manual lists what inspectors check "
            "turmeric for: added dyes such as metanil yellow, lead salts, and chalk powder.",
            "Some of this you can check in your kitchen, and some only a lab can find. This guide covers "
            "both, plus two popular tests that do not work for turmeric. Try them on any turmeric you "
            "buy, ours included.",
        ],
        quick="Sprinkle a teaspoon of turmeric on a glass of water and let it settle without stirring. "
              "Turmeric sinks and leaves the water pale yellow; water that turns strong yellow straight "
              "away points to added colour. This check cannot find lead chromate or chalk, so for a sure "
              "answer, use a food testing lab. Skip the iodine test: turmeric is starchy to begin with.",
        te_line="ఒక గ్లాసు నీటిపై చెంచా పసుపు చల్లి, కలపకుండా అలాగే ఉంచండి. పసుపు అడుగుకు చేరి, నీళ్లు "
                "లేత పసుపు రంగులో ఉంటాయి. నీళ్లు వెంటనే ముదురు పసుపు రంగులోకి మారితే, రంగు కలిపి "
                "ఉండొచ్చు. లెడ్ క్రోమేట్, సుద్ద పొడిని ఈ పరీక్ష పట్టుకోలేదు; వాటికి ల్యాబ్ పరీక్ష కావాలి. "
                "పసుపులో ముందునుంచే పిండిపదార్థం ఉంటుంది కాబట్టి అయోడిన్ పరీక్ష పసుపుకు పనికిరాదు.",
        hi_line="एक गिलास पानी पर एक चम्मच हल्दी छिड़कें और बिना हिलाए छोड़ दें। हल्दी नीचे बैठ जाती है "
                "और पानी हल्का पीला रहता है। अगर पानी तुरंत गहरा पीला हो जाए, तो रंग मिलाया गया हो सकता "
                "है। लेड क्रोमेट और चॉक पाउडर इस जाँच में नहीं पकड़े जाते, उनके लिए लैब टेस्ट ज़रूरी है। "
                "हल्दी में पहले से स्टार्च होता है, इसलिए आयोडीन टेस्ट हल्दी पर काम नहीं करता।",
        figure=dict(
            svg=WATER_GLASS_SVG,
            label="The water check",
            caption="Left: the powder has settled and the water is pale yellow. Right: strong yellow "
                    "trails ran from the powder as it sank, and the water turned deep yellow. That one "
                    "is worth a lab test."),
        packs=["turmeric-powder", "hill-turmeric-powder"],
        packs_label="Our turmeric",
        packs_note='Try these checks on ours too. If anything looks off, <a href="{wa}" target="_blank" '
                   'rel="noopener">WhatsApp us</a> a photo with the batch number from the pack.',
        sections=[
            ("what", "What FSSAI checks turmeric for", """            <dl class="gd-dl">
              <dt>Added dyes</dt>
              <dd>Such as metanil yellow, which can make dull turmeric look brighter. FSSAI does not allow added colour in turmeric.</dd>
              <dt>Lead chromate and other lead salts</dt>
              <dd>Lead chromate is a yellow pigment used in paint. Stanford-led studies published in 2019 and 2024 found it in turmeric from parts of South Asia. FSSAI does not allow it in turmeric at all.</dd>
              <dt>Chalk powder</dt>
              <dd>A cheap white powder that adds weight.</dd>
              <dt>Foreign starch</dt>
              <dd>Flour or starch from other crops. FSSAI's standard rules it out too.</dd>
            </dl>"""),
            ("water-check", "Check 1: the water glass", """            <ol class="rcp-steps">
              <li id="step-1">Fill a clear glass with water at room temperature.</li>
              <li id="step-2">Sprinkle one level teaspoon of turmeric powder on top. Do not stir.</li>
              <li id="step-3">Watch the first minute as the powder sinks. Look for coloured trails running down from it.</li>
              <li id="step-4">Leave it for 15 to 20 minutes. Then hold the glass against a white wall or a sheet of paper and look at the water above the settled powder.</li>
            </ol>
            <div class="gd-results">
              <div class="gd-result">
                <p class="gd-result-head">Pale yellow water, powder at the bottom</p>
                <p>No sign of added dye.</p>
              </div>
              <div class="gd-result gd-result-warn">
                <p class="gd-result-head">Strong yellow trails, or deep yellow water within minutes</p>
                <p>Possible added colour. Stop using that batch and get it tested.</p>
              </div>
            </div>
            <p><strong>Why it works.</strong> Turmeric's own yellow, curcumin, hardly dissolves in water, so the powder sinks and only tints the water. Dyes such as metanil yellow dissolve easily and colour the water fast.</p>
            <p><strong>What it misses.</strong> Lead chromate and chalk do not dissolve in water either, so turmeric mixed with them can pass this check. Only a lab test can rule them out.</p>
            <p class="gd-note">Very fine powder can keep the water cloudy for a while. Cloudy is fine; a strong yellow colour in the water is a sign of added colour.</p>"""),
            ("whole", "Check 2: if you buy whole turmeric", """            <p>Snap a finger of dried turmeric in half. Turmeric is yellow-orange right through, so the inside should look much like the outside. A bright yellow skin over a pale or dull core can mean colour was added to the surface. Ask the seller about it, or get it tested.</p>"""),
            ("skip", "Two tests to skip", """            <div class="gd-skip">
              <h3>The iodine test</h3>
              <p>Iodine turns blue-black when it meets starch, and it is often suggested for spotting flour in turmeric. But turmeric is starchy itself, so it turns blue-black either way. That is why FSSAI's own manual uses the iodine test for powdered spices other than turmeric.</p>
            </div>
            <div class="gd-skip">
              <h3>Acid tests at home</h3>
              <p>FSSAI's tests for lead, metanil yellow and chalk in turmeric use concentrated hydrochloric or sulphuric acid. These acids burn skin and eyes. They belong in a lab, not a kitchen.</p>
            </div>"""),
            ("lab", "For a sure answer: a food testing lab", """            <p>A NABL-accredited food testing lab can test turmeric for lead and for added colours. Ask the lab how much sample it needs, keep the powder in its sealed pack or a clean sealed bag, and note the batch number printed on the pack. FSSAI publishes a list of notified food testing labs on its website.</p>"""),
            ("pack", "Read the pack before you buy", """            <ul class="rcp-bullets">
              <li>An FSSAI licence or registration number. You can look it up on FSSAI's FoSCoS website.</li>
              <li>The name and address of whoever made or packed it.</li>
              <li>Net quantity, MRP, a batch or lot number, and a best-before date.</li>
              <li>Where it was grown. Turmeric from different regions differs in colour, so a named region helps you compare like with like.</li>
            </ul>"""),
            ("store", "Keep it well", """            <ul class="rcp-bullets">
              <li>Keep the pack zipped shut, or move the powder to a dry, airtight jar.</li>
              <li>Use a dry spoon. A damp spoon is what makes turmeric lumpy.</li>
              <li>Keep it out of direct sunlight, which fades the colour.</li>
              <li>Use it within the best-before date on the pack.</li>
            </ul>"""),
        ],
        faq=[
            ("Is very bright yellow turmeric a bad sign?",
             "Not by itself. Colour changes with the variety, where it was grown and how it was dried and "
             "ground, so turmerics differ a lot. What matters is colour that leaves the powder too easily, "
             "as in the water check."),
            ("Can the water check show that turmeric has no lead?",
             "No. Lead chromate does not dissolve in water, so the water check cannot see it. Only a lab "
             "test can."),
            ("Why does turmeric go lumpy?",
             "Moisture. A wet spoon or an open pack lets the powder take in water. Break the lumps with a "
             "dry spoon and keep the pack sealed."),
            ("What should I do if a check looks wrong?",
             "Stop using that batch, keep the pack, and contact the seller with the batch number. You can "
             "also report it to FSSAI through its Food Safety Connect app. If it is ours, WhatsApp us a "
             "photo of the pack and the glass."),
        ],
        sources=[
            ("Forsyth et al., lead chromate pigments added to turmeric in Bangladesh, Environmental Research (2019)",
             "https://doi.org/10.1016/j.envres.2019.108722"),
            ("FSSAI: Manual of Methods for testing common adulterants (2019), section IV, Spices and condiments",
             "https://fssai.gov.in/upload/uploadfiles/files/Manual_Methods_Testing_Adulterants_18_10_2019.pdf"),
            ("FSSAI: DART, Detect Adulteration with Rapid Test (household tests)",
             "https://www.fssai.gov.in/book-details.php?bkid=201"),
            ("Forsyth et al., Evidence of turmeric adulteration with lead chromate across South Asia, "
             "Science of the Total Environment (2024)",
             "https://doi.org/10.1016/j.scitotenv.2024.175003"),
        ],
    ),
    dict(
        slug="cane-vs-palm-jaggery",
        name="Cane jaggery or palm jaggery: which to use",
        short="Cane jaggery or palm jaggery",
        names='<span lang="te">చెరుకు బెల్లం</span> · <span lang="te">తాటి బెల్లం</span> · '
              '<span lang="hi">गन्ने का गुड़</span> · <span lang="hi">ताड़ का गुड़</span> · '
              '<span lang="sa">इक्षुगुडः</span> · <span lang="sa">तालगुडः</span>',
        eyebrow="Guide · jaggery",
        title="Thati Bellam vs Cheruku Bellam: Palm vs Cane Jaggery · తాటి బెల్లం, చెరుకు బెల్లం | 1acrefarms",
        desc="Thati bellam is palm jaggery, from palmyra sap; cheruku bellam is cane jaggery, from sugarcane juice. How they differ, which to use where, and how to store them.",
        published="2026-10-31",
        modified="2026-11-07",  # Sanskrit names beside the Telugu heading
        tile_line="What each is made from, how they taste, and which to use where. With a Telugu section.",
        intro=[
            "Bellam in a Telugu kitchen usually means one of two things: cheruku bellam, made from sugarcane "
            "juice, or thati bellam, made from the sap of the palmyra palm. FSSAI treats them as two "
            "separate products, each with its own standard.",
            "They can look alike in a lump, but they taste different and suit different dishes. Here is how "
            "to tell them apart, which to use where, and how to keep them. There is a full Telugu section "
            "further down.",
        ],
        quick="Cane jaggery (cheruku bellam) is boiled-down sugarcane juice with a mellow, caramel "
              "sweetness: the one for payasam, pongal and chimmili. Palm jaggery (thati bellam) is "
              "boiled-down palmyra sap, darker and deeper in taste: a favourite in filter coffee and tea. "
              "You can swap one for the other gram for gram; start with a little less palm jaggery. Keep "
              "both in an airtight jar.",
        te_line="చెరుకు బెల్లాన్ని చెరుకు రసంతో, తాటి బెల్లాన్ని తాటి నీరాతో చేస్తారు. పరమాన్నం, పొంగలి, "
                "చిమ్మిలికి చెరుకు బెల్లం; కాఫీ, టీకి తాటి బెల్లం బాగుంటుంది. రెండింటినీ గాలి చొరబడని "
                "డబ్బాలో ఉంచండి.",
        hi_line="गन्ने का गुड़ गन्ने के रस से और ताड़ का गुड़ ताड़ के रस से बनता है। खीर, पोंगल और तिल के "
                "लड्डू के लिए गन्ने का गुड़, कॉफ़ी और चाय के लिए ताड़ का गुड़ अच्छा रहता है। दोनों को हवाबंद "
                "डिब्बे में रखें।",
        figure=dict(
            packs=["cane-jaggery", "palm-jaggery"],
            label="Our two jaggeries",
            caption="Left: cane jaggery from the Chittoor and Anakapalli cane belts. Right: palm jaggery "
                    "from the Godavari delta. Both packed in Narasaraopet."),
        packs=["cane-jaggery", "palm-jaggery"],
        packs_label="Our jaggery",
        packs_note="",
        sections=[
            ("glance", "At a glance", """            <div class="gd-table-wrap">
              <table class="gd-table">
                <thead>
                  <tr><th></th><th>Cane jaggery<span lang="te">చెరుకు బెల్లం</span><span lang="sa">इक्षुगुडः</span></th><th>Palm jaggery<span lang="te">తాటి బెల్లం</span><span lang="sa">तालगुडः</span></th></tr>
                </thead>
                <tbody>
                  <tr><th>Made from</th><td>Juice pressed out of sugarcane</td><td>Sap of the palmyra palm (thati neera)</td></tr>
                  <tr><th>Made by</th><td>Boiling the juice down until it sets</td><td>Boiling the sap down until it sets</td></tr>
                  <tr><th>FSSAI standard</th><td>"Cane jaggery or cane gur": moisture up to 7%</td><td>"Gur or jaggery" from palmyra, date or coconut palm: moisture up to 10%</td></tr>
                  <tr><th>Colour</th><td>Golden to dark brown</td><td>Dark brown</td></tr>
                  <tr><th>Taste</th><td>Mellow, caramel sweetness</td><td>Deeper, slightly smoky sweetness</td></tr>
                  <tr><th>Good for</th><td>Payasam, pongal, paramannam, chimmili, chikki, laddu</td><td>Filter coffee, tea, payasam, sunnundalu</td></tr>
                </tbody>
              </table>
            </div>"""),
            ("where", "Where they come from", """            <p>Cane jaggery is made wherever sugarcane grows: the juice is pressed out of the cane and boiled down in open pans. In Andhra Pradesh, Anakapalli has the second largest jaggery market in India.</p>
            <p>Palm jaggery is made from the sap of the palmyra palm, thati chettu in Telugu. The sap is called neera, or thati neera, and it is boiled down until it sets.</p>"""),
            ("which", "Which one to use", """            <ul class="rcp-bullets">
              <li>Payasam, sweet pongal and <a href="/recipes/paramannam/">bellam paramannam</a>: cane jaggery.</li>
              <li><a href="/recipes/chimmili/">Chimmili</a>, chikki and laddu: cane jaggery.</li>
              <li>Filter coffee and tea: palm jaggery. Its deeper taste stands up to the decoction; try our <a href="/recipes/palm-jaggery-coffee/">palm jaggery coffee</a>.</li>
              <li><a href="/recipes/pasupu-paalu/">Pasupu paalu</a>: either one, as you like it.</li>
            </ul>"""),
            ("swap", "Swapping one for the other", """            <p>Use the same weight. Palm jaggery tastes stronger, so start with a little less and add more to taste.</p>
            <p>In milk, coffee or tea, add either jaggery after the milk is off the boil, so the milk does not split.</p>"""),
            ("store", "Keeping it well", """            <ul class="rcp-bullets">
              <li>Keep jaggery in an airtight jar in a cool, dry place.</li>
              <li>Use a dry spoon or knife. Jaggery takes in moisture from the air and turns sticky.</li>
              <li>If it sets hard, grate it.</li>
              <li>Use it within the best-before date on the pack.</li>
            </ul>"""),
            ("telugu", "తెలుగులో: చెరుకు బెల్లం (इक्षुगुडः), తాటి బెల్లం (तालगुडः)", """            <div class="gd-te" lang="te">
              <p>చెరుకు బెల్లాన్ని చెరుకు రసాన్ని మరిగించి చేస్తారు. తాటి బెల్లాన్ని తాటి నీరాను మరిగించి చేస్తారు. FSSAI ఈ రెండింటికీ వేర్వేరు ప్రమాణాలు పెట్టింది: చెరుకు బెల్లంలో తేమ 7% వరకు, తాటి బెల్లంలో 10% వరకు ఉండొచ్చు.</p>
              <p>రుచిలో కూడా తేడా ఉంటుంది. చెరుకు బెల్లం తీపి తేలికగా, పాకం రుచితో ఉంటుంది. తాటి బెల్లం రంగు ముదురుగా, రుచి లోతుగా, కొంచెం పొగ రుచితో ఉంటుంది.</p>
              <ul class="rcp-bullets">
                <li>పరమాన్నం, పొంగలి, చిమ్మిలి, చిక్కీ, లడ్డూలకు: చెరుకు బెల్లం.</li>
                <li>ఫిల్టర్ కాఫీ, టీకి: తాటి బెల్లం.</li>
                <li>ఒకదానికి బదులు మరొకటి అదే బరువుతో వాడొచ్చు. తాటి బెల్లం రుచి ఎక్కువ కాబట్టి కొంచెం తక్కువతో మొదలుపెట్టండి.</li>
                <li>పాలు, కాఫీ, టీలో బెల్లం వేసేటప్పుడు పాలు మరగడం ఆగాక వేయండి; లేకపోతే పాలు విరిగిపోవచ్చు.</li>
                <li>గాలి చొరబడని డబ్బాలో ఉంచి, పొడి చెంచాతో వాడండి. గట్టిపడితే తురుముకోండి.</li>
              </ul>
              <p>అనకాపల్లిలో దేశంలోనే రెండో అతిపెద్ద బెల్లం మార్కెట్ ఉంది.</p>
            </div>"""),
        ],
        faq=[
            ("Is palm jaggery the same as karupatti?",
             "Yes. Karupatti is the Tamil name for jaggery made from palmyra sap. In Telugu it is thati "
             "bellam, and in Hindi taad ka gud."),
            ("Is gud the same as jaggery?",
             "Yes. Gud, or gur, is the Hindi word for jaggery, and bellam is the Telugu one. On its own it "
             "usually means cane jaggery."),
            ("Why has my jaggery gone sticky?",
             "It has taken in moisture from the air, which happens faster in humid weather. Move it to an "
             "airtight jar and use a dry spoon."),
            ("Can I use palm jaggery in payasam?",
             "Yes. It gives a darker colour and a deeper taste. Add it off the heat, as you would cane "
             "jaggery."),
        ],
        sources=[
            ("FSSAI: Food Products Standards regulations, chapter 2.8 (sweetening agents), 2.8.4 Gur or "
             "jaggery and Cane jaggery or cane gur",
             "https://www.fssai.gov.in/upload/uploadfiles/files/Chapter%202_8%20(Sweetening%20agents%20including%20Honey).pdf"),
            ("Anakapalli district, Government of Andhra Pradesh: district profile",
             "https://anakapalli.ap.gov.in/"),
        ],
    ),
    dict(
        slug="hill-turmeric-vs-turmeric",
        name="Hill turmeric (konda pasupu) or turmeric: the difference",
        short="Hill turmeric or turmeric",
        names='<span lang="te">కొండ పసుపు</span> · <span lang="te">పసుపు</span> · '
              '<span lang="hi">पहाड़ी हल्दी</span> · <span lang="hi">हल्दी</span> · '
              '<span lang="sa">गिरिहरिद्राचूर्णम्</span> · <span lang="sa">हरिद्राचूर्णम्</span> · Konda Pasupu · Pasupu',
        eyebrow="Guide · turmeric",
        title="Konda Pasupu vs Turmeric: Hill vs Plains Turmeric · కొండ పసుపు | 1acrefarms",
        desc="Konda pasupu (hill turmeric) vs plains turmeric: where each grows, how each is dried, what curcumin is, cooking and storage.",
        published="2026-11-09",
        tile_line="Where each grows, how it is dried, what curcumin is, and how to compare two. With a Telugu section.",
        intro=[
            "Konda pasupu means hill turmeric: turmeric grown in hill country. In Andhra Pradesh that includes "
            "the agency hills of the Eastern Ghats around Araku Valley, Chintapalle and Paderu, where most "
            "tribal farmers grow turmeric. Plains turmeric grows on farmland in districts such as Guntur.",
            "FSSAI's standard for turmeric powder is the same wherever it grew. What changes is the place, "
            "the variety, and how it is grown and dried. This guide covers each of those, what curcumin is, "
            "how to cook with each and how to compare two turmerics fairly. There is a Telugu section "
            "further down.",
        ],
        quick="Hill turmeric (konda pasupu) grows in hill country, such as the Eastern Ghats around Araku, "
              "where most tribal farmers grow it. Plains turmeric grows on farmland in districts such as "
              "Guntur. Both are boiled, dried and ground, and FSSAI holds both to the same "
              "standard. Curcumin, the yellow pigment in turmeric, changes with variety, soil, climate and "
              "processing, so the word hill or plains does not tell you how much a turmeric has. Cook with "
              "both the same way.",
        te_line="కొండ పసుపు తూర్పు కనుమల కొండల్లో, అరకు చుట్టుపక్కల పండుతుంది; అక్కడి గిరిజన రైతుల్లో "
                "ఎక్కువమంది పసుపు పండిస్తారు. మైదాన పసుపు గుంటూరు లాంటి జిల్లాల్లోని పొలాల్లో పండుతుంది. "
                "రెండింటినీ ఉడకబెట్టి, ఎండబెట్టి, పొడి చేస్తారు; FSSAI ప్రమాణం రెండింటికీ ఒకటే. పసుపుకు "
                "రంగు ఇచ్చే కర్కుమిన్ శాతం పసుపు రకం, నేల, వాతావరణం, తయారీ విధానాన్ని బట్టి మారుతుంది, కాబట్టి \"కొండ\" "
                "లేదా \"మైదానం\" అనే మాట అది ఎంత ఉందో చెప్పదు. రెండింటినీ వంటల్లో ఒకేలా వాడండి.",
        hi_line="पहाड़ी हल्दी पूर्वी घाट की पहाड़ियों में, अरकू के आसपास उगती है, जहाँ के ज़्यादातर आदिवासी किसान "
                "हल्दी उगाते हैं। मैदानी हल्दी गुंटूर जैसे ज़िलों के खेतों में उगती है। दोनों को उबालकर, "
                "सुखाकर पीसा जाता है, और FSSAI का मानक दोनों के लिए एक ही है। हल्दी को पीला रंग देने वाले "
                "करक्यूमिन की मात्रा किस्म, मिट्टी, जलवायु और प्रोसेसिंग से बदलती है, इसलिए सिर्फ़ \"पहाड़ी\" या \"मैदानी\" "
                "शब्द से पता नहीं चलता कि उसमें कितना है। दोनों को खाने में एक ही तरह इस्तेमाल करें।",
        figure=dict(
            packs=["hill-turmeric-powder", "turmeric-powder"],
            label="Our two turmerics",
            caption="Left: hill turmeric from the Araku and Maredumilli hills. Right: turmeric grown in "
                    "Palnadu and Guntur. Both packed in Narasaraopet."),
        packs=["turmeric-powder", "hill-turmeric-powder"],
        packs_label="Our turmeric",
        packs_note="Both packs list one ingredient, turmeric (Curcuma longa), and name where it was grown.",
        sections=[
            ("glance", "At a glance", """            <div class="gd-table-wrap">
              <table class="gd-table">
                <thead>
                  <tr><th></th><th>Hill turmeric<span lang="te">కొండ పసుపు</span><span lang="sa">गिरिहरिद्राचूर्णम्</span></th><th>Plains turmeric<span lang="te">మైదాన పసుపు</span><span lang="sa">हरिद्राचूर्णम्</span></th></tr>
                </thead>
                <tbody>
                  <tr><th>Where it grows</th><td>Hill country, such as the Paderu agency hills of the Eastern Ghats: Araku Valley, Chintapalle and Paderu</td><td>Farmland in districts such as Guntur</td></tr>
                  <tr><th>Who grows it</th><td>Most tribal farmers in the Paderu agency</td><td>Farms in Guntur district, where turmeric is one of the commercial crops, with cotton, chillies and tobacco</td></tr>
                  <tr><th>In the ground</th><td>The old local variety has often been left for 2 to 3 seasons, up to 18 to 24 months; newer varieties such as Roma are dug after one season</td><td>ICAR-IISR's general guide: a well-managed crop is ready in 7 to 9 months, usually dug between January and March</td></tr>
                  <tr><th>After digging</th><td>Boiled and dried by hand, which takes a lot of labour and firewood</td><td>The usual steps: boiled, sun-dried, then polished by hand or by machine</td></tr>
                  <tr><th>FSSAI standard</th><td colspan="2">The same one for both: at least 2% curcuminoids on a dry basis, and added colour is not allowed</td></tr>
                  <tr><th>Our pack says</th><td>Araku and Maredumilli hills. Whole hill turmeric fingers, packed as fine powder</td><td>Grown in Palnadu and Guntur. Sun-dried, stone-ground</td></tr>
                </tbody>
              </table>
            </div>
            <p class="gd-note">The rows above describe each region in general, from the sources at the end of this page. Only the last row is about our packs.</p>"""),
            ("where", "Where each grows", """            <p><strong>Hill turmeric.</strong> ICAR-IISR's report on the Paderu agency, the tribal hill country of the Eastern Ghats that takes in Araku Valley, Chintapalle and Paderu, says turmeric is grown there by most tribal farmers.</p>
            <p><strong>Plains turmeric.</strong> Guntur district lists turmeric among its commercial crops, with cotton, chillies and tobacco. Duggirala, in Guntur, has a turmeric processing cluster that makes processed turmeric and turmeric powder. In 2022, Guntur district was divided into three districts: Guntur, Palnadu and Bapatla.</p>
            <p>Turmeric can be grown either way: ICAR-IISR says it can be grown rain-fed or irrigated, from sea level up to 1,500 m.</p>
            <p>Our <a href="/hill-turmeric-powder/">hill turmeric</a> comes from the Araku and Maredumilli hills, and our <a href="/turmeric-powder/">turmeric</a> is grown in Palnadu and Guntur. Both are packed in Narasaraopet.</p>"""),
            ("grown", "How each is grown and dried", """            <p><strong>In the hills.</strong> ICAR-IISR's Paderu report says tribal farmers there have grown a local variety called Chayapasupu, or Chintapalle Local, for ages. It has been common practice to leave it in the ground for two or three seasons, up to 18 to 24 months, before digging. From 2011-12, ICAR-IISR and the Horticultural Research Station at Chintapalle tested varieties for the hill zone and brought in Roma and IISR Pragati, which are dug after one season. The report says tribal farmers boil and dry their turmeric by hand, which takes a lot of labour and firewood; the project gave four farmer producer organisations turmeric boilers and polishers.</p>
            <p><strong>The usual steps.</strong> ICAR-IISR's turmeric guide describes how the crop is handled after it is dug:</p>
            <ol class="rcp-steps">
              <li id="step-1">Dig it when the leaves dry and turn light brown to yellowish. A well-managed crop is ready seven to nine months after planting, usually between January and March.</li>
              <li id="step-2">Separate the fingers from the bulbs and boil them within 3 or 4 days of digging, in water until soft: 45 to 60 minutes for fingers and 90 minutes for bulbs. Boiling takes away the raw smell, cuts the drying time and gives an even colour.</li>
              <li id="step-3">Dry them in the sun in layers 5 to 7 cm deep, heaped and covered at night. It may take 10 to 12 days for the moisture to fall below 12%.</li>
              <li id="step-4">Polish off the rough, dull, scaly skin by rubbing, by hand or in a turning drum.</li>
              <li id="step-5">Grind the dried turmeric into powder. FSSAI allows turmeric powder up to 10% moisture.</li>
            </ol>
            <p class="gd-note">Fingers are the side branches of the turmeric rhizome, usually 2.5 to 7.5 cm long; bulbs are the shorter, thicker central rhizome. Our hill turmeric pack says whole hill turmeric fingers, packed as fine powder. Our turmeric pack says sun-dried and stone-ground.</p>"""),
            ("curcumin", "Curcumin, and how they look", """            <p>Curcumin is the yellow pigment in turmeric, ICAR-IISR says. FSSAI measures a turmeric powder's colouring power as its curcuminoid content, and asks for at least 2% on a dry basis. That standard is the same for hill and plains turmeric.</p>
            <p>Curcumin changes from one turmeric to the next:</p>
            <ul class="rcp-bullets">
              <li><strong>Variety.</strong> ICAR-IISR's 2022 turmeric guide lists its own varieties from 4.3% curcumin (Suvarna) to 6.5% (IISR Prabha).</li>
              <li><strong>Soil and climate.</strong> ICAR-IISR notes that turmeric from different regions differs in quality because of soil, climate and farming practice. Its Paderu report calls curcumin content highly sensitive to changes in the growing environment.</li>
              <li><strong>Processing.</strong> Handling and processing after harvest add to the differences, and boiling too long or too short affects the quality of the dried turmeric.</li>
            </ul>
            <p class="gd-note">So the word hill or plains on a pack does not tell you a turmeric's curcumin content. A food testing lab can measure the curcuminoid content of a batch.</p>
            <p><strong>How they look.</strong> Colour varies too. ICAR-IISR describes its varieties' rhizomes as ranging from reddish yellow to deep orange. Processing counts as well: boiling evens out the colour, drying in too thin a layer can spoil it, and polishing by hand leaves a rough, dull surface.</p>"""),
            ("cook", "Cooking with each, and keeping it", """            <ul class="rcp-bullets">
              <li>Use either one wherever you use turmeric: dal, sambar, rasam, curries and pulihora.</li>
              <li>Add it on a low flame so it does not burn.</li>
              <li>To swap one for the other, start with the amount you usually use and adjust to taste.</li>
              <li>Try either one in <a href="/recipes/pasupu-annam/">pasupu annam</a>, <a href="/recipes/nimmakaya-pulihora/">nimmakaya pulihora</a>, <a href="/recipes/tomato-pappu/">tomato pappu</a> or <a href="/recipes/pasupu-paalu/">pasupu paalu</a>.</li>
            </ul>
            <p><strong>Keeping it well.</strong></p>
            <ul class="rcp-bullets">
              <li>Keep the pack zipped shut, or move the powder to a dry, airtight jar.</li>
              <li>Use a dry spoon every time.</li>
              <li>Store it in a cool, dry place, away from light.</li>
              <li>Use it within the best-before date on the pack.</li>
            </ul>"""),
            ("compare", "How to compare two turmerics fairly", """            <ol class="rcp-steps">
              <li id="cmp-1">Compare powder with powder. FSSAI allows whole turmeric up to 12% moisture and powder up to 10%, so the two are held to different limits.</li>
              <li id="cmp-2">Read both packs: where it was grown, the batch or lot number, the best-before date and the FSSAI licence or registration number. Note the batch numbers, so you know which lots you compared.</li>
              <li id="cmp-3">Do the water check on both, side by side, with the same amount in the same kind of glass. The steps are in <a href="/learn/turmeric-adulteration-test/">how to check turmeric powder at home</a>.</li>
              <li id="cmp-4">Cook the same dish with each, with the same amount, and compare the colour and taste.</li>
              <li id="cmp-5">Do not judge curcumin by colour alone. A brighter yellow is not a measurement; a food testing lab can measure curcuminoid content.</li>
            </ol>"""),
            ("telugu", "తెలుగులో: తేడా ఏమిటి?", """            <div class="gd-te" lang="te">
              <p><strong>కొండ పసుపు</strong> <span lang="sa">गिरिहरिद्राचूर्णम्</span> · <strong>మైదాన పసుపు</strong> <span lang="sa">हरिद्राचूर्णम्</span></p>
              <p>కొండ పసుపు అంటే కొండ ప్రాంతాల్లో పండే పసుపు. తూర్పు కనుమల్లోని పాడేరు ఏజెన్సీలో (అరకు లోయ, చింతపల్లి, పాడేరు) గిరిజన రైతుల్లో ఎక్కువమంది పసుపు పండిస్తారు. అక్కడి రైతులు చాలా కాలంగా ఛాయ పసుపు (చింతపల్లి లోకల్) అనే పాత రకాన్ని పండిస్తున్నారు. దాన్ని రెండు మూడు సీజన్లు, 18 నుంచి 24 నెలల వరకు, తవ్వకుండా భూమిలోనే ఉంచడం అక్కడ మామూలు. 2011-12 నుంచి ICAR-IISR, చింతపల్లి ఉద్యాన పరిశోధన స్థానం రెండూ కలిసి కొండ ప్రాంతానికి తగిన రకాలను పరీక్షించి, రోమా, IISR ప్రగతి అనే కొత్త రకాలను ప్రవేశపెట్టాయి; ఇవి ఒక్క సీజన్‌లోనే తవ్వకానికి వస్తాయి.</p>
              <p>మైదాన ప్రాంతాల పసుపు గుంటూరు లాంటి జిల్లాల్లో పండుతుంది. గుంటూరు జిల్లాలో పత్తి, మిరప, పొగాకుతో పాటు పసుపు కూడా ఒక వాణిజ్య పంట. గుంటూరు జిల్లా దుగ్గిరాలలో పసుపు ప్రాసెసింగ్ క్లస్టర్ ఉంది. 2022లో గుంటూరు జిల్లాను గుంటూరు, పల్నాడు, బాపట్ల అనే మూడు జిల్లాలుగా విభజించారు.</p>
              <p>తవ్విన పసుపు కొమ్ములను, దుంపలను వేరు చేసి, మెత్తబడే వరకు నీటిలో ఉడకబెడతారు. తర్వాత 10 నుంచి 12 రోజులు ఎండలో ఆరబెట్టి, పాలిష్ చేసి, పొడి చేస్తారు. ఉడకబెట్టడం వల్ల పచ్చి వాసన పోతుంది, త్వరగా ఆరుతుంది, రంగు అంతటా ఒకేలా వస్తుంది. పాడేరు ఏజెన్సీలో గిరిజన రైతులు ఉడకబెట్టడం, ఆరబెట్టడం చేతితోనే చేస్తారు; దానికి శ్రమ, కట్టెలు ఎక్కువగా పడతాయి.</p>
              <p>FSSAI ప్రమాణం ప్రకారం పసుపు పొడిలో తేమ లేని బరువు లెక్కన కర్కుమినాయిడ్లు కనీసం 2% ఉండాలి, ఏ రంగూ కలపకూడదు, తేమ 10% మించకూడదు. ఈ ప్రమాణం కొండ పసుపుకు, మైదాన పసుపుకు ఒకటే.</p>
              <p>కర్కుమిన్ పసుపులో ఉండే పసుపు రంగు పదార్థం. దీని శాతం రకం, నేల, వాతావరణం, సాగు, తయారీ పద్ధతులను బట్టి మారుతుంది. ICAR-IISR రకాల్లోనే కర్కుమిన్ 4.3% నుంచి 6.5% వరకు ఉంది. కాబట్టి ప్యాక్ మీద "కొండ" లేదా "మైదానం" అనే మాట కర్కుమిన్ ఎంతో చెప్పదు. రంగును బట్టి మాత్రమే దాన్ని అంచనా వేయకండి; ఒక బ్యాచ్‌లో ఎంత ఉందో ఫుడ్ టెస్టింగ్ ల్యాబ్ కొలవగలదు.</p>
              <ul class="rcp-bullets">
                <li>పసుపు వేసే ప్రతి వంటలో రెండింటినీ వాడొచ్చు: పప్పు, సాంబారు, రసం, కూరలు, పులిహోర.</li>
                <li>మాడిపోకుండా సన్నని మంటపై వేయండి.</li>
                <li>రెండింటినీ పోల్చాలంటే: పొడిని పొడితోనే పోల్చండి. ప్యాక్ మీద పండిన ప్రాంతం, బ్యాచ్ నంబర్, బెస్ట్ బిఫోర్ తేదీ, FSSAI నంబర్ చూడండి. రెండింటికీ పక్కపక్కనే <a href="/learn/turmeric-adulteration-test/">నీటి పరీక్ష</a> చేయండి.</li>
                <li>తడి లేని చెంచా వాడండి, ప్యాక్ జిప్ మూసి ఉంచండి. చల్లని, పొడి చోట, వెలుతురు తగలకుండా ఉంచండి.</li>
              </ul>
              <p>మా కొండ పసుపు అరకు, మారేడుమిల్లి కొండల నుంచి వస్తుంది. మా మైదాన ప్రాంత పసుపు పల్నాడు, గుంటూరులో పండినది. రెండూ నరసరావుపేటలో ప్యాక్ చేసినవి.</p>
            </div>"""),
        ],
        faq=[
            ("What is konda pasupu?",
             "Konda pasupu is Telugu for hill turmeric: turmeric grown in hill country. In Andhra Pradesh it "
             "grows in the Eastern Ghats, for example in the Paderu agency around Araku Valley and "
             "Chintapalle, where most tribal farmers grow turmeric."),
            ("Is hill turmeric different from regular turmeric?",
             "FSSAI holds all turmeric powder to the same standard, wherever it grew. Hill and plains "
             "turmeric can differ in where they grow, the varieties grown, and how they are grown and dried. In "
             "the Paderu hills, for example, an old local variety has often been left in the ground for up to "
             "two years."),
            ("Does hill turmeric have more curcumin?",
             "The word hill alone does not tell you. Curcumin changes with the variety, the soil and climate, "
             "and how the turmeric was boiled and dried. A food testing lab can measure the curcuminoid "
             "content of a batch."),
            ("What are the types of turmeric (haldi) in India?",
             "ICAR-IISR says India grows many turmeric cultivars, mostly known by the name of the place where "
             "they are grown, such as Duggirala, Mydukur, Tekkurpet and Amalapuram. It has also released "
             "improved varieties such as IISR Prabha, IISR Prathibha and IISR Pragati."),
            ("Can I use hill turmeric instead of regular turmeric?",
             "Yes. Use it wherever you use turmeric, start with the amount you usually use, and add it on a "
             "low flame so it does not burn."),
        ],
        sources=[
            ("FSSAI: Food Products Standards regulations, chapter 2.9 (Version 4, 01.08.2025), "
             "2.9.18 Turmeric (Haldi)",
             "https://www.fssai.gov.in/upload/uploadfiles/files/Chapter%202_9_Salt_Spices_Condiments%20and%20related%20products.pdf"),
            ("ICAR-Indian Institute of Spices Research: Turmeric, extension pamphlet (March 2022), on the "
             "Spices Board India website",
             "https://indianspices.com/sites/default/files/185.%20Institute%20Publication-Turmeric%20Extension%20Pamphlet%20-%20March%202022.pdf"),
            ("ICAR-Indian Institute of Spices Research: Spices Varieties of ICAR-IISR (2022), preface",
             "https://spices.res.in/sites/default/files/IISR%20Varieties-Booklet%20-%20Final.pdf"),
            ("ICAR-Indian Institute of Spices Research: Value chain model for promotion of spice farming "
             "systems in Paderu tribal agency area, Visakhapatnam",
             "https://spices.res.in/storage/app/public/pdfs/GENERAL/17ENG.pdf"),
            ("Guntur district, Government of Andhra Pradesh: about the district",
             "https://guntur.ap.gov.in/about-district/"),
        ],
    ),
    dict(
        slug="chilli-powder-adulteration-test",
        name="How to check chilli powder at home",
        short="How to check chilli powder at home",
        names='<span lang="te">సన్నం కారం</span> · <span lang="te">తేజ కారం</span> · '
              '<span lang="hi">सन्नम मिर्च पाउडर</span> · <span lang="hi">तेजा मिर्च पाउडर</span> · '
              '<span lang="sa">सन्नम-रक्तमरिचचूर्णम्</span> · <span lang="sa">तेजा-रक्तमरिचचूर्णम्</span> · '
              'Kaaram · Lal mirch',
        eyebrow="Guide · chilli powder",
        title="Chilli Powder Adulteration Test at Home (Kaaram) · కారం కల్తీ | 1acrefarms",
        desc="How to check chilli powder at home: the water glass, rub and iodine tests, what they miss, and when you need a lab.",
        published="2026-11-09",
        tile_line="The water glass, the rub test, the iodine test, and when you need a lab. With a Telugu section.",
        intro=[
            "FSSAI's standard says chilli powder must be dry and free from dirt, added colouring matter, "
            "flavouring matter and mineral oil. Its testing manual has methods for finding brick powder, "
            "added starch, added colour, colours that dissolve in oil, and the dyes Sudan III and "
            "Rhodamine B.",
            "Some of this you can check in your kitchen with a glass of water, your fingers and a few drops "
            "of iodine. Some, like Sudan dyes, only a lab can find. This guide covers both. Try the checks "
            "on any chilli powder you buy.",
        ],
        quick="Sprinkle a teaspoon of chilli powder on a glass of water and do not stir. Colour streaks "
              "running down at once point to added colour, and bits still floating after the powder sinks "
              "point to sawdust or bran. Rub the sediment: grit points to brick powder or sand, a soapy feel "
              "to soapstone. Iodine turning the powder blue points to added starch. Dyes such as Sudan I do "
              "not show in water; for those, use a lab.",
        te_line="ఒక గ్లాసు నీటిపై చెంచా కారం చల్లి, కలపకుండా ఉంచండి. వెంటనే రంగు గీతలు కిందికి దిగితే రంగు "
                "కలిపి ఉండొచ్చు. పొడి అడుగుకు చేరాక కూడా పైన తేలేవి రంపపు పొట్టు లేదా తవుడు కావచ్చు. "
                "అడుగున మిగిలినదాన్ని వేళ్లతో రుద్దండి: గరుకుగా ఉంటే ఇటుక పొడి లేదా ఇసుక కావచ్చు, సబ్బులా "
                "నునుపుగా ఉంటే బలపం రాయి కావచ్చు. అయోడిన్ చుక్కలతో నీలం రంగు వస్తే పిండిపదార్థం కలిపి "
                "ఉండొచ్చు. సూడాన్ I వంటి రంగులు నీటి పరీక్షలో కనిపించవు; వాటికి ల్యాబ్ పరీక్ష కావాలి.",
        hi_line="एक गिलास पानी पर एक चम्मच लाल मिर्च पाउडर छिड़कें और बिना हिलाए छोड़ दें। अगर तुरंत रंग की "
                "धारियाँ नीचे उतरें, तो रंग मिलाया गया हो सकता है। पाउडर बैठने के बाद भी ऊपर तैरते कण बुरादा "
                "या चोकर हो सकते हैं। तली में बचे हिस्से को उँगलियों से रगड़ें: किरकिरा लगे तो ईंट का चूरा या "
                "रेत, साबुन जैसा चिकना लगे तो सोपस्टोन हो सकता है। आयोडीन की बूँदों से नीला रंग आए तो स्टार्च "
                "मिलाया गया हो सकता है। सूडान I जैसे रंग पानी की जाँच में नहीं दिखते, उनके लिए लैब टेस्ट ज़रूरी है।",
        figure=dict(
            packs=["sannam-chilli-powder", "teja-chilli-powder"],
            label="Our two chilli powders",
            caption="Left: Sannam chilli powder. Right: Teja chilli powder. Both from chillies grown in "
                    "Palnadu and Guntur, sun-dried and packed in Narasaraopet."),
        packs=["sannam-chilli-powder", "teja-chilli-powder"],
        packs_label="Our chilli powder",
        packs_note="Both are grown in Palnadu and Guntur and packed in Narasaraopet.",
        sections=[
            ("what", "What FSSAI checks chilli powder for", """            <dl class="gd-dl">
              <dt>Added colour</dt>
              <dd>FSSAI's chilli powder standard does not allow added colouring matter. FSSAI's tests look for colours that dissolve in water, colours that dissolve in oil, and the dyes Sudan III and Rhodamine B.</dd>
              <dt>Sudan dyes</dt>
              <dd>Sudan I is used to colour oils, fats, waxes, and shoe and floor polish. The Indian Standard on quick tests for adulterants says Sudan III, much used in wax polishes, has been used to make chilli pods shine, and so finds its way into chilli powder.</dd>
              <dt>Brick powder, sand, salt, talc and soapstone</dt>
              <dd>FSSAI's household tests list these for chilli powder. The Indian Standard says brick powder is mixed in to increase bulk.</dd>
              <dt>Starch</dt>
              <dd>FSSAI's manual tests powdered spices other than turmeric for added starch. The Indian Standard notes that colour is also added to chilli powder to hide added starch.</dd>
              <dt>Sawdust and bran</dt>
              <dd>Both float on water, which is how FSSAI's household tests spot them.</dd>
            </dl>"""),
            ("water-check", "Check 1: the water glass and the rub test", """            <ol class="rcp-steps">
              <li id="step-1">Fill a clear glass with water at room temperature.</li>
              <li id="step-2">Sprinkle one teaspoon of chilli powder on top. Do not stir.</li>
              <li id="step-3">Watch the first minute. Look for coloured streaks running down from the powder.</li>
              <li id="step-4">Leave it until most of the powder has sunk. Look at the surface for bits still floating.</li>
              <li id="step-5">Pour off most of the water and rub the sediment at the bottom between your fingers.</li>
            </ol>
            <div class="gd-table-wrap">
              <table class="gd-table">
                <thead>
                  <tr><th>What you see or feel</th><th>What it can point to</th></tr>
                </thead>
                <tbody>
                  <tr><th>Colour streaks running down at once</th><td>Added colour that dissolves in water</td></tr>
                  <tr><th>Bits still floating after the powder sinks</th><td>Sawdust or bran</td></tr>
                  <tr><th>Sediment that feels gritty</th><td>Brick powder or sand</td></tr>
                  <tr><th>White sediment that feels soapy and smooth</th><td>Soapstone</td></tr>
                </tbody>
              </table>
            </div>
            <div class="gd-results">
              <div class="gd-result">
                <p class="gd-result-head">None of these</p>
                <p>No sign of what this check can find.</p>
              </div>
              <div class="gd-result gd-result-warn">
                <p class="gd-result-head">Any one of these</p>
                <p>Possible adulteration. Stop using that batch and get it tested.</p>
              </div>
            </div>
            <p><strong>Why it works.</strong> Colours that dissolve in water leave the powder and run down as streaks. Brick powder is heavy and settles to the bottom, while sawdust and bran float.</p>
            <p><strong>What it misses.</strong> Dyes that do not dissolve in water stay in the powder. Sudan I is one: it does not dissolve in water, and it is used to colour oils, fats and waxes. Chilli powder coloured with such dyes can pass this check. Only a lab test can rule them out.</p>
            <p class="gd-note">Wash your hands after the rub test, before you touch your eyes.</p>"""),
            ("iodine", "Check 2: the iodine test for starch", """            <p>FSSAI's manual uses the iodine test for powdered spices other than turmeric, so chilli powder can take it. <a href="/learn/turmeric-adulteration-test/">Our turmeric guide</a> explains why turmeric is left out.</p>
            <ol class="rcp-steps">
              <li id="iodine-1">Put half a teaspoon of chilli powder on a white saucer.</li>
              <li id="iodine-2">Add a few drops of tincture of iodine from a chemist.</li>
              <li id="iodine-3">Look at the colour where the drops land.</li>
              <li id="iodine-4">Throw that powder away afterwards.</li>
            </ol>
            <div class="gd-results">
              <div class="gd-result">
                <p class="gd-result-head">No blue colour</p>
                <p>No sign of added starch.</p>
              </div>
              <div class="gd-result gd-result-warn">
                <p class="gd-result-head">A blue colour</p>
                <p>Points to added starch. Stop using that batch and get it tested. On red powder a faint change is hard to judge, so if you are not sure, let a lab decide.</p>
              </div>
            </div>
            <p><strong>Why it works.</strong> Iodine turns blue when it meets starch.</p>"""),
            ("lab", "Leave these to a lab", """            <div class="gd-skip">
              <h3>Acid and solvent tests at home</h3>
              <p>The methods in FSSAI's manual for brick powder, added colour, oil-soluble colours, Sudan III and Rhodamine B in chilli powder use strong acids and solvents such as chloroform, petroleum ether, hexane and acetone. The acids can cause burns, and several of the solvents catch fire easily. They belong in a lab, not a kitchen.</p>
            </div>
            <p>For a sure answer, send a sample to a NABL-accredited food testing lab. Ask it to test for added colours, including Sudan dyes, and against FSSAI's chilli powder standard. Its limits include moisture up to 11%, total ash up to 8%, and ash insoluble in dilute hydrochloric acid up to 1.3%, all by weight, with both ash limits on a dry basis. Keep the powder in its sealed pack or a clean sealed bag, and note the batch number printed on the pack.</p>"""),
            ("pack", "Read the pack before you buy", """            <ul class="rcp-bullets">
              <li>An FSSAI licence or registration number.</li>
              <li>The name and address of whoever made or packed it.</li>
              <li>Net quantity, a batch or lot number, and a best-before date.</li>
              <li>The ingredients. FSSAI allows up to 2% edible vegetable oil by weight in chilli powder, but only if the label says which oil and how much.</li>
              <li>Where it was grown, and the chilli variety if named. Our <a href="/sannam-chilli-powder/">Sannam</a> and <a href="/teja-chilli-powder/">Teja</a> packs say Palnadu and Guntur.</li>
            </ul>"""),
            ("store", "Keep it well", """            <ul class="rcp-bullets">
              <li>Keep the pack zipped shut, or move the powder to a dry, airtight jar.</li>
              <li>Use a dry spoon, and keep the jar away from steam from the stove.</li>
              <li>Keep it in a cool, dry place, out of direct sunlight.</li>
              <li>Use it within the best-before date on the pack, in dishes such as <a href="/recipes/vellulli-kaaram/">vellulli kaaram</a>, <a href="/recipes/gongura-pachadi/">gongura pachadi</a> or <a href="/recipes/tomato-pachadi/">tomato pachadi</a>.</li>
            </ul>"""),
            ("telugu", "తెలుగులో: ఇంట్లోనే కల్తీ పరీక్ష", """            <div class="gd-te" lang="te">
              <p>FSSAI ప్రమాణం ప్రకారం కారం ఎండి ఉండాలి; అందులో మట్టి, అదనంగా కలిపిన రంగు, రుచి కోసం కలిపే పదార్థాలు, మినరల్ ఆయిల్ ఉండకూడదు. FSSAI పరీక్షలు కారంలో వెతికే కల్తీలు: ఇటుక పొడి, ఇసుక, ఉప్పు, టాల్క్, బలపం రాయి, రంపపు పొట్టు, తవుడు, పిండిపదార్థం, రంగులు.</p>
              <ul class="rcp-bullets">
                <li>నీటి గ్లాసు పరీక్ష: ఒక గ్లాసు నీటిపై చెంచా కారం చల్లండి, కలపకండి. వెంటనే రంగు గీతలు కిందికి దిగితే, నీటిలో కరిగే రంగు కలిపి ఉండొచ్చు.</li>
                <li>పొడి అడుగుకు చేరాక కూడా పైన ఏదైనా తేలుతూ ఉంటే, అది రంపపు పొట్టు లేదా తవుడు కావచ్చు.</li>
                <li>రుద్దే పరీక్ష: చాలావరకు నీళ్లు ఒంపేసి, అడుగున మిగిలినదాన్ని వేళ్లతో రుద్దండి. గరుకుగా తగిలితే ఇటుక పొడి లేదా ఇసుక కావచ్చు; తెల్లగా, సబ్బులా నునుపుగా ఉంటే బలపం రాయి కావచ్చు. తర్వాత, కళ్లు ముట్టుకునే ముందు చేతులు కడుక్కోండి.</li>
                <li>అయోడిన్ పరీక్ష: తెల్లని సాసర్‌లో అర చెంచా కారం వేసి, కొన్ని చుక్కల టింక్చర్ అయోడిన్ వేయండి. నీలం రంగు వస్తే పిండిపదార్థం కలిపి ఉండొచ్చు. FSSAI మాన్యువల్ ఈ పరీక్షను పసుపు తప్ప మిగతా మసాలా పొడులకు వాడుతుంది; కారం వాటిలో ఒకటి. పరీక్ష తర్వాత ఆ పొడిని పారేయండి.</li>
                <li>సూడాన్ I వంటి రంగులు నీటిలో కరగవు, కాబట్టి నీటి పరీక్షలో కనిపించవు. వాటికి ల్యాబ్ పరీక్ష కావాలి. ఆమ్లాలు, ద్రావకాలతో చేసే పరీక్షలు ఇంట్లో చేయకండి. కచ్చితమైన సమాధానం కోసం NABL గుర్తింపు ఉన్న ఫుడ్ టెస్టింగ్ ల్యాబ్‌కు శాంపిల్ పంపండి.</li>
                <li>కొనేముందు ప్యాక్‌పై FSSAI నంబర్, తయారు చేసినవారి లేదా ప్యాక్ చేసినవారి పేరు, చిరునామా, నికర బరువు, బ్యాచ్ నంబర్, బెస్ట్-బిఫోర్ తేదీ చూడండి. FSSAI కారంలో బరువులో 2% వరకు వంట నూనె కలపడానికి అనుమతిస్తుంది, కానీ ఏ నూనె, ఎంత అనేది ప్యాక్‌పై రాసి ఉండాలి.</li>
                <li>ప్యాక్‌ను జిప్ మూసి, చల్లని పొడి చోట, ఎండ తగలకుండా ఉంచండి. తడి లేని చెంచాతో వాడండి.</li>
              </ul>
            </div>"""),
        ],
        faq=[
            ("How do I check chilli powder for brick powder at home?",
             "Put a teaspoon of chilli powder in a glass of water and let it settle. Pour off most of the "
             "water and rub the sediment between your fingers: grit points to brick powder or sand, and a "
             "white residue that feels soapy and smooth points to soapstone."),
            ("Can the water test detect Sudan dye in chilli powder?",
             "No. Sudan I does not dissolve in water, so it cannot run out as streaks. FSSAI's manual tests "
             "for Sudan III and for oil-soluble colours with solvents such as hexane and petroleum ether, so "
             "those tests need a lab."),
            ("Does the iodine test work on chilli powder?",
             "Yes. FSSAI's manual uses the iodine test for powdered spices other than turmeric, and chilli "
             "powder is one of them. A blue colour points to added starch."),
            ("Is bright red chilli powder a sign of adulteration?",
             "Colour alone does not tell you. The water check looks for colour that leaves the powder and "
             "runs down as streaks, not for how red the powder looks, and a lab can test for added colours."),
            ("What should I do if a check looks wrong?",
             "Stop using that batch and keep the pack. Contact the seller with the batch number, or send a "
             "sample to a NABL-accredited food testing lab for a sure answer."),
        ],
        sources=[
            ("FSSAI: Food Products Standards regulations, chapter 2.9 (Version 4, 01.08.2025), 2.9.3 "
             "Chillies and Capsicum (Lal Mirchi) powder",
             "https://www.fssai.gov.in/upload/uploadfiles/files/Chapter%202_9_Salt_Spices_Condiments%20and%20related%20products.pdf"),
            ("FSSAI (Eat Right India): DART, Detect Adulteration with Rapid Test, household and sensory tests",
             "https://eatrightindia.gov.in/dart/"),
            ("FSSAI: Manual of Methods for testing common adulterants (2019), section IV, Spices and condiments",
             "https://fssai.gov.in/upload/uploadfiles/files/Manual_Methods_Testing_Adulterants_18_10_2019.pdf"),
            ("BIS: IS 15642 (Parts 1 and 2): 2006, Quick methods for detection of adulterants/contaminants "
             "in common food products",
             "https://law.resource.org/pub/in/bis/S06/is.15642.1-2.2006.pdf"),
            ("PubChem (NCBI) compound record: Sudan I, solubility and uses",
             "https://pubchem.ncbi.nlm.nih.gov/compound/13297"),
        ],
    ),
    dict(
        slug="sannam-vs-teja-chilli",
        name="Sannam or Teja chilli powder: which to use",
        short="Sannam or Teja chilli powder",
        names='<span lang="te">సన్నం కారం</span> · <span lang="te">తేజ కారం</span> · '
              '<span lang="hi">सन्नम मिर्च पाउडर</span> · <span lang="hi">तेजा मिर्च पाउडर</span> · '
              '<span lang="sa">सन्नम-रक्तमरिचचूर्णम्</span> · <span lang="sa">तेजा-रक्तमरिचचूर्णम्</span> · '
              'Sannam Kaaram · Teja Kaaram',
        eyebrow="Guide · chilli",
        title="Sannam vs Teja Chilli Powder (S4 vs S17) · సన్నం కారం, తేజ కారం | 1acrefarms",
        desc="Sannam (S4) vs Teja (S17) chilli powder: what each is, heat and colour, the Guntur chilli yard, which to use, and storage.",
        published="2026-11-14",
        modified="2027-01-01",  # chilli powder amounts for 12 dishes
        tile_line="What S4 and S17 mean, how heat and colour are measured, and which to use where. "
                  "With a Telugu section.",
        intro=[
            "Sannam and Teja are two chilli types grown around Guntur and sold at the Guntur Mirchi "
            "Yard, Asia's largest dried red chilli market. Sannam is Telugu for thin, and the chilli is "
            "traded as the S4 type. Teja, also known as S17, is a hybrid.",
            "Both go into curries, chutneys, podis and pickles. Of our two packs, Teja is the one marked "
            "extra hot. Here is what each one is, how heat and colour are measured, which to use where, "
            "and how to keep the powder. There is a full Telugu section further down.",
        ],
        quick="Sannam is Telugu for thin, and the chilli is traded as the S4 type; Teja (S17) is a hybrid. "
              "Both are grown around Guntur and sold at its Mirchi Yard. Use Sannam chilli powder for "
              "everyday curries, pulusu, pappu and tomato pachadi. Use Teja when you want a dish extra hot, "
              "as in kodi vepudu or gongura pachadi; our Teja pack is marked extra hot, so start with less. "
              "Keep both airtight, dry and out of the light.",
        te_line="సన్నం అంటే సన్నని అని; ఈ మిరపను వ్యాపారంలో S4 రకంగా అమ్ముతారు. తేజ (S17) ఒక హైబ్రిడ్ "
                "రకం. రెండూ గుంటూరు ప్రాంతంలో పండుతాయి, గుంటూరు మిర్చి యార్డులో అమ్ముతారు. రోజువారీ "
                "కూరలు, పులుసు, పప్పు, టమాటా పచ్చడికి సన్నం కారం; కోడి వేపుడు, గోంగూర పచ్చడి లాంటి "
                "ఘాటు ఎక్కువ కావాల్సిన వంటలకు తేజ కారం. మా తేజ ప్యాక్ మీద ఎక్స్‌ట్రా హాట్ అని ఉంది, "
                "కాబట్టి కొంచెం తక్కువతో మొదలుపెట్టండి. రెండు కారం పొడులనూ గాలి చొరబడని డబ్బాలో, తేమ, "
                "వెలుతురు తగలకుండా ఉంచండి.",
        hi_line="तेलुगु में सन्नम का अर्थ है पतला; व्यापार में यह मिर्च S4 टाइप के नाम से बिकती है। तेजा "
                "(S17) एक हाइब्रिड किस्म है। दोनों गुंटूर के आसपास उगती हैं और गुंटूर मिर्ची यार्ड में बिकती "
                "हैं। रोज़ की करी, पुलुसु, दाल और टमाटर की चटनी के लिए सन्नम मिर्च पाउडर; कोडी वेपुडु "
                "(चिकन फ्राई) और गोंगुरा चटनी जैसे ज़्यादा तीखे व्यंजनों के लिए तेजा मिर्च पाउडर। हमारे "
                "तेजा पैक पर एक्स्ट्रा हॉट लिखा है, इसलिए कम मात्रा से शुरू करें। दोनों को हवाबंद डिब्बे "
                "में, नमी और रोशनी से दूर रखें।",
        figure=dict(
            packs=["sannam-chilli-powder", "teja-chilli-powder"],
            label="Our two chilli powders",
            caption="Left: Sannam chilli powder, from whole sun-dried Sannam chillies, packed as fine "
                    "powder. Right: Teja chilli powder, extra hot, sun-dried and stone-ground. Both grown "
                    "in Palnadu and Guntur and packed in Narasaraopet."),
        packs=["sannam-chilli-powder", "teja-chilli-powder"],
        packs_label="Our chilli powder",
        packs_note="Both are grown in Palnadu and Guntur and packed in Narasaraopet.",
        sections=[
            ("glance", "At a glance", """            <div class="gd-table-wrap">
              <table class="gd-table">
                <thead>
                  <tr><th></th><th>Sannam chilli<span lang="te">సన్నం కారం</span><span lang="sa">सन्नम-रक्तमरिचचूर्णम्</span></th><th>Teja chilli<span lang="te">తేజ కారం</span><span lang="sa">तेजा-रक्तमरिचचूर्णम्</span></th></tr>
                </thead>
                <tbody>
                  <tr><th>What it is</th><td>A chilli type; sannam is Telugu for thin</td><td>A hybrid chilli</td></tr>
                  <tr><th>Trade name</th><td>S4. A variety called 334 is also listed as Sannam S4</td><td>S17, also written S-17</td></tr>
                  <tr><th>Grown in</th><td>Guntur, Warangal and Khammam districts, says Spices Board</td><td>Guntur district, among its hybrids</td></tr>
                  <tr><th>Heat</th><td>Hot, says Spices Board; capsaicin 0.226%</td><td>Second hottest extract of 19 varieties in a 2020 lab study</td></tr>
                  <tr><th>Colour</th><td>Red; ASTA colour value 32.11, says Spices Board</td><td>No figure in the Spices Board list</td></tr>
                  <tr><th>Traded at</th><td>The Guntur Mirchi Yard</td><td>The Guntur Mirchi Yard</td></tr>
                  <tr><th>Our pack</th><td><a href="/sannam-chilli-powder/">Whole sun-dried chillies, packed as fine powder</a></td><td><a href="/teja-chilli-powder/">Extra hot, sun-dried, stone-ground</a></td></tr>
                  <tr><th>Try it in</th><td>Tomato pappu, tomato pachadi, gutti vankaya kura, pulusu</td><td>Kodi vepudu, gongura pachadi, vellulli kaaram</td></tr>
                </tbody>
              </table>
            </div>"""),
            ("what", "What Sannam and Teja are", """            <dl class="gd-dl">
              <dt>Sannam (S4)</dt>
              <dd>Sannam is Telugu for thin, and Sannam chilli is traded as the S4 type. In a 2020 study of chillies from the Guntur Mirchi Yard, a variety called 334 is listed as Sannam S4. Spices Board's list of Indian chilli varieties has a Sannam S4 entry for chillies grown in Guntur, Warangal and Khammam districts, harvested from December to May.</dd>
              <dt>Teja (S17)</dt>
              <dd>A hybrid chilli, also known as S17. In Guntur district, hybrids such as Teja cover 60% of the chilli area, and open-pollinated varieties the other 40%, says the district's One District One Product page.</dd>
              <dt>Where they are traded</dt>
              <dd>The Guntur Mirchi Yard, about 5 km from the centre of Guntur, is known as Asia's biggest chilli market yard, and it influences chilli prices in India and abroad.</dd>
            </dl>"""),
            ("heat", "Heat and colour: how they are measured", """            <p><strong>Heat</strong> comes mainly from capsaicin and related compounds called capsaicinoids, and is measured in Scoville heat units (SHU).</p>
            <p><strong>Colour</strong> is measured in ASTA units, by a method of the American Spice Trade Association that measures the colour that can be extracted from the chilli. The higher the value, the brighter or richer the red. The red comes from pigments called carotenoids, such as capsanthin and capsorubin.</p>
            <p><strong>Sannam.</strong> Spices Board's entry for the Sannam S4 type grown in Guntur, Warangal and Khammam describes it as thick-skinned, hot and red, with an ASTA colour value of 32.11 and capsaicin of 0.226%.</p>
            <p><strong>Teja.</strong> Teja is not in that list. In a 2020 lab study of 19 chilli varieties collected at the Guntur Mirchi Yard, Teja (S-17) gave the second hottest concentrated extract of the 19, and a hotter one than 334 (Sannam S4).</p>
            <p class="gd-note">We give no Scoville number for either chilli: that study measured extracts made from the chillies, not chilli powder, and Spices Board gives capsaicin as a percentage. Colour also changes with how the powder is packed and stored.</p>"""),
            ("which", "Which one to use", """            <p>This is how our recipes use them:</p>
            <ul class="rcp-bullets">
              <li>Vegetable curries and pulusu: Sannam. Try <a href="/recipes/gutti-vankaya-kura/">gutti vankaya kura</a>, <a href="/recipes/guddu-pulusu/">kodi guddu pulusu</a> or <a href="/recipes/chepala-pulusu/">chepala pulusu</a>.</li>
              <li>Pappu and tomato pachadi: Sannam, as in <a href="/recipes/tomato-pappu/">tomato pappu</a> and <a href="/recipes/tomato-pachadi/">tomato pachadi</a>.</li>
              <li>Fry dishes: Teja, as in <a href="/recipes/kodi-vepudu/">kodi vepudu</a>.</li>
              <li>Chicken, mutton and prawn curries: Teja, as in <a href="/recipes/andhra-kodi-kura/">Andhra kodi kura</a>, <a href="/recipes/gongura-mamsam/">gongura mamsam</a> and <a href="/recipes/royyala-iguru/">royyala iguru</a>.</li>
              <li>Gongura pachadi and podis: Teja, as in <a href="/recipes/gongura-pachadi/">gongura pachadi</a> and <a href="/recipes/vellulli-kaaram/">vellulli kaaram</a>.</li>
              <li>Snacks: Sannam, as in <a href="/recipes/jeedipappu-pakodi/">jeedipappu pakodi</a>.</li>
              <li>Pickles: either. Both packs list pickles among their uses.</li>
            </ul>"""),
            ("amounts", "How much chilli powder for each dish", chilli_amounts()),
            ("swap", "Swapping and mixing", """            <p>To use Teja where a recipe asks for Sannam, start with less, taste, and add more. Our Teja pack is marked extra hot. Going the other way, add Sannam a little at a time until the heat suits you.</p>
            <p>To turn up the heat in a dish made with Sannam, mix in a little Teja.</p>
            <p>Add either powder to hot oil on a low flame, so it does not burn.</p>"""),
            ("store", "Keeping it well", """            <ul class="rcp-bullets">
              <li>Keep the pack zipped shut, or move the powder to a dry, airtight jar. Air slowly breaks down the red pigments, so the colour fades.</li>
              <li>Keep it out of the light, which speeds up that loss.</li>
              <li>Keep it away from the stove. Warmth speeds it up too.</li>
              <li>Use a dry spoon. Damp powder can grow mould.</li>
              <li>Use it within the best-before date on the pack.</li>
            </ul>"""),
            ("telugu", "తెలుగులో: ఏ కారం పొడి దేనికి?", """            <div class="gd-te" lang="te">
              <p>సన్నం, తేజ రెండూ గుంటూరు ప్రాంతంలో పండే మిరప రకాలు. సన్నం అంటే సన్నని అని అర్థం; ఈ మిరపను వ్యాపారంలో S4 రకంగా అమ్ముతారు. 2020 నాటి ఒక అధ్యయనంలో 334 అనే రకాన్ని సన్నం S4గా చూపారు. తేజ ఒక హైబ్రిడ్ రకం; దీన్ని S17 అని కూడా అంటారు. గుంటూరు జిల్లాలో మిరప సాగులో 60% విస్తీర్ణం తేజ లాంటి హైబ్రిడ్ రకాలదే. రెండూ గుంటూరు మిర్చి యార్డులో అమ్ముడవుతాయి; ఆసియాలోనే అతిపెద్ద మిరప మార్కెట్‌గా ఈ యార్డుకు పేరుంది.</p>
              <p>స్పైసెస్ బోర్డు జాబితా ప్రకారం గుంటూరు, వరంగల్, ఖమ్మం జిల్లాల్లో పండే సన్నం S4 రకం మందమైన తొక్కతో, ఘాటుగా, ఎర్రగా ఉంటుంది. 2020లో గుంటూరు మిర్చి యార్డు నుంచి తీసుకున్న 19 మిరప రకాలపై చేసిన ఒక ల్యాబ్ అధ్యయనంలో, తేజ (S17) నుంచి తీసిన సారం ఘాటులో రెండో స్థానంలో నిలిచింది; 334 (సన్నం S4) సారం కంటే ఘాటుగా ఉంది.</p>
              <ul class="rcp-bullets">
                <li>రోజువారీ కూరలు, పులుసు, పప్పు, టమాటా పచ్చడికి: సన్నం కారం.</li>
                <li>కోడి వేపుడు, గోంగూర పచ్చడి, వెల్లుల్లి కారం లాంటి ఘాటైన వంటకాలకు: తేజ కారం.</li>
                <li>ఊరగాయలకు రెండూ వాడొచ్చు.</li>
                <li>సన్నం బదులు తేజ వాడితే, కొంచెం తక్కువతో మొదలుపెట్టి, రుచి చూసి పెంచండి. మా తేజ ప్యాక్ మీద ఎక్స్‌ట్రా హాట్ అని ఉంది.</li>
                <li>కారాన్ని వేడి నూనెలో వేసేటప్పుడు మంట తగ్గించండి; లేకపోతే మాడిపోతుంది.</li>
                <li>గాలి చొరబడని డబ్బాలో, వెలుతురు, వేడి, తేమ తగలకుండా ఉంచి, తడి లేని చెంచాతో వాడండి.</li>
              </ul>
              <p>గాలి తగిలితే కారం పొడిలోని ఎర్ర రంగు మెల్లగా వెలిసిపోతుంది; వెలుతురు, వేడి తగిలితే రంగు ఇంకా త్వరగా పోతుంది. అందుకే ప్యాక్ జిప్ ఎప్పుడూ మూసి ఉంచండి.</p>
            </div>"""),
        ],
        faq=[
            ("Which is hotter, Sannam or Teja chilli powder?",
             "Of our two packs, Teja is the one marked extra hot. In a 2020 lab study of 19 chilli varieties "
             "from the Guntur Mirchi Yard, the extract from Teja (S-17) tested hotter than the one from 334 "
             "(Sannam S4). Start with a little and taste as you add."),
            ("What are S4 and S17 chillies?",
             "S4 is the type Sannam chilli is traded as, and a variety called 334 is also listed as Sannam "
             "S4. S17 is another name for Teja, a hybrid chilli grown in Guntur district."),
            ("What does Sannam mean?",
             "Sannam is Telugu for thin. Spices Board lists a Sannam S4 type grown in Guntur, Warangal and "
             "Khammam districts."),
            ("Can I use Teja chilli powder instead of Sannam?",
             "Yes. Start with less Teja than the recipe asks for, taste, and add more. Going the other way, "
             "add Sannam a little at a time."),
            ("Why does chilli powder lose its colour?",
             "Air slowly breaks down its red pigments, and light and warmth speed this up. Keep the pack "
             "zipped shut, out of the light and away from the stove."),
        ],
        sources=[
            ("Spices Board India: Chilli, Indian chilli varieties (ASTA colour value and capsaicin by type)",
             "https://www.indianspices.com/spice-catalog/chilli-1.html"),
            ("Guntur district, Government of Andhra Pradesh: One District One Product 2024, chillies",
             "https://guntur.ap.gov.in/odop2024/"),
            ("Sarojam et al., A comparative study on cultivars of Capsicum: critical assessment based on "
             "colour values, pungency and total capsaicinoids content, The Open Food Science Journal (2020)",
             "https://benthamopenarchives.com/abstract.php?ArticleCode=TOFSJ-12-9"),
            ("Nath, Kale and Meena (ICAR-CIPHET), Influence of packaging material and storage temperature on "
             "colour quality and shelf life of red chilli powder, Indian Journal of Horticulture (2019)",
             "https://www.journal.iahs.org.in/index.php/ijh/article/download/376/1503"),
        ],
    ),
    dict(
        slug="cashew-grades-explained",
        name="Cashew grades explained: W180, W240, W320 and more",
        short="Cashew grades explained",
        names='<span lang="te">జీడిపప్పు</span> · <span lang="hi">काजू</span> · <span lang="sa">काजूतकम्</span> · '
              'Jeedipappu · Kaju',
        eyebrow="Guide · cashew",
        title="Cashew Grades Explained: W180, W240, W320, W450 · జీడిపప్పు | 1acrefarms",
        desc="What cashew grades W180, W240, W320 and W450 mean: kernels per pound and per kg, SW, splits, LWP and pieces, and which grade to use.",
        published="2026-11-14",
        tile_line="What W180, W240 and W320 mean, kernels per kg, and which grade suits which dish. With a "
                  "Telugu section.",
        intro=[
            "W180, W240, W320: these are cashew kernel grades, and each letter and number means something "
            "exact. In India the grades are set out in AGMARK's Cashew Kernels Grading and Marking Rules, "
            "and the Cashew Export Promotion Council of India (CEPCI) describes the grades India exports.",
            "This guide explains each grade name, gives the kernels per pound and per kg for the whole "
            "grades, and says what a grade tells you and what it does not. It also covers which kind suits "
            "which dish, where Andhra's cashews grow and how to keep them. There is a Telugu section further "
            "down.",
        ],
        quick="In a grade such as W320, W means white whole kernels and the number is how many kernels make "
              "a pound (454 g): W320 is 300 to 320 kernels a pound, or 660 to 705 a kg. A smaller number "
              "means bigger kernels, and W180 is the biggest grade listed. SW means scorched wholes, browner "
              "from longer roasting. S, B, LWP, SWP and BB are splits, butts and pieces. A grade describes "
              "size, colour and wholeness, not taste.",
        te_line="W320 లాంటి గ్రేడ్‌లో W అంటే తెల్లని పూర్తి జీడిపప్పు; సంఖ్య అంటే ఒక పౌండు (454 గ్రాములు)లో "
                "ఎన్ని పప్పులు ఉంటాయో. W320 అంటే పౌండుకు 300 నుంచి 320, కిలోకు 660 నుంచి 705 పప్పులు. "
                "సంఖ్య తక్కువైతే పప్పు పెద్దది; W180 అన్నింటికంటే పెద్దది. SW అంటే ఎక్కువసేపు వేయించడం వల్ల "
                "కొద్దిగా గోధుమ రంగుకు మారిన పూర్తి పప్పు. S, B, LWP, SWP, BB అంటే బద్దలు, ముక్కలు. గ్రేడ్ "
                "సైజు, రంగు, పప్పు పూర్తిగా ఉందా అనేది చెబుతుంది; రుచిని కాదు.",
        hi_line="W320 जैसे ग्रेड में W का मतलब है सफ़ेद साबुत काजू, और संख्या बताती है कि एक पाउंड (454 ग्राम) "
                "में कितने दाने आते हैं। W320 में एक पाउंड में 300 से 320 और एक किलो में 660 से 705 दाने होते "
                "हैं। संख्या जितनी कम, दाना उतना बड़ा; W180 सबसे बड़ा है। SW यानी ज़्यादा देर भूनने से हल्के "
                "भूरे हो गए साबुत काजू। S, B, LWP, SWP और BB टुकड़ों के ग्रेड हैं। ग्रेड से आकार, रंग और दाना "
                "साबुत है या टूटा, यह पता चलता है; स्वाद नहीं।",
        figure=dict(
            packs=["cashew-kernels"],
            label="Our cashew kernels",
            caption="Whole, plain, unsalted cashew kernels from the Chirala, Bapatla and Vizag coast, packed "
                    "in Narasaraopet."),
        packs=["cashew-kernels"],
        packs_label="Our cashews",
        packs_note="Our pack holds whole, plain, unsalted cashew kernels, packed in Narasaraopet.",
        sections=[
            ("names", "What the grade names mean", """            <dl class="gd-dl">
              <dt>W: white wholes (W180, W210, W240, W320, W450 and more)</dt>
              <dd>Whole kernels that are white, pale ivory or light ash in colour. The number is how many kernels make a pound (454 g), so a smaller number means bigger kernels.</dd>
              <dt>SW: scorched wholes</dt>
              <dd>Whole kernels that are light brown, light ivory, light ash or deep ivory in colour from scorching, which AGMARK puts down to overheating and CEPCI to longer roasting. CEPCI notes they have all the other characteristics of white kernels.</dd>
              <dt>SWS and DW: scorched wholes seconds and dessert wholes</dt>
              <dd>Whole kernels with more marks allowed, such as speckled, discoloured or shrivelled kernels.</dd>
              <dt>B: butts</dt>
              <dd>Kernels broken across (crosswise), but not split apart along their length.</dd>
              <dt>S: splits</dt>
              <dd>Kernels split along their length.</dd>
              <dt>LWP, SWP and BB: large white pieces, small white pieces and baby bits</dt>
              <dd>Broken kernels, sorted by sieve. LWP are kernels broken into more than two pieces. In the ISO standard, LWP stay on a 4.75 mm sieve, SWP on a 2.80 mm sieve and BB on a 1.70 mm sieve.</dd>
              <dt>SB, SS, SP and SSP</dt>
              <dd>Scorched butts, scorched splits, scorched pieces and scorched small pieces: the same cuts in the browner scorched colours.</dd>
            </dl>"""),
            ("counts", "Kernels per pound and per kg", """            <div class="gd-table-wrap">
              <table class="gd-table">
                <thead>
                  <tr><th>Grade</th><th>Kernels per pound (454 g)</th><th>Kernels per kg</th></tr>
                </thead>
                <tbody>
                  <tr><th>W180</th><td>120 to 180</td><td>265 to 395</td></tr>
                  <tr><th>W210</th><td>200 to 210</td><td>440 to 465</td></tr>
                  <tr><th>W240</th><td>220 to 240</td><td>485 to 530</td></tr>
                  <tr><th>W280</th><td>260 to 280</td><td>575 to 620</td></tr>
                  <tr><th>W320</th><td>300 to 320</td><td>660 to 705</td></tr>
                  <tr><th>W400</th><td>350 to 400</td><td>770 to 880</td></tr>
                  <tr><th>W450</th><td>400 to 450</td><td>880 to 990</td></tr>
                  <tr><th>W500</th><td>450 to 500</td><td>990 to 1,100</td></tr>
                </tbody>
              </table>
            </div>
            <p>The W210 to W500 rows are from AGMARK's rules, whose table starts at W210. The W180 row is from ISO 6477, the international standard for cashew kernels, and CEPCI lists W180 among the grades India exports.</p>
            <p><strong>Count it yourself.</strong> ISO 6477's test for the white whole grades counts the kernels in 1 kg or 1 lb. For a rough check at home, count the whole kernels in 100 g on a kitchen scale, multiply by 10 and compare with the per kg column.</p>
            <p class="gd-note">AGMARK's whole grades allow up to 5% broken kernels at the time of packing.</p>"""),
            ("means", "What a grade tells you, and what it does not", """            <ul class="rcp-bullets">
              <li><strong>Size.</strong> The number is a count, so W180 kernels are bigger than W320 kernels.</li>
              <li><strong>Colour.</strong> White wholes are white, pale ivory or light ash. Scorched grades are browner from scorching.</li>
              <li><strong>Whole or broken.</strong> Wholes, butts, splits and pieces are separate grades.</li>
              <li><strong>Limits on defects.</strong> AGMARK's white whole grades must be reasonably dry, free from insect damage, damaged kernels and black or brown spots, and completely free from testa, the kernel's skin. ISO 6477 caps moisture at 5%.</li>
            </ul>
            <p><strong>What a grade does not tell you.</strong> AGMARK's grade definitions are about count, colour, shape and defects, and none of them ranks flavour. So a W180 is a bigger kernel than a W320, not one graded as tastier. Scorched is a colour grade too: CEPCI notes scorched wholes have all the other characteristics of white kernels.</p>"""),
            ("which", "Which grade for which dish", """            <ul class="rcp-bullets">
              <li><strong>To eat as they are, or toasted in a dry pan:</strong> whole kernels, in whatever size you like.</li>
              <li><strong><a href="/recipes/jeedipappu-pakodi/">Jeedipappu pakodi</a>:</strong> whole kernels, which stay crunchy inside the coating. Split any very large ones in half.</li>
              <li><strong><a href="/recipes/kaju-upma/">Jeedipappu upma</a>:</strong> wholes or halves, fried golden in ghee and stirred in at the end.</li>
              <li><strong><a href="/recipes/paramannam/">Paramannam</a>:</strong> our recipe halves the cashews before frying them in ghee, so splits do the same job.</li>
              <li><strong>Cooking, sweets and savoury snacks:</strong> butts, splits and pieces. CEPCI calls them ideal for these.</li>
              <li><strong>The everyday grade:</strong> CEPCI calls W320 the most popular grade and the most widely available worldwide.</li>
            </ul>
            <p>Our <a href="/cashew-kernels/">cashew kernels</a> are whole, plain and unsalted.</p>"""),
            ("belt", "Andhra's cashew belt", """            <p>Andhra Pradesh is one of India's main cashew states. In 2017-18 it produced 14% of India's cashew nuts, second only to Maharashtra at 33%, going by CEPCI figures cited in a 2021 study.</p>
            <p>In Srikakulam district alone, cashew grows on about 24,000 hectares, across the plains, the tribal high-altitude areas and the sea coast. Cashew kernels are the district's One District One Product for 2024.</p>
            <p>Our cashew kernels come from the Chirala, Bapatla and Vizag coast and are packed in Narasaraopet.</p>"""),
            ("store", "Keeping cashews well", """            <ul class="rcp-bullets">
              <li>Keep the zip shut after use, or move the kernels to a dry, airtight jar.</li>
              <li>Keep them in a cool, dry place, out of direct sunlight.</li>
              <li>A rancid taste is taken as the first sign that nuts are going off, since most nuts hold a lot of oil. Taste one before you cook with a batch that has been open a while.</li>
              <li>Use them within the best-before date on the pack.</li>
            </ul>"""),
            ("telugu", "తెలుగులో: జీడిపప్పు గ్రేడ్లు", """            <div class="gd-te" lang="te">
              <p>జీడిపప్పు గ్రేడ్‌లో W అంటే తెల్లని పూర్తి పప్పు. దాని పక్కన ఉన్న సంఖ్య ఒక పౌండు (454 గ్రాములు)లో ఎన్ని పప్పులు పడతాయో చెబుతుంది. సంఖ్య తక్కువైతే పప్పు పెద్దది.</p>
              <ul class="rcp-bullets">
                <li>W180: పౌండుకు 120 నుంచి 180, కిలోకు 265 నుంచి 395 పప్పులు. ఈ గ్రేడ్లలో ఇదే అతి పెద్ద పప్పు.</li>
                <li>W240: పౌండుకు 220 నుంచి 240, కిలోకు 485 నుంచి 530 పప్పులు.</li>
                <li>W320: పౌండుకు 300 నుంచి 320, కిలోకు 660 నుంచి 705 పప్పులు. ఎక్కువగా దొరికే గ్రేడ్ ఇదే.</li>
                <li>W450: పౌండుకు 400 నుంచి 450, కిలోకు 880 నుంచి 990 పప్పులు.</li>
                <li>SW: ఎక్కువసేపు వేయించడం వల్ల కొద్దిగా గోధుమ రంగుకు మారిన పూర్తి పప్పు.</li>
                <li>S అంటే పొడవుగా చీలిన పప్పు (బద్దలు); B అంటే అడ్డంగా విరిగిన పప్పు; LWP, SWP, BB అంటే పెద్ద, చిన్న, ఇంకా చిన్న ముక్కలు.</li>
              </ul>
              <p>గ్రేడ్ జీడిపప్పు సైజు, రంగు, పప్పు పూర్తిగా ఉందా లేదా అనేది చెబుతుంది; రుచిని చెప్పదు. నేరుగా తినడానికి, పకోడీకి పూర్తి జీడిపప్పు బాగుంటుంది. వంటలకు, స్వీట్లకు బద్దలు, ముక్కలు సరిపోతాయి.</p>
              <p>శ్రీకాకుళం జిల్లాలోనే సుమారు 24,000 హెక్టార్లలో జీడి తోటలు ఉన్నాయి.</p>
              <p>జీడిపప్పును గాలి చొరబడని డబ్బాలో, చల్లని, పొడి చోట, ఎండ తగలకుండా ఉంచండి.</p>
            </div>"""),
        ],
        faq=[
            ("What does W320 mean in cashew?",
             "W320 means white whole cashew kernels at 300 to 320 kernels per pound, or 660 to 705 per kg, "
             "under AGMARK's rules. CEPCI calls it the most popular grade and the most widely available "
             "worldwide."),
            ("What is the difference between W240 and W320 cashews?",
             "Size. W240 has 220 to 240 kernels per pound (485 to 530 per kg) and W320 has 300 to 320 "
             "(660 to 705 per kg), so W240 kernels are bigger. Both are white whole grades under AGMARK's "
             "rules."),
            ("Which cashew grade is best?",
             "No grade is best for everything. W180 and W210 are the biggest whole kernels, W320 is the most "
             "widely available, and CEPCI calls butts, splits and pieces ideal for cooking and sweets. A grade "
             "describes size, colour and wholeness, not taste."),
            ("How many cashews are there in 1 kg?",
             "It depends on the grade. Under AGMARK's rules, 1 kg of W240 holds 485 to 530 kernels, W320 "
             "holds 660 to 705 and W450 holds 880 to 990."),
            ("What does SW mean on cashews?",
             "SW means scorched wholes: whole kernels with a slight brown colour from longer roasting. CEPCI "
             "notes they have all the other characteristics of white kernels."),
        ],
        sources=[
            ("AGMARK: Cashew Kernels Grading and Marking Rules, Schedules I to VI, Directorate of Marketing "
             "and Inspection",
             "https://dmi.gov.in/Documents/cashewkernelsgmr.pdf"),
            ("Cashew Export Promotion Council of India (CEPCI): Cashew kernels, specifications and grades",
             "http://cashewindia.org/cashew-kernels"),
            ("ISO 6477:1988, Cashew kernels: Specification (preview of the standard, with the grade table)",
             "https://cdn.standards.iteh.ai/samples/12841/dc872c80da6e4dd28178731790bf176d/ISO-6477-1988.pdf"),
            ("Srikakulam district, Government of Andhra Pradesh: One District One Product 2024, cashew kernels",
             "https://srikakulam.ap.gov.in/departments/one-district-one-product-odop-2024-cashew-kernels/"),
            ("Jacob and Sobhana, Qualitative and organoleptic evaluation of immature cashew kernels under "
             "storage, Journal of Horticultural Sciences 16(2), 2021",
             "https://doi.org/10.24154/jhs.v16i2.990"),
        ],
    ),
    dict(
        slug="telugu-food-words-in-indian-languages",
        name="Telugu kitchen words in other Indian languages",
        short="Telugu kitchen words",
        names='<span lang="te">పసుపు</span> · <span lang="hi">हल्दी</span> · <span lang="sa">हरिद्रा</span> · '
              '<span lang="ta">மஞ்சள்</span> · <span lang="kn">ಅರಿಶಿನ</span> · <span lang="ml">മഞ്ഞൾ</span> · '
              '<span lang="mr">हळद</span>',
        eyebrow="Guide · kitchen words",
        title="Telugu Food Words in Hindi, Tamil, Kannada, Marathi | 1acrefarms",
        desc="What pasupu, bellam, thati bellam, gongura, atukulu and 15 more Telugu kitchen words are called in "
             "English, Hindi, Tamil, Kannada, Malayalam and Marathi.",
        published="2026-12-11",
        tile_line="20 everyday Telugu kitchen words, with their names in other Indian languages and in English.",
        intro=[
            "Telugu kitchens have their own words for everyday things: pasupu, bellam, gongura, atukulu. Cook "
            "from a Telugu recipe in another state, or shop for Andhra staples far from home, and you need the "
            "local word, or at least the English one.",
            "Below are 20 of these words, each with its names in English, Hindi, Tamil, Kannada, Malayalam and "
            "Marathi, in each language's script and in Latin letters. Every name is backed by at least two "
            "published sources, such as dictionaries and government food and spice lists, listed at the end.",
        ],
        quick="Pasupu (turmeric) is haldi in Hindi, arishina in Kannada, manjal in Tamil and Malayalam, and halad "
              "in Marathi. Thati bellam is palm jaggery: taad ka gud in Hindi, karupatti in Tamil and taale bella "
              "in Kannada. Gongura is ambadi in Marathi and pundi in Kannada, atukulu (poha) is avalakki in "
              "Kannada, and vellulli (garlic) is lahsun in Hindi. The cards below give 20 words in six languages.",
        te_line="పసుపును హిందీలో హల్దీ, కన్నడలో అరిశిన, తమిళ, మలయాళ భాషల్లో మంజళ్, మరాఠీలో హళద్ అంటారు. "
                "తాటి బెల్లాన్ని హిందీలో తాడ్ కా గుడ్, తమిళంలో కరుప్పట్టి, కన్నడలో తాళె బెల్ల అంటారు. గోంగూరను "
                "మరాఠీలో అంబాడీ, కన్నడలో పుండి అంటారు. ఈ పేజీలో 20 తెలుగు వంటింటి పదాలు, ఆరు భాషల్లో వాటి పేర్లతో ఉన్నాయి.",
        hi_line="पसुपु यानी हल्दी; इसे कन्नड़ में अरिशिन, तमिल और मलयालम में मंजल और मराठी में हळद कहते हैं। "
                "ताटि बेल्लम यानी ताड़ का गुड़, जिसे तमिल में करुप्पट्टी और कन्नड़ में ताळे बेल्ल कहते हैं। "
                "गोंगुरा को हिंदी में पटवा और मराठी में अंबाडी कहते हैं। अटुकुलु यानी पोहा, और वेल्लुल्लि यानी लहसुन।",
        figure=dict(
            packs=["turmeric-powder", "palm-jaggery"],
            label="Two of the words",
            caption="Pasupu and thati bellam, turmeric powder and palm jaggery, as our packs."),
        packs=["turmeric-powder", "palm-jaggery", "cashew-kernels"],
        packs_label="Three of the words",
        packs_note="Pasupu, thati bellam and jeedipappu, as our packs. Each word card links to its pack or recipe.",
        sections=[
            ("words", "The 20 words", gw_index()),
        ] + [(gid, head, gw_section(words)) for gid, head, words in GW_GROUPS],
        faq=[
            ("What is gongura called in Marathi?",
             "Ambadi (अंबाडी). Gongura is the leaf of roselle and kenaf, two related Hibiscus plants. It is patwa "
             "in Hindi, pundi in Kannada and pulichai keerai in Tamil."),
            ("What is thati bellam called in English?",
             "Palm jaggery: jaggery made by boiling down the sap of the palmyra palm. It is karupatti or panai "
             "vellam in Tamil, taale bella in Kannada and taad ka gud in Hindi."),
            ("What is pasupu called in Hindi?",
             "Haldi (हल्दी), which is turmeric. Pasupu is arishina in Kannada, manjal in Tamil and Malayalam, and "
             "halad in Marathi."),
            ("What is atukulu called in Kannada?",
             "Avalakki (ಅವಲಕ್ಕಿ). Atukulu is flattened rice, also called beaten rice or poha: poha in Hindi, pohe "
             "in Marathi and aval in Tamil and Malayalam."),
            ("What is vellulli called in Hindi?",
             "Lahsun (लहसुन), which is garlic. Vellulli is bellulli in Kannada, poondu in Tamil, veluthulli in "
             "Malayalam and lasun in Marathi."),
        ],
        sources=[
            ("NIN (ICMR), Hyderabad: Indian Food Composition Tables 2017, food names in Indian languages",
             "https://nin.res.in/ebooks/IFCT2017.pdf"),
            ("Spices Board India: spice catalogue, Indian names of turmeric, chilli, garlic, tamarind, fenugreek, "
             "mustard, cumin and curry leaf",
             "https://www.indianspices.com/spices-development/spice-catalogue.html"),
            ("McGregor: The Oxford Hindi-English Dictionary (Digital Dictionaries of South Asia)",
             "https://dsal.uchicago.edu/dictionaries/mcgregor/"),
            ("Tamil Lexicon, University of Madras (Digital Dictionaries of South Asia)",
             "https://dsal.uchicago.edu/dictionaries/tamil-lex/"),
            ("Kittel: A Kannada-English Dictionary (Digital Dictionaries of South Asia)",
             "https://dsal.uchicago.edu/dictionaries/kittel/"),
            ("V. Krishna: Alar, a Kannada-English dictionary",
             "https://alar.ink/"),
            ("Gundert: A Malayalam and English Dictionary (Digital Dictionaries of South Asia)",
             "https://dsal.uchicago.edu/dictionaries/gundert/"),
            ("Molesworth: A Dictionary, Marathi and English (Digital Dictionaries of South Asia)",
             "https://dsal.uchicago.edu/dictionaries/molesworth/"),
            ("Brown: A Telugu-English Dictionary (Digital Dictionaries of South Asia)",
             "https://dsal.uchicago.edu/dictionaries/brown/"),
            ("Wiktionary: English entries with translations, for example jaggery",
             "https://en.wiktionary.org/wiki/jaggery"),
            ("Wikipedia, Hindi: गुड़ (jaggery), on cane jaggery and ताड़ का गुड़",
             "https://hi.wikipedia.org/wiki/%E0%A4%97%E0%A5%81%E0%A4%A1%E0%A4%BC"),
            ("Wikipedia, Malayalam: ചക്കര (palm jaggery)",
             "https://ml.wikipedia.org/wiki/%E0%B4%9A%E0%B4%95%E0%B5%8D%E0%B4%95%E0%B4%B0"),
            ("Wikipedia, Malayalam: പുളിവെണ്ട (roselle)",
             "https://ml.wikipedia.org/wiki/%E0%B4%AA%E0%B5%81%E0%B4%B3%E0%B4%BF%E0%B4%B5%E0%B5%86%E0%B4%A3%E0%B5%8D%E0%B4%9F"),
            ("Vikaspedia (C-DAC, Government of India): പുളിവെണ്ട (roselle), in Malayalam",
             "https://ml.vikaspedia.in/agriculture/d1cd48d35d15d43d37d3f/d2ad41d33d3fd35d46d23d4dd1f"),
            ("Vikaspedia: Mesta, package of practices",
             "https://en.vikaspedia.in/viewcontent/agriculture/crop-production/package-of-practices/commercial-crops/mesta?lgn=en"),
            ("Tarla Dalal: palm jaggery glossary, in Hindi",
             "https://www.tarladalal.com/glossary-palm-jaggery-karuppatti-hindi-2622i"),
            ("FSSAI: Food Products Standards regulations, chapter 2.8 (sweetening agents), 2.8.4 Gur or jaggery "
             "and Cane jaggery or cane gur",
             "https://www.fssai.gov.in/upload/uploadfiles/files/Chapter%202_8%20(Sweetening%20agents%20including%20Honey).pdf"),
            ("Aaj Tak: लाल मिर्च पाउडर (red chilli powder), Hindi",
             "https://www.aajtak.in/visualstories/food/red-chilli-powder-adulteration-brick-powder-soap-powder-lal-mirch-mein-milavat-lbsv-49413-15-07-2023"),
            ("Amar Ujala: मिर्च पाउडर (chilli powder), Hindi",
             "https://www.amarujala.com/rajasthan/didwana-kuchaman-food-department-seizes-535-kg-of-adulterated-chilli-powder-2026-08-21"),
            ("Aval Vikatan: மிளகாய்த்தூள் (chilli powder), Tamil",
             "https://www.vikatan.com/food/complete-guidance-about-adulteration-in-food"),
            ("Daily Thanthi: மிளகாய்த்தூள் (chilli powder), Tamil",
             "https://www.dailythanthi.com/News/State/increasing-adulteration-in-food-products-975747"),
            ("TV9 Kannada: ಮೆಣಸಿನ ಪುಡಿ (chilli powder), Kannada",
             "https://tv9kannada.com/lifestyle/kitchen-hacks-is-your-chilly-powder-adulterated-here-is-how-to-check-it-kannada-news-siu-981403.html"),
            ("Prajavani: ಮೆಣಸಿನ ಪುಡಿ (chilli powder), Kannada",
             "https://www.prajavani.net/explainer/olanota/olanota-explainer-about-food-adulteration-2995992"),
            ("Malayala Manorama: മുളകുപൊടി (chilli powder), Malayalam",
             "https://www.manoramaonline.com/pachakam/features/2023/09/04/how-to-check-for-adulteration-in-red-chilli-powder.html"),
            ("Kerala Kaumudi: മുളകുപൊടി (chilli powder), Malayalam",
             "https://keralakaumudi.com/lifestyle/food/ways-to-find-out-adulteration-in-chilly-powder-1755594"),
            ("Andhra Jyothy: కారం పొడి (chilli powder), Telugu",
             "https://www.andhrajyothy.com/2026/lifestyle/food/tips-to-identify-adulterated-red-chilli-powder-at-home-sj-1535141.html"),
            ("eSakal: कढीपत्ता (curry leaves), Marathi",
             "https://www.esakal.com/ampstories/web-story/curry-leaves-chutney-recipe-kadhipatta-chutney-recipe-how-to-make-at-home-15-days-storage-tips-vsb99"),
        ],
    ),
]

PACK_BY_SLUG = {p["slug"]: p for p in bp.PACKS}


GUIDES += ANSWERS
# A guide with "draft": True is checked on every build, but never written into learn/: the language builder takes every page
# it finds there, and a page in the tree is public after a push. To look at drafts: GUIDE_DRAFTS=/some/folder outside the
# site. They stand in no list, menu or sitemap. Take the flag out after Bhargava's yes.
# "early": ("te",) = live in English and these languages while the others are still being translated. The guide list and the
# recipe pages exist in all languages, and a name without a translation there stops the build. So an early guide stands in
# LIVE (sitemap, llms.txt, English pack pages), not in LISTED; early_links() adds it to the lists of its own languages at
# the very end. When every language is ready, take "early" out: the guide then goes into all lists by itself.
LIVE = [g for g in GUIDES if not g.get("draft")]
LISTED = [g for g in LIVE if not g.get("early")]


def list_name(g):
    """The name in lists (hub, home page, llms.txt). These stand next to our packs and prices, so a guide whose heading
    asks about a word we never use there ("allow") is listed under its short name."""
    return g["short"] if packs_last(g) else g["name"]


def amazon(p):
    """The order link for a pack: its Amazon.in listing while buyable, otherwise our Amazon store (Amazon.in only)."""
    a = bp.amazon_link(p)
    if a:
        return f'<a class="rcp-amazon" href="{a}" target="_blank" rel="noopener">Buy on Amazon</a>'
    return f'<a class="rcp-amazon" href="{bp.AMAZON_STORE}" target="_blank" rel="noopener">Our Amazon store</a>'


def links_by_pack(early=False):
    """{pack slug: [(url, short name)]} for the pack pages' guide links. Not the answer pages with packs_last(). With
    early=True also the guides that are not in every language yet: for the English pack pages only."""
    out = {}
    for g in LIVE if early else LISTED:
        if packs_last(g):
            continue
        for s in g["packs"]:
            out.setdefault(s, []).append((f"/learn/{g['slug']}/", g["short"]))
    return out


def article_ld(g, url):
    return {
        "@type": "Article",
        "@id": url + "#article",
        "headline": g["name"],
        "description": g["desc"],
        "image": [SITE + g.get("image", "/assets/og-image.jpg")],
        "inLanguage": "en-IN",
        "datePublished": g["published"],
        "dateModified": g.get("modified", g["published"]),  # set "modified" when the guide's own data changes
        "author": {"@type": "Organization", "@id": f"{SITE}/#business", "name": "1acrefarms", "url": f"{SITE}/"},
        "publisher": {"@id": f"{SITE}/#business"},
        "mainEntityOfPage": url,
        "citation": [u for _, u in g["sources"]],
    }


def pack_figure(slugs):
    """The pack photos side by side, each with its name under it."""
    cells = "\n".join(f"""            <a href="/{PACK_BY_SLUG[s]['slug']}/">
              <img src="/assets/packs/{PACK_BY_SLUG[s]['pack']}" alt="{PACK_BY_SLUG[s]['name']} {PACK_BY_SLUG[s]['g']} g pack" width="800" height="1122" />
              <span>{PACK_BY_SLUG[s]['name']}<br /><span lang="te">{PACK_BY_SLUG[s]['te']}</span> · <span lang="sa">{PACK_BY_SLUG[s]['sa']}</span></span>
            </a>""" for s in slugs)
    return f"""<div class="gd-packfig">
{cells}
          </div>"""


def buy_now(p, cls="rcp-amazon"):
    """"Buy now" on this website, for a pack sold here ("Buy now" is a piece of the home page, translated everywhere)."""
    return f'<a class="{cls}" href="{bp.checkout_href(buy=p["code"])}" rel="nofollow">Buy now</a>' if bp.direct(p) else ""


def packs_top(g):
    """The guide's packs right under its name (24-12-2026): the first buy link on a guide was 5,200-14,000 px down a phone.
    One <p> per pack, made only of pieces the language files already translate, with whitespace between the elements."""
    rows = []
    for slug in g["packs"]:
        p = PACK_BY_SLUG[slug]
        if not bp.direct(p):
            continue
        rows.append(f"""            <p class="gd-line">
              <a class="gd-img" href="/{p['slug']}/"><img src="/assets/packs/{p['pack']}" alt="{p['name']} {p['g']} g pack" width="800" height="1122" decoding="async" /></a>
              <a class="po-name" href="/{p['slug']}/">{p['name']}</a>
              <span class="gd-g"><span>{p['g']} g</span> {bp.short_price(p) if bp.shows_price(p) else ""}</span>
              {buy_now(p, "btn btn-primary gd-buy")}
            </p>""")
    if not rows:
        return ""
    return f"""
          <div class="gd-top">
            <p class="eyebrow">{e(g['packs_label'])}</p>
            <p class="gd-free">Free delivery</p>
{chr(10).join(rows)}
          </div>"""


def offer_js(g):
    """Switches the dated prices in packs_top and our_packs; after <main>, because i18n_pages cannot read a script inside it."""
    return bp.OFFER_JS if any(bp.offer_states(PACK_BY_SLUG[x]) for x in g["packs"]) else ""


def today(p):
    """The dated website price right after "Buy now" in the end block (02-01-2027): digits only, switched by OFFER_JS. It
    stands beside our own button, not beside the MRP, because Amazon may ask another price. Empty outside an offer, and
    for a pack whose price is its MRP: then the MRP line says it."""
    days = [(o, price) for o, price, _ in bp.offer_states(p) if price != p["mrp"]]
    if not days:
        return ""
    spans = "".join(f'<span data-offer="{o["id"]}"{bp.when(o["start"], o["end"])}{"" if bp.running(o) else " hidden"}><b>₹{price}</b></span>'
                    for o, price in days)
    return f' <span class="s-price price-states" translate="no" dir="ltr">{spans}</span>'


def our_packs(g):
    wa = f"https://wa.me/{bp.WA}"
    cards = []
    for slug in g["packs"]:
        p = PACK_BY_SLUG[slug]
        pay = f'<span class="gd-pay">{buy_now(p)}{today(p)}</span>' if today(p) else buy_now(p)
        cards.append(f"""          <div class="rcp-pack">
            <a href="/{p['slug']}/"><img src="/assets/packs/{p['pack']}" alt="{p['name']} {p['g']} g pack" width="800" height="1122" loading="lazy" /></a>
            <div>
              <a class="po-name" href="/{p['slug']}/">{p['name']}</a>
              <span class="po-te"><span lang="te">{p['te']}</span> · <span lang="sa">{p['sa']}</span> · {p['local']}</span>{br.po_price(p)}
              <span class="rcp-pack-links">{pay}{amazon(p)}<a href="/{p['slug']}/">See the pack</a></span>
            </div>
          </div>""")
    note = f"""\n          <p class="rcp-also">{g['packs_note'].format(wa=wa)}</p>""" if g["packs_note"] else ""
    first = f"""\n          <p class="gd-first">{e(g['packs_first'])}</p>""" if g.get("packs_first") else ""
    first += "".join(f"""\n          <p class="pdp-lang" lang="{lang}">{line}</p>""" for lang, line in first_lines(g))
    return f"""        <div class="rcp-made">
          <p class="eyebrow">{e(g['packs_label'])}</p>{first}
{chr(10).join(cards)}
{note}
        </div>"""


def tile(g):
    return f"""        <a class="gd-tile" href="/learn/{g['slug']}/">
          <span class="eyebrow">{e(g['eyebrow'])}</span>
          <span class="gd-tile-name">{e(list_name(g))}</span>
          <span class="gd-tile-line">{e(g['tile_line'])}</span>
          <span class="gd-tile-go">Read the guide</span>
        </a>"""


def first_lines(g):
    """"packs_first" once more in Telugu and in Hindi, for an answer page. On the Telugu and the Hindi page the line that
    would stand twice goes away (i18n_pages.FIRST)."""
    return [(lang, g[f"packs_first_{lang}"]) for lang in ("te", "hi") if g.get("packs_first") and g.get(f"packs_first_{lang}")]


def packs_last(g):
    """An answer page: its heading asks about a word we never put next to a pack, a price or a buy button. So no pack
    under the heading and none beside the text: the packs come last, in a block of their own."""
    return "allow" in g


def guide_page(g, live):
    url = f"{SITE}/learn/{g['slug']}/"
    last = packs_last(g)
    image = f"{SITE}{g['image']}" if g.get("image") else f"{SITE}/assets/og-image.jpg"  # answer pages: a drawing, not our packs
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        article_ld(g, url),
        br.faq_ld(g, url),
        br.crumbs_ld(("Home", f"{SITE}/"), ("Guides", f"{SITE}/learn/"), (g["name"], url)),
    ]}, ensure_ascii=False, indent=2)
    intro = "\n".join(f"          <p>{e(p)}</p>" for p in g["intro"])
    sections = "\n\n".join(f"""          <section class="rcp-section gd-section" id="{sid}">
            <h2>{e(head)}</h2>
{body}
          </section>""" for sid, head, body in g["sections"])
    faq = "\n".join(f"""          <div class="rcp-qa">
            <h3>{e(q)}</h3>
            <p>{e(a)}</p>
          </div>""" for q, a in g["faq"])
    sources = "\n".join(f'              <li><a href="{u}" target="_blank" rel="noopener">{e(label)}</a></li>'
                        for label, u in g["sources"])
    fig = g["figure"]
    near = f"""\n          <p class="gd-near"><a href="{g['near'][1]}">{e(g['near'][0])}</a></p>""" if g.get("near") else ""
    top = "" if last else packs_top(g)
    late = top if g.get("packs_after_quick") else ""  # the answer first, then the packs
    aside = f"""
        <aside class="rcp-aside">
{our_packs(g)}
        </aside>
      </div>""" if not last else f"""      </div>

      <aside class="gd-last">
{our_packs(g)}
      </aside>"""
    return br.head(g["title"], g["desc"], url, "article", g["name"] if last else f"{g['name']} · 1acrefarms",
                   image, ld, g.get("image_alt")) + f"""
<body class="pdp-page rcp-page gd-page">
{bp.HEADER}

  <main class="container">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <a href="/learn/">Guides</a> <span aria-hidden="true">›</span> <span aria-current="page">{e(g['short'])}</span></nav>

    <article>
      <header class="rcp-hero">
        <div class="rcp-hero-text">
          <p class="eyebrow">{e(g['eyebrow'])}</p>
          <h1>{e(g['name'])}</h1>
          <p class="pdp-names">{g['names']}</p>{"" if late else top}
          <div class="rcp-intro">
{intro}
          </div>{near}
        </div>
        <figure class="rcp-card gd-figure">
          {fig.get('svg') or pack_figure(fig['packs'])}
          <figcaption><span>{e(fig['label'])}</span>{e(fig['caption'])}</figcaption>
        </figure>
      </header>

      <section class="rcp-quick" aria-label="In short">
        <p class="eyebrow">In short</p>
        <p>{e(g['quick'])}</p>
        <p class="pdp-lang" lang="te">{g['te_line']}</p>
        <p class="pdp-lang" lang="hi">{g['hi_line']}</p>
      </section>{late}

      <div class="rcp-body gd-body{' gd-one' if last else ''}">
        <div class="rcp-rest">
{sections}

          <section class="rcp-section rcp-faq">
            <h2>Questions</h2>
{faq}
          </section>

          <section class="rcp-section gd-sources">
            <h2>Sources</h2>
            <ul>
{sources}
            </ul>
          </section>
        </div>
{aside}
    </article>
  </main>{offer_js(g)}

{bp.footer(live)}
</body>
</html>
"""


def hub_page(live):
    url = f"{SITE}/learn/"
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url + "#page", "name": "Guides", "url": url,
         "publisher": {"@id": f"{SITE}/#business"},
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i, "url": f"{SITE}/learn/{g['slug']}/", "name": list_name(g)}
             for i, g in enumerate(LISTED, 1)]}},
        br.crumbs_ld(("Home", f"{SITE}/"), ("Guides", url)),
    ]}, ensure_ascii=False, indent=2)
    tiles = "\n".join(tile(g) for g in LISTED)
    desc = "Plain answers to what buyers ask us, starting with how to check turmeric powder at home."
    return br.head("Buyer Guides for Turmeric & Jaggery | 1acrefarms", desc, url,
                   "website", "Guides · 1acrefarms", f"{SITE}/assets/og-image.jpg", ld) + f"""
<body class="pdp-page rcp-page gd-page">
{bp.HEADER}

  <main class="container">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <span aria-current="page">Guides</span></nav>

    <section class="rcp-hub">
      <p class="eyebrow">Know what you buy</p>
      <h1>Guides</h1>
      <p class="pdp-lede">Plain answers to what buyers ask us, with the sources behind them.</p>
      <div class="gd-grid">
{tiles}
      </div>
    </section>
  </main>

{bp.footer(live)}
</body>
</html>
"""


def sitemap_rows():
    """Rows for build_pages.sitemap(): the guide list, then each guide with the pack photos its finished page shows."""
    return [(f"{SITE}/learn/", "monthly", "0.6")] + [
        (f"{SITE}/learn/{g['slug']}/", "monthly", "0.7", bp.shown_images(f"{SITE}/learn/{g['slug']}/", "/assets/packs/"))
        for g in LIVE]


def early_links():
    """One of the last steps of the build: the early guides on the guide list, in English and in each of their languages. After
    the sitemap, like build_sankranti.recipe_links(): a text without a translation would cost the list its other languages."""
    for lang in ["en"] + sorted({x for g in LIVE for x in g.get("early", ())}):
        pre = "" if lang == "en" else f"/{lang}"
        words = {} if lang == "en" else json.loads((ROOT / "tools" / "i18n" / f"{lang}.json").read_text(encoding="utf-8"))["strings"]
        new = [g for g in LIVE if g.get("early") and (lang == "en" or lang in g["early"])]

        def say(text):
            if lang == "en":
                return text
            w = words.get(ip.key_of(text))
            if not w or not w["back"]:
                sys.exit(f"build_guides: no {lang} text, or no blind reading of it, for {text!r}")
            for rx in (br.CLAIMS, RISKY, ASKED):
                hit = rx.search(w["t"]) or rx.search(w["back"])
                if hit:
                    sys.exit(f"build_guides: {hit.group(0)!r} in the {lang} guide list")
            return w["t"]
        tiles = ""
        for g in new:
            if not (ROOT / pre.lstrip("/") / "learn" / g["slug"] / "index.html").exists():
                sys.exit(f"build_guides: {pre}/learn/{g['slug']}/ is not built")
            tiles += "\n" + re.sub(r">([^<>\n]+)</span>", lambda m: f">{e(say(html.unescape(m[1])))}</span>",
                                   tile(g).replace('href="/learn/', f'href="{pre}/learn/'))
        f = ROOT / pre.lstrip("/") / "learn" / "index.html"
        page, n = re.subn(r'(<div class="gd-grid">.*?</a>)(\s*</div>)', lambda m: m[1] + tiles + m[2],
                          f.read_text(encoding="utf-8"), count=1, flags=re.S)
        if n != 1:
            sys.exit(f"build_guides: no guide list on {f.relative_to(ROOT)}")

        def ld(m):
            d = json.loads(m[1])
            for x in d.get("@graph", ()):
                if x.get("@type") == "CollectionPage":
                    items = x["mainEntity"]["itemListElement"]
                    items += [{"@type": "ListItem", "position": i, "url": f"{SITE}{pre}/learn/{g['slug']}/", "name": say(list_name(g))}
                              for i, g in enumerate(new, len(items) + 1)]
            return '<script type="application/ld+json">\n' + json.dumps(d, ensure_ascii=False, indent=2) + "\n  </script>"
        page = re.sub(r'<script type="application/ld\+json">(.*?)</script>', ld, page, flags=re.S)
        if lang == "en":
            check_copy(f.relative_to(ROOT), page)
        f.write_text(page, encoding="utf-8")
        if new:
            print(f"added to {f.relative_to(ROOT)}:", ", ".join(g["slug"] for g in new))


def check_copy(name, page):
    br.check_copy(name, page)
    text = re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", " ", page, flags=re.S))
    hit = RISKY.search(text)
    if hit:
        sys.exit(f"Risky word in {name}: {hit.group(0)!r}")


def check_answer(name, g, page):
    """An answer page: the usual checks plus ASKED, on everything but its listed sentences and its source addresses. A
    listed sentence that is no longer on the page stops the build, and so does one inside the pack block, except
    "packs_first" (the line that says what our packs are not)."""
    for s in g.get("allow", ()):
        if not any(f in page for f in (s, e(s), json.dumps(s, ensure_ascii=False)[1:-1])):
            sys.exit(f"{name}: listed sentence is not on the page: {s!r}")
    rest = ca.without(page, g)
    for _, u in g["sources"]:
        rest = rest.replace(u, "")
    fams = ca.families(g.get("packs_first", ""), ca.sentences([g]))  # the same rule as for a translation of this line
    for lang, line in first_lines(g):
        for rx in (br.CLAIMS, RISKY, ASKED):
            hit = [m.group(0) for m in rx.finditer(line) if not ca.excused(m.group(0), fams)]
            if hit:
                sys.exit(f"{name}: {hit[0]!r} in packs_first_{lang}")
        rest = rest.replace(line, " ")
    check_copy(name, rest)
    packs = our_packs({**g, "packs_first": ""})
    for part, where in ((rest, "outside the listed sentences"), (packs, "in the pack block")):
        for rx in (br.CLAIMS, RISKY, ASKED):
            hit = rx.search(re.sub(r"<!--.*?-->", " ", part, flags=re.S))
            if hit:
                sys.exit(f"{name}: {hit.group(0)!r} {where}")


def build(live):
    live_slugs = {p["slug"] for p in live}
    ca.check_lists(GUIDES)
    for g in GUIDES:
        missing = [s for s in g["packs"] if s not in live_slugs]
        if missing:
            sys.exit(f"{g['slug']} links to packs that are not live: {missing}")
        words = len(" ".join(g["intro"]).split())
        if len(g["intro"]) != 2 or not 50 <= words <= 120:
            sys.exit(f"{g['slug']}: intro should be 2 paragraphs, 50-120 words (has {words})")
    pages = {ROOT / "learn" / "index.html": hub_page(live)}
    for g in GUIDES:
        pages[ROOT / "learn" / g["slug"] / "index.html"] = guide_page(g, live)
    answers = {ROOT / "learn" / g["slug"] / "index.html": g for g in ANSWERS}
    drafts = {ROOT / "learn" / g["slug"] / "index.html" for g in GUIDES if g.get("draft")}
    preview = Path(os.environ["GUIDE_DRAFTS"]).resolve() if os.environ.get("GUIDE_DRAFTS") else None
    if preview and preview.is_relative_to(ROOT):
        sys.exit("GUIDE_DRAFTS must be a folder outside the site")
    for path, body in pages.items():
        if path in answers:
            check_answer(path.relative_to(ROOT), answers[path], body)
        else:
            check_copy(path.relative_to(ROOT), body)
        if path in drafts:
            if path.exists():
                sys.exit(f"{path.relative_to(ROOT)} is a draft and must not stand in the site: take the folder away")
            if not preview:
                continue
            path = preview / path.parent.name / "index.html"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        print("wrote", path.relative_to(ROOT))


def main():
    live = [p for p in bp.PACKS if bp.is_live(p)]
    bp.check_mrps(live)
    build(live)


if __name__ == "__main__":
    main()
