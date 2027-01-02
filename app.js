/* =========================================================
   1acrefarms — storefront logic
   PACKS  = our own printed packs (from the SKU Master sheet,
            "1acrefarms catalogue 2026-09-23", 49 SKUs). Fixed MRPs.
   MORE_SECTIONS = the wider pantry, made to order: price &
            sizes confirmed on WhatsApp.
   Ordering = Amazon.in only (Bhargava 05-11-2026) until the FSSAI central licence arrives: each pack card links
   to its Amazon.in listing while buyable (AMAZON), otherwise to our Amazon store. The old WhatsApp checkout,
   cart, delivery fee and pay-on-delivery rules were removed on 06-11-2026 (see git history before then).
   ========================================================= */

const WHATSAPP_NUMBER = "917899929779"; // 91 (India) + 7899929779 — WhatsApp Business number

// Website offers: the SAME list as checkout-worker/src/catalogue.json "offers", which the Worker charges; tools/build_pages.py
// stops the build if they differ. MRP never changes. Cane jaggery is never in an offer (Bhargava's rule). Each one switches
// itself on and off by date (IST); ?offerpreview=<id> shows that one early for checking (?offerpreview=1 = the next one).
//   web9-2026       Bhargava 25-11-2026 via Shiva: "go 9%, except the cane jaggery". MRP shown struck through.
//   sankranti-2027  Bhargava 10-12-2026: "lets do price cuts for Sankranthi". From 01-01-2027 the E-Commerce (Amendment)
//                   Rules 2026 r.4(13): a price cut shows the prior price = the lowest price in the 30 days before it
//                   ("prior"), so it is shown as "Sankranti price / Lowest price in the 30 days before 1 Jan / MRP", never "% off".
// (Earlier: the Vijayadashami offer 20-26 Oct 2026, TURM 324 / KPAS 405 / TBEL 405.)
const OFFERS = [
  { id: "web9-2026",
    start: Date.parse("2026-11-25T00:00:00+05:30"),
    end: Date.parse("2026-12-25T00:00:00+05:30"),
    label: "Website offer · 25 Nov – 24 Dec",
    prices: { "TURM@540": 360, "KPAS@540": 450, "SANN@540": 450, "TEJA@540": 450, "TBEL@540": 450, "CASH@540": 810 },
  },
  { id: "sankranti-2027",
    start: Date.parse("2027-01-01T00:00:00+05:30"),
    end: Date.parse("2027-01-18T00:00:00+05:30"),
    label: "Sankranti price · 1–17 Jan",
    prices: { "KPAS@540": 405, "TEJA@540": 405, "SANN@540": 405, "TBEL@540": 405, "TURM@540": 324, "CASH@540": 729 },
    prior: { "KPAS@540": 450, "TEJA@540": 450, "SANN@540": 450, "TBEL@540": 450, "TURM@540": 360, "CASH@540": 810 },
    tipUntil: Date.parse("2027-01-07T00:00:00+05:30"),
  },
];
// The offer running now (or the one asked for by ?offerpreview=), else null. home.js reads this same const.
const OFFER = (() => {
  const m = location.search.match(/[?&]offerpreview=([\w-]+)/);
  if (m) return OFFERS.find((o) => o.id === m[1]) || (m[1] === "1" ? OFFERS.find((o) => Date.now() < o.end) : null) || null;
  return OFFERS.find((o) => Date.now() >= o.start && Date.now() < o.end) || null;
})();
const offerOn = () => !!OFFER;
const offerPrice = (p, sku) => (OFFER && OFFER.prices[`${p.code}@${sku.g}`]) || null;
const priorPrice = (p, sku) => (OFFER && OFFER.prior && OFFER.prior[`${p.code}@${sku.g}`]) || null;
const sellPrice = (p, sku) => offerPrice(p, sku) || sku.mrp;

// Deepavali combos (approved by Bhargav 12-10-2026): WhatsApp + website only, 27 Oct – 8 Nov 2026 (IST),
// i.e. after the Vijayadashami offer ends (they must never overlap it). Bundle prices from the 09-10 Pricing tab.
// Each combo = our printed 540 g packs shipped together; every pack keeps its own label and MRP, and the combo
// price stays below the sum of MRPs, so no new label is needed. Cheruku is only ever discounted inside a combo.
// Profit checked 12-10 with real Shiprocket rates (memory: discount guardrails). ?combopreview=1 shows them early.
const COMBOS = {
  start: Date.parse("2026-10-27T00:00:00+05:30"),
  end: Date.parse("2026-11-09T00:00:00+05:30"),
  label: "Deepavali combos · 27 Oct – 8 Nov",
  dates: "27 Oct – 8 Nov", until: "8 Nov",   // shown on the page; keep in step with start/end
  list: [
    { id: "buy2-pasupu", name: "Buy 2 Pasupu", te: "పసుపు × 2", sa: "हरिद्राचूर्णम् × 2", items: [["TURM", 540, 2]], price: 747 },
    { id: "pasupu-duo", name: "Pasupu Duo", te: "పసుపు + కొండ పసుపు", sa: "हरिद्राचूर्णम् + गिरिहरिद्राचूर्णम्", items: [["TURM", 540, 1], ["KPAS", 540, 1]], price: 846 },
    { id: "festive-trio", name: "Festive Trio", te: "పసుపు + కొండ పసుపు + చెరుకు బెల్లం", sa: "हरिद्राचूर्णम् + गिरिहरिद्राचूर्णम् + इक्षुगुडः", items: [["TURM", 540, 1], ["KPAS", 540, 1], ["CBEL", 540, 1]], price: 990 },
  ],
};
const combosOn = () => false;  // website combos are off: Amazon.in only since 06-11-2026


// soft "kraft" tile colours, cycled across products
const MEDIA = ["#e9e2d2","#e7efd9","#f6e3cf","#fdf3da","#f3ddd6","#eef2e6","#f1e8d6","#f6e7cf"];

// ---------------------------------------------------------
// Our packs — one row per product, one entry per SKU (net g, MRP ₹).
// MRPs follow the Rule of Nine (every MRP's digits sum to 9).
// live:true = printed and in the first batch; everything else is pre-order.
// soon:"<date>" = printed but stock not in yet: shown with "Coming <date>", cannot be added or ordered (Bhargav 19-10-2026).
// ---------------------------------------------------------
const MAKER = {
  mfd: "Manufactured &amp; Marketed By",
  packed: "Packed &amp; Marketed By",
  address: "1acrefarms, Flat No. 202, Prudhvi Exotica, D.No. 13-1-375/7/A, Srinivasa Nagar, Narasaraopet, Palnadu Dist., A.P. 522601",
};
const IMPORTED = "Declared on the pack for each lot";

