#!/usr/bin/env python3
"""Build the recipe pages: /recipes/ (a list) and /recipes/<slug>/ for each recipe.

Why: Google indexes the homepage and the pack pages only. A crawlable page per recipe ("thati
bellam coffee", "bellam paramannam", "chimmili", "pasupu paalu") with Recipe and FAQ structured
data gives people more ways to find us, and each recipe links to the pack it is made with.

Copy: each recipe starts from the approved November social post (docs/marketing/social/
month_2026-11/month_specs.json for ingredients, steps and the tip; calendar_2026-10-22_to_11-24.json
for the English, Telugu and Hindi captions). The approved text is kept verbatim inside the fuller
recipe: every approved ingredient is an ingredient line, every approved step sentence sits inside a
method step, the approved tip is a tip, and the approved captions are the "In short" lines.
Everything else is plain home-cooking detail, marked ADDED below. No claim words and no health,
nutrition or benefit talk: checked on every build.

docs/ is not in git, so the copy lives here. When docs/ is present, the build warns if the approved
copy has changed or is no longer inside the page, and copies the post's feed.png render to
/assets/recipes/<slug>.png for a recipe that has no card yet. A card that is already on the site is
never replaced by a build: social posts get their own text, so a newer feed.png is only reported
(26-12-2026). To use it, copy it by hand and check it. Every build also keeps /assets/recipes/<slug>.webp in step with the PNG (cwebp).

Run from the repo root:
  python3 tools/build_pages.py     # packs, sitemap, homepage links AND these recipe pages
  python3 tools/build_recipes.py   # only the recipe pages
"""
import html
import json
import re
import shutil
import struct
import subprocess
import sys

sys.dont_write_bytecode = True  # no tools/__pycache__ left in the repo
import build_pages as bp  # noqa: E402

ROOT = bp.ROOT
SITE = bp.SITE
SOCIAL = ROOT / "docs" / "marketing" / "social"
SPECS = SOCIAL / "month_2026-11" / "month_specs.json"
CALENDAR = SOCIAL / "month_2026-11" / "calendar_2026-10-22_to_11-24.json"
RECIPE_SPECS = SOCIAL / "recipes" / "specs.json"  # recipe cards for tools/recipes/*.json (make_recipe_cards.py)
MORE = ROOT / "tools" / "recipes"  # one JSON file per recipe, same fields as below (lists for tuples)
IMG_LIMIT = 400_000  # bytes, per recipe image
# A photo of the finished dish (SEO audit R4, 11-12-2026; tools/make_recipe_dish_photos.py). A recipe that has one shows
# it at the top of the page and uses it as its Recipe image, og:image and video poster; the text card moves below
# "In short". The caption says it is a representative photo: a stock picture of the dish, not of our own cooking.
# The caption is not cut into the page's translated pieces (i18n_pages.SKIP_CLASSES has rcp-dish-note): the language
# pages swap in the OPTIONAL key ui.dish_photo (build_i18n.content_page), so it never holds a language page back.
DISH_TAGS = ("16x9", "4x3", "1x1")  # Google recipe results: the finished dish in these three shapes
DISH_NOTE = "Representative photo"
DISH_NOTE_HTML = f'<figcaption class="rcp-dish-note">{DISH_NOTE}</figcaption>'

# Stricter than build_pages.BANNED: claim words in English, Telugu and Hindi, plus any health,
# benefit or remedy talk. Run over the whole generated page (text, meta tags and JSON-LD).
# Hindi nukta letters (ज़, फ़) are listed both precomposed and with a combining nukta.
CLAIMS = re.compile(
    r"natural|\bpure|100\s*%|no[- ]added|tradition|chemical|organic|health|authentic|premium|fresh|"
    r"immun|digest|detox|remed|medic|\bheal|\bcur(?:e|es|ed|ing)\b|wellness|benefit|nutri|vitamin|"
    r"antioxid|inflam|\bcough|\bcold\b|\bflu\b|good for you|superfood|boost|goodness|wholesome|"
    r"\bsleep|sooth|ayurved|throat|"
    r"సహజ|శుద్ధ|స్వచ్ఛ|నేచురల్|ఆర్గానిక్|ఫ్రెష్|సాంప్రదాయ|సంప్రదాయ|సేంద్రి|సేంద్రీ|ఆరోగ్య|ప్రీమియం|"
    r"తాజా|రసాయన|అసలైన|రోగనిరోధ|జలుబు|దగ్గు|జీర్ణ|ఔషధ|"
    r"प्राकृतिक|नेचुरल|शुद्ध|पारंपरिक|परंपरा|जैविक|ऑर्गेनिक|सेहत|स्वस्थ|स्वास्थ्य|प्रीमियम|"
    "ताज़ा|ताज़ा|ताजा|केमिकल|रसायन|असली|इम्यु|इम्यू|प्रतिरक्षा|सर्दी|खांसी|खाँसी|पाचन|औषध|"
    "फ़ायद|फ़ायद|फायद",
    re.I)
# A 10-digit Indian mobile number in the visible text (the footer's wa.me link is an href, not text).
PHONE = re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)")

