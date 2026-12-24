/* Phone menu and phone Buy bar (24-12-2026). Loaded by the shared header (tools/build_pages.py HEADER) and the home page
   (tools/build_home.py). The menu opens and closes without this file; it only adds "tap outside closes". The Buy bar
   reuses the page's own Buy now link and price, so it never holds a price or a word of its own. CART_WORDS = the approved
   ui.cart_added / ui.cart_full translations, written by tools/build_pages.py phone_js(). */
(function () {
  "use strict";
  const CART_WORDS = {"en": ["Added to your cart", "Your cart already has the most we can send in one order"], "as": ["কাৰ্টত যোগ কৰা হ’ল", "এটা অৰ্ডাৰত যিমান পেকেট পঠিয়াব পাৰি, আপোনাৰ কাৰ্টত সিমান আছেই"], "bn": ["কার্টে যোগ হয়েছে", "একটি অর্ডারে যত প্যাক পাঠানো যায়, আপনার কার্টে ততগুলি আছে"], "brx": ["नोंनि कार्टआव दाजाबबाय", "अर्डार मोनसेयाव जोंनि फाथायनो हानाय बांसिन पेक नोंनि कार्टआव दङोसै"], "doi": ["तुंदे कार्ट च पाई दित्ता", "इक आर्डर च जिन्ने पैक भेजी सकने आं, उन्ने तुंदे कार्ट च पैह्लें गै न"], "gu": ["કાર્ટમાં ઉમેરાયું", "એક ઓર્ડરમાં અમે મોકલી શકીએ તેટલા પેક તમારી કાર્ટમાં પહેલેથી છે"], "hi": ["कार्ट में डाल दिया", "एक ऑर्डर में जितने पैक भेज सकते हैं, उतने आपके कार्ट में पहले से हैं"], "kn": ["ನಿಮ್ಮ ಕಾರ್ಟ್‌ಗೆ ಸೇರಿಸಲಾಗಿದೆ", "ಒಂದು ಆರ್ಡರ್‌ನಲ್ಲಿ ಕಳುಹಿಸಬಹುದಾದಷ್ಟು ಪ್ಯಾಕ್‌ಗಳು ಈಗಾಗಲೇ ನಿಮ್ಮ ಕಾರ್ಟ್‌ನಲ್ಲಿವೆ"], "kok": ["कार्टांत घालें", "एका ऑर्डरींत आमी धाडूंक शकतात तितले पॅक तुमच्या कार्टांत आदींच आसात"], "ks": ["تُہٕنٛدِس کارٹس منٛز آو تراونہٕ", "تُہٕنٛدِس کارٹس منٛز چھُ گۄڈے اکِس آرڈرس ہُند زیادٕ کھۄتہٕ زیادٕ سامان"], "mai": ["अहाँक कार्टमे राखि देल गेल", "एक ऑर्डरमे जतेक पठा सकैत छी, ततेक अहाँक कार्टमे पहिनहिसँ अछि"], "ml": ["നിങ്ങളുടെ കാർട്ടിൽ ചേർത്തു", "ഒരു ഓർഡറിൽ അയയ്ക്കാവുന്ന പരമാവധി എണ്ണം ഇതിനകം നിങ്ങളുടെ കാർട്ടിലുണ്ട്"], "mni": ["ꯅꯍꯥꯛꯀꯤ ꯀꯥꯔꯠꯇꯥ ꯍꯥꯞꯂꯦ", "ꯑꯣꯔꯗꯔ ꯑꯃꯗꯥ ꯊꯥꯕꯥ ꯉꯝꯕꯥ ꯈ꯭ꯕꯥꯏꯗꯒꯤ ꯌꯥꯝꯕꯥ ꯃꯁꯤꯡ ꯑꯗꯨ ꯅꯍꯥꯛꯀꯤ ꯀꯥꯔꯠꯇꯥ ꯍꯥꯟꯅꯅ ꯂꯩꯔꯦ"], "mr": ["कार्टमध्ये टाकले", "एका ऑर्डरमध्ये जितके पाठवता येतात तितके पॅक तुमच्या कार्टमध्ये आधीच आहेत"], "ne": ["तपाईंको कार्टमा थपियो", "एउटा अर्डरमा पठाउन सकिने जति प्याक तपाईंको कार्टमा भइसक्यो"], "or": ["କାର୍ଟରେ ଯୋଡ଼ାଗଲା", "ଗୋଟିଏ ଅର୍ଡରରେ ଯେତେ ପ୍ୟାକେଟ ପଠାଯାଇପାରିବ, ଆପଣଙ୍କ କାର୍ଟରେ ସେତିକି ଅଛି"], "pa": ["ਤੁਹਾਡੇ ਕਾਰਟ ਵਿੱਚ ਪਾ ਦਿੱਤਾ", "ਤੁਹਾਡੇ ਕਾਰਟ ਵਿੱਚ ਪਹਿਲਾਂ ਹੀ ਓਨੇ ਪੈਕ ਹਨ ਜਿੰਨੇ ਅਸੀਂ ਇੱਕ ਆਰਡਰ ਵਿੱਚ ਭੇਜ ਸਕਦੇ ਹਾਂ"], "sa": ["भवतः क्रयपेटिकायां योजितम्", "एकस्मिन् क्रयादेशे यावत् प्रेषयितुं शक्यते तावत् भवतः क्रयपेटिकायां पूर्वमेव अस्ति"], "sat": ["ᱟᱢᱟᱜ ᱠᱟᱨᱴ ᱨᱮ ᱥᱮᱞᱮᱫ ᱮᱱᱟ", "ᱢᱤᱫ ᱚᱨᱰᱟᱨ ᱨᱮ ᱡᱟᱦᱟᱸᱱ ᱟᱹᱰᱤ ᱵᱟᱹᱲᱛᱤ ᱞᱮ ᱠᱩᱞ ᱫᱟᱲᱮᱭᱟᱜᱼᱟ, ᱚᱱᱟ ᱟᱢᱟᱜ ᱠᱟᱨᱴ ᱨᱮ ᱢᱮᱱᱟᱜ ᱜᱮᱭᱟ"], "sd": ["توهان جي ڪارٽ ۾ شامل ٿي ويو", "توهان جي ڪارٽ ۾ اڳ ئي هڪ آرڊر جي وڌ ۾ وڌ مقدار آهي"], "ta": ["உங்கள் கார்ட்டில் சேர்க்கப்பட்டது", "ஒரு ஆர்டரில் அனுப்பக்கூடிய அதிகபட்ச அளவு ஏற்கனவே உங்கள் கார்ட்டில் உள்ளது"], "te": ["మీ కార్ట్‌లో చేర్చాం", "ఒక ఆర్డర్‌లో పంపగలిగినన్ని ప్యాక్‌లు ఇప్పటికే మీ కార్ట్‌లో ఉన్నాయి"], "ur": ["آپ کے کارٹ میں شامل ہو گیا", "آپ کے کارٹ میں پہلے ہی ایک آرڈر کی زیادہ سے زیادہ مقدار ہے"]};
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

  // recipe boxes: what "Add to cart" says after a tap, in the page's language (checkout/cart.js shows it)
  const cw = CART_WORDS[own] || CART_WORDS.en;
  if (cw) d.querySelectorAll("a[data-cart-add]:not([data-added])").forEach((a) => { a.dataset.added = cw[0]; a.dataset.full = cw[1]; });

  /* ---- Buy bar: recipe and history pages, phones only (styles.css hides it above 900px) ---- */
  const text = (el) => (el ? el.textContent.replace(/\s+/g, " ").trim() : "");
  const make = (tag, cls, txt) => { const n = d.createElement(tag); n.className = cls; if (txt) n.textContent = txt; return n; };
  const priceNow = (box) => box && [...box.querySelectorAll("b")].find((b) => !b.closest("[hidden]"));  // of the dated prices, the one on show today
  const pack = d.querySelector(".pdp-info"), made = d.querySelector(".rcp-made-top"), story = d.querySelector(".hs-pack");
  let href = "", word = "", img = null, name = "", title = null, sub = null, watch = [];

  if (pack) {
    return;  // pack pages carry their own bar with price, Buy now and Amazon (tools/build_pages.py buy_bar)
  } else if (made) {
    const a = made.querySelector(".rmt-buy");
    if (!a) return;
    href = a.getAttribute("href"); word = text(a.querySelector(".rmt-word") || a);
    name = [...made.querySelectorAll(".rmt-need .po-name")].map(text).join(" + ");
    const rows = [...made.querySelectorAll(".rmt-need")], sizes = [...new Set(rows.map((r) => text(r.querySelector(".gd-g > span"))))];
    const several = rows.length > 1 && sizes.length === 1;
    img = make("span", "bb-pics");  // the photo of every pack the button buys (three at most)
    rows.slice(0, 3).forEach((r) => { const p = r.querySelector("img").cloneNode(); p.alt = ""; p.removeAttribute("loading"); img.append(p); });
    if (several) { title = make("bdi", "", rows.length + " × " + sizes[0]); title.dir = "ltr"; }
    sub = () => {  // several packs: the total alone, so that it is never cut; one pack: its price and "Free delivery"
      const box = a.querySelector(".s-price") || made.querySelector(".rmt-need .s-price"), n = make("span", "bb-sub");
      const now = priceNow(box);
      if (now && several) { n.classList.add("bb-total"); n.append(now.cloneNode(true)); return n; }
      if (now) n.append(now.cloneNode(true), " · ");
      n.append(text(made.querySelector(".gd-free")));
      return n;
    };
    watch = [made];
  } else if (story) {
    const a = story.querySelector(".hs-buy"), pic = story.querySelector("img");
    href = a.getAttribute("href"); word = text(a); name = text(story.querySelector(".hs-name"));
    img = pic.cloneNode(); img.alt = ""; img.removeAttribute("loading");
    sub = () => {  // today's price, if there is one, then "Free delivery" (the line's last words)
      const line = story.querySelector(".hs-sub"), now = priceNow(line.querySelector(".s-price")), n = make("span", "bb-sub");
      if (now) n.append(now.cloneNode(true), " · ");
      n.append(text(line).split(" · ").pop());
      return n;
    };
    watch = [story, ...d.querySelectorAll(".reels")];
  } else return;

  const bar = make("div", "phonebar"), info = make("div", "bb-info"), btn = make("a", "bb-buy", word);
  btn.href = href; btn.rel = "nofollow"; btn.setAttribute("aria-label", word + ": " + name);
  const line = make("span", "bb-name", title ? "" : name);
  if (title) line.append(title);
  info.append(line, sub());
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