// What is printed on each pack's back panel: storage line and nutrition table, exported from
// print/make_pouch_masters.py (the artwork generator) on 11-10-2026, so the site matches the pouch.
// Per 100 g / per serve / %RDA per serve. Regenerate from that script if the artwork changes.
const PACK_FACTS = {"TURM":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Store cool, dry; reseal after use.","serve":5,"hh":"1 heaped tsp","rows":[["Energy","316 kcal","16 kcal","0.8%"],["Protein","7.7 g","0.4 g","–"],["Carbohydrate","49.2 g","2.5 g","–"],["Total sugars","1.2 g","0.1 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","5.0 g","0.3 g","0.4%"],["Saturated fat","1.6 g","0.1 g","0.4%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","24 mg","1.2 mg","0.1%"],["Dietary fibre","21.4 g","1.1 g","–"],["Iron","46 mg","2.3 mg","–"]],"src":"Values: ICMR-NIN Indian Food Composition Tables 2017 (G033). Energy calculated per FSS (Labelling & Display) Regulations, 2020."},"KPAS":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Store cool, dry; reseal after use.","serve":5,"hh":"1 heaped tsp","rows":[["Energy","316 kcal","16 kcal","0.8%"],["Protein","7.7 g","0.4 g","–"],["Carbohydrate","49.2 g","2.5 g","–"],["Total sugars","1.2 g","0.1 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","5.0 g","0.3 g","0.4%"],["Saturated fat","1.6 g","0.1 g","0.4%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","24 mg","1.2 mg","0.1%"],["Dietary fibre","21.4 g","1.1 g","–"],["Iron","46 mg","2.3 mg","–"]],"src":"Values: ICMR-NIN Indian Food Composition Tables 2017 (G033). Energy calculated per FSS (Labelling & Display) Regulations, 2020."},"SANN":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Store cool, dry; reseal after use.","serve":5,"hh":"1 heaped tsp","rows":[["Energy","289 kcal","14 kcal","0.7%"],["Protein","12.7 g","0.6 g","–"],["Carbohydrate","29.5 g","1.5 g","–"],["Total sugars","4.7 g","0.2 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","6.4 g","0.3 g","0.5%"],["Saturated fat","1.1 g","0.1 g","0.3%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","19 mg","1.0 mg","0%"],["Dietary fibre","31.1 g","1.6 g","–"],["Iron","6.2 mg","0.3 mg","–"]],"src":"Values: ICMR-NIN Indian Food Composition Tables 2017 (G022, dry red chillies). Energy calculated per FSS (Labelling & Display) Regulations, 2020."},"TEJA":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Store cool, dry; reseal after use.","serve":5,"hh":"1 heaped tsp","rows":[["Energy","289 kcal","14 kcal","0.7%"],["Protein","12.7 g","0.6 g","–"],["Carbohydrate","29.5 g","1.5 g","–"],["Total sugars","4.7 g","0.2 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","6.4 g","0.3 g","0.5%"],["Saturated fat","1.1 g","0.1 g","0.3%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","19 mg","1.0 mg","0%"],["Dietary fibre","31.1 g","1.6 g","–"],["Iron","6.2 mg","0.3 mg","–"]],"src":"Values: ICMR-NIN Indian Food Composition Tables 2017 (G022, dry red chillies). Energy calculated per FSS (Labelling & Display) Regulations, 2020."},"CBEL":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Store cool, dry; reseal after use.","serve":10,"hh":"2 tsp","rows":[["Energy","348 kcal","35 kcal","1.7%"],["Protein","1.9 g","0.2 g","–"],["Carbohydrate","84.9 g","8.5 g","–"],["Total sugars","84.3 g","8.4 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","0.2 g","0 g","0%"],["Saturated fat","0.1 g","0 g","0%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","25 mg","2.5 mg","0.1%"],["Iron","4.6 mg","0.5 mg","–"]],"src":"Values: ICMR-NIN Indian Food Composition Tables 2017 (I001). Energy calculated per FSS (Labelling & Display) Regulations, 2020."},"TBEL":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Store cool, dry; reseal after use.","serve":10,"hh":"2 tsp","rows":[["Energy","352 kcal","35 kcal","1.8%"],["Protein","1.4 g","0.1 g","–"],["Carbohydrate","86.2 g","8.6 g","–"],["Total sugars","73.9 g","7.4 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","0.2 g","0 g","0%"],["Saturated fat","0.1 g","0 g","0%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","25 mg","2.5 mg","0.1%"],["Iron","8.0 mg","0.8 mg","–"]],"src":"Values: Vengaiah et al. 2017 (ICAR), palmyra jaggery; sodium: IFCT 2017 jaggery. Energy calculated per FSS (Labelling & Display) Regulations, 2020."},"CASH":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Store cool, dry; reseal after use.","serve":30,"hh":"a handful","rows":[["Energy","591 kcal","177 kcal","8.9%"],["Protein","18.8 g","5.6 g","–"],["Carbohydrate","25.5 g","7.6 g","–"],["Total sugars","3.1 g","0.9 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","45.2 g","13.6 g","20%"],["Saturated fat","7.8 g","2.3 g","11%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","9.0 mg","2.7 mg","0.1%"],["Dietary fibre","3.9 g","1.2 g","–"],["Iron","6.0 mg","1.8 mg","–"]],"src":"Values: ICMR-NIN Indian Food Composition Tables 2017 (H005, cashew nut). Energy calculated per FSS (Labelling & Display) Regulations, 2020."},"WALN":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Store cool, dry; reseal after use.","serve":30,"hh":"a handful","rows":[["Energy","689 kcal","207 kcal","10%"],["Protein","14.9 g","4.5 g","–"],["Carbohydrate","10.1 g","3.0 g","–"],["Total sugars","3.2 g","1.0 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","64.3 g","19.3 g","29%"],["Saturated fat","5.2 g","1.6 g","7.1%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","1.3 mg","0.4 mg","0%"],["Dietary fibre","5.4 g","1.6 g","–"],["Iron","3.2 mg","1.0 mg","–"]],"src":"Values: ICMR-NIN Indian Food Composition Tables 2017 (H021, walnut). Energy calculated per FSS (Labelling & Display) Regulations, 2020."},"ALMD":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Store cool, dry; reseal after use.","serve":30,"hh":"a handful","rows":[["Energy","638 kcal","191 kcal","9.6%"],["Protein","18.4 g","5.5 g","–"],["Carbohydrate","3.0 g","0.9 g","–"],["Total sugars","2.2 g","0.7 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","58.5 g","17.5 g","26%"],["Saturated fat","4.4 g","1.3 g","5.9%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","1.5 mg","0.5 mg","0%"],["Dietary fibre","13.1 g","3.9 g","–"],["Iron","4.6 mg","1.4 mg","–"]],"src":"Values: ICMR-NIN Indian Food Composition Tables 2017 (H001, almond). Energy calculated per FSS (Labelling & Display) Regulations, 2020."},"PIST":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Store cool, dry; reseal after use.","serve":30,"hh":"a handful","rows":[["Energy","560 kcal","168 kcal","8.4%"],["Protein","23.4 g","7.0 g","–"],["Carbohydrate","15.8 g","4.7 g","–"],["Total sugars","7.9 g","2.4 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","42.5 g","12.7 g","19%"],["Saturated fat","4.0 g","1.2 g","5.5%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","6.9 mg","2.1 mg","0.1%"],["Dietary fibre","10.6 g","3.2 g","–"],["Iron","4.5 mg","1.4 mg","–"]],"src":"Values: ICMR-NIN Indian Food Composition Tables 2017 (H018, pistachio nuts). Energy calculated per FSS (Labelling & Display) Regulations, 2020."},"PUMP":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Store cool, dry; reseal after use.","serve":30,"hh":"a handful","rows":[["Energy","618 kcal","185 kcal","9.3%"],["Protein","30.2 g","9.1 g","–"],["Carbohydrate","10.7 g","3.2 g","–"],["Total sugars","1.4 g","0.4 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","49.1 g","14.7 g","22%"],["Saturated fat","8.7 g","2.6 g","12%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","7.0 mg","2.1 mg","0.1%"],["Dietary fibre","6.0 g","1.8 g","–"],["Iron","8.8 mg","2.6 mg","–"]],"src":"Values: USDA FoodData Central (seeds, pumpkin and squash seed kernels, dried). Energy calculated per FSS (Labelling & Display) Regulations, 2020."},"SUNF":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Store cool, dry; reseal after use.","serve":30,"hh":"a handful","rows":[["Energy","610 kcal","183 kcal","9.1%"],["Protein","23.5 g","7.1 g","–"],["Carbohydrate","6.8 g","2.1 g","–"],["Total sugars","2.8 g","0.8 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","51.9 g","15.6 g","23%"],["Saturated fat","6.2 g","1.8 g","8.4%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","1.9 mg","0.6 mg","0%"],["Dietary fibre","10.8 g","3.2 g","–"],["Iron","5.8 mg","1.8 mg","–"]],"src":"Values: ICMR-NIN Indian Food Composition Tables 2017 (H020, sunflower seeds). Energy calculated per FSS (Labelling & Display) Regulations, 2020."},"FLAX":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Store cool, dry; reseal after use.","serve":15,"hh":"1 tbsp","rows":[["Energy","492 kcal","74 kcal","3.7%"],["Protein","18.6 g","2.8 g","–"],["Carbohydrate","11.0 g","1.6 g","–"],["Total sugars","0.6 g","0.1 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","35.7 g","5.4 g","8.0%"],["Saturated fat","3.0 g","0.4 g","2.0%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","33 mg","4.9 mg","0.2%"],["Dietary fibre","26.2 g","3.9 g","–"],["Iron","5.4 mg","0.8 mg","–"]],"src":"Values: ICMR-NIN Indian Food Composition Tables 2017 (H014, linseeds). Energy calculated per FSS (Labelling & Display) Regulations, 2020."},"KORR":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Airtight jar once opened.","serve":50,"hh":"1/4 cup","rows":[["Energy","332 kcal","166 kcal","8.3%"],["Protein","12.3 g","6.2 g","–"],["Carbohydrate","60.9 g","30.4 g","–"],["Total sugars","1.3 g","0.7 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","4.3 g","2.1 g","3.2%"],["Saturated fat","0.2 g","0.1 g","0.5%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","3.0 mg","1.5 mg","0.1%"]],"src":"Values: NIN-ICMR Nutritive Value of Indian Foods; sugars, SFA, Na: IFCT 2017 (A017). Energy calculated per FSS (Labelling & Display) Regulations, 2020."},"RAGI":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Airtight jar once opened.","serve":50,"hh":"1/4 cup","rows":[["Energy","336 kcal","168 kcal","8.4%"],["Protein","7.2 g","3.6 g","–"],["Carbohydrate","66.8 g","33.4 g","–"],["Total sugars","0.3 g","0.2 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","1.9 g","1.0 g","1.4%"],["Saturated fat","0.3 g","0.2 g","0.7%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","4.8 mg","2.4 mg","0.1%"],["Dietary fibre","11.2 g","5.6 g","–"],["Iron","4.6 mg","2.3 mg","–"],["Calcium","364 mg","182 mg","–"]],"src":"Values: ICMR-NIN Indian Food Composition Tables 2017 (A010, ragi). Energy calculated per FSS (Labelling & Display) Regulations, 2020."},"RAJM":{"storage":"3-layer metallised pouch keeps out light, air and moisture. Airtight jar once opened.","serve":50,"hh":"1/4 cup","rows":[["Energy","323 kcal","162 kcal","8.1%"],["Protein","19.9 g","10.0 g","–"],["Carbohydrate","48.6 g","24.3 g","–"],["Total sugars","1.5 g","0.8 g","–"],["Added sugars","0 g","0 g","0%"],["Total fat","1.8 g","0.9 g","1.3%"],["Saturated fat","0.3 g","0.1 g","0.6%"],["Trans fat","0 g","0 g","0%"],["Cholesterol","0 mg","0 mg","–"],["Sodium","10 mg","5.2 mg","0.3%"],["Dietary fibre","16.6 g","8.3 g","–"],["Iron","6.1 mg","3.1 mg","–"]],"src":"Values: ICMR-NIN Indian Food Composition Tables 2017 (B020, rajmah, red). Energy calculated per FSS (Labelling & Display) Regulations, 2020."}};