# Fields
#   approved   exact copy of the month_specs.json entry (checked); the page shows the fuller recipe
#   te, hi, sa the dish name in Telugu, Hindi and Sanskrit (sa: blind back-checked, 05-11-2026)
#   quick      the approved English caption (after the emoji); te_line / hi_line the approved
#              Telugu / Hindi captions; te_more / hi_more one ADDED line each
#   times      (prep, cook, total) in minutes · yields (label, shown, schema.org recipeYield)
#   groups     [(heading or None, [(ingredient, note), ...])]; ingredient text stays verbatim
#   packs      the "Made with" box · also: packs named in one "Sweeten it with" line
RECIPES = [
    dict(
        slug="palm-jaggery-coffee", post="2026-10-28_recipe-palm-coffee",
        name="Palm Jaggery Coffee",
        gloss="Thati Bellam Coffee",       # the Telugu name in Latin letters
        te="తాటి బెల్లం కాఫీ", hi="ताड़ के गुड़ वाली कॉफ़ी", sa="तालगुड-काफी",
        te_tr="Thati Bellam Coffee",
        hi_tr="Taad Ke Gud Wali Coffee",   # ADDED: transliteration of the approved Hindi name
        alt=[],
        eyebrow="Recipe · filter coffee",
        title="Thati Bellam Coffee & Tea Recipe · Palm Jaggery · తాటి బెల్లం కాఫీ | 1acrefarms",
        desc="Thati bellam coffee, the Andhra way: 1–2 tsp grated palm jaggery stirred into 1 cup hot milk and 2 tbsp filter decoction, off the heat. Makes 1 tumbler.",
        approved=dict(
            ingredients=["1 cup milk", "2 tbsp filter coffee decoction", "1–2 tsp grated palm jaggery"],
            steps=["Bring the milk to a boil.",
                   "Pour the decoction into a tumbler and add the hot milk.",
                   "Stir in the palm jaggery off the heat.",
                   "Pour between tumbler and davara to froth."],
            meta="Add jaggery after the milk is off the boil so it does not split."),
        # ADDED (everything below except quick / te_line / hi_line and the verbatim approved text)
        intro=[
            "Filter coffee is how many Telugu homes start the day: a strong decoction dripped through a "
            "steel filter, topped up with hot milk and frothed between a tumbler and davara. This version "
            "is sweetened with grated palm jaggery (thati bellam) in place of sugar.",
            "Palm jaggery gives the cup a deep, slightly smoky caramel sweetness that sits well with the "
            "bitterness of the decoction. Once the decoction is ready it takes about 5 minutes, and it "
            "suits a slow morning as much as an evening break.",
        ],
        quick="Boil the milk, add it to the decoction, then stir in grated palm jaggery off the heat. "
              "Froth it between tumbler and davara.",
        te_line="పాలు మరిగించి డికాషన్‌లో కలపండి, స్టవ్ ఆపాక తురిమిన తాటి బెల్లం వేసి కలపండి. "
                "టంబ్లర్, దవరాతో నురుగు వచ్చేలా ఆడించండి.",
        hi_line="दूध उबालकर डिकॉक्शन में मिलाएँ, फिर आँच बंद करके कसा हुआ ताड़ का गुड़ घोलें। "
                "टंबलर और दवरा से झाग बनाएँ।",
        te_more="ఒక కప్పు పాలకు 2 టేబుల్ స్పూన్ల డికాషన్, 1–2 టీస్పూన్ల తాటి బెల్లం "
                "సరిపోతాయి.",
        hi_more="एक कप दूध में दो बड़े चम्मच डिकॉक्शन और एक-दो छोटे चम्मच ताड़ का गुड़ काफ़ी है।",
        times=(15, 5, 20),
        time_note="5 minutes if your decoction is already made.",
        yields=("Makes", "1 tumbler", "1 tumbler"),
        groups=[
            ("For the decoction", [                                           # ADDED group
                ("2 tbsp filter coffee powder", "enough decoction for 2–3 cups"),
                ("½ cup water, just off the boil", ""),
            ]),
            ("For the coffee", [
                ("1 cup milk", "about 240 ml"),
                ("2 tbsp filter coffee decoction", "from above; 3 tbsp for a stronger cup"),
                ("1–2 tsp grated palm jaggery", "to taste"),
            ]),
        ],
        steps=[
            "Make the decoction: put 2 tbsp filter coffee powder in the top chamber of a South Indian "
            "coffee filter, set the perforated press on it and pour in ½ cup water just off the boil. "
            "Cover and leave it to drip for 10–15 minutes.",
            "While it drips, grate the palm jaggery finely so it dissolves in seconds.",
            "Pour the milk into a small saucepan and set it on medium heat.",
            "Bring the milk to a boil. As soon as it froths up the sides of the pan, switch off the heat.",
            "Pour the decoction into a tumbler and add the hot milk. Use 2 tbsp decoction for a mild cup "
            "and 3 tbsp for a strong one.",
            "Let it stand for about a minute, so the milk is just off the boil.",
            "Stir in the palm jaggery off the heat. Keep stirring for 20–30 seconds, until no grains are "
            "left at the bottom of the tumbler.",
            "Taste, and add a little more jaggery if you like it sweeter.",
            "Pour between tumbler and davara to froth. Hold the tumbler high and pour into the davara, "
            "then back again, 3–4 times, until a light foam sits on top.",
            "Serve straight away, in the tumbler set inside the davara.",
        ],
        tips=[
            "Add jaggery after the milk is off the boil so it does not split.",
            "Grate the jaggery finely: fine shreds dissolve in seconds, while lumps sink and stay at the "
            "bottom of the tumbler.",
            "Palm jaggery has a deep, slightly smoky sweetness, so start with 1 tsp and add more to taste.",
            "A steel tumbler and davara keep the coffee hot and make frothing easy; a mug and a jug work too.",
        ],
        variations=[
            "Cane jaggery: use the same amount of grated cane jaggery for a lighter, caramel-like sweetness.",
            "Palm jaggery tea: make your usual milk tea, switch off the heat, wait a minute, then stir in "
            "the palm jaggery the same way.",
            "No coffee filter: dissolve 1 tsp instant coffee in 2 tbsp hot water and use it in place of "
            "the decoction.",
        ],
        serving="Serve hot after a breakfast of idli, dosa or upma, or in the evening with biscuits or "
                "murukulu.",
        storage="Make each cup as you need it; coffee reheated after the jaggery goes in can split. Keep "
                "extra decoction covered at room temperature and use it within the day.",
        faq=[
            ("Why did my coffee curdle when I added palm jaggery?",
             "Jaggery stirred into milk that is still boiling can make it split. Take the milk off the "
             "heat, let it stand for about a minute, then stir in the grated jaggery."),
            ("Can I use cane jaggery instead of palm jaggery?",
             "Yes. Use the same amount of grated cane jaggery. The coffee tastes lighter and more like "
             "caramel, while palm jaggery gives a deeper, slightly smoky cup."),
            ("How much palm jaggery should I add to one cup of coffee?",
             "1 to 2 tsp of grated palm jaggery for 1 cup of milk and 2 tbsp of decoction. Start with 1 tsp, "
             "taste, and add more if you like."),
            ("Can I make palm jaggery coffee without a coffee filter?",
             "Yes. Dissolve 1 tsp instant coffee in 2 tbsp hot water, use it in place of the decoction and "
             "follow the same steps."),
        ],
        packs=["palm-jaggery"],
        category="Drink",
        keywords="thati bellam coffee, palm jaggery coffee, filter coffee, Andhra coffee",
    ),
    dict(
        slug="paramannam", post="2026-11-05_recipe-paramannam",
        name="Bellam Paramannam",
        og_name="Bellam Paramannam for Sankranti",  # og:title only (language <title>s), 22-12-2026; the H1 stays
        gloss="Jaggery Rice Kheer",        # ADDED: English gloss
        te="బెల్లం పరమాన్నం", hi="गुड़ वाली खीर", sa="गुडतण्डुलपायसम्",
        te_tr="Bellam Paramannam",
        hi_tr="Gud Wali Kheer",            # ADDED: transliteration of the approved Hindi name
        alt=["Paramannam"],
        eyebrow="Diwali recipe · serves 4",
        title="Bellam Paramannam for Sankranti · Jaggery Rice Kheer Recipe | 1acrefarms",
        desc="Bellam paramannam for Sankranti (gud wali kheer): ½ cup rice cooked soft in 4 cups milk, then ¾ cup cane jaggery stirred in off the heat. Serves 4.",
        approved=dict(
            ingredients=["½ cup rice", "4 cups milk", "¾ cup grated cane jaggery", "2 tbsp ghee · 10 cashews",
                         "½ tsp cardamom powder"],
            steps=["Cook the washed rice in the milk on a low flame till soft and creamy, about 30 minutes. "
                   "Stir often.",
                   "Switch off and let it rest 5 minutes.",
                   "Stir in the jaggery till it melts.",
                   "Fry the cashews in ghee; add with the cardamom."],
            meta="Jaggery goes in off the heat so the milk does not split."),
        intro=[
            "Paramannam is the rice-and-milk sweet that Telugu homes cook for festivals and pujas: rice "
            "simmered slowly in milk until soft and creamy, then sweetened. Bellam paramannam, made with "
            "jaggery, is a common naivedyam at Diwali, Sankranti and Varalakshmi Vratham, offered at the "
            "puja and then shared at the festive meal.",
            "Cane jaggery turns it a light caramel colour and gives a rounder, toffee-like sweetness. "
            "Ghee-fried cashews and a little cardamom finish it. This recipe serves 4.",
        ],
        quick="Cook rice in milk till creamy, rest it 5 minutes, then stir in grated cane jaggery. "
              "Finish with ghee-fried cashews and cardamom.",
        te_line="బియ్యాన్ని పాలలో మెత్తగా ఉడికించి స్టవ్ ఆపండి. 5 నిమిషాల తర్వాత తురిమిన "
                "చెరుకు బెల్లం కలపండి. నెయ్యిలో వేయించిన జీడిపప్పు, యాలకుల పొడి వేయండి.",
        hi_line="चावल को दूध में तब तक पकाएँ, जब तक चावल पूरी तरह नरम और दूध गाढ़ा न हो "
                "जाए। आँच बंद करके 5 मिनट रुकें, फिर कसा हुआ गन्ने का गुड़ मिलाएँ। घी में "
                "भुने काजू और इलायची डालें।",
        te_more="బెల్లం వేశాక మళ్ళీ స్టవ్ మీద పెట్టకండి, పాలు విరిగిపోతాయి.",
        hi_more="गुड़ डालने के बाद खीर को दोबारा आँच पर न रखें, वरना दूध फट सकता है।",
        times=(10, 40, 55),
        time_note="Total includes the 5-minute rest before the jaggery goes in.",
        yields=("Serves", "4", "4 servings"),
        groups=[
            ("For the paramannam", [
                ("½ cup rice", "sona masoori or another short-grain rice, about 100 g"),
                ("4 cups milk", "about 1 litre; whole milk gives the creamiest result"),
                ("¾ cup grated cane jaggery", "lightly packed; up to 2 tbsp more if you like it sweeter"),
            ]),
            ("To finish", [
                ("2 tbsp ghee", ""),
                ("10 cashews", "halved"),
                ("1 tbsp raisins (optional)", ""),                               # ADDED
                ("½ tsp cardamom powder", "or the crushed seeds of 4–5 pods"),
            ]),
        ],
        steps=[
            "Wash the rice in 2–3 changes of water until the water runs almost clear, then drain it well.",
            "Pour the milk into a heavy-bottomed pan and bring it to a boil on medium heat, about 8–10 "
            "minutes. Stir now and then so it does not catch at the bottom.",
            "Add the drained rice to the boiling milk and turn the heat to low.",
            "Cook the washed rice in the milk on a low flame till soft and creamy, about 30 minutes. "
            "Stir often, scraping the bottom and sides of the pan each time.",
            "Check the rice: take out a grain with a spoon and let it cool for a moment; it should mash easily "
            "between your fingers, and the milk should have "
            "thickened slightly. For a creamier paramannam, lightly mash a few grains against the side of "
            "the pan.",
            "Switch off and let it rest 5 minutes. This brings the milk below the boil, so the jaggery "
            "will not split it.",
            "Stir in the jaggery till it melts, about 1–2 minutes, keeping the pan off the heat.",
            "Taste, and stir in a little more grated jaggery if you want it sweeter.",
            "Heat the ghee in a small pan on medium-low heat.",
            "Fry the cashews in ghee; add with the cardamom. Stir the cashews until golden, about 1 minute, "
            "adding the raisins for the last few seconds until they puff up. Pour the nuts and ghee into "
            "the paramannam, sprinkle in the cardamom powder and stir.",
            "Serve warm. Paramannam thickens as it stands; loosen it with a few spoons of warm milk, off "
            "the heat, if needed.",
        ],
        tips=[
            "Jaggery goes in off the heat so the milk does not split.",
            "Use a heavy-bottomed pan and scrape the bottom each time you stir; milk catches easily during "
            "the long simmer.",
            "Cook the rice until fully soft before the jaggery goes in; the grains do not soften further "
            "once it is sweetened.",
            "Grate the jaggery finely so it melts in the hot milk without going back on the stove.",
            "For children under 5, crush the cashews finely or leave them out; "
            "they can choke on whole cashews and large pieces.",
        ],
        variations=[
            "Palm jaggery: use the same amount of grated palm jaggery for a darker colour and a deeper, "
            "smoky sweetness.",
            "Pesarapappu paramannam: dry-roast 2 tbsp split moong dal until light golden, wash it and cook "
            "it with the rice.",
            "Coconut: fry 2 tbsp thin slivers of dry coconut in the ghee along with the cashews.",
        ],
        serving="Serve warm as naivedyam at the Diwali or Lakshmi puja, then as the sweet at the festive "
                "meal, within 2 hours of cooking. Some like it chilled the next day.",
        storage="Cool leftovers quickly, put them in the fridge within 2 hours of cooking and eat them within 1 day. It sets thick when chilled; "
                "stir in a little warm milk, off the heat, before serving.",
        faq=[
            ("Why did my paramannam curdle after adding jaggery?",
             "Jaggery stirred into milk that is still on the heat or boiling can make it split. Switch off, "
             "let the paramannam rest for about 5 minutes, then stir in the grated jaggery."),
            ("Can I use palm jaggery instead of cane jaggery?",
             "Yes. Use the same amount of grated palm jaggery (thati bellam). The paramannam turns darker "
             "and tastes deeper and slightly smoky."),
            ("Which rice is best for paramannam?",
             "A short-grain rice such as sona masoori cooks soft and creamy in milk. Long-grain basmati "
             "keeps its grains separate and gives a thinner paramannam."),
            ("How do I fix paramannam that has become too thick?",
             "Stir in a few spoons of warm milk, off the heat, until it loosens. It thickens as it cools, so "
             "stop when it is a little thinner than you want."),
        ],
        packs=["cane-jaggery"],
        category="Dessert",
        keywords="bellam paramannam, paramannam, jaggery rice kheer, gud wali kheer, Sankranti sweet",
    ),
    dict(
        slug="chimmili", post="2026-11-12_recipe-chimmili",
        # 22-12-2026 (Bhargava: "go ahead with the Sankranti titles"): the page moved from Nagula Chavithi (13-11, past)
        # to Sankranti. The festival word in Telugu and Hindi is the site's back-checked one (సంక్రాంతి, संक्रांति).
        name="Chimmili for Sankranti",
        ld_desc=True,                      # JSON-LD/video description = desc (the intro opens with Nagula Chavithi history)
        gloss="Sesame Jaggery Balls",      # ADDED: English gloss
        te="సంక్రాంతికి చిమ్మిలి", hi="संक्रांति के लिए तिल-गुड़ के लड्डू", sa="तिलगुडगोलकाः",
        # the 12-11 post's approved names (Nagula Chavithi), so check_against_social() still compares like with like
        post_te="నాగుల చవితికి చిమ్మిలి", post_hi="नागुल चविति के लिए तिल-गुड़ के लड्डू",
        te_tr="Nuvvula Chimmili",          # ADDED: the usual Telugu name (nuvvulu = sesame)
        hi_tr="Til-Gud Ke Laddoo",         # ADDED: transliteration of the approved Hindi name
        alt=["Chimmili", "చిమ్మిలి", "तिल-गुड़ के लड्डू"],
        eyebrow="Sankranti recipe · makes about 12",
        title="Chimmili Sweet for Sankranti · Sesame Jaggery Balls Recipe | 1acrefarms",
        desc="Nuvvula chimmili (til gud laddoo) for Sankranti: roasted sesame and cane jaggery with cardamom, shaped into about 12 balls in 30 minutes. Keeps a week.",
        approved=dict(
            ingredients=["1 cup white sesame seeds", "¾ cup grated cane jaggery", "¼ tsp cardamom powder"],
            steps=["Dry-roast the sesame on a low flame till it crackles and turns light golden. Cool.",
                   "Grind the sesame coarsely in short pulses.",
                   "Add the jaggery and cardamom; pulse till it comes together.",
                   "Shape into small balls."],
            meta="Makes about 12 · keeps a week in an airtight jar."),
        intro=[
            "Chimmili is a small Telugu sweet of roasted sesame and jaggery, ground coarsely and rolled into "
            "balls. It is one of the offerings made on Nagula Chavithi in Karthika masam, along with "
            "chalimidi and the milk poured at the snake anthill (putta). Sesame and jaggery sweets like it "
            "are made again at Sankranti.",
            "Roasted sesame gives it a nutty, toasty taste, and cane jaggery a caramel sweetness. The texture "
            "is soft and a little crumbly, and each ball is gone in two bites. This recipe makes about 12.",
        ],
        quick="Make chimmili at home: roast sesame till it crackles, grind coarsely, pulse with grated cane "
              "jaggery and cardamom, shape into balls.",
        te_line="ఇంట్లోనే చిమ్మిలి: నువ్వులు చిటపటలాడే వరకు వేయించి, 5 నిమిషాలు "
                "చల్లార్చి, బరకగా పొడి చేసి, తురిమిన చెరుకు బెల్లం, యాలకుల పొడితో కలిపి "
                "ఉండలు చేయండి.",
        hi_line="घर पर तिल-गुड़ के लड्डू: तिल को चटकने तक भूनें, 5 मिनट ठंडा करें, दरदरा "
                "पीसें, फिर कसा हुआ गन्ने का गुड़ और इलायची मिलाकर लड्डू बनाएँ।",
        te_more="నువ్వులు గోరువెచ్చగా ఉన్నప్పుడే బెల్లంతో కలిపి, త్వరగా ఉండలు చుట్టండి.",
        hi_more="तिल हल्के गरम रहते ही गुड़ के साथ पीसें और जल्दी से लड्डू बाँध लें।",
        times=(15, 10, 30),
        time_note="Total includes 5 minutes for the roasted sesame to cool. Allow 15 minutes more for the balls to cool before storing.",
        yields=("Makes", "About 12", "About 12 balls"),
        groups=[
            (None, [
                ("1 cup white sesame seeds", "about 150 g"),
                ("¾ cup grated cane jaggery", "lightly packed; soft jaggery binds best"),
                ("¼ tsp cardamom powder", ""),
                ("1 tsp ghee, for greasing your palms", ""),                     # ADDED
            ]),
        ],
        steps=[
            "Grate the jaggery and measure out the sesame before you start; once the sesame is roasted, "
            "the rest moves quickly.",
            "Heat a heavy kadai or pan on low heat for a minute. Add the sesame; no oil or ghee is needed.",
            "Dry-roast the sesame on a low flame till it crackles and turns light golden. Stir all the time; "
            "the seeds start to pop and smell nutty after 4–6 minutes. Do not let them turn brown.",
            "Tip the sesame onto a wide plate straight away so it stops browning. Cool it for about "
            "5 minutes, until it is just warm to the touch.",
            "Grind the sesame coarsely in short pulses. Use the small jar of the mixer and pulse 3–4 times, "
            "a second or two at a time; stop while you can still see broken seeds.",
            "Add the jaggery and cardamom; pulse till it comes together. This takes 4–6 more short pulses; "
            "switch off the mixie and scrape down the sides once. A pinch pressed between your fingers should hold its shape.",
            "If the mixture is too dry to hold, add 1–2 tsp more grated jaggery and pulse once or twice "
            "again.",
            "Tip the mixture into a bowl and grease your palms lightly with ghee.",
            "Shape into small balls. Take a heaped tablespoon at a time, press it firmly in your fist, then "
            "roll it smooth. Work quickly while the mixture is still warm, as it turns crumbly when it cools.",
            "Leave the balls on a plate until they cool completely, about 15 minutes, then store them in an "
            "airtight jar.",
        ],
        tips=[
            "Roast on a low flame and keep stirring; sesame goes from golden to burnt quickly, and burnt "
            "sesame tastes bitter.",
            "Grind in short pulses only; long runs turn sesame into an oily paste.",
            "Shape while the mixture is warm. If it turns crumbly, pulse it once more with a teaspoon of "
            "grated jaggery.",
            "Soft jaggery binds best. If yours is hard, grate it finely so it blends in evenly.",
        ],
        variations=[
            "Palm jaggery: use the same amount of grated palm jaggery for darker chimmili with a smoky "
            "sweetness.",
            "Black sesame (nalla nuvvulu): roast and grind it the same way for darker, stronger-tasting balls.",
            "Peanut or coconut: pulse in 2 tbsp roasted peanuts or grated dry coconut with the jaggery. "
            "For children under 5, crush the peanuts finely or leave them out.",
            "Without a mixer: pound the warm sesame and jaggery together in a stone mortar (rolu) until the "
            "mixture holds, then shape.",
        ],
        serving="On Nagula Chavithi morning, offer chimmili with milk at the snake anthill (putta) or in "
                "your puja, then share them as prasadam. They also go well with evening tea.",
        storage="Keeps a week in an airtight jar. Store the jar at room temperature, in a dry place.",
        faq=[
            ("Why is my chimmili not holding together?",
             "The sesame may be under-ground, or the mixture may have cooled. Pulse it once more with "
             "1–2 tsp extra grated jaggery and shape it while it is still warm."),
            ("Why does my chimmili taste bitter?",
             "The sesame was roasted too dark. Roast it on a low flame only until it crackles and turns light "
             "golden, then tip it onto a plate at once so it stops browning."),
            ("Can I use palm jaggery instead of cane jaggery?",
             "Yes. Use the same amount of grated palm jaggery (thati bellam). The chimmili will be darker, "
             "with a deeper, slightly smoky sweetness."),
            ("When is Sankranti in 2027?",  # 22-12-2026: was "When is Nagula Chavithi in 2026?" (13-11-2026, past)
             "Bhogi is on Thursday, 14 January 2027, Sankranti on Friday, 15 January and Kanuma on Saturday, "
             "16 January. Chimmili is made in the days before, so it is ready for the festival."),
        ],
        packs=["cane-jaggery"],
        category="Sweet",
        keywords="chimmili, nuvvula chimmili, sesame jaggery balls, til gud laddoo, Sankranti sweet",
    ),
    dict(
        slug="pasupu-paalu", post="2026-11-16_recipe-pasupu-paalu",
        name="Warm Pasupu Paalu",
        gloss="Turmeric Milk",             # ADDED: English gloss
        te="పసుపు పాలు", hi="हल्दी वाला दूध", sa="हरिद्रादुग्धम्",
        te_tr="Pasupu Paalu",
        hi_tr="Haldi Wala Doodh",          # ADDED: transliteration of the approved Hindi name
        alt=["Haldi Doodh"],               # from the approved hashtag #HaldiDoodh
        eyebrow="Karthika Somavaram · 5 minutes",
        title="Turmeric Milk Recipe (Pasupu Paalu, Haldi Doodh) · పసుపు పాలు | 1acrefarms",
        desc="Pasupu paalu (haldi doodh) in 5 minutes: 1 cup milk simmered with ¼ tsp turmeric powder and a pinch of pepper, then 1 tsp jaggery stirred in off the heat.",
        approved=dict(
            ingredients=["1 cup milk", "¼ tsp turmeric powder", "A pinch of black pepper",
                         "1 tsp grated palm or cane jaggery"],
            steps=["Warm the milk with the turmeric and pepper; simmer 2 minutes.",
                   "Switch off and wait a minute.",
                   "Stir in the jaggery and serve warm."],
            meta="Strain through a fine sieve if you like it smooth."),
        intro=[
            "Pasupu paalu is warm milk simmered with a little turmeric and a pinch of black pepper, then "
            "sweetened with jaggery. It is an everyday cup in many Telugu homes, made on cool evenings and "
            "often through Karthika masam, the month of Somavaram (Monday) pujas and evening lamps.",
            "The turmeric turns the milk golden and gives it its own, slightly bitter taste, the pepper adds "
            "a little heat, and the jaggery rounds it off with a caramel sweetness. This recipe makes one cup "
            "in about 5 minutes.",
        ],
        quick="Simmer milk with turmeric and a pinch of pepper, switch off, then stir in a spoon of jaggery.",
        te_line="పాలలో పసుపు, చిటికెడు మిరియాల పొడి వేసి మరిగించి, స్టవ్ ఆపండి. ఒక నిమిషం "
                "తర్వాత 1 టీస్పూన్ తురిమిన బెల్లం కలపండి.",
        hi_line="दूध में हल्दी और चुटकी भर काली मिर्च डालकर उबालें। आँच बंद करके एक मिनट "
                "रुकें, फिर 1 छोटा चम्मच कसा हुआ गुड़ मिलाएँ।",
        te_more="మెత్తగా కావాలంటే సన్నని జల్లెడతో వడకట్టండి.",
        hi_more="एक कप दूध में चौथाई छोटा चम्मच हल्दी काफ़ी है; चाहें तो बारीक छलनी से छान लें।",
        times=(1, 4, 5),
        time_note="",
        yields=("Makes", "1 cup", "1 cup"),
        groups=[
            (None, [
                ("1 cup milk", "about 240 ml"),
                ("¼ tsp turmeric powder", "Turmeric Powder or Hill Turmeric Powder"),
                ("A pinch of black pepper", "powdered or crushed"),
                ("1 tsp grated palm or cane jaggery", "or to taste"),
                ("A pinch of cardamom powder (optional)", ""),                    # ADDED
            ]),
        ],
        steps=[
            "Pour the milk into a small steel saucepan.",
            "Add the turmeric and pepper (and the cardamom, if using) and stir until no specks of turmeric "
            "float on top. They mix in more evenly before the milk is heated.",
            "Set the pan on medium-low heat. Warm the milk with the turmeric and pepper; simmer 2 minutes. "
            "Count the 2 minutes once small bubbles appear around the edge and you have turned the heat to low.",
            "Stir now and then and keep an eye on the pan, as milk rises fast once it boils. If it starts to "
            "climb, lift the pan off the heat for a few seconds.",
            "It is ready when the milk is an even golden yellow and the raw smell of turmeric has gone.",
            "Switch off and wait a minute. The milk drops just below the boil, so the jaggery will not "
            "split it.",
            "For a smooth cup, pour the milk through a fine sieve into a tumbler or mug.",
            "Stir in the jaggery and serve warm. Stir for 20–30 seconds, until it dissolves, and taste for "
            "sweetness.",
        ],
        tips=[
            "Strain through a fine sieve if you like it smooth.",
            "Add the jaggery only after switching off; jaggery stirred into boiling milk can split it.",
            "Use a steel pan and spoon; turmeric stains plastic and wood.",
            "Making more? Use the same amounts for each cup of milk.",
        ],
        variations=[
            "Hill turmeric: use Hill Turmeric Powder (konda pasupu) in place of turmeric powder, in the same "
            "amount.",
            "Palm or cane jaggery: palm jaggery gives a deeper, slightly smoky sweetness; cane jaggery a "
            "lighter, caramel one.",
            "Milder cup: leave out the pepper and add a pinch of cardamom powder instead.",
        ],
        serving="Serve warm in a tumbler or mug, on a cool evening or after the Karthika Somavaram puja.",
        storage="Make it as you need it and drink it warm. Reheating after the jaggery is in can split the "
                "milk.",
        faq=[
            ("Why did my pasupu paalu curdle?",
             "Jaggery stirred into milk that is still boiling can make it split. Switch off the heat, wait "
             "about a minute, then stir in the grated jaggery."),
            ("How much turmeric should I use for one cup of milk?",
             "¼ tsp turmeric powder for 1 cup (about 240 ml) of milk. More than that makes the taste sharp "
             "and bitter."),
            ("Can I skip the black pepper?",
             "Yes. The pepper adds a little heat to the taste; leave it out, or use a pinch of cardamom "
             "instead, for a milder cup."),
            ("Should I use palm jaggery or cane jaggery?",
             "Either works, 1 tsp grated per cup. Palm jaggery tastes deeper and slightly smoky; cane jaggery "
             "is lighter and more like caramel."),
        ],
        packs=["turmeric-powder", "hill-turmeric-powder"],
        also=["palm-jaggery", "cane-jaggery"],  # ADDED: one "sweeten it with" line; the recipe uses either
        category="Drink",
        keywords="pasupu paalu, turmeric milk, haldi doodh, Karthika Somavaram",
    ),
]
RECIPES += [json.loads(f.read_text(encoding="utf-8")) for f in sorted(MORE.glob("*.json"))]
# Long steps ("step_paras": true, first on the Sankranti sweets, 26-12-2026): in the JSON a step has a line break after its first
# sentence (the card line) and between its paragraphs. r["steps"] is the plain text, for the structured data and every check;
# the paragraphs are in r["_paras"] (step_html).
for _r in RECIPES:
    if _r.get("step_paras"):
        _r["_paras"] = [s.split("\n") for s in _r["steps"]]
        _r["steps"] = [" ".join(p) for p in _r["_paras"]]

