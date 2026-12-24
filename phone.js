/* Phone menu and phone Buy bar (24-12-2026). Loaded by the shared header (tools/build_pages.py HEADER) and the home page
   (tools/build_home.py). The menu opens and closes without this file; it only adds "tap outside closes". The Buy bar
   reuses the page's own Buy now link and price, so it never holds a price or a word of its own except BUY_WORD, the
   approved ui.buy_now translations, which tools/build_pages.py phone_js() writes together with PACK_BY_PATH. */
(function () {
  "use strict";
  const PACK_BY_PATH = {"turmeric-powder": "TURM", "hill-turmeric-powder": "KPAS", "sannam-chilli-powder": "SANN", "teja-chilli-powder": "TEJA", "cane-jaggery": "CBEL", "palm-jaggery": "TBEL", "cashew-kernels": "CASH"};
  const BUY_WORD = {"en": "Buy now", "as": "এতিয়াই কিনক", "bn": "এখনই কিনুন", "brx": "दानो बाय", "doi": "हुनै खरीदो", "gu": "હમણાં ખરીદો", "hi": "अभी खरीदें", "kn": "ಈಗಲೇ ಖರೀದಿಸಿ", "kok": "आतां विकतें घेयात", "ks": "وۄنۍ خرید کٔرِو", "mai": "एखने कीनू", "ml": "ഇപ്പോൾ വാങ്ങൂ", "mni": "ꯍꯧꯖꯤꯛ ꯂꯩꯕꯤꯌꯨ", "mr": "आत्ता खरेदी करा", "ne": "अहिले किन्नुहोस्", "or": "ଏବେ କିଣନ୍ତୁ", "pa": "ਹੁਣੇ ਖਰੀਦੋ", "sa": "इदानीं क्रीणातु", "sat": "ᱱᱤᱛᱚᱜ ᱠᱤᱨᱤᱧ ᱢᱮ", "sd": "هاڻي خريد ڪريو", "ta": "இப்போதே வாங்கு", "te": "ఇప్పుడే కొనండి", "ur": "ابھی خریدیں"};
  const d = document, menu = d.querySelector("details.menu"), lang = d.querySelector("details.lang-menu");

  if (menu) {
    const links = d.querySelector("details.menu ~ .nav-links, details.menu ~ .hdr-nav");
    // pointerdown, not click: iPhones send no click for a tap on plain text or a photo
    d.addEventListener("pointerdown", (e) => {
      if (menu.open && !menu.contains(e.target) && !(links && links.contains(e.target))) menu.open = false;
    });
    if (links) links.addEventListener("click", (e) => { if (e.target.closest("a")) menu.open = false; });
    d.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && menu.open) { menu.open = false; menu.querySelector("summary").focus(); }
    });
    menu.addEventListener("toggle", () => { if (menu.open && lang) lang.open = false; });
    if (lang) lang.addEventListener("toggle", () => { if (lang.open) menu.open = false; });
  }

  // language pages: a Buy now link without a language opens the checkout in the page's own language
  const own = (d.documentElement.lang || "en").replace(/^en-.*/, "en");
  if (own !== "en") d.querySelectorAll('main a[href^="/checkout/?"]:not([href*="lang="])').forEach((a) => {
    a.setAttribute("href", a.getAttribute("href").replace("/checkout/?", "/checkout/?lang=" + own + "&"));
  });

  /* ---- Buy bar: pack pages and recipe pages, phones only (styles.css hides it above 900px) ---- */
  const text = (el) => (el ? el.textContent.replace(/\s+/g, " ").trim() : "");
  const make = (tag, cls, txt) => { const n = d.createElement(tag); n.className = cls; if (txt) n.textContent = txt; return n; };
  const pack = d.querySelector(".pdp-info"), made = d.querySelector(".rcp-made-top"), story = d.querySelector(".hs-pack");
  let href = "", word = "", img = null, name = "", sub = null, watch = [];

  if (pack) {
    const a = pack.querySelector('a[href*="/checkout/"][href*="buy="]');
    if (!a) return;
    href = a.getAttribute("href"); word = text(a);
    const h1 = pack.querySelector("h1").cloneNode(true);
    h1.querySelectorAll(".pdp-local").forEach((n) => n.remove());
    name = text(h1);
    sub = () => {  // the price block that is on show now: offer prices switch by date on the page itself
      const row = [...pack.querySelectorAll(".price-states > *")].find((n) => !n.hidden && n.querySelector(".mrp"));
      return (row || pack).querySelector(".mrp").cloneNode(true);
    };
    watch = [...pack.querySelectorAll('a[href*="/checkout/?"]')];
  } else if (made) {
    const go = made.querySelector(".rmt-go, .po-name"), path = go ? new URL(go.href).pathname.split("/").filter(Boolean).pop() : "";
    const code = PACK_BY_PATH[path];
    const lg = (d.documentElement.lang || "en").replace(/^en-.*/, "en");
    word = BUY_WORD[lg] || BUY_WORD.en;
    if (!code || !word) return;
    href = "/checkout/?" + (lg !== "en" ? "lang=" + lg + "&" : "") + "buy=" + code;
    name = text(made.querySelector(".po-name"));
    const src = made.querySelector(".rmt-img img");
    if (src) { img = src.cloneNode(); img.alt = ""; img.removeAttribute("loading"); }
    sub = () => make("span", "bb-sub", [text(made.querySelector(".rmt-g")), text(made.querySelector(".rmt-free"))].filter(Boolean).join(" · "));
    watch = [made, ...d.querySelectorAll('.reel-buy a[href*="buy="]')];
  } else if (story) {
    const a = story.querySelector(".hs-buy"), pic = story.querySelector("img");
    href = a.getAttribute("href"); word = text(a); name = text(story.querySelector(".hs-name"));
    img = pic.cloneNode(); img.alt = ""; img.removeAttribute("loading");
    sub = () => make("span", "bb-sub", text(story.querySelector(".hs-sub")));
    watch = [story, ...d.querySelectorAll(".reels")];
  } else return;

  const bar = make("div", "phonebar"), info = make("div", "bb-info"), btn = make("a", "bb-buy", word);
  btn.href = href; btn.rel = "nofollow"; btn.setAttribute("aria-label", word + ": " + name);
  info.append(make("span", "bb-name", name), sub());
  if (img) bar.append(img);
  bar.append(info, btn);
  bar.hidden = true;
  d.body.append(bar);

  const foot = d.querySelector("footer.footer"), seen = new Set();
  const show = () => {
    const on = seen.size === 0;
    if (on === !bar.hidden) return;
    if (on) info.lastChild.replaceWith(sub());
    bar.hidden = !on;
    d.documentElement.classList.toggle("has-phonebar", on);
  };
  if (!("IntersectionObserver" in window)) return;
  const io = new IntersectionObserver((rows) => {
    rows.forEach((r) => (r.isIntersecting ? seen.add(r.target) : seen.delete(r.target)));
    show();
  });
  if (foot) watch.push(foot);
  watch.forEach((n) => io.observe(n));
})();