const PACK_SECTIONS = [
  {
    id: "spices", eyebrow: "Spices", chip: "Spices",
    title: "Turmeric &amp; chilli powders",
    blurb: "Spice powders from Palnadu, Guntur and the Araku hills.",
    products: [
      { code: "TURM", name: "Turmeric Powder", te: "పసుపు", sa: "हरिद्राचूर्णम्", tr: "Pasupu", note: "Farm-sourced · sun-dried · stone-ground",
        origin: "Grown in Palnadu &amp; Guntur", pack: "assets/packs/turmeric-540g.jpg", by: "mfd", shelf: 9, useBy: 12,
        ingredients: "Turmeric (Curcuma longa).",
        skus: [[270, 198], [540, 396, true], [1080, 702]] },
      { code: "KPAS", name: "Hill Turmeric Powder", te: "కొండ పసుపు", sa: "गिरिहरिद्राचूर्णम्", tr: "Konda Pasupu", note: "Whole hill turmeric fingers, packed as fine powder",
        origin: "Araku &amp; Maredumilli hills", pack: "assets/packs/hill-turmeric-540g.jpg", by: "mfd", shelf: 9, useBy: 12,
        ingredients: "Turmeric (Curcuma longa).",
        skus: [[270, 252], [540, 495, true], [1080, 900]] },
      { code: "SANN", soon: "31 Oct", name: "Sannam Chilli Powder", te: "సన్నం కారం", sa: "सन्नम-रक्तमरिचचूर्णम्", tr: "Sannam Kaaram", note: "Whole sun-dried chillies, packed as fine powder",
        origin: "Grown in Palnadu &amp; Guntur", pack: "assets/packs/sannam-540g.jpg", by: "mfd", shelf: 9, useBy: 12,
        ingredients: "Sannam red chillies (Capsicum annuum).",
        skus: [[180, 135], [270, 180], [540, 495, true]] },
      { code: "TEJA", soon: "31 Oct", name: "Teja Chilli Powder", te: "తేజ కారం", sa: "तेजा-रक्तमरिचचूर्णम्", tr: "Teja Kaaram", note: "Extra hot · sun-dried · stone-ground",
        origin: "Grown in Palnadu &amp; Guntur", pack: "assets/packs/teja-540g.jpg", by: "mfd", shelf: 9, useBy: 12,
        ingredients: "Teja red chillies (Capsicum annuum).",
        skus: [[180, 144], [270, 198], [540, 495, true]] },
    ],
  },
  {
    id: "jaggery", eyebrow: "Jaggery", chip: "Jaggery",
    title: "Desi jaggery, instead of white sugar",
    blurb: "Dark desi cane jaggery and palm jaggery from village makers in Andhra Pradesh.",
    products: [
      { code: "CBEL", name: "Cane Jaggery", te: "చెరుకు బెల్లం", sa: "इक्षुगुडः", tr: "Cheruku Bellam", note: "Village desi · dark · slow-boiled",
        origin: "Chittoor &amp; Anakapalli cane belts", pack: "assets/packs/cane-jaggery-540g.jpg", by: "packed", shelf: 9, useBy: 12,
        ingredients: "Sugarcane jaggery.",
        skus: [[270, 108], [540, 234, true], [1080, 369]] },
      { code: "TBEL", name: "Palm Jaggery", te: "తాటి బెల్లం", sa: "तालगुडः", tr: "Thati Bellam", note: "Village desi · palmyra sap",
        origin: "From the Godavari delta", pack: "assets/packs/palm-jaggery-540g.jpg", by: "packed", shelf: 9, useBy: 12,
        ingredients: "Palmyra palm jaggery.",
        skus: [[270, 225], [540, 495, true], [1080, 711]] },
    ],
  },
  {
    id: "nuts", eyebrow: "Nuts", chip: "Nuts",
    title: "Whole kernels, plain and unsalted",
    blurb: "Cashews from the Andhra coast, plus walnuts, almonds and pistachios from select orchards.",
    products: [
      { code: "CASH", soon: "31 Oct", name: "Cashew Kernels", te: "జీడిపప్పు", sa: "काजूतकम्", tr: "Jeedipappu", note: "Whole kernels · plain · unsalted",
        origin: "Chirala · Bapatla · Vizag coast", pack: "assets/packs/cashew-540g.jpg", by: "packed", shelf: 9, useBy: 12,
        ingredients: "Cashew kernels (Anacardium occidentale).", allergen: "Contains cashew (tree nut).",
        skus: [[90, 180], [180, 324], [270, 477], [540, 891, true]] },
      { code: "WALN", name: "Walnut Kernels", te: "అక్రోటు", tr: "Akrotu", note: "Kernels · plain",
        origin: "Sourced from select orchards", country: IMPORTED, by: "packed", shelf: 6,
        ingredients: "Walnut kernels (Juglans regia).", allergen: "Contains walnut (tree nut).",
        skus: [[90, 198], [180, 360], [270, 522], [540, 981]] },
      { code: "ALMD", name: "Almond Kernels", te: "బాదం", tr: "Badam", note: "Kernels · plain",
        origin: "Sourced from select orchards", country: IMPORTED, by: "packed", shelf: 6,
        ingredients: "Almond kernels (Prunus amygdalus).", allergen: "Contains almond (tree nut).",
        skus: [[90, 171], [180, 297], [270, 432], [540, 801]] },
      { code: "PIST", name: "Pistachio Kernels", te: "పిస్తా", tr: "Pista", note: "Shelled green kernels",
        origin: "Sourced from select orchards", country: IMPORTED, by: "packed", shelf: 6,
        ingredients: "Pistachio kernels (Pistacia vera).", allergen: "Contains pistachio (tree nut).",
        skus: [[90, 351], [180, 666], [270, 981], [540, 1899]] },
    ],
  },
  {
    id: "seeds", eyebrow: "Seeds", chip: "Seeds",
    title: "Everyday seeds",
    blurb: "Pumpkin, sunflower and flax seeds for salads, podis and breakfast bowls.",
    products: [
      { code: "PUMP", name: "Pumpkin Seeds", te: "గుమ్మడి గింజలు", tr: "Gummadi Ginjalu", note: "Kernels",
        origin: "Sourced from select farms", country: IMPORTED, by: "packed", shelf: 6,
        ingredients: "Pumpkin seed kernels (Cucurbita sp.).",
        skus: [[90, 126], [180, 225], [270, 315], [540, 567]] },
      { code: "SUNF", name: "Sunflower Kernels", te: "పొద్దుతిరుగుడు గింజలు", tr: "Poddu Tirugudu Ginjalu", note: "Hulled kernels",
        origin: "Grown in Raichur, Karnataka", by: "packed", shelf: 6,
        ingredients: "Sunflower seed kernels (Helianthus annuus).",
        skus: [[90, 90], [180, 135], [270, 180], [540, 324]] },
      { code: "FLAX", name: "Raw Flax Seeds", te: "అవిసె గింజలు", tr: "Avise Ginjalu", note: "Whole linseed",
        origin: "Grown in Mandsaur-Neemuch, Madhya Pradesh", by: "packed", shelf: 6,
        ingredients: "Flax seeds / linseed (Linum usitatissimum).",
        skus: [[90, 72], [180, 99], [270, 171], [540, 207]] },
    ],
  },
  {
    id: "millets", eyebrow: "Millets &amp; rajma", chip: "Millets",
    title: "Millets &amp; hill rajma",
    blurb: "Foxtail millet from Rayalaseema, ragi from Uttarandhra, and rajma from the Araku hills.",
    products: [
      { code: "KORR", name: "Foxtail Millet", te: "కొర్రలు", tr: "Korralu", note: "Village desi · siridhanyam",
        origin: "Grown in Rayalaseema", by: "packed", shelf: 6,
        ingredients: "Foxtail Millet (Setaria italica).",
        skus: [[1080, 261]] },
      { code: "RAGI", name: "Finger Millet", te: "రాగులు", tr: "Ragulu", note: "Village desi · siridhanyam",
        origin: "Grown in Uttarandhra", by: "packed", shelf: 6,
        ingredients: "Finger Millet / Ragi (Eleusine coracana).",
        skus: [[1080, 180]] },
      { code: "RAJM", name: "Red Kidney Beans", te: "రాజ్మా", tr: "Rajma", note: "Whole beans",
        origin: "Grown in the Araku hills", by: "packed", shelf: 9,
        ingredients: "Rajma / red kidney beans (Phaseolus vulgaris).",
        skus: [[1080, 405]] },
    ],
  },
];