PACK_BY_SLUG = {p["slug"]: p for p in bp.PACKS}


def amazon(p):
    """The order link for a pack: its Amazon.in listing while buyable, otherwise our Amazon store (Amazon.in only)."""
    a = bp.amazon_link(p)
    if a:
        return f'<a class="rcp-amazon" href="{a}" target="_blank" rel="noopener">Buy on Amazon</a>'
    return f'<a class="rcp-amazon" href="{bp.AMAZON_STORE}" target="_blank" rel="noopener">Our Amazon store</a>'


def e(s):
    return html.escape(s, quote=True)


def iso(minutes):
    h, m = divmod(minutes, 60)
    return "PT" + (f"{h}H" if h else "") + (f"{m}M" if m or not h else "")


def items(r):
    return [text for _, group in r["groups"] for text, _ in group]


def sentences(text):
    """Approved step text split into sentences, without the closing full stop."""
    return [s.rstrip(".") for s in re.split(r"(?<=\.)\s+", text.strip()) if s]


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        sys.exit(f"{path} is not a PNG")
    return struct.unpack(">II", head[16:24])


def jpeg_size(path):
    """(width, height) from a JPEG's frame header."""
    data = path.read_bytes()
    if data[:2] != b"\xff\xd8":
        sys.exit(f"{path} is not a JPEG")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        if marker in (0xD8, 0x01) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    sys.exit(f"{path}: no frame header")


