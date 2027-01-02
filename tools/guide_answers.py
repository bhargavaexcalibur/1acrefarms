"""Three buyer answer pages (Bhargava's idea, 02-01-2027): people search "organic turmeric", "jaggery adulteration test" and
"original thati bellam". We answer the question and say plainly what our packs are not. Built by tools/build_guides.py.

Facts: every source was opened and read on 02-01-2027. What is easy to get wrong:
- FSSAI's logo: news stories of June 2024 said one new logo would replace "Jaivik Bharat". FSSAI's labelling rules as updated
  on 04-12-2026 (Schedule I, page 30) still ask for the green Jaivik Bharat logo on every package of certified organic food.
- FSSAI's 2019 lab manual has NO jaggery test. Its acid test (page 49) names sugar, flour and ice cream. The one jaggery test
  is in DART: 10 g in water, chalk settles.
- The knife test for hard palm jaggery is in the 2025 study only as an idea that was tested and dropped.
- The glass shows whatever does not dissolve (chalk, lime, bran, flour), not "chalk and nothing else". FSSAI gives no waiting
  time; the study's 5 minutes were for 2 g in 5 ml. In a full glass fine chalk needs longer, so we say half an hour.
- Cane jaggery is judged by SULPHATED ash, palm jaggery by total ash. Jaggery with added sugar can still meet both standards.
- In the 2022 study the sugar was added to raw sap, not to finished jaggery.
- Small producers AND those who collect from them and sell straight to the buyer may sell organic food without a certificate.

Words: these pages explain words we never use for our own goods. Each sentence that needs one stands in the guide's "allow"
list, letter by letter (rules: tools/claim_allow.py); build_guides.check_answer checks everything else with all word filters.
A guide with an "allow" list shows no pack at the top: its packs come last, in a block of their own.
"draft": True = built, but in no list, menu or sitemap, until every language is ready and Bhargava has said yes.
"""

LABEL_SVG = """<svg class="gd-glasses" viewBox="0 0 340 224" role="img" aria-labelledby="gd-label-title" xmlns="http://www.w3.org/2000/svg">
            <title id="gd-label-title">A plain drawing of the back of a label with three numbered places: 1 and 2 are round marks, 3 is a line of text with a number.</title>
            <rect x="14" y="14" width="312" height="196" rx="10" fill="#fffdf7" stroke="#6c7060" stroke-width="1.6"/>
            <rect x="32" y="32" width="120" height="9" rx="4.5" fill="#d9d5c6"/>
            <rect x="32" y="50" width="86" height="7" rx="3.5" fill="#e7e3d6"/>
            <circle cx="92" cy="108" r="33" fill="#eef3e6" stroke="#3f6b35" stroke-width="2" stroke-dasharray="5 5"/>
            <circle cx="248" cy="108" r="33" fill="#eaf1f6" stroke="#3b6a8c" stroke-width="2" stroke-dasharray="5 5"/>
            <rect x="32" y="162" width="276" height="32" rx="6" fill="#faf1e4" stroke="#b5761f" stroke-width="2" stroke-dasharray="5 5"/>
            <g font-family="Inter, sans-serif" font-weight="700" font-size="24" fill="#1f2419" text-anchor="middle">
              <text x="92" y="117">1</text>
              <text x="248" y="117">2</text>
              <text x="54" y="187" font-size="20">3</text>
            </g>
            <rect x="74" y="174" width="150" height="7" rx="3.5" fill="#dcc7a4"/>
            <rect x="234" y="174" width="56" height="7" rx="3.5" fill="#c9a468"/>
          </svg>"""

JAGGERY_GLASS_SVG = """<svg class="gd-glasses" viewBox="0 0 340 236" role="img" aria-labelledby="gd-jag-title" xmlns="http://www.w3.org/2000/svg">
            <title id="gd-jag-title">Two glasses of jaggery water. Left: brown water with hardly anything at the bottom. Right: brown water with a white layer at the bottom.</title>
            <defs>
              <clipPath id="gd-jg-a"><path d="M33 28 H137 L127 186 Q127 192 121 192 H49 Q43 192 43 186 Z"/></clipPath>
              <clipPath id="gd-jg-b"><path d="M203 28 H307 L297 186 Q297 192 291 192 H219 Q213 192 213 186 Z"/></clipPath>
            </defs>
            <g clip-path="url(#gd-jg-a)">
              <rect x="30" y="52" width="110" height="142" fill="#b9793a"/>
              <circle cx="66" cy="188" r="1.6" fill="#5d3514"/><circle cx="92" cy="189" r="1.3" fill="#5d3514"/><circle cx="108" cy="188" r="1.5" fill="#5d3514"/>
            </g>
            <g clip-path="url(#gd-jg-b)">
              <rect x="200" y="52" width="110" height="142" fill="#bd8450"/>
              <path d="M200 176 Q228 170 256 174 T310 173 V196 H200 Z" fill="#f4efe4"/>
            </g>
            <path d="M33 28 H137 L127 186 Q127 192 121 192 H49 Q43 192 43 186 Z" fill="none" stroke="#6c7060" stroke-width="1.6"/>
            <path d="M203 28 H307 L297 186 Q297 192 291 192 H219 Q213 192 213 186 Z" fill="none" stroke="#6c7060" stroke-width="1.6"/>
            <path d="M44 40 L52 172" stroke="#ffffff" stroke-width="3" stroke-linecap="round" opacity=".45"/>
            <path d="M214 40 L222 166" stroke="#ffffff" stroke-width="3" stroke-linecap="round" opacity=".45"/>
            <text x="85" y="218" text-anchor="middle" font-family="Inter, sans-serif" font-size="13" font-weight="600" fill="#1f2419">A few specks</text>
            <text x="255" y="218" text-anchor="middle" font-family="Inter, sans-serif" font-size="13" font-weight="600" fill="#1f2419">White layer</text>
          </svg>"""