const MORE_SECTIONS = [
  {
    id: "more-grains",
    eyebrow: "Rice & more millets",
    title: "Village grains & forgotten millets",
    blurb: "Village rice varieties and the millets (siridhanyalu) our grandparents grew.",
    products: [
      { name: "Sona Masuri Rice",            unit: "1 kg / 5 kg",  emoji: "🍚" },
      { name: "Brown Rice",                  unit: "1 kg",         emoji: "🍚" },
      { name: "Red Rice",                    unit: "1 kg",         emoji: "🍚", tag: "Village" },
      { name: "Little Millet (Samalu)",      unit: "500 g / 1 kg", emoji: "🌾" },
      { name: "Barnyard Millet (Udalu)",     unit: "500 g / 1 kg", emoji: "🌾" },
      { name: "Kodo Millet (Arikelu)",       unit: "500 g / 1 kg", emoji: "🌾" },
      { name: "Pearl Millet (Sajjalu)",      unit: "1 kg",         emoji: "🌾" },
      { name: "Poha (Atukulu)",              unit: "500 g",        emoji: "🥣" },
      { name: "Whole Wheat",                 unit: "1 kg / 5 kg",  emoji: "🌾" },
    ],
  },
  {
    id: "pulses",
    eyebrow: "Pulses & legumes",
    title: "Everyday dals",
    blurb: "The dals and desi legumes your kitchen runs on.",
    products: [
      { name: "Toor Dal (Kandi Pappu)",   unit: "500 g / 1 kg", emoji: "🟡" },
      { name: "Moong Dal (Pesara Pappu)", unit: "500 g / 1 kg", emoji: "🟢" },
      { name: "Urad Dal (Minapa Pappu)",  unit: "500 g / 1 kg", emoji: "⚪" },
      { name: "Chana Dal",                unit: "500 g / 1 kg", emoji: "🟡" },
      { name: "Masoor Dal",               unit: "500 g / 1 kg", emoji: "🟠" },
      { name: "Horse Gram (Ulavalu)",     unit: "500 g / 1 kg", emoji: "🟤", tag: "Village" },
      { name: "Cowpea (Bobbarlu)",        unit: "500 g / 1 kg", emoji: "🫘" },
    ],
  },
  {
    id: "podis",
    eyebrow: "More spices & podis",
    title: "Andhra spices &amp; podis",
    blurb: "Whole spices, tamarind and the Andhra podis.",
    products: [
      { name: "Coriander (Dhania)",      unit: "250 g",  emoji: "🌿" },
      { name: "Cumin (Jeera)",           unit: "200 g",  emoji: "🟤" },
      { name: "Black Pepper",            unit: "100 g",  emoji: "⚫" },
      { name: "Mustard Seeds",           unit: "200 g",  emoji: "🟡" },
      { name: "Dry Ginger (Sonti)",      unit: "100 g",  emoji: "🫚" },
      { name: "Tamarind",                unit: "500 g",  emoji: "🟤" },
      { name: "Idli Karam Podi",         unit: "200 g",  emoji: "🥣", tag: "Small batch" },
      { name: "Curry-leaf Podi",         unit: "200 g",  emoji: "🥣" },
      { name: "Flaxseed Podi",           unit: "200 g",  emoji: "🥣" },
    ],
  },
  {
    id: "oils",
    eyebrow: "Chekku oils",
    title: "Wood-pressed oils",
    blurb: "Chekku / ganuga oils, pressed in small batches.",
    products: [
      { name: "Groundnut Oil",                unit: "1 litre", emoji: "🫗" },
      { name: "Sesame / Gingelly Oil",        unit: "1 litre", emoji: "🫗", tag: "Nuvvula nune" },
      { name: "Coconut Oil",                  unit: "1 litre", emoji: "🥥" },
      { name: "Sunflower Oil",                unit: "1 litre", emoji: "🌻" },
    ],
  },
  {
    id: "honey-ghee",
    eyebrow: "Honey &amp; ghee",
    title: "Forest honey &amp; ghee",
    blurb: "Forest honey from the hills, and cow ghee.",
    products: [
      { name: "Forest Honey",               unit: "500 g",  emoji: "🍯", tag: "Forest" },
      { name: "Cow Ghee",                   unit: "500 ml", emoji: "🧈" },
    ],
  },
  {
    id: "dried",
    eyebrow: "Dried fruit &amp; more seeds",
    title: "Dried fruit &amp; seeds",
    blurb: "Dried fruit and edible seeds.",
    products: [
      { name: "Dried Fig",            unit: "200 g", emoji: "🫐" },
      { name: "Dried Mango",          unit: "200 g", emoji: "🥭" },
      { name: "Dried Lemon Slices",   unit: "100 g", emoji: "🍋" },
      { name: "Dates",                unit: "500 g", emoji: "🌴" },
      { name: "Chia Seeds",           unit: "200 g", emoji: "⚫" },
      { name: "Sesame Seeds (Nuvvulu)",unit: "200 g",emoji: "⚪" },
    ],
  },
  {
    id: "teas",
    eyebrow: "Herbal teas &amp; botanicals",
    title: "Caffeine-free, flower &amp; leaf",
    blurb: "Edible flowers and leaves, dried for teas and infusions.",
    products: [
      { name: "Butterfly Pea (Blue Tea)", unit: "50 g",  emoji: "🌸", tag: "House blend" },
      { name: "Dried Rose Petals",        unit: "50 g",  emoji: "🌹" },
      { name: "Chamomile",                unit: "50 g",  emoji: "🌼" },
      { name: "Hibiscus",                 unit: "50 g",  emoji: "🌺" },
      { name: "Lemongrass",               unit: "50 g",  emoji: "🌿" },
      { name: "Moringa Leaf Powder",      unit: "100 g", emoji: "🍃" },
      { name: "Tulsi Leaf",               unit: "50 g",  emoji: "🌿" },
    ],
  },
  {
    id: "pickles",
    eyebrow: "Pickles &amp; preserves",
    title: "Small-batch Andhra pickles",
    blurb: "Avakaya, gongura and more — made in small batches with our own chillies.",
    products: [
      { name: "Mango Avakaya",     unit: "250 g / 500 g", emoji: "🥭", tag: "Andhra classic" },
      { name: "Gongura Pickle",    unit: "250 g / 500 g", emoji: "🫙" },
      { name: "Lemon Pickle",      unit: "250 g / 500 g", emoji: "🍋" },
      { name: "Tomato Pickle",     unit: "250 g / 500 g", emoji: "🍅" },
      { name: "Garlic Pickle",     unit: "250 g",         emoji: "🧄" },
      { name: "Red Chilli Pickle", unit: "250 g",         emoji: "🌶️" },
    ],
  },
  {
    id: "care",
    eyebrow: "Home &amp; care",
    title: "Care, beyond the kitchen",
    blurb: "Village ways to wash and bathe, made from plants.",
    products: [
      { name: "Soap Nuts (Kunkudukayalu)",  unit: "250 g", emoji: "🟤", tag: "Plant wash" },
      { name: "Karakkaya",                  unit: "250 g", emoji: "🌰" },
      { name: "Shikakai (Seekakaya)",       unit: "200 g", emoji: "🌿" },
      { name: "Hibiscus Hair Powder",       unit: "100 g", emoji: "🌺" },
      { name: "Sunnipindi (Bath Powder)",   unit: "200 g", emoji: "🛁", tag: "Village" },
      { name: "Neem Powder",                unit: "100 g", emoji: "🌿" },
    ],
  },
  {
    id: "soil",
    eyebrow: "For your soil",
    title: "Feed your soil like we feed ours",
    blurb: "Vermicompost and farm inputs for your garden.",
    products: [
      { name: "Vermicompost",           unit: "5 kg / 25 kg", emoji: "🪱", tag: "Our own" },
      { name: "Vermiwash",              unit: "1 litre",      emoji: "🧴" },
      { name: "Neem Cake",              unit: "1 kg",         emoji: "🌿" },
      { name: "Jeevamrutham",           unit: "5 litres",     emoji: "🪣" },
      { name: "Dried Cow-dung Cakes",   unit: "Pack of 12",   emoji: "🟤" },
    ],
  },
];