def webp_size(path):
    """(width, height) from a WebP file's first chunk (VP8, VP8L or VP8X)."""
    with open(path, "rb") as f:
        d = f.read(30)
    if len(d) < 30 or d[:4] != b"RIFF" or d[8:12] != b"WEBP":
        sys.exit(f"{path} is not a WebP")
    kind = d[12:16]
    if kind == b"VP8 ":
        w, h = struct.unpack("<HH", d[26:30])
        return w & 0x3FFF, h & 0x3FFF
    if kind == b"VP8L":
        b = int.from_bytes(d[21:25], "little")
        return (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
    if kind == b"VP8X":
        return int.from_bytes(d[24:27], "little") + 1, int.from_bytes(d[27:30], "little") + 1
    sys.exit(f"{path}: unknown WebP chunk {kind!r}")


def image_size(path):
    """(width, height) of a JPEG, PNG or WebP file."""
    suffix = path.suffix.lower()
    if suffix == ".png":
        return png_size(path)
    if suffix == ".webp":
        return webp_size(path)
    return jpeg_size(path)


# Share previews (og:image): every page states its image's width and height, read from the file (never assumed: the brand
# card is 1200x630, a dish photo 1600x900, a recipe card 1080x1350), and an alt text (image SEO, 22-12-2026). The brand
# card's alt keeps its English motto on every language, as the language homes do. Per-page cards (/assets/og/) wait for a
# re-render with the real logo lockup; until then guides, hubs and language homes keep the brand card.
OG_DEFAULT = f"{SITE}/assets/og-image.jpg"
OG_DEFAULT_ALT = "1acrefarms: Let the soil breathe again."


def og_image_meta(url, alt=None):
    """og:image, og:image:width, og:image:height and og:image:alt lines (head indent). alt may be left out only for the
    brand card."""
    if alt is None:
        if url != OG_DEFAULT:
            sys.exit(f"og:image {url} needs an alt text")
        alt = OG_DEFAULT_ALT
    if not url.startswith(SITE + "/"):
        sys.exit(f"og:image {url} is not on {SITE}")
    f = ROOT / url[len(SITE) + 1:]
    if not f.is_file():
        sys.exit(f"og:image {url}: no such file in the repo")
    w, h = image_size(f)
    return (f'  <meta property="og:image" content="{url}" />\n'
            f'  <meta property="og:image:width" content="{w}" />\n'
            f'  <meta property="og:image:height" content="{h}" />\n'
            f'  <meta property="og:image:alt" content="{e(alt)}" />')


def dish_tags(r):
    """A CC BY-SA photo ("dish_credit") is shown whole and unchanged: only the 4:3 file, no 16:9 and no 1:1 (Sankranti
    sweets, 26-12-2026). Its og:image and video poster are the 16:9 recipe card (wide_image)."""
    return ("4x3",) if r.get("dish_credit") else DISH_TAGS


def wide_image(r, d):
    """The 16:9 picture for og:image and the video poster: the dish photo, or the recipe card when the photo stays whole."""
    if not r.get("dish_credit"):
        return f"{d['base']}-16x9.jpg"
    card = f"/assets/recipes/{r['slug']}-16x9.jpg"
    if not (ROOT / card[1:]).exists():
        sys.exit(f"{r['slug']}: {card} is missing (the photo is not cropped, so the 16:9 recipe card stands in)")
    return card


def dish(r):
    """The recipe's finished-dish photo set, or None while it has only the text card:
    {"base": "/assets/recipes/<slug>-dish", "w": hero width, "h": hero height}."""
    d = ROOT / "assets" / "recipes"
    tags = dish_tags(r)
    files = [d / f"{r['slug']}-dish-{t}.jpg" for t in tags + ("hero",)] + [d / f"{r['slug']}-dish-hero.webp"]
    have = [f for f in files if f.exists()]
    if not have:
        return None
    if len(have) != len(files):
        sys.exit(f"{r['slug']}: dish photo set incomplete, missing "
                 f"{[f.name for f in files if f not in have]}; run tools/make_recipe_dish_photos.py {r['slug']}")
    big = [f.name for f in files if f.stat().st_size > IMG_LIMIT]
    if big:
        sys.exit(f"{r['slug']}: over {IMG_LIMIT // 1000} KB: {big}")
    w, h = jpeg_size(d / f"{r['slug']}-dish-hero.jpg")
    return {"base": f"/assets/recipes/{r['slug']}-dish", "w": w, "h": h}


def refresh_image(r):
    """Copy the post's feed.png render to /assets/recipes/<slug>.png when the site has no card yet (and docs/ is here)."""
    dst = ROOT / "assets" / "recipes" / f"{r['slug']}.png"
    src = SOCIAL / "posts_v2" / r["post"] / "feed.png"
    if src.exists() and dst.exists() and src.stat().st_mtime > dst.stat().st_mtime and src.read_bytes() != dst.read_bytes():
        print(f"note: {r['slug']}: the post's feed.png is newer than the site card; the site card stays")
    if src.exists() and not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
        if dst.stat().st_size > IMG_LIMIT:
            subprocess.run(["sips", "-Z", "960", str(dst)], check=True, capture_output=True)
        print("copied", src.relative_to(ROOT), "->", dst.relative_to(ROOT), f"({dst.stat().st_size // 1024} KB)")
    if not dst.exists():
        sys.exit(f"missing {dst.relative_to(ROOT)} and no render at {src.relative_to(ROOT)}")
    if dst.stat().st_size > IMG_LIMIT:
        sys.exit(f"{dst.relative_to(ROOT)} is over {IMG_LIMIT // 1000} KB; shrink it with: sips -Z 960 {dst}")
    return png_size(dst)


# The recipe card as WebP next to its PNG (image SEO, 22-12-2026): about 70 KB instead of about 200 KB, same pixels to the
# eye (PSNR 41.5-42.8 dB, text, logo and pouch checked at 100 %). Pages show it through <picture> with the PNG as the
# fallback; the PNG stays for "Open full size", the og:image and the Recipe image (a WebP forwarded on WhatsApp arrives as a
# sticker). cwebp -q 86 -m 6 gives byte for byte the reviewed 22-12 set, so a rebuild never changes those files.
CWEBP = shutil.which("cwebp") or "/opt/homebrew/bin/cwebp"
CWEBP_ARGS = ["-q", "86", "-m", "6", "-metadata", "none"]


def refresh_webp(r, size):
    """Make /assets/recipes/<slug>.webp from the PNG when it is missing, older than the PNG or a different size; stop the
    build if a card still has no WebP of the PNG's size."""
    png = ROOT / "assets" / "recipes" / f"{r['slug']}.png"
    webp = png.with_suffix(".webp")
    stale = not webp.exists() or webp.stat().st_mtime < png.stat().st_mtime or webp_size(webp) != tuple(size)
    if stale:
        if not shutil.which(CWEBP):  # an absolute path is found too, if it is executable
            sys.exit(f"{webp.relative_to(ROOT)} is missing or older than the PNG, and cwebp is not installed "
                     f"(brew install webp), so the card cannot be made")
        subprocess.run([CWEBP, *CWEBP_ARGS, str(png), "-o", str(webp)], check=True, capture_output=True)
        print("made", webp.relative_to(ROOT), f"({webp.stat().st_size // 1024} KB)")
    if not webp.exists() or webp_size(webp) != tuple(size):
        sys.exit(f"{webp.relative_to(ROOT)}: missing or not {size[0]}x{size[1]} like the PNG")
    if webp.stat().st_size > IMG_LIMIT:
        sys.exit(f"{webp.relative_to(ROOT)} is over {IMG_LIMIT // 1000} KB")


def card_picture(png, img_tag):
    """A recipe card <img> (PNG) inside <picture> with the WebP as the first choice. The <img> is the page's earlier tag,
    unchanged: bp.body_hash() leaves this exact wrapper out, so switching to WebP moved no sitemap <lastmod>."""
    return f'<picture><source type="image/webp" srcset="{png[:-len(".png")]}.webp" />{img_tag}</picture>'


def approved_inside(r):
    """Where the approved text is missing from the fuller recipe (works without docs/)."""
    a, missing = r["approved"], []
    shown = set(items(r))
    missing += [f"ingredient {part!r}" for line in a["ingredients"] for part in line.split(" · ")
                if part not in shown]
    steps = " ".join(r["steps"])
    missing += [f"step {s!r}" for step in a["steps"] for s in sentences(step) if s not in steps]
    extra = " ".join(r["tips"] + [r["storage"], f"{r['yields'][0]} {r['yields'][1]}"]).lower()
    missing += [f"tip {part!r}" for part in a["meta"].rstrip(".").split(" · ") if part.lower() not in extra]
    return missing


def check_against_social():
    """Warn (don't stop) if the approved copy in docs/ changed since this file was written."""
    if not SPECS.exists():
        return
    specs = {s["id"]: s for f in (SPECS, RECIPE_SPECS) if f.exists() for s in json.loads(f.read_text(encoding="utf-8"))}
    cal = {c["id"]: c for c in json.loads(CALENDAR.read_text(encoding="utf-8"))} if CALENDAR.exists() else {}
    emoji = re.compile(r"[☀-➿\U0001F000-\U0001FAFF]\s*")
    for r in RECIPES:
        s, c, drift = specs.get(r["post"]), cal.get(r["post"]), []
        if not s:
            drift.append("post not in month_specs.json")
        else:
            drift += [k for k in ("ingredients", "steps", "meta") if s[k] != r["approved"][k]]
            # post_te/post_hi: the post's names when the page has since renamed the dish (chimmili, 22-12-2026)
            drift += [k for k in ("te", "hi") if s[k] != r.get("post_" + k, r[k])]
            if s.get("sa") and s["sa"] != r["sa"]:
                drift.append(f"sa: post {s['sa']} vs page {r['sa']}")
        if c:
            en, te, hi = c["caption"].split("\n")[:3]
            for label, line, ours in (("en", en, r["quick"]), ("te", te, r["te_line"]), ("hi", hi, r["hi_line"])):
                if emoji.split(line, 1)[-1].strip() not in ours:
                    drift.append(f"caption {label}")
        if drift:
            print(f"WARNING {r['slug']}: approved copy changed or differs ({', '.join(drift)}); check {r['post']}")


def check_recipe(r):
    """Stop the build if a recipe falls below the page standard or loses its approved text."""
    words = len(" ".join(r["intro"]).split())
    problems = []
    if len(r["intro"]) != 2 or not 60 <= words <= 120:
        problems.append(f"intro should be 2 paragraphs, 60-120 words (has {len(r['intro'])}, {words})")
    for key, lo, hi in (("steps", 8, 12), ("tips", 3, 5), ("variations", 2, 4), ("faq", 3, 4)):
        if not lo <= len(r[key]) <= hi:
            problems.append(f"{key}: {len(r[key])} (want {lo}-{hi})")
    prep, cook, total = r["times"]
    if total < prep + cook:
        problems.append("total time is less than prep + cook")
    problems += approved_inside(r)
    if problems:
        sys.exit(f"{r['slug']}: " + "; ".join(problems))


def check_copy(name, page):
    hit = CLAIMS.search(page)
    if hit:
        sys.exit(f"Claim word in {name}: {hit.group(0)!r}")
    text = re.sub(r"<[^>]+>", " ", page)
    phone = PHONE.search(text)
    if phone:
        sys.exit(f"Phone number in the text of {name}: {phone.group(0)!r}")
    title = html.unescape(re.search(r"<title>(.*?)</title>", page).group(1))
    if len(title) > 65:
        print(f"WARNING {name}: title is {len(title)} characters")
    # Google shows ~155 characters of the description: lead with the Latin name people type and real numbers, never
    # with Telugu script (that belongs on the /te/ page). SEO audit R1/R2, 11-12-2026.
    m = re.search(r'<meta name="description" content="([^"]*)"', page)
    desc = html.unescape(m.group(1)) if m else ""
    if re.match(r"[\u0c00-\u0c7f]", desc):
        sys.exit(f"{name}: the meta description starts with Telugu script; lead with the Latin name people type")
    if len(desc) > 170:
        print(f"WARNING {name}: description is {len(desc)} characters (Google cuts at ~155-160)")


def head(title, desc, url, og_type, og_title, og_image, ld, og_alt=None):
    json.loads(ld)  # stop here if the JSON-LD is not valid JSON
    return f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}" />
{bp.ROBOTS_META}
  <link rel="canonical" href="{url}" />
  <meta property="og:type" content="{og_type}" />
  <meta property="og:site_name" content="1acrefarms" />
  <meta property="og:url" content="{url}" />
  <meta property="og:title" content="{e(og_title)}" />
  <meta property="og:description" content="{e(desc)}" />
{og_image_meta(og_image, og_alt)}
  <meta property="og:locale" content="en_IN" />
  <meta name="twitter:card" content="summary_large_image" />
  <script type="application/ld+json">
{ld}
  </script>
{bp.HEAD_ASSETS}
</head>"""


def crumbs_ld(*links):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u}
                            for i, (n, u) in enumerate(links, 1)],
    }


def published(r):
    """First git commit of the recipe (tools/recipes/<slug>.json, or its entry in this file), kept in
    tools/lastmod.json so it never moves."""
    known = bp.LASTMOD["recipe_published"]
    if r["slug"] not in known:
        f = MORE / f"{r['slug']}.json"
        d = (bp.git_first_date("--diff-filter=A", "--", str(f.relative_to(ROOT))) if f.exists() else
             bp.git_first_date("-S", f'slug="{r["slug"]}"', "--", "tools/build_recipes.py"))
        known[r["slug"]] = d or bp.TODAY.isoformat()
    return known[r["slug"]]


def recipe_images(r):
    """Recipe `image`: the finished dish in 16:9, 4:3 and 1:1 (tools/make_recipe_dish_photos.py); the text cards are not
    "the completed dish", so they leave this list once a photo exists (they stay on the page). Until then: the card in
    16:9, 4:3 and 1:1 (tools/make_recipe_wide_cards.py), then the 4:5 card."""
    d = dish(r)
    if d:
        return [f"{SITE}{d['base']}-{t}.jpg" for t in dish_tags(r)]
    return [f"{SITE}/assets/recipes/{r['slug']}-{t}.jpg" for t in ("16x9", "4x3", "1x1")
            if (ROOT / "assets" / "recipes" / f"{r['slug']}-{t}.jpg").exists()] + [f"{SITE}/assets/recipes/{r['slug']}.png"]


def recipe_ld(r, url):
    prep, cook, total = r["times"]
    names = [r["gloss"], r["te"], r["hi"], r["sa"], r["te_tr"], r["hi_tr"]] + r["alt"]
    d = dish(r)
    return {
        "@type": "Recipe",
        "@id": url + "#recipe",
        "name": r["name"],
        "alternateName": list(dict.fromkeys(n for n in names if n != r["name"])),
        # ld_desc (optional): "desc" instead of intro[0] when the intro leads with an out-of-season festival (chimmili, 22-12-2026)
        "description": r["desc"] if r.get("ld_desc") else r["intro"][0],
        "image": recipe_images(r),
        "author": {"@type": "Organization", "@id": f"{SITE}/#business", "name": "1acrefarms", "url": f"{SITE}/"},
        "datePublished": published(r),
        "recipeCuisine": "Andhra / Telugu",
        "recipeCategory": r["category"],
        "keywords": r["keywords"],
        "prepTime": iso(prep),
        "cookTime": iso(cook),
        # ld_no_total (optional, chia 02-01-2027): no total when the cooling time has no source
        **({} if r.get("ld_no_total") else {"totalTime": iso(total)}),
        "recipeYield": r["yields"][2],
        "recipeIngredient": items(r),
        "recipeInstructions": [{"@type": "HowToStep", "position": i, "text": s, "url": f"{url}#step-{i}"}
                               for i, s in enumerate(r["steps"], 1)],
        **({"video": bp.video_ld(f"recipe-{r['slug']}", r["name"], r["desc"] if r.get("ld_desc") else r["intro"][0],
                                 thumb=f"{SITE}{wide_image(r, d)}" if d else None)}
           if f"recipe-{r['slug']}" in bp.VIDEOS else {}),
    }


def faq_ld(r, url):
    return {
        "@type": "FAQPage",
        "@id": url + "#faq",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                       for q, a in r["faq"]],
    }


def po_price(p):
    """08-11-2026: the MRP line only while the pack is buyable on Amazon.in (bp.shows_price)."""
    return f"\n              <span class=\"po-price\">MRP ₹{p['mrp']} · {p['g']} g</span>" if bp.shows_price(p) else ""


def buy_now(p, cls="rcp-amazon"):
    """"Buy now" on this website, before the Amazon link, for a pack sold here (24-12-2026)."""
    return (f'\n            <a class="{cls}" href="{bp.checkout_href(buy=p["code"])}" rel="nofollow">Buy now</a>'
            if bp.direct(p) else "")


def made_with(r):
    cards = []
    for slug in r["packs"]:
        p = PACK_BY_SLUG[slug]
        cards.append(f"""          <div class="rcp-pack">
            <a href="/{p['slug']}/"><img src="/assets/packs/{p['pack']}" alt="{p['name']} {p['g']} g pack" width="800" height="1122" loading="lazy" /></a>
            <div>
              <a class="po-name" href="/{p['slug']}/">{p['name']}</a>
              <span class="po-te"><span lang="te">{p['te']}</span> · <span lang="sa">{p['sa']}</span> · {p['local']}</span>{po_price(p)}
              <span class="rcp-pack-links">{buy_now(p)}{amazon(p)}<a href="/{p['slug']}/">See the pack</a></span>
            </div>
          </div>""")
    also = ""
    if r.get("also"):
        links = " or ".join(f'<a href="/{s}/">{PACK_BY_SLUG[s]["name"]}</a>' for s in r["also"])
        lead = "Sweeten it with" if all(PACK_BY_SLUG[s]["section"] == "jaggery" for s in r["also"]) else "Also good with"
        also = f'\n          <p class="rcp-also">{lead} {links}.</p>'
        # 07-11-2026: a single buyable "also" pack gets the same Buy on Amazon link as the made-with cards, on its
        # own line so the translated "Also good with" piece stays as it is ("Buy on Amazon" is already translated).
        if len(r["also"]) == 1 and bp.amazon_link(PACK_BY_SLUG[r["also"][0]]):
            also += f'\n          <p class="rcp-also rcp-also-buy"><span class="rcp-pack-links">{amazon(PACK_BY_SLUG[r["also"][0]])}</span></p>'
    # Buyer guides about these packs. The label is the guide's own eyebrow ("Guide · jaggery") and the link its
    # short name: both are already translated pieces, so the 22 language copies need no new strings.
    import build_guides as bg  # lazy: build_guides imports this module
    eyebrow = {f"/learn/{g['slug']}/": g["eyebrow"] for g in bg.GUIDES}
    guides = dict(gl for s in r["packs"] for gl in bg.links_by_pack().get(s, ()))
    also += "".join(f'\n          <p class="rcp-also rcp-guide"><span>{e(eyebrow[u])}</span> <a href="{u}">{e(n)}</a></p>'
                    for u, n in guides.items())
    return f"""        <div class="rcp-made">
          <p class="eyebrow">Made with</p>
{chr(10).join(cards)}{also}
        </div>"""


COOK = {k: v for k, v in json.loads((ROOT / "tools" / "recipe_packs.json").read_text(encoding="utf-8")).items() if k[0] != "_"}
PACK_BY_CODE = {p["code"]: p for p in bp.PACKS}


def cook_packs(r):
    """(needs, optional): the packs on sale today that this dish uses, from tools/recipe_packs.json, the ONE list for the box
    on the page and the short cart link /cook/<recipe>/. A pack that is not on sale is left out; a "later" pack
    (seedless-tamarind) joins on the first build after the pack with that address goes on sale."""
    x = COOK[r["slug"]]

    def pick(codes, words):
        packs = [PACK_BY_CODE[c] for c in codes] + [p for w in words for p in bp.PACKS if w == p["slug"]]
        return [p for p in packs if bp.direct(p) and bp.shows_price(p)]
    needs = pick(x["needs"], x.get("later_needs", []))
    return needs, [p for p in pick(x["optional"], x.get("later_optional", [])) if p not in needs]


def cook_href(packs, lang=None):
    return bp.checkout_href(lang, buy=",".join(p["code"] for p in packs))


FESTIVAL = ("CBEL", "CASH", "TBEL", "TEJA", "TURM")  # the packs of /sankranti/ (tools/build_sankranti.py), one of each
FESTIVAL_DISHES = ("ariselu", "bellam-pongali", "sunnundalu", "andhra-kodi-kura",
                   "kajjikayalu", "nuvvula-undalu", "poornam-boorelu", "chakralu", "chimmili")


def festival_line(r):
    """On the Sankranti dishes: the order-by lines, each inside its own dates (OFFER_JS switches them). Pieces every language
    file has. build_sankranti adds the way to /sankranti/ after it on the English and Telugu pages."""
    o = next((x for x in bp.OFFER_DOCS if x["id"] == "sankranti-2027"), None)
    if r["slug"] not in FESTIVAL_DISHES or not o or not bp.tips(o):
        return ""
    lines = " ".join(f'<span data-when{bp.when(a, b)}{"" if now else " hidden"}>{e(bp._txt(o, part))}</span>' for part, a, b, now in bp.tips(o))
    return f"""
            <p class="rmt-fest price-states">{lines}</p>"""


def made_top(r):
    """Near the recipe's name: EVERY pack the dish needs, one row each, and one button that takes them all to the checkout
    (24-12-2026, Bhargava: "for each recipe have users buy multiple items"). One pack: its row carries Buy now. Several: each
    row has "Add to cart" and the button under them has Buy now + today's total. Optional packs follow with their own
    "Add to cart", outside the button's total. Built ONLY from pieces the language files already translate, with whitespace between the elements, so the 22
    language copies need no new string; phone.js gives "Add to cart" its after-tap words in each language."""
    needs, optional = cook_packs(r)
    if not needs:
        return ""

    def row(p, cls, button, tag=""):
        return f"""            <p class="gd-line {cls}">
              <a class="gd-img" href="/{p['slug']}/"><img src="/assets/packs/{p['pack']}" alt="{p['name']} {p['g']} g pack" width="800" height="1122" decoding="async" /></a>
              <a class="po-name" href="/{p['slug']}/">{p['name']}</a>{tag}
              <span class="gd-g"><span>{p['g']} g</span> {bp.short_price(p)}</span>
              {button}
            </p>"""

    def add(p):
        return (f'<a class="btn btn-wa gd-buy" href="{bp.checkout_href(add=p["code"])}" rel="nofollow" '
                f'data-cart-add="{p["code"]}">Add to cart</a>')
    if len(needs) == 1:
        rows = [row(needs[0], "rmt-need", f'<a class="btn btn-primary gd-buy rmt-buy" href="{cook_href(needs)}" rel="nofollow">Buy now</a>')]
    else:
        rows = [row(p, "rmt-need rmt-add", add(p)) for p in needs]
        rows.append(f"""            <p class="rmt-all">
              <a class="btn btn-primary rmt-buy" href="{cook_href(needs)}" rel="nofollow"><span class="rmt-word">Buy now</span> {bp.short_total(needs)}</a>
            </p>""")
    # "Optional" beside the name: a guest with a nut allergy must see that the dish is made without this pack too
    rows += [row(p, "rmt-opt rmt-add", add(p), '\n              <span class="rmt-tag">Optional</span>') for p in optional]
    import build_soon  # packs of this dish that are not on sale yet: picture and name, no button, never in the cart link
    rows += build_soon.recipe_rows(r)
    return f"""
          <div class="gd-top rcp-made-top">
            <p class="eyebrow">Made with</p>
            <p class="gd-free">Free delivery</p>{festival_line(r)}
{chr(10).join(rows)}
          </div>"""


def offer_js(r):
    """The script that switches made_top's dated prices; after <main>, because i18n_pages cannot read a script inside it."""
    needs, optional = cook_packs(r)
    o = next((x for x in bp.OFFER_DOCS if x["id"] == "sankranti-2027"), None)
    dated = r["slug"] in FESTIVAL_DISHES and o and bp.BUILD_NOW < bp._win(o)[1]  # festival_line, and build_sankranti's link after it
    return bp.OFFER_JS if dated or any(bp.offer_states(p) for p in needs + optional) else ""