PALM_PHOTO = ('<img src="/assets/home/p-palmyra-land.webp" alt="Palmyra palms reflected in a village pond at dawn" '
              'width="1920" height="1080" />')

FSSAI_28 = ("FSSAI: Food Products Standards regulations, chapter 2.8, standards for gur or jaggery (palms) and for cane jaggery",
            "https://fssai.gov.in/docs/food-law/regulations/compendium/food-products-standards/Chapter%202_8%20(Sweetening%20agents%20including%20Honey).pdf")
LABELLING = ("FSSAI: Labelling and Display Regulations 2020, version of 4 December 2026",
             "https://www.fssai.gov.in/docs/food-law/regulations/Comp_Labelling_Display_Version_IX_04_12_2026.pdf")
LABS = ("FSSAI: list of notified food testing laboratories, 4 December 2026",
        "https://www.fssai.gov.in/docs/food-law/advisory/Validity%20order%20dated%2004.12.2026%20(with%20list%20of%20laboratories).pdf")
PRI_2025 = ("Kirushanthi and others, Palmyrah Research Institute, Sri Lanka (2025): on-site protocol for mixed palmyrah jaggery, 20 batches",
            "https://doi.org/10.46676/ij-fanres.v6i2.495")
PRI_2022 = ("Glanista and others, Palmyrah Research Institute, Sri Lanka (2022): palmyrah jaggery and added cane sugar, Ceylon Journal of Science",
            "https://doi.org/10.4038/cjs.v51i1.7984")
MANUAL = ("FSSAI: Manual of Methods for testing common adulterants (2019), section V, pages 49 and 50",
          "https://fssai.gov.in/upload/uploadfiles/files/Manual_Methods_Testing_Adulterants_18_10_2019.pdf")
DART = ("FSSAI (Eat Right India): DART, Detect Adulteration with Rapid Test, sugar and confectionery, test 2",
        "https://eatrightindia.gov.in/dart/")
LAB_LIST = ('<a href="' + LABS[1] + '" target="_blank" rel="noopener">a list of the laboratories it has approved</a>')