// ---------------------------------------------------------
// Engine — usually no need to edit below.
// ---------------------------------------------------------

const slug = (s) => s.toLowerCase().replace(/&amp;/g,"").replace(/[^a-z0-9]+/g,"-").replace(/^-|-$/g,"");
const inr = (n) => "₹" + n.toLocaleString("en-IN");
const qtyLabel = (g) => g + " g";   // keep the sums-to-nine numbers as printed (1080 g, not 1.08 kg)
// Legal Metrology (Packaged Commodities) r.6(11): per g below 1 kg, per kg from 1 kg, 2 decimals.
const unitPrice = (g, mrp) => g >= 1000 ? `₹${(mrp / (g / 1000)).toFixed(2)} per kg` : `₹${(mrp / g).toFixed(2)} per g`;
const skuCode = (p, g) => `1AF-${p.code}-${String(g).padStart(4, "0")}`;

// Category photos for the made-to-order range (cycled). Add more anytime.
const CATEGORY_IMAGES = {
  "more-grains": ["assets/products/grains-1.jpg","assets/products/grains-2.jpg","assets/products/grains-3.jpg"],
  pulses: ["assets/products/pulses-1.jpg","assets/products/pulses-2.jpg"],
  podis: ["assets/products/spices-1.jpg","assets/products/spices-2.jpg"],
  oils: ["assets/products/oils-1.jpg","assets/products/oils-2.jpg"],
  "honey-ghee": ["assets/products/sweeteners-2.jpg","assets/products/sweeteners-3.jpg"],
  dried: ["assets/products/dried-1.jpg","assets/products/dried-3.jpg"],
  teas: ["assets/products/teas-1.jpg","assets/products/teas-2.jpg"],
  pickles: ["assets/products/pickles-1.jpg","assets/products/pickles-2.jpg"],
  care: ["assets/products/care-1.jpg","assets/products/care-2.jpg"],
  soil: ["assets/products/soil-1.jpg","assets/products/soil-2.jpg"],
};