def cook_links():
    """/cook/<recipe>/: the short address people read off a reel and type (24-12-2026, Bhargava: "a single cart link for all
    those products"). It adds at least one of each pack the dish needs to the cart and opens the checkout, where the buyer
    sees every pack and the total. Printed on reels: never rename or remove one. The utm_ words stay on the address; cook=
    tells Analytics which dish. Not indexed and not in the sitemap. 404.html sends a mistyped one to the recipes."""
    out = ROOT / "cook"
    pages = {}
    for r in RECIPES:
        needs, _ = cook_packs(r)
        to = f"{bp.CHECKOUT_PATH}?buy={','.join(p['code'] for p in needs)}&cook={r['slug']}" if needs else f"/recipes/{r['slug']}/"
        pages[r["slug"]] = (to, r["name"])
    festival = [PACK_BY_CODE[c] for c in FESTIVAL if bp.direct(PACK_BY_CODE[c]) and bp.shows_price(PACK_BY_CODE[c])]
    pages["sankranti"] = (f"{bp.CHECKOUT_PATH}?buy={','.join(p['code'] for p in festival)}&cook=sankranti" if festival
                          else "/sankranti/", "Sankranti cooking")  # every pack of /sankranti/ (02-01-2027)
    pages[""] = ("/recipes/", "Recipes")
    for slug, (to, name) in pages.items():
        f = out / slug / "index.html"
        f.parent.mkdir(parents=True, exist_ok=True)
        href = to.replace("&", "&amp;")
        f.write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="robots" content="noindex, follow" />
  <title>{e(name)} · 1acrefarms</title>
{bp.ICON_LINKS}
  <script>(function () {{ var to = {json.dumps(to)}, q = location.search.slice(1); location.replace(to + (q ? (to.indexOf("?") > 0 ? "&" : "?") + q : "")); }})();</script>
  <noscript><meta http-equiv="refresh" content="0; url={href}" /></noscript>