ANSWERS = [
    dict(
        slug="which-logo-to-look-for",
        draft=True,
        name="Organic turmeric and jaggery: which logo to look for",
        short="Which logo to look for",
        names='<span lang="te">పసుపు, బెల్లం</span> · <span lang="hi">हल्दी, गुड़</span> · <span lang="sa">हरिद्रा, गुडः</span> · Pasupu, bellam · Haldi, gud',
        eyebrow="Guide · reading a label",
        title="Organic Turmeric and Jaggery: Which Logo to Look For",
        desc="The green Jaivik Bharat logo, the India Organic or PGS-India mark, and a name you can look up. "
             "How to check an organic label in India in 5 steps.",
        published="2027-01-04",
        image="/assets/learn/which-logo-to-look-for.png",
        image_alt="A plain drawing of the back of a label with three numbered places to look at",
        tile_line="Three things to find on the packet, and where to look up the company.",
        intro=[
            "Organic is a word with a law behind it. In India a packet of certified organic food has to carry the green Jaivik "
            "Bharat logo of FSSAI, the government's food safety authority.",
            "Our turmeric and jaggery are not certified organic and we do not sell them as organic, so our packs carry no organic "
            "logo. What we do tell you is where each one comes from. The ring with a small plant on our packs and our website is "
            "our brand sign, none of the logos below.",
        ],
        near=("See where our turmeric comes from", "/turmeric-powder/"),
        quick="On a packet, find three things: FSSAI's green Jaivik Bharat logo; the India Organic or PGS-India Organic mark; and the "
              "certifier's name and number, or for PGS-India a code. Then look the company up on FSSAI's Jaivik Bharat website. The "
              "word organic alone is not enough. One exception: small farmers' food needs no certificate if they, or someone who "
              "collected it from them, sell it straight to you.",
        te_line="ప్యాకెట్ మీద మూడు విషయాలు వెతకండి: FSSAI వారి ఆకుపచ్చ Jaivik Bharat లోగో; India Organic లేదా "
                "PGS-India Organic గుర్తు; సర్టిఫికెట్ ఇచ్చిన సంస్థ పేరు, దాని గుర్తింపు నంబర్ (PGS-India అయితే ఈ "
                "పేరు, నంబర్‌కు బదులు ఒక కోడ్). తర్వాత FSSAI వారి Jaivik Bharat వెబ్‌సైట్‌లో, ఆ ఆహారాన్ని తయారు చేసిన "
                "లేదా ప్యాక్ చేసిన కంపెనీ పేరు వెతికి చూడండి. organic అనే పదం ఒక్కటే సరిపోదు. ఒక మినహాయింపు ఉంది: "
                "చిన్న రైతులు పండించిన ఆహారాన్ని వాళ్లు గానీ, వాళ్ల దగ్గర నుంచి సేకరించినవాళ్లు గానీ నేరుగా మీకు "
                "అమ్మితే, దానికి సర్టిఫికెట్ అవసరం లేదు. మా పసుపుకు గానీ, మా బెల్లానికి గానీ organic సర్టిఫికెట్ "
                "లేదు; వాటిని organic పేరుతో మేము అమ్మడం లేదు.",
        hi_line="पैकेट पर तीन चीज़ें देखें: FSSAI का हरा Jaivik Bharat लोगो, India Organic या PGS-India Organic का "
                "निशान, और सर्टिफ़िकेट देने वाली संस्था का नाम और उसका मान्यता नंबर (PGS-India हो तो इस नाम और नंबर "
                "की जगह एक कोड)। फिर FSSAI की Jaivik Bharat वेबसाइट पर उस कंपनी का नाम खोजें जिसने यह सामान बनाया या "
                "पैक किया है। हमारी हल्दी और हमारा गुड़ certified organic नहीं हैं, और हम उन्हें organic कहकर नहीं "
                "बेचते।",
        figure=dict(
            svg=LABEL_SVG,
            label="Look in three places",
            caption="1: FSSAI's green logo. 2: the India Organic or PGS-India Organic mark. 3: the certifier's name and number, or "
                    "the PGS-India code. We drew this ourselves and show no logos, because our packs do not carry them. The links "
                    "below open the official ones."),
        packs=["turmeric-powder", "hill-turmeric-powder", "cane-jaggery", "palm-jaggery"],
        packs_label="Our turmeric and jaggery",
        packs_first="These four are not certified organic.",
        packs_note="Each pack page says where the food comes from and shows the printed label.",
        sections=[
            ("logos", "The logos, one by one", """            <dl class="gd-dl">
              <dt>Jaivik Bharat, from FSSAI</dt>
              <dd>A green ring with a leaf shaped like a tick, and the words Jaivik Bharat below. Packets of certified organic food have to carry it; only very small ones may leave it out. <a href="https://fssai.gov.in/citizen/organic-food" target="_blank" rel="noopener">See it on FSSAI's page</a>.</dd>
              <dt>India Organic, from APEDA</dt>
              <dd>A blue circle with a green plant in it and the words India Organic on the right. It also has the words Jaivik Bharat at the bottom, so do not take it for FSSAI's green logo. <a href="https://npop.apeda.gov.in/india-organic-logo" target="_blank" rel="noopener">See it on APEDA's page</a>.</dd>
              <dt>PGS-India Organic, from farmers' groups</dt>
              <dd>Two green leaves, like a pair of hands, holding up a blue ball. A red ball is the sign of PGS-India Green: that farm is still changing over, and its food is not organic yet. <a href="https://pgsindia-ncof.gov.in/" target="_blank" rel="noopener">See both on the PGS-India page</a>.</dd>
            </dl>"""),
            ("check", "How to check a packet", """            <ol class="rcp-steps">
              <li id="step-1">Find FSSAI's green Jaivik Bharat logo.</li>
              <li id="step-2">Find the second mark: India Organic or PGS-India Organic.</li>
              <li id="step-3">Read who gave the certificate. With India Organic it is the certifier's name and accreditation number. With PGS-India it is the unique ID code printed with the logo. That logo is not allowed without the code.</li>
              <li id="step-4">Open <a href="https://jaivikbharat.fssai.gov.in/" target="_blank" rel="noopener">FSSAI's Jaivik Bharat website</a>, tap Company and type the name of the maker or packer from the packet, not the certifier's. You can also search by product or by licence number. If nothing comes up, ask the seller before you pay more.</li>
              <li id="step-5">Read the result: under which system the company is certified (NPOP is the one behind India Organic), for which products, and until what date. Your product should be on the list, and the date should not have passed.</li>
            </ol>
            <p>If one of the three is missing on a shop packet, ask before you pay more for the word organic.</p>
            <p class="gd-note">To check further: APEDA has <a href="https://npop.apeda.gov.in/Certification-Body-Operator-Details" target="_blank" rel="noopener">a page with the certifiers</a>, each with two lists: the farms and companies it certifies now, and those it no longer certifies. PGS-India has <a href="https://pgsindia-ncof.gov.in/consumer-verification" target="_blank" rel="noopener">a page where you enter the code from the packet</a>. We last opened these pages on 2 January 2027.</p>"""),
            ("law", "What the law says", """            <dl class="gd-dl">
              <dt>Two systems, both accepted</dt>
              <dd>Behind India Organic stands the National Programme for Organic Production (NPOP): an accredited certifier checks the farm and the packer. Behind PGS-India stand groups of farmers who check one another, and a regional council that approves the result. FSSAI accepts both.</dd>
              <dt>Small farmers</dt>
              <dd>A small farmer or a farmers' group, as FSSAI defines them, may sell their own organic food straight to you without a certificate. So may someone who collects it from them and sells it straight to you. That person has to keep records that trace the food back, and may not use FSSAI's organic logo.</dd>
              <dt>Farms still changing over</dt>
              <dd>Their food may be labelled “In-conversion to organic” or “PGS-Green”. It may carry neither FSSAI's organic logo nor the India Organic logo.</dd>
            </dl>"""),
            ("limits", "What the logo does not tell you", """            <ul class="rcp-bullets">
              <li>Organic food may still have a trace of insecticide in it. FSSAI's limit for organic food is one twentieth of the usual one, or the smallest amount a lab can measure if that is higher.</li>
              <li>The logo is about how the crop was grown and handled. It does not speak about colour, taste or curcumin, the yellow part of turmeric.</li>
              <li>“Desi” and “village” are not certificates. Our own packs use these words, and there they do not mean certified.</li>
            </ul>"""),
            ("without", "If a packet has no logo", """            <p>No logo does not mean that something is wrong with the food. It means the packet does not show that it is organic. If it says organic all the same, ask for the certified farm or packer, or for the small farmer it came from.</p>
            <p>With any packet you can ask where the crop was grown, who packed it and when. To look for added colour in turmeric, use <a href="/learn/turmeric-adulteration-test/">the water check for turmeric powder</a>.</p>"""),
        ],
        faq=[
            ("I want organic turmeric powder for puja. Which logo do I need?",
             "If you could also eat it, the same ones: there is no separate organic mark for puja. FSSAI's green logo is only for food. "
             "If the turmeric is sold for puja only, ask the seller who certified it as organic. A black cross in a square on the packet "
             "means that it is not meant for eating."),
            ("Which logo is right for organic jaggery or palm jaggery?",
             "The same logos as for any other food. In FSSAI's search, type jaggery and read which kind the company is certified for."),
            ("Does an organic logo mean that no sugar was added to the jaggery?",
             "Do not read it that way. The logo speaks about how the food was grown and handled. For sugar, read the ingredients and "
             "ask the seller."),
            ("The shop says its loose turmeric roots are organic. How do I know?",
             "Ask who grew them. A shop that collected them from small farmers needs no certificate, but has to keep records that "
             "trace them back. Ask to see the record. Any other shop should be able to name the certified farm or packer, and you can "
             "look that name up. If you get no answer, do not pay more for the word organic."),
        ],
        sources=[
            ("FSSAI: Organic Foods Regulations 2017, version of 1 June 2022, regulations 3, 4, 5 and 7",
             "https://fssai.gov.in/docs/food-law/regulations/Compendium_Organic_Food_05_06_2022.pdf"),
            (LABELLING[0] + ", regulations 5(15) and 8(1), and Schedule I, page 30", LABELLING[1]),
            ("FSSAI: Jaivik Bharat website, search by product, company or licence number", "https://jaivikbharat.fssai.gov.in/"),
            ("APEDA: National Programme for Organic Production, 8th edition, label rules (page 78) and logo (pages 207 to 210)",
             "https://agritech.tnau.ac.in/org_farm/pdf/NPOP%208th%20Edition%20.pdf"),
            ("FSSAI: Organic Food page with the Jaivik Bharat logo", "https://fssai.gov.in/citizen/organic-food"),
            ("APEDA: India Organic logo", "https://npop.apeda.gov.in/india-organic-logo"),
            ("PGS-India: guidelines and standards, updated 1 May 2023, chapter 7 (logo and label)",
             "https://pgsindia-ncof.gov.in/uploads/operational_manuals/165217720544Revised_PGS_India_Guidlines.pdf"),
        ],
        allow=[
            'Organic turmeric and jaggery: which logo to look for',
            'Organic Turmeric and Jaggery: Which Logo to Look For',
            'The green Jaivik Bharat logo, the India Organic or PGS-India mark, and a name you can look up.',
            'How to check an organic label in India in 5 steps.',
            "On a packet, find three things: FSSAI's green Jaivik Bharat logo; the India Organic or PGS-India Organic mark; and the certifier's name and number, or for PGS-India a code.",
            'The word organic alone is not enough.',
            'ప్యాకెట్ మీద మూడు విషయాలు వెతకండి: FSSAI వారి ఆకుపచ్చ Jaivik Bharat లోగో; India Organic లేదా PGS-India Organic గుర్తు; సర్టిఫికెట్ ఇచ్చిన సంస్థ పేరు, దాని గుర్తింపు నంబర్ (PGS-India అయితే ఈ పేరు, నంబర్\u200cకు బదులు ఒక కోడ్).',
            'organic అనే పదం ఒక్కటే సరిపోదు.',
            'మా పసుపుకు గానీ, మా బెల్లానికి గానీ organic సర్టిఫికెట్ లేదు; వాటిని organic పేరుతో మేము అమ్మడం లేదు.',
            'पैकेट पर तीन चीज़ें देखें: FSSAI का हरा Jaivik Bharat लोगो, India Organic या PGS-India Organic का निशान, और सर्टिफ़िकेट देने वाली संस्था का नाम और उसका मान्यता नंबर (PGS-India हो तो इस नाम और नंबर की जगह एक कोड)।',
            'हमारी हल्दी और हमारा गुड़ certified organic नहीं हैं, और हम उन्हें organic कहकर नहीं बेचते।',
            'Organic is a word with a law behind it.',
            "In India a packet of certified organic food has to carry the green Jaivik Bharat logo of FSSAI, the government's food safety authority.",
            'Our turmeric and jaggery are not certified organic and we do not sell them as organic, so our packs carry no organic logo.',
            'These four are not certified organic.',
            '2: the India Organic or PGS-India Organic mark.',
            'Packets of certified organic food have to carry it; only very small ones may leave it out.',
            'India Organic, from APEDA',
            'A blue circle with a green plant in it and the words India Organic on the right.',
            "PGS-India Organic, from farmers' groups",
            'A red ball is the sign of PGS-India Green: that farm is still changing over, and its food is not organic yet.',
            'Find the second mark: India Organic or PGS-India Organic.',
            "With India Organic it is the certifier's name and accreditation number.",
            'Read the result: under which system the company is certified (NPOP is the one behind India Organic), for which products, and until what date.',
            'If one of the three is missing on a shop packet, ask before you pay more for the word organic.',
            'Behind India Organic stands the National Programme for Organic Production (NPOP): an accredited certifier checks the farm and the packer.',
            "A small farmer or a farmers' group, as FSSAI defines them, may sell their own organic food straight to you without a certificate.",
            "That person has to keep records that trace the food back, and may not use FSSAI's organic logo.",
            'Their food may be labelled “In-conversion to organic” or “PGS-Green”.',
            "It may carry neither FSSAI's organic logo nor the India Organic logo.",
            'Organic food may still have a trace of insecticide in it.',
            "FSSAI's limit for organic food is one twentieth of the usual one, or the smallest amount a lab can measure if that is higher.",
            'Our own packs use these words, and there they do not mean certified.',
            'It means the packet does not show that it is organic.',
            'If it says organic all the same, ask for the certified farm or packer, or for the small farmer it came from.',
            'I want organic turmeric powder for puja.',
            'If you could also eat it, the same ones: there is no separate organic mark for puja.',
            'If the turmeric is sold for puja only, ask the seller who certified it as organic.',
            'Which logo is right for organic jaggery or palm jaggery?',
            "In FSSAI's search, type jaggery and read which kind the company is certified for.",
            'Does an organic logo mean that no sugar was added to the jaggery?',
            'The shop says its loose turmeric roots are organic.',
            'Any other shop should be able to name the certified farm or packer, and you can look that name up.',
            'If you get no answer, do not pay more for the word organic.',
            'FSSAI: Organic Foods Regulations 2017, version of 1 June 2022, regulations 3, 4, 5 and 7',
            'APEDA: National Programme for Organic Production, 8th edition, label rules (page 78) and logo (pages 207 to 210)',
            'FSSAI: Organic Food page with the Jaivik Bharat logo',
            'APEDA: India Organic logo',
        ],
    ),
    dict(
        slug="check-jaggery-at-home",
        draft=True,
        name="How to check jaggery at home",
        short="How to check jaggery at home",
        names='<span lang="te">బెల్లం</span> · <span lang="hi">गुड़</span> · <span lang="sa">गुडः</span> · Bellam · Gud',
        eyebrow="Guide · jaggery",
        title="Jaggery Adulteration Test at Home: Chalk in Bellam and Gud",
        desc="How to check jaggery (bellam, gud) at home: FSSAI's water test for chalk in 4 steps, what the glass cannot show, and "
             "when you need a lab.",
        published="2027-01-04",
        packs_after_quick=True,
        tile_line="The water test for chalk, what it misses, and when you need a lab.",
        intro=[
            "Put a little jaggery in a glass of water and wait. If chalk was mixed in, it settles at the bottom. This is the one home "
            "test for jaggery that FSSAI, the government's food safety authority, has in its list. Try it on any jaggery you buy, "
            "ours included.",
            "The glass shows only what does not dissolve, such as chalk, bran or flour. Added sugar, washing soda and dyes dissolve, "
            "so you will not see them.",
        ],
        quick="Dissolve 10 g of jaggery, about one level tablespoon when grated, in a clear glass of water. After half an hour look at the "
              "bottom from the side. A few small specks mean little. A white layer is a reason to get the jaggery tested. Added sugar, "
              "washing soda and dyes do not show in the glass, and dark or light colour proves nothing.",
        te_line="లోపల కనిపించే గాజు గ్లాసులో నీళ్లు పోసి, అందులో 10 g బెల్లం కరిగించండి; తురిమిన బెల్లం అయితే, స్పూన్ "
                "అంచుకు సమానంగా తీసిన సుమారు ఒక టేబుల్ స్పూన్. అరగంట తర్వాత, పక్క నుంచి గ్లాసు అడుగు భాగాన్ని చూడండి. "
                "కొన్ని చిన్న నలకలు ఉంటే పెద్ద విషయం కాదు. తెల్లని పొర ఉంటే, ఆ బెల్లానికి పరీక్ష చేయించడం మంచిది. "
                "కలిపిన చక్కెర, వాషింగ్ సోడా, రంగులు గ్లాసులో కనిపించవు; బెల్లం రంగు ముదురుగా ఉన్నా, లేతగా ఉన్నా, అది "
                "దేనికీ రుజువు కాదు.",
        hi_line="काँच के पारदर्शी गिलास में पानी लें और उसमें 10 ग्राम कद्दूकस किया गुड़ (लगभग एक समतल बड़ा चम्मच) "
                "घोलें। आधे घंटे तक बिना हिलाए रखें, फिर गिलास की तली को बगल से देखें। कुछ छोटे कण दिखें तो यह कोई "
                "बड़ी बात नहीं है। तली में सफ़ेद परत जमी हो तो उस गुड़ की जाँच लैब में कराएँ। मिलाई गई चीनी, वॉशिंग "
                "सोडा या ऊपर से मिलाए गए रंग का पता इस जाँच से नहीं चलता। गुड़ का गहरा या हल्का रंग किसी बात का सबूत "
                "नहीं है।",
        figure=dict(
            svg=JAGGERY_GLASS_SVG,
            label="The water test",
            caption="Left: the jaggery has dissolved and only a few specks lie at the bottom. Right: a white layer has settled. That "
                    "one is worth a lab test."),
        packs=["cane-jaggery", "palm-jaggery"],
        packs_label="Our jaggery",
        packs_note='Try the test on ours too. If anything looks off, <a href="{wa}" target="_blank" rel="noopener">WhatsApp us</a> '
                   'a photo with the batch number from the pack.',
        sections=[
            ("water-test", "The water test", """            <ol class="rcp-steps">
              <li id="step-1">Take 10 g of jaggery. Without a scale, grate it and take about one level tablespoon.</li>
              <li id="step-2">Stir it into a clear glass of water until no lump is left. Warm water works faster. A steel tumbler will not do, because you have to see the bottom.</li>
              <li id="step-3">Now let the glass stand by a window for half an hour. Do not move it.</li>
              <li id="step-4">Look at the bottom from the side, without lifting the glass.</li>
            </ol>
            <div class="gd-results">
              <div class="gd-result">
                <p class="gd-result-head">Yellow or brown water, a few specks at most</p>
                <p>No sign of chalk. It does not tell you about sugar, washing soda or dyes.</p>
              </div>
              <div class="gd-result gd-result-warn">
                <p class="gd-result-head">A white layer at the bottom</p>
                <p>Possible chalk, lime or flour. Keep the rest of that jaggery aside, tell the seller and get it tested.</p>
              </div>
            </div>
            <p><strong>How much is allowed.</strong> FSSAI's jaggery standards allow up to 2% of matter that does not dissolve. In this glass that is about 0.2 g, so a few specks mean little. Whether a white layer is over the limit, only a lab can say.</p>
            <p class="gd-note">The 10 g and the glass of water are FSSAI's. It gives no waiting time. A 2025 study of palm jaggery waited 5 minutes, but with a small piece in a spoonful of water. In a full glass fine chalk has further to sink, so we say half an hour.</p>"""),
            ("misses", "What the glass cannot show", """            <dl class="gd-dl">
              <dt>Added sugar</dt>
              <dd>It dissolves just as the jaggery does.</dd>
              <dt>Washing soda</dt>
              <dd>It dissolves too.</dd>
              <dt>Dyes such as metanil yellow</dt>
              <dd>They only colour the water, and jaggery does that by itself: light jaggery turns it yellow, dark jaggery brown. FSSAI does not allow added colour in cane jaggery.</dd>
            </dl>"""),
            ("skip", "Two things to leave out", """            <div class="gd-skip">
              <h3>The acid test</h3>
              <p>Do not use acid at home. It can burn you. You may read that bubbles in hydrochloric acid mean washing soda; FSSAI's lab manual has such a test for sugar and flour. In jaggery, bubbles prove little: makers may use cooking soda (sodium bicarbonate) to clear the juice, and what is left of it can bubble too.</p>
            </div>
            <div class="gd-skip">
              <h3>Judging by the colour</h3>
              <p>FSSAI's standards for jaggery do not name a right colour. In the 2025 study of palm jaggery the team put the differences in colour down mostly to the heat of cooking, not to what had been mixed in. Our own cane jaggery is dark. That is how it looks; it proves nothing.</p>
            </div>"""),
            ("lab", "When you need a lab", """            <p>Tell the lab what you are looking for, and ask for the figures, not only for pass or fail:</p>
            <ul class="rcp-bullets">
              <li><strong>A white layer:</strong> matter that does not dissolve in water.</li>
              <li><strong>Added sugar:</strong> sucrose, reducing sugars and ash, which is what stays behind when jaggery is burnt (sulphated ash for cane jaggery, total ash for palm jaggery). Jaggery with some added sugar can still reach FSSAI's figures.</li>
              <li><strong>Washing soda or dyes:</strong> each needs a test of its own.</li>
            </ul>
            <p>FSSAI publishes """ + LAB_LIST + """. Call first and ask for the price and how much to send.</p>"""),
        ],
        faq=[
            ("Can I find added sugar in jaggery at home?",
             "No. Sugar dissolves just as jaggery does. A lab can look at the sucrose, the reducing sugars and the ash."),
            ("Does the water test work for palm jaggery (thati bellam)?",
             "Yes, with one difference. Palm sap is collected in pots coated with lime (sunnam), and poor straining can leave some of it "
             "behind. So white at the bottom can also be lime from the pot, and the glass cannot tell the two apart. A few white specks "
             "mean little. With a whole layer, keep the rest aside and ask for a test, as with any jaggery."),
            ("There is a white layer in my glass. What now?",
             "Do not use the rest of that jaggery for now. Tell the seller, and if there is a packet, note the batch number. For a sure "
             "answer have a piece of the same jaggery tested in a lab."),
        ],
        sources=[DART, MANUAL, FSSAI_28, PRI_2025, LABS],
    ),
    dict(
        slug="thati-bellam-and-sugar",
        draft=True,
        name="Original thati bellam: can you tell it from jaggery with sugar?",
        short="Thati bellam and sugar",
        names='<span lang="te">తాటి బెల్లం</span> · <span lang="hi">ताड़ का गुड़</span> · <span lang="sa">तालगुडः</span> · Karupatti · Taad ka gud',
        eyebrow="Guide · palm jaggery",
        title="Original Thati Bellam: Can You Tell It From Mixed Jaggery?",
        desc="Colour, hardness and the water glass do not settle whether palm jaggery has sugar in it. What a lab can measure, and 4 "
             "questions to ask before you buy.",
        published="2027-01-04",
        image="/assets/learn/thati-bellam-and-sugar.jpg",
        image_alt="Palmyra palms reflected in a village pond at dawn",
        tile_line="Why colour and hardness do not settle it, what a lab can measure, and what to ask.",
        intro=[
            "Thati bellam is palm jaggery: the sap of the palmyra palm, boiled down until it sets. White sugar costs less than palm "
            "jaggery, so people ask how to tell original thati bellam from jaggery with sugar in it.",
            "We looked for a home test that gives a sure answer and found none. What helps is a lab figure and four plain questions to "
            "the seller. Both are below, with our own answers to the questions.",
        ],
        near=("See where our thati bellam comes from", "/palm-jaggery/"),
        quick="At home you cannot be sure. Sugar dissolves just as palm jaggery does, and colour, hardness and taste are hints at most. A "
              "lab can measure the ash. In a Sri Lankan study it was near 3% in palm jaggery from cooperatives and below 1% in market "
              "batches that the team suspected. A low figure is a reason to ask, not a proof. So ask the seller which palm, where it was boiled and "
              "whether sugar went in.",
        te_line="ఇంట్లో ఖచ్చితంగా చెప్పలేం. చక్కెర కూడా తాటి బెల్లం లాగానే కరిగిపోతుంది; రంగు, గట్టిదనం, రుచి మహా "
                "అయితే సూచనలు మాత్రమే. బెల్లాన్ని కాల్చితే మిగిలే మొత్తం బూడిదను (total ash) ల్యాబ్ కొలవగలదు. "
                "శ్రీలంకలో జరిగిన ఒక అధ్యయనంలో, సహకార సంఘాల తాటి బెల్లంలో అది 3% దగ్గర ఉంది; వేరేవి కలిపారని "
                "పరిశోధకుల బృందం అనుమానించిన మార్కెట్ బ్యాచ్‌లలో 1% కంటే తక్కువ ఉంది. అంకె తక్కువగా ఉంటే, అది "
                "అడగడానికి ఒక కారణం మాత్రమే, రుజువు కాదు. కాబట్టి అమ్మేవారిని అడగండి: ఏ చెట్టు నీరా, ఎక్కడ "
                "మరిగించారు, చక్కెర కలిపారా.",
        hi_line="ताड़ के गुड़ में चीनी मिलाई गई है या नहीं, यह घर की जाँच से पक्का नहीं कहा जा सकता। चीनी भी ताड़ के "
                "गुड़ की तरह पानी में घुल जाती है; रंग, कड़ापन और स्वाद से सिर्फ़ इशारा मिलता है। लैब में नापा जा "
                "सकता है कि गुड़ जलाने पर कितनी राख बचती है (total ash)। श्रीलंका के एक अध्ययन में सहकारी समितियों के "
                "ताड़ के गुड़ में यह लगभग 3% थी; बाज़ार के जिस गुड़ पर शोध टीम को मिलावट का शक था, उसमें 1% से कम। "
                "राख कम निकले तो यह सबूत नहीं, पूछने की वजह है। बेचने वाले से पूछें: रस किस पेड़ का है, उसे कहाँ "
                "पकाया गया और उसमें चीनी मिलाई गई या नहीं।",
        figure=dict(
            svg=PALM_PHOTO,
            label="Where it starts",
            caption="Palmyra palms, thati chettu in Telugu. Thati bellam is made from their sap."),
        packs=["palm-jaggery"],
        packs_label="Our palm jaggery",
        packs_note='Anything else you want to know about it, <a href="{wa}" target="_blank" rel="noopener">ask us on WhatsApp</a>. The '
                   'printed label is on the page <a href="/palm-jaggery/">thati bellam</a>.',
        sections=[
            ("signs", "Signs that do not settle it", """            <p>For a study published in 2025, the Palmyrah Research Institute in Sri Lanka compared 20 batches from local producers with one made in its laboratory.</p>
            <dl class="gd-dl">
              <dt>Dark or light colour</dt>
              <dd>The team put the differences in colour down mostly to the heat of cooking, not to what had been mixed in.</dd>
              <dt>Hard or soft</dt>
              <dd>Mixed batches were hard as well as soft, so the team dropped this sign. Still, the three batches they suspected of white sugar were all hard. Hardness is a hint at most.</dd>
              <dt>Taste and smell</dt>
              <dd>Fifteen trained tasters, with an unmixed piece beside them, noticed a difference in 12 of the 20 batches. Nine of these held starch; in the other three the team suspected white sugar. Without such a piece to compare, taste is a hint too.</dd>
              <dt>A piece in a glass of water</dt>
              <dd>It shows what does not dissolve, such as chalk, bran or flour. Sugar leaves nothing to see. The steps are in <a href="/learn/check-jaggery-at-home/">how to check jaggery at home</a>.</dd>
            </dl>"""),
            ("lab", "What a lab can measure", """            <p>The ash figure can point to a lot of added sugar. It cannot prove that there is none.</p>
            <p>Palm sap holds minerals, and white sugar has almost none. When jaggery is burnt in a lab, the minerals stay behind as ash. So added sugar lowers the ash. The same institute published these figures in 2022:</p>
            <div class="gd-table-wrap">
              <table class="gd-table gd-two">
                <thead>
                  <tr><th>Palm jaggery</th><th>Total ash, average</th></tr>
                </thead>
                <tbody>
                  <tr><th>30 batches from palm cooperatives</th><td>2.98%</td></tr>
                  <tr><th>30 market batches the team already suspected of being mixed</th><td>0.76%</td></tr>
                  <tr><th>Made in the lab, no sugar</th><td>3.15%</td></tr>
                  <tr><th>Made in the lab, 10 g sugar added to 100 g of sap</th><td>2.94%</td></tr>
                  <tr><th>The same with 20 g sugar</th><td>1.15%</td></tr>
                  <tr><th>The same with 30 g sugar</th><td>0.83%</td></tr>
                </tbody>
              </table>
            </div>
            <p><strong>How to read a report.</strong> If the total ash is nearer to 1% than to 3%, ask the seller why. It is a reason to ask, not a proof: these were Sri Lankan batches, and sap from other places can differ.</p>
            <p><strong>A figure near 3% does not rule out sugar.</strong> With 10 g it hardly moved. That is not a small share: the sugar went into the raw sap, and most of the sap boils away.</p>
            <p><strong>Ask for three figures together:</strong> total ash, sucrose and reducing sugars. White sugar pushes the sucrose up and the other two down. In the 2022 study, jaggery made without sugar had about 77 to 84% sucrose and 2 to 4% reducing sugars. The suspected market batches had 93.2% and 0.83%. Neither study mixed in cane jaggery, so we have no figure for that.</p>
            <p>FSSAI publishes """ + LAB_LIST + """, with addresses in Visakhapatnam and Hyderabad among them. Call first and ask for the price and how much to send.</p>"""),
            ("ask", "Four questions for the seller", """            <ol class="rcp-steps">
              <li id="ask-1">Which palm is the sap from? FSSAI has one standard for jaggery from palmyra, date palm and coconut palm, so “palm jaggery” can be any of the three. Thati means palmyra.</li>
              <li id="ask-2">Where was it boiled, and when? A good answer names a place and a month.</li>
              <li id="ask-3">Did any sugar or cane jaggery go into the pan? On a packet, read the ingredients: a food made from more than one ingredient has to list them all.</li>
              <li id="ask-4">Is there a lab report for this batch, with total ash, sucrose and reducing sugars?</li>
            </ol>"""),
            ("ours", "Our own answers", """            <dl class="gd-dl">
              <dt>Which palm</dt>
              <dd>Palmyra.</dd>
              <dt>Where and when</dt>
              <dd>Konaseema, in the Godavari delta. Our pouch shows the packing month and the batch number. It does not show the month of boiling.</dd>
              <dt>Sugar or cane jaggery in the pan</dt>
              <dd>Our ingredient list has one entry: palmyra palm jaggery. It names no sugar and no cane jaggery.</dd>
              <dt>Lab report</dt>
              <dd>We do not have a lab report with these three figures. What you read here is our word and our label, not a test result.</dd>
            </dl>"""),
            ("standard", "Why FSSAI's figures do not settle it", """            <p>All jaggery is mostly sugar, because the sap is sweet. FSSAI's standards for palm jaggery and for cane jaggery both set a minimum for total sugars. That figure does not show where the sugar came from, so jaggery with some white sugar in it can still reach it.</p>"""),
        ],
        faq=[
            ("Is original thati bellam always black?",
             "No, and a dark colour proves nothing either way. The 2025 study calls golden yellow the standard colour and puts the "
             "differences down mostly to the heat of cooking. FSSAI's standard does not name a colour."),
            ("Is pure thati bellam the same as karupatti?",
             "Thati bellam is the Telugu name and karupatti the Tamil name for jaggery from palmyra sap. Neither name tells you whether "
             "sugar was added."),
            ("Who can test thati bellam for me?",
             "A food testing laboratory. Send a piece of the batch you want to know about and ask for total ash, sucrose and reducing "
             "sugars."),
        ],
        sources=[PRI_2025, PRI_2022, FSSAI_28, (LABELLING[0] + ", regulation 5(2), list of ingredients", LABELLING[1]), LABS],
        allow=[
            'Original thati bellam: can you tell it from jaggery with sugar?',
            'Original Thati Bellam: Can You Tell It From Mixed Jaggery?',
            'White sugar costs less than palm jaggery, so people ask how to tell original thati bellam from jaggery with sugar in it.',
            'Is original thati bellam always black?',
            'Is pure thati bellam the same as karupatti?',
        ],
    ),
]