const PRODUCTS = {};
PACK_SECTIONS.forEach((s) => s.products.forEach((p) => {
  p.id = "pk-" + p.code.toLowerCase();
  p.skus = p.skus.map(([g, mrp, live]) => ({ g, mrp, live: !!live }));
  p.live = p.skus.some((k) => k.live);
  p.sel = (p.skus.find((k) => k.live) || p.skus[0]).g;   // default size = the printed one
  PRODUCTS[p.id] = p;
}));
// Bhargav 21-10-2026: "have only what we are selling". With SELLING_ONLY the site shows and accepts only
// printed packs that are in stock (the live size, not marked "soon"): pre-order sizes and products and the
// made-to-order enquiry sections are hidden and can't be ordered. Set to false to show everything again.
const SELLING_ONLY = true;
// Bhargav 21-10-2026: chilli + cashew stock confirmed for 31 Oct, so the "soon" packs go live by themselves
// from 31 Oct 00:00 IST. ?soonpreview=1 shows them early for checking.
const SOON_LIVE = Date.parse("2026-10-31T00:00:00+05:30");
const soonLive = /[?&]soonpreview=1/.test(location.search) || Date.now() >= SOON_LIVE;
if (soonLive) Object.values(PRODUCTS).forEach((p) => { if (p.soon === "31 Oct") delete p.soon; });
// 06-11-2026: one of our seven Amazon packs shows on the home page only while it is buyable on Amazon.in
// (AMAZON below, written by tools/build_pages.py from tools/amazon.json). The 31 Oct switch above had
// marked chilli + cashew "In stock" here while their Amazon listings had no stock.
const onAmazonNow = (p) => !PACK_PAGE[p.code] || Boolean(AMAZON[p.code]);
// CHECKOUT:START(sellable) written by tools/build_pages.py while CHECKOUT_LIVE = True; with False the build puts
// back the Amazon-only line. DIRECT = the packs sold on this website ("sellable" in checkout-worker/src/catalogue.json).
const DIRECT = ["TURM", "KPAS", "SANN", "TEJA", "CBEL", "TBEL", "CASH"];
const sellable = (p) => p.live && !p.soon && (onAmazonNow(p) || DIRECT.includes(p.code));
// CHECKOUT:END(sellable)
// One crawlable page per pack, built by tools/build_pages.py (SEO). Add a code here only once its page exists.
const AMAZON_STORE = "https://www.amazon.in/stores/page/50DF04FC-8BF5-4F2F-97C2-371C2DEB0A29";  // our Amazon.in store, for packs not buyable there yet
const AMAZON = {"TURM": "B0HPX556NS", "KPAS": "B0HPWYG3KW", "SANN": "B0HPY66QPX", "TEJA": "B0HPXYLWDC", "CBEL": "B0HPXK9M5X", "TBEL": "B0HPX8DXT8", "CASH": "B0HPY39Q6V"};  // buyable on Amazon.in; written by tools/build_pages.py
const PACK_PAGE = { TURM: "/turmeric-powder/", KPAS: "/hill-turmeric-powder/", CBEL: "/cane-jaggery/", TBEL: "/palm-jaggery/", SANN: "/sannam-chilli-powder/", TEJA: "/teja-chilli-powder/", CASH: "/cashew-kernels/" };
if (SELLING_ONLY) {
  PACK_SECTIONS.forEach((s) => s.products.forEach((p) => { p.skus = p.skus.filter((k) => k.live); }));
  const spices = PACK_SECTIONS.find((s) => s.id === "spices");
  if (spices && !spices.products.some((p) => sellable(p) && /^(SANN|TEJA)$/.test(p.code)))
    Object.assign(spices, { chip: "Turmeric", title: "Turmeric, sun-dried and stone-ground",
      blurb: "Turmeric powders from Palnadu, Guntur and the Araku hills." });
}
if (soonLive && ["SANN", "TEJA", "CASH"].every((c) => AMAZON[c])) {  // only once chilli + cashew are on Amazon
  const badge = document.querySelector(".hero-photo-badge");
  if (badge) badge.innerHTML = "<strong>Our new packs</strong> Turmeric, jaggery, chilli powders &amp; cashew: all ready now.";
  const subSoon = document.querySelector(".hero-sub-soon");
  if (subSoon) subSoon.textContent = "Sannam and Teja chilli powders and cashew are ready now too.";
  document.querySelectorAll('a[href="#spices"]').forEach((a) => { if (a.textContent.trim() === "Turmeric") a.textContent = "Turmeric & Chilli"; });
}
const shownPackSections = () => (SELLING_ONLY
  ? PACK_SECTIONS.map((s) => ({ ...s, products: s.products.filter(sellable) })).filter((s) => s.products.length)
  : PACK_SECTIONS);
// Combos: resolve each item to its pack, and drop any combo that breaks the price rules
// (rule of 9, below the sum of MRPs, only printed packs) so a typo can never go live.
const COMBO_BY_ID = {};
COMBOS.list.forEach((c) => {
  c.id = "cb-" + c.id;
  c.lines = c.items.map(([code, g, q]) => {
    const p = PRODUCTS["pk-" + code.toLowerCase()];
    return { p, sku: p && p.skus.find((k) => k.g === g), q };
  });
  c.packs = c.lines.reduce((n, l) => n + l.q, 0);
  c.mrp = c.lines.reduce((n, l) => n + (l.sku ? l.sku.mrp * l.q : 0), 0);
  const ok = c.lines.every((l) => l.sku && l.sku.live) && c.packs >= 2 && c.price < c.mrp && c.price % 9 === 0;
  if (ok) COMBO_BY_ID[c.id] = c; else console.error("Combo hidden, it breaks the price rules:", c.name);
});
const activeCombos = () => (combosOn() ? Object.values(COMBO_BY_ID) : []);
const comboContents = (c) => c.lines.map((l) => `${l.p.name} ${qtyLabel(l.sku.g)}${l.q > 1 ? " × " + l.q : ""}`).join(" + ");

let _mi = 0;
MORE_SECTIONS.forEach((s) => {
  const imgs = CATEGORY_IMAGES[s.id] || [];
  s.products.forEach((p, i) => {
    p.id = s.id + "-" + slug(p.name);
    p.media = MEDIA[_mi++ % MEDIA.length];
    if (!p.img && imgs.length) p.img = imgs[i % imgs.length];
    PRODUCTS[p.id] = p;
  });
});


const VISIBLE_PER_SECTION = 6; // made-to-order cards shown before "Show all"

const CHIP_LABELS = {
  "more-grains": "Rice & Millets", pulses: "Pulses", podis: "Podis", oils: "Oils",
  "honey-ghee": "Honey & Ghee", dried: "Dried Fruit", teas: "Herbal Teas",
  pickles: "Pickles", care: "Home & Care", soil: "For Your Soil",
};