</head>
<body>
  <p style="font: 18px/1.5 sans-serif; padding: 24px"><a href="{href}">{e(name)}: open the cart</a></p>
</body>
</html>
""", encoding="utf-8")
    for f in out.glob("*/index.html"):
        if f.parent.name not in pages:
            sys.exit(f"cook/{f.parent.name}/ has no recipe: this address may be printed on a reel, keep it (tools/recipe_packs.json)")
    nf = ROOT / "404.html"
    body, n = re.subn(r"var COOK = \[.*?\];", lambda _: f"var COOK = {json.dumps(sorted(x for x in pages if x))};",
                      nf.read_text(encoding="utf-8"), count=1)
    if n != 1:
        sys.exit("404.html: the line 'var COOK = [...];' is missing")
    nf.write_text(body, encoding="utf-8")
    print(f"wrote cook/: {len(pages) - 1} short cart links")


def related(r, n=6):
    """'More recipes' on a recipe page (SEO audit R6, 11-12-2026): 6 related recipes instead of all of them, so each page
    stays about its own dish (a 23-tile grid made every page rank weakly for every dish). Same main pack first, then
    recipes sharing any pack, then the same category; then (so every page shows 6: paramannam had only 3) recipes whose
    main pack is in the same shelf section (jaggery / spices / nuts), then the rest in list order. The hub /recipes/
    keeps every tile."""
    same_main = [q for q in RECIPES if q is not r and q["packs"][0] == r["packs"][0]]
    shares = [q for q in RECIPES if q is not r and q not in same_main and set(q["packs"]) & set(r["packs"])]
    same_cat = [q for q in RECIPES if q is not r and q not in same_main + shares and q["category"] == r["category"]]
    picked = same_main + shares + same_cat
    section = PACK_BY_SLUG[r["packs"][0]]["section"]
    same_section = [q for q in RECIPES if q is not r and q not in picked and PACK_BY_SLUG[q["packs"][0]]["section"] == section]
    rest = [q for q in RECIPES if q is not r and q not in picked + same_section]
    return (picked + same_section + rest)[:n]


def tile(r):
    p = PACK_BY_SLUG[r["packs"][0]]
    label, shown, _ = r["yields"]
    # "Makes 20" with hours of soaking: the number, not "385 minutes"
    when = f"{label} {shown}" if label == "Serves" or shown.lower().startswith("about") or r.get("hours") else f"{r['times'][2]} minutes"
    png = f"/assets/recipes/{r['slug']}.png"
    img = f'<img src="{png}" alt="{e(r["name"])} recipe card" width="{r["_w"]}" height="{r["_h"]}" loading="lazy" />'
    return f"""        <a class="rcp-tile" href="/recipes/{r['slug']}/">
          {card_picture(png, img)}
          <span class="rt-name">{e(r['name'])}</span>
          <span class="rt-names"><span lang="te">{r['te']}</span> · <span lang="hi">{r['hi']}</span> · <span lang="sa">{r['sa']}</span></span>
          <span class="rt-line">With {p['name']} · {when.lower()}</span>
        </a>"""


def ingredients_html(r):
    out = []
    for heading, group in r["groups"]:
        if heading:
            out.append(f'          <h3 class="rcp-group">{e(heading)}</h3>')
        lis = "\n".join(
            f"            <li>{e(text)}" + (f' <span class="rcp-note">{e(note)}</span>' if note else "") + "</li>"
            for text, note in group)
        out.append(f'          <ul class="rcp-ing">\n{lis}\n          </ul>')
    if r.get("tools"):  # what must stand ready before a hot syrup: not an ingredient, so not in the structured data
        out.append(f'          <h3 class="rcp-group">{e(r["tools"][0])}</h3>\n          <ul class="rcp-ing">\n' +
                   "\n".join(f"            <li>{e(x)}</li>" for x in r["tools"][1]) + "\n          </ul>")
    return "\n".join(out)


def clock(r, m):
    """Minutes as on every page; a recipe with "hours": true (soaking overnight) shows 930 as "15 h 30 min"."""
    if not r.get("hours") or m < 60:
        return f"{m} min"
    return f"{m // 60} h" + (f" {m % 60} min" if m % 60 else "")


def step_html(r, i):
    """One step: plain text, or its first sentence in bold on a line of its own with the details below it."""
    if "_paras" not in r:
        return e(r["steps"][i - 1])
    lead, *rest = r["_paras"][i - 1]
    return f'<p class="rcp-lead">{e(lead)}</p>' + "".join(f"<p>{e(p)}</p>" for p in rest)


def bullets(lines):
    return "\n".join(f"            <li>{e(x)}</li>" for x in lines)


def video(r):
    d = dish(r)
    tag = bp.video_html(f"recipe-{r['slug']}", "rcp-video", poster=wide_image(r, d) if d else None) + \
        bp.more_shorts_html(f"/recipes/{r['slug']}/")  # our brand Shorts for this dish (English page only)
    return f"\n      {tag}\n" if tag else ""


def reel_of(r):
    """The recipe's approved reel, or None: "reel": {"url", "title", "desc", "date", "secs", "cover"} on the
    recipe-<slug> entry under "videos" in tools/youtube.json (24-12-2026). Add it only after the owner has approved the reel and it is
    public; cover = our own 9:16 WebP (540x960), e.g. /assets/recipes/reel-<slug>.webp."""
    x = (bp.YT.get(f"recipe-{r['slug']}") or {}).get("reel")
    if not x:
        return None
    m = re.search(r"/shorts/([A-Za-z0-9_-]{11})$", x["url"])
    if not m or not (ROOT / x["cover"].lstrip("/")).exists():
        sys.exit(f"{r['slug']}: the reel needs a /shorts/ link and a cover file in the repo")
    return {**x, "id": m.group(1)}


def reel_link(r, x, lazy=""):
    return (f'<a class="hr-reel" href="{x["url"]}" data-yt="{x["id"]}" data-title="{e(x["title"])}" target="_blank" rel="noopener">'
            f'<img src="{x["cover"]}" alt="Reel: {e(x["title"])}" width="540" height="960"{lazy} decoding="async" />'
            f'<span class="reel-play" aria-hidden="true"></span></a>')


def reel_block(r):
    """"Watch the reel" right above the pack box (made_top), which holds the packs and Buy now; nothing here repeats them.
    The same outer shape as bp.more_shorts_html (class yt-more, translate="no", no nested div), so the language copies
    drop the whole block. No approved reel, no block."""
    x = reel_of(r)
    if not x:
        return ""
    ld = json.dumps({"@context": "https://schema.org", "@type": "VideoObject", "name": x["title"], "description": x["desc"],
                     "thumbnailUrl": [SITE + x["cover"]], "uploadDate": x["date"], "duration": f"PT{int(x['secs'])}S",
                     "embedUrl": f"https://www.youtube.com/embed/{x['id']}", "publisher": {"@id": f"{SITE}/#business"}}, ensure_ascii=False)
    return f"""