function renderChipNav() {
  const nav = document.getElementById("chipNav");
  if (!nav) return;
  nav.innerHTML =
    (activeCombos().length ? `<a class="chip" href="#combos" data-chip="combos">Deepavali combos</a>` : "") +
    shownPackSections().map((s) => `<a class="chip" href="#${s.id}" data-chip="${s.id}">${s.chip}</a>`).join("") +
    (SELLING_ONLY ? "" : `<span class="chip-sep" aria-hidden="true"></span>` +
    MORE_SECTIONS.map((s) => `<a class="chip chip-more" href="#${s.id}" data-chip="${s.id}">${CHIP_LABELS[s.id] || s.eyebrow}</a>`).join(""));
}

function sectionHead(s) {
  return `
        <div class="section-head">
          <div>
            <p class="eyebrow">${s.eyebrow}</p>
            <h2>${s.title}</h2>
          </div>
          <p>${s.blurb}</p>
        </div>`;
}

function renderCatalog() {
  const root = document.getElementById("catalog");
  if (!root) return;  // the English homepage (12-2026, tools/build_home.py) draws its shelf in HTML; home.js applies OFFER
  const combos = activeCombos();
  const comboSection = combos.length ? `
    <section class="section" id="combos">
      <div class="container">${sectionHead({
        eyebrow: COMBOS.dates,
        title: "Deepavali combos",
        blurb: "Our printed 540 g packs, shipped together at one combo price. Free delivery. On WhatsApp &amp; this website only.",
      })}
        <div class="grid grid-packs">${combos.map(comboCard).join("")}</div>
      </div>
    </section>` : "";
  const packs = comboSection + shownPackSections().map((s) => `
    <section class="section" id="${s.id}">
      <div class="container">${sectionHead(s)}
        <div class="grid grid-packs">${s.products.map(packCard).join("")}</div>
      </div>
    </section>`).join("");
  const divider = `
    <section class="more-intro" id="pantry">
      <div class="container">
        <p class="eyebrow">Made to order</p>
        <h2>More from the pantry</h2>
        <p>Small batches we pack on request. Add what you need and we'll confirm price, sizes and availability on WhatsApp.</p>
      </div>
    </section>`;
  const more = MORE_SECTIONS.map((s) => {
    const extra = s.products.length - VISIBLE_PER_SECTION;
    const showAll = extra > 0
      ? `<div class="show-all-row"><button class="show-all" data-showall="${s.id}">Show all ${s.products.length} →</button></div>`
      : "";
    return `
    <section class="section" id="${s.id}">
      <div class="container">${sectionHead(s)}
        <div class="grid" data-grid="${s.id}">${s.products.map((p, i) => moreCard(p, i >= VISIBLE_PER_SECTION)).join("")}</div>
        ${showAll}
      </div>
    </section>`;
  }).join("");
  root.innerHTML = packs + (SELLING_ONLY ? "" : divider + more);
}

function packMedia(p) {
  if (p.pack) {
    const g = p.skus.find((k) => k.live).g;
    return `<div class="pack-media"><img src="${p.pack}" alt="${p.name} ${g} g pack — front" loading="lazy" width="800" height="1122" /></div>
      <p class="pack-caption"><b>New pack</b> · shown: ${g} g</p>`;
  }
  // No printed pack yet: a plain name tile in the pack colours (no stand-in photo).
  return `<div class="pack-media pack-tile">
      <span class="pt-brand"><span class="one">1</span>acrefarms</span>
      <span class="pt-name">${p.name}</span>
      <span class="pt-te" lang="te">${p.te}</span>${p.sa ? `<span class="pt-te" lang="sa">${p.sa}</span>` : ""}
      <span class="pt-origin">${p.origin}</span>
    </div>
    <p class="pack-caption">Pack in print</p>`;
}

function nutritionTable(p, sku) {
  const f = PACK_FACTS[p.code];
  if (!f) return "";
  const body = f.rows.map(([label, per100, perServe, rda]) => {
    const sub = /^(Total sugars|Added sugars|Saturated fat|Trans fat)$/.test(label) ? ' class="sub"' : "";
    return `<tr${sub}><th scope="row">${label}</th><td>${per100}</td><td>${perServe}</td><td>${rda}</td></tr>`;
  }).join("");
  return `<div class="nutri">
      <p class="nutri-title">Nutritional information</p>
      <p class="nutri-serve">Serving size ${f.serve} g (${f.hh}) · Servings per pack: ${Math.round(sku.g / f.serve)}</p>
      <table>
        <thead><tr><th scope="col"><span class="vh">Nutrient</span></th><th scope="col">per 100 g</th><th scope="col">per serve</th><th scope="col">%RDA</th></tr></thead>
        <tbody>${body}</tbody>
      </table>
      <p class="nutri-note">%RDA = share of the Recommended Dietary Allowance per serve, on a 2000 kcal adult diet. ${f.src}</p>
    </div>`;
}

function packCard(p) {
  const sku = p.skus.find((k) => k.g === p.sel);
  const sizes = p.skus.length > 1
    ? `<div class="sizes" role="radiogroup" aria-label="Pack size">${p.skus.map((k) =>
        `<button class="size${k.g === p.sel ? " on" : ""}" role="radio" aria-checked="${k.g === p.sel}" data-size="${p.id}@${k.g}">${qtyLabel(k.g)}</button>`).join("")}</div>`
    : `<div class="sizes"><span class="size on solo">${qtyLabel(sku.g)}</span></div>`;
  const status = p.soon
    ? `<span class="avail pre">Coming ${p.soon}</span>`
    : sku.live
    ? `<span class="avail live">In stock</span>`
    : `<span class="avail pre">Pre-order · pack in print</span>`;
  const by = MAKER[p.by];
  return `
    <article class="card pack-card" id="${p.id}">
      <div class="card-media-wrap">${packMedia(p)}</div>
      <div class="card-body">
        <h3 class="card-name">${PACK_PAGE[p.code] ? `<a href="${PACK_PAGE[p.code]}">${p.name}</a>` : p.name}</h3>
        <p class="card-te"><span lang="te">${p.te}</span>${p.sa ? ` · <span lang="sa">${p.sa}</span>` : ""} · ${p.tr}</p>
        <p class="card-note">${p.note}</p>
        <p class="card-origin">${p.origin}</p>
        ${sizes}
        <div class="price-row">
          ${priorPrice(p, sku)  // from 01-01-2027: offer price + the 30-day lowest + MRP, no struck MRP, no "Save" (r.4(13))
            ? `<span class="mrp offer"><small>${OFFER.label.split(" · ")[0]}</small> ${inr(offerPrice(p, sku))}</span>
               <span class="save">Lowest price in the 30 days before 1 Jan ${inr(priorPrice(p, sku))} · MRP ${inr(sku.mrp)}</span>`
            : offerPrice(p, sku)
            ? `<span class="mrp offer"><small>MRP</small> <s>${inr(sku.mrp)}</s> ${inr(offerPrice(p, sku))}</span>
               <span class="save">Save ${inr(sku.mrp - offerPrice(p, sku))}</span>`
            : `<span class="mrp"><small>MRP</small> ${inr(sku.mrp)}</span>`}
          <span class="upp">${unitPrice(sku.g, sku.mrp)}</span>
        </div>
        ${offerPrice(p, sku) ? `<p class="offer-tag">${OFFER.label} · on WhatsApp &amp; this website</p>` : ""}
        <p class="tax">Incl. of all taxes · ${status}</p>
        <div class="card-foot" id="order-${p.id}">${p.soon
          ? `<button class="add-btn block" disabled aria-disabled="true">Coming ${p.soon}</button>`
          : AMAZON[p.code]
          ? `<a class="add-btn block" href="https://www.amazon.in/dp/${AMAZON[p.code]}" target="_blank" rel="noopener">Buy on Amazon</a>`
          : `<a class="add-btn block" href="${AMAZON_STORE}" target="_blank" rel="noopener">Our Amazon store</a>`}</div>
        <details class="facts">
          <summary>Product details</summary>
          <dl>
            <dt>Ingredients</dt><dd>${p.ingredients}</dd>
            ${p.allergen ? `<dt>Allergen</dt><dd>${p.allergen}</dd>` : ""}
            <dt>Net quantity</dt><dd>${qtyLabel(sku.g)} · SKU ${skuCode(p, sku.g)}</dd>
            <dt>Best before</dt><dd>${p.shelf} months from packing</dd>
            ${p.useBy ? `<dt>Use by</dt><dd>${p.useBy} months from packing</dd>` : ""}
            ${PACK_FACTS[p.code] ? `<dt>Storage</dt><dd>${PACK_FACTS[p.code].storage}</dd>` : ""}
            <dt>${by}</dt><dd>${MAKER.address}</dd>
            <dt>FSSAI</dt><dd><img class="fssai-logo" src="/assets/fssai-logo.svg" alt="FSSAI logo" width="41" height="20" /> Reg. No. 20126161000590</dd>
            <dt>Country of origin</dt><dd>${p.country || "India"}</dd>
            <dt>Customer care</dt><dd>WhatsApp +91 78999 29779 · 1acrefarmsindia@gmail.com</dd>
          </dl>
          ${nutritionTable(p, sku)}
        </details>
      </div>
    </article>`;
}