<div class="yt-more" translate="no"><h2 class="yt-more-h">Watch the reel</h2>
{reel_link(r, x)}
<p class="reel-t"><span class="reel-n">{int(x['secs'])} seconds</span>{bp.video_title(x['id'], e(x['title']))}</p>
<script type="application/ld+json">{ld}</script>
<script src="/reels.js" defer></script>
</div>
"""


def reel_row():
    """The same reels in one row on /recipes/ (nothing until a recipe has a reel)."""
    items = "\n".join(f"""<li class="reel-card">{reel_link(r, x, ' loading="lazy"')}
<p class="reel-t">{e(r['name'])}</p>
<p class="reel-l"><a class="hs-see" href="/recipes/{r['slug']}/">See the recipe</a></p></li>""" for r in RECIPES if (x := reel_of(r)))
    return f"""
<div class="yt-more" translate="no"><h2 class="yt-more-h">Watch and cook</h2>
<ul class="reels">
{items}
</ul>
<p><a class="hs-see" href="/videos/">All our videos</a></p>
<script src="/reels.js" defer></script>
</div>
""" if items else ""


def card_alt(r):
    return f"{r['name']}: the recipe card from 1acrefarms, with ingredients and method"


def card_figure(r, img, cls="rcp-card", lazy=""):
    """The text recipe card. Same alt and caption wherever it sits: the caption pieces are translated already.
    img: the PNG (also the "Open full size" link); the WebP is offered first (card_picture)."""
    tag = f'<img src="{img}" alt="{e(card_alt(r))}" width="{r["_w"]}" height="{r["_h"]}"{lazy} />'
    return f"""        <figure class="{cls}">
          {card_picture(img, tag)}
          <figcaption><span>The recipe card</span>Save it or send it to family. <a href="{img}">Open full size</a></figcaption>
        </figure>"""


def dish_note(r):
    """The line under the dish photo: "Representative photo", or the page's own sentence ("dish_note", a translated piece)
    when the photo shows something the recipe has not. A photo with a licence that asks for it carries its credit; names and
    licence stay as they are in every language (translate="no")."""
    if not r.get("dish_note"):
        return DISH_NOTE_HTML
    c = r.get("dish_credit")
    credit = (f'<div class="rcp-dish-credit" translate="no" dir="ltr" lang="en">Photo: {e(c["by"])}, <a href="{c["page"]}">{c["site"]}</a>, '
              f'<a href="{c["licence_url"]}">{c["licence"]}</a>, {c["note"]}</div>') if c else ""
    return f'<figcaption class="rcp-dish-own"><div>{e(r["dish_note"])}</div>{credit}</figcaption>'


def hero_figure(r, img):
    """The finished-dish photo when the recipe has one (alt = the recipe's name, already a translated piece), else the card."""
    d = dish(r)
    if not d:
        return card_figure(r, img)
    b, w, h = d["base"], d["w"], d["h"]
    whole = " rcp-dish-whole" if r.get("dish_credit") else ""
    return f"""        <figure class="rcp-dish{whole}">
          <picture><source type="image/webp" srcset="{b}-hero.webp" width="{w}" height="{h}" /><img src="{b}-hero.jpg" alt="{e(r['name'])}" width="{w}" height="{h}" decoding="async" /></picture>
          {dish_note(r)}
        </figure>"""


def card_after_quick(r, img):
    """With a dish photo at the top, the card sits just after "In short"."""
    if not dish(r):
        return ""
    fig = card_figure(r, img, "rcp-card rcp-card-after", ' loading="lazy"')
    return "\n" + "\n".join(line[2:] for line in fig.split("\n")) + "\n"  # two spaces less: it sits in <article>


def care_block(r):
    """Optional "care" list above the method: hot-oil care for fried dishes (26-12-2026, first on kajjikayalu)."""
    if not r.get("care"):
        return ""
    return f"""          <section class="rcp-section">
            <h2>{e(r.get("care_title", "Care with hot oil"))}</h2>
            <ul class="rcp-bullets">
{bullets(r['care'])}
            </ul>
          </section>

"""


def allergens_block(r):
    """Optional "allergens" line: what the dish contains, from its own ingredient list. Never a "free from" line."""
    if not r.get("allergens"):
        return ""
    return f"""
          <section class="rcp-section">
            <h2>Allergy check: contains</h2>
            <p>{e(r['allergens'])}</p>
          </section>
"""


def recipe_page(r, live):
    url = f"{SITE}/recipes/{r['slug']}/"
    img = f"/assets/recipes/{r['slug']}.png"
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        recipe_ld(r, url),
        faq_ld(r, url),
        crumbs_ld(("Home", f"{SITE}/"), ("Recipes", f"{SITE}/recipes/"), (r["name"], url)),
    ]}, ensure_ascii=False, indent=2)
    prep, cook, total = r["times"]
    facts = "\n".join(f"          <li><span>{k}</span>{v}</li>" for k, v in (
        ("Prep", clock(r, prep)), ("Cook", clock(r, cook)), ("Total", clock(r, total)), r["yields"][:2]))
    note = f'\n        <p class="rcp-time-note">{e(r["time_note"])}</p>' if r["time_note"] else ""
    intro = "\n".join(f"          <p>{e(p)}</p>" for p in r["intro"])
    steps = "\n".join(f'            <li id="step-{i}">{step_html(r, i)}</li>' for i in range(1, len(r["steps"]) + 1))
    faq = "\n".join(f"""          <div class="rcp-qa">
            <h3>{e(q)}</h3>
            <p>{e(a)}</p>
          </div>""" for q, a in r["faq"])
    more = "\n".join(tile(q) for q in related(r))
    d = dish(r)
    og_image = f"{SITE}{wide_image(r, d)}" if d else f"{SITE}{img}"
    og_alt = r["name"] if d and not r.get("dish_credit") else card_alt(r)  # the same words as that photo's alt on the page (translated pieces already)
    # og_name (optional): the og:title's name when it should say more than the H1, e.g. the festival (Sankranti,
    # 22-12-2026). The language pages take their <title> from the translated og:title (i18n_pages.own_title), the H1 stays.
    return head(r["title"], r["desc"], url, "article", f"{r.get('og_name') or r['name']} ({r['gloss']}) · 1acrefarms",
                og_image, ld, og_alt) + f"""
<body class="pdp-page rcp-page">
{bp.HEADER}

  <main class="container">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <a href="/recipes/">Recipes</a> <span aria-hidden="true">›</span> <span aria-current="page">{e(r['name'])}</span></nav>

    <article>
      <header class="rcp-hero">
        <div class="rcp-hero-text">
          <p class="eyebrow">{e(r['eyebrow'])}</p>
          <h1>{e(r['name'])} <span class="pdp-local">({e(r['gloss'])})</span></h1>
          <p class="pdp-names"><span lang="te">{r['te']}</span> · <span lang="hi">{r['hi']}</span> · <span lang="sa">{r['sa']}</span> · {" · ".join(e(x) for x in dict.fromkeys((r['te_tr'], r['hi_tr'])))}</p>{reel_block(r)}{made_top(r)}
          <div class="rcp-intro">
{intro}
          </div>
          <ul class="pdp-facts rcp-facts">
{facts}
          </ul>{note}
        </div>
{hero_figure(r, img)}
      </header>
{video(r)}
      <section class="rcp-quick" aria-label="In short">
        <p class="eyebrow">In short</p>
        <p>{e(r['quick'])}</p>
        <p class="pdp-lang" lang="te" dir="ltr">{r['te_line']} {r['te_more']}</p>
        <p class="pdp-lang" lang="hi" dir="ltr">{r['hi_line']} {r['hi_more']}</p>
      </section>
{card_after_quick(r, img)}
      <div class="rcp-body">
        <section class="rcp-section rcp-ingredients">
          <h2>Ingredients <span class="rcp-yield">{r['yields'][0].lower()} {r['yields'][1].lower()}</span></h2>
{ingredients_html(r)}
        </section>

        <aside class="rcp-aside">
{made_with(r)}
        </aside>

        <div class="rcp-rest">
{care_block(r)}          <section class="rcp-section">
            <h2>Method</h2>
            <ol class="rcp-steps">
{steps}
            </ol>
          </section>

          <section class="rcp-section">
            <h2>Tips</h2>
            <ul class="rcp-bullets">
{bullets(r['tips'])}
            </ul>
          </section>

          <section class="rcp-section">
            <h2>Variations</h2>
            <ul class="rcp-bullets">
{bullets(r['variations'])}
            </ul>
          </section>

          <section class="rcp-section rcp-two">
            <div>
              <h2>Serving</h2>
              <p>{e(r['serving'])}</p>
            </div>
            <div>
              <h2>Storage</h2>
              {"".join(f"<p>{e(p)}</p>" for p in r['storage'].split(chr(10)))}
            </div>
          </section>
{allergens_block(r)}
          <section class="rcp-section rcp-faq">
            <h2>Questions</h2>
{faq}
          </section>
        </div>
      </div>
    </article>

    <section class="rcp-more">
      <h2>More recipes</h2>
      <div class="rcp-grid">
{more}
      </div>
      <p class="rcp-all"><a href="/recipes/">All recipes</a></p>
    </section>
  </main>
{offer_js(r)}
{bp.footer(live)}
</body>
</html>
"""


def hub_page(live):
    url = f"{SITE}/recipes/"
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url + "#page", "name": "Recipes", "url": url,
         "publisher": {"@id": f"{SITE}/#business"},
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i, "url": f"{SITE}/recipes/{r['slug']}/", "name": r["name"]}
             for i, r in enumerate(RECIPES, 1)]}},
        crumbs_ld(("Home", f"{SITE}/"), ("Recipes", url)),
    ]}, ensure_ascii=False, indent=2)
    groups = []
    for p in bp.PACKS:  # one shelf per pack, in shop order; a recipe sits under its main (first) pack
        rs = [r for r in RECIPES if r["packs"][0] == p["slug"]]
        if rs:
            tiles = "\n".join(tile(r) for r in rs)
            groups.append(f"""      <h2 class="rcp-shelf" id="with-{p['slug']}">With {e(p['name'])} <span lang="te">{p['te']}</span> · <span lang="sa">{p['sa']}</span></h2>
      <div class="rcp-grid">
{tiles}
      </div>""")
    desc = ("Andhra home recipes with their Telugu names, step by step: kodi kura, gongura mamsam, chepala pulusu, pulihora, pappu, paramannam, chimmili and more.")
    return head("Andhra Recipes: Kura, Pachadi, Pulusu and Sweets · ఆంధ్ర వంటకాలు | 1acrefarms", desc, url, "website",
                "Recipes · 1acrefarms", f"{SITE}/assets/og-image.jpg", ld) + f"""
<body class="pdp-page rcp-page">
{bp.HEADER}

  <main class="container">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <span aria-current="page">Recipes</span></nav>

    <section class="rcp-hub">
      <p class="eyebrow">From an Andhra kitchen</p>
      <h1>Andhra recipes with our packs</h1>
      <p class="pdp-lede">Andhra home cooking with our kaaram, pasupu, bellam and jeedipappu, from Sunday kodi kura to festival paramannam. Each recipe links to the pack it uses.</p>{reel_row()}
{chr(10).join(groups)}
    </section>
  </main>

{bp.footer(live)}
</body>
</html>
"""


def links_by_pack():
    """{pack slug: [(url, name)]} of every recipe that uses the pack (for the pack pages)."""
    out = {}
    for r in RECIPES:
        for s in r["packs"]:
            out.setdefault(s, []).append((f"/recipes/{r['slug']}/", r["name"]))
    return out


def page_images(r):
    """The image sitemap's photos of a recipe page (site paths): the finished dish in 16:9, 4:3 and 1:1 (Google's recipe
    shapes) when it has one, a CC BY-SA photo only whole (dish_tags), then the recipe card as WebP. build_pages.sitemap()
    leaves out any file that is not there."""
    d = dish(r)
    return ([f"{d['base']}-{t}.jpg" for t in dish_tags(r)] if d else []) + [f"/assets/recipes/{r['slug']}.webp"]


def sitemap_rows():
    """Rows for build_pages.sitemap(): the recipe list, then each recipe with its photos."""
    return [(f"{SITE}/recipes/", "monthly", "0.6")] + [
        (f"{SITE}/recipes/{r['slug']}/", "monthly", "0.7", page_images(r)) for r in RECIPES]


def build(live):
    check_against_social()
    live_slugs = {p["slug"] for p in live}
    if sorted(COOK) != sorted(r["slug"] for r in RECIPES):
        sys.exit(f"tools/recipe_packs.json and the recipes differ: {sorted(set(COOK) ^ {r['slug'] for r in RECIPES})}")
    for r in RECIPES:
        check_recipe(r)
        missing = [s for s in r["packs"] + r.get("also", []) if s not in live_slugs]
        if missing:
            sys.exit(f"{r['slug']} links to packs that are not live: {missing}")
        r["_w"], r["_h"] = refresh_image(r)
        refresh_webp(r, (r["_w"], r["_h"]))
        published(r)
    pages = {ROOT / "recipes" / "index.html": hub_page(live)}
    for r in RECIPES:
        pages[ROOT / "recipes" / r["slug"] / "index.html"] = recipe_page(r, live)
    for path, body in pages.items():
        check_copy(path.relative_to(ROOT), body)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        print("wrote", path.relative_to(ROOT))
    cook_links()
    bp.save_lastmod()  # keeps new recipes' datePublished


def main():
    live = [p for p in bp.PACKS if bp.is_live(p)]
    bp.check_mrps(live)
    build(live)


if __name__ == "__main__":
    main()