function comboCard(c) {
  const imgs = c.lines.flatMap((l) => Array(l.q).fill(l.p));
  return `
    <article class="card pack-card combo-card" id="${c.id}">
      <div class="card-media-wrap">
        <div class="combo-media n${imgs.length}">${imgs.map((p, i) =>
          `<img src="${p.pack}" alt="${p.name} 540 g pack" loading="lazy" width="800" height="1122" style="--i:${i}" />`).join("")}</div>
        <p class="pack-caption"><b>${c.packs} packs</b> · one parcel</p>
      </div>
      <div class="card-body">
        <h3 class="card-name">${c.name}</h3>
        <p class="card-te"><span lang="te">${c.te}</span>${c.sa ? `<br /><span lang="sa">${c.sa}</span>` : ""}</p>
        <p class="card-note">${comboContents(c)}</p>
        <div class="price-row">
          <span class="mrp offer"><small>MRP total</small> <s>${inr(c.mrp)}</s> ${inr(c.price)}</span>
          <span class="save">Save ${inr(c.mrp - c.price)}</span>
        </div>
        <p class="offer-tag">Till ${COMBOS.until} · on WhatsApp &amp; this website</p>
        <p class="tax">Incl. of all taxes · free delivery · each pack carries its own label</p>
        <div class="card-foot"><button class="add-btn block" data-add="${c.id}">Add combo +</button></div>
      </div>
    </article>`;
}

function moreCard(p, hidden) {
  const tag = p.tag ? `<span class="card-tag">${p.tag}</span>` : "";
  const media = p.img
    ? `<div class="card-media has-photo" style="background:${p.media};background-image:url('${p.img}')"></div>`
    : `<div class="card-media" style="background:${p.media}"><span class="card-emoji">${p.emoji}</span></div>`;
  return `
    <article class="card${hidden ? " hidden-extra" : ""}">
      <div class="card-media-wrap">${media}${tag}</div>
      <div class="card-body">
        <h3 class="card-name">${p.name}</h3>
        <p class="card-unit">${p.unit || ""} · price on request</p>
        <div class="card-foot"><button class="add-btn block ghost" data-add="${p.id}">Add to enquiry +</button></div>
      </div>
    </article>`;
}

function rerenderPack(id) {
  const el = document.getElementById(id);
  const open = el.querySelector("details.facts")?.open;
  el.outerHTML = packCard(PRODUCTS[id]);
  if (open) document.querySelector(`#${id} details.facts`).open = true;
}


document.addEventListener("click", (e) => {
  const size = e.target.closest("[data-size]");
  const showall = e.target.closest("[data-showall]");
  if (size) {
    const [id, g] = size.dataset.size.split("@");
    PRODUCTS[id].sel = +g; rerenderPack(id);
    document.querySelector(`[data-size="${id}@${g}"]`)?.focus();
  }
  if (showall) {
    const id = showall.dataset.showall;
    document.querySelectorAll(`[data-grid="${id}"] .hidden-extra`).forEach((el) => el.classList.remove("hidden-extra"));
    showall.closest(".show-all-row").remove();
  }
});

const footWa = document.getElementById("footerWhatsapp");  // language homes use the shared footer, which has no such link
if (footWa) footWa.href = `https://wa.me/${WHATSAPP_NUMBER}`;
const ctaWa = document.getElementById("ctaWhatsapp");
if (ctaWa) ctaWa.href = `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent("Hi 1acrefarms! Please add me to your harvest updates.")}`;
const yearEl = document.getElementById("year");
if (yearEl) yearEl.textContent = new Date().getFullYear();

// highlight active category chip while scrolling
const chipObserver = new IntersectionObserver((entries) => {
  entries.forEach((en) => {
    if (en.isIntersecting) {
      document.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", c.dataset.chip === en.target.id));
    }
  });
}, { rootMargin: "-20% 0px -70% 0px" });

// CHECKOUT:START(buttons) written by tools/build_pages.py while CHECKOUT_LIVE = True (removed when False):
// "Add to cart" and "Buy now" under the Amazon.in button of each pack sold here; /checkout/cart.js does the adding.
const directButtons = (p) => `<div class="card-direct"><a class="add-btn add-cart" href="/checkout/?add=${p.code}" rel="nofollow" data-cart-add="${p.code}" data-added="Added to your cart" data-full="Your cart already has the most we can send in one order">Add to cart</a><a class="add-btn" href="/checkout/?buy=${p.code}" rel="nofollow">Buy now</a></div>`;
packCard = ((amazonCard) => (p) => {
  const card = amazonCard(p);
  if (!DIRECT.includes(p.code) || p.soon) return card;
  return card.replace(new RegExp(`(id="order-${p.id}">[\\s\\S]*?)(</div>)`), (m, foot, end) => foot + directButtons(p) + end);
})(packCard);
// CHECKOUT:END(buttons)
renderChipNav();
renderCatalog();
document.querySelectorAll(".section[id]").forEach((s) => chipObserver.observe(s));
// Older links (?add=pk-turm@540, from when the site took orders) land on that pack's Amazon button.
const addParam = new URLSearchParams(location.search).get("add");
if (addParam) {
  const btn = document.querySelector(`#order-${CSS.escape(addParam.split("@")[0])} a`);
  if (btn) { btn.scrollIntoView({ block: "center" }); btn.focus({ preventScroll: true }); }
  history.replaceState(null, "", location.pathname + location.hash);
}

/* ---------------------------------------------------------
   NEW PACK PRINTED? Add its front to assets/packs/, set "pack"
   on the product and mark the printed size live:true in "skus".
   PRICE CHANGE? Edit the MRP in "skus" — keep the Rule of Nine.
   --------------------------------------------------------- */
