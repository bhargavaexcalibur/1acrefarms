/* 1acrefarms homepage (12-2026 redesign; markup written by tools/build_home.py). Vanilla, deferred, one IIFE, declares no
   globals, so it runs after app.js and reads its `const OFFER` without redeclaring anything.
   1 prices + offer bar   2 video lifecycle   3 hero reel (one rAF loop)   4 header, buy bar, reveals, map
   5 deep links ?p=CODE and #slug (run at DOMContentLoaded)   6 desktop tile loops on hover */
(function () {
  "use strict";
  var d = document, root = d.documentElement;
  root.classList.add("js");
  var $ = function (s, r) { return (r || d).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || d).querySelectorAll(s)); };
  var hasIO = "IntersectionObserver" in window;
  var main = $("#main");

  /* ---------- 1. prices: ONE source, app.js `const OFFER` = the website offer running now (tools/build_pages.py checks app.js's
     OFFERS against catalogue.json, which the checkout Worker charges). The HTML carries M.R.P. only, so the page falls back to
     M.R.P. by itself outside every offer. An offer with `prior` (from 01-01-2027, E-Commerce Amendment Rules 2026 r.4(13))
     shows "<label> ₹405 · Lowest price in the 30 days before 1 Jan ₹450 · M.R.P. ₹495": no struck M.R.P., no "% off", no "Save". ---------- */
  function readOffer() {
    var o = null;
    try { if (typeof OFFER === "object" && OFFER && OFFER.prices) o = OFFER; } catch (err) { o = null; }
    if (!o) return null;
    var t = function (x) { return typeof x === "number" ? x : Date.parse(x); };
    return { id: o.id || "", start: t(o.start), end: t(o.end), prices: o.prices || {}, prior: o.prior || null,
      tipUntil: o.tipUntil ? t(o.tipUntil) : 0 };
  }
  var OFF = readOffer();
  var preview = /[?&]offerpreview=/.test(location.search);
  var now = OFF && preview ? OFF.start : Date.now();      // a preview shows the offer as on its first day
  var offerOn = !!OFF && now >= OFF.start && now < OFF.end;
  // ₹ in its own span, drawn from the system font: phones never fetch Inter's 83 KB latin-ext file for one glyph
  var rs = function (n) { return '<span class="inr">₹</span>' + Number(n).toLocaleString("en-IN"); };
  var fill = function (tpl, map) { return tpl.replace(/\{(\w+)\}/g, function (m, k) { return k in map ? map[k] : m; }); };
  var tpl = function (name, dflt) { return (main && main.getAttribute("data-tpl-" + name)) || dflt; };

  if (offerOn) {
    var saveTpl = tpl("save", "Save {amt}");
    var nowWord = tpl("offer-" + OFF.id, tpl("offer", "Offer price"));
    var priorTpl = tpl("prior", "Lowest price in the 30 days before 1 Jan {amt}");
    var pct = 100, onCodes = {};
    $$("[data-price]").forEach(function (el) {
      var host = el.closest("[data-code]");
      if (!host) return;
      var code = host.getAttribute("data-code"), mrp = Number(host.getAttribute("data-mrp")), g = host.getAttribute("data-g") || "540";
      var sale = OFF.prices[code + "@" + g];
      if (!sale || !(sale < mrp)) return;                 // CBEL is never in an offer: stays "₹234 M.R.P."
      var lab = el.querySelector(".mrp-l"), mrpWord = lab ? lab.textContent : "M.R.P.";
      if (OFF.prior) {
        var prior = OFF.prior[code + "@" + g];
        if (!prior) return;                                // a prior-price offer without its prior shows nothing new
        onCodes[code] = 1;
        el.classList.add("has-prior");
        el.innerHTML = '<span class="ofl">' + nowWord + '</span> <b>' + rs(sale) + '</b> <span class="was">' +
          fill(priorTpl, { amt: rs(prior) }) + ' · ' + mrpWord + ' ' + rs(mrp) + '</span>';
        return;
      }
      onCodes[code] = 1;
      pct = Math.min(pct, Math.floor((1 - sale / mrp) * 100 + 1e-9));
      var save = fill(saveTpl, { amt: rs(mrp - sale) });
      el.innerHTML = '<b><span class="vh">' + nowWord + ' </span>' + rs(sale) + '</b> <span class="was">' + mrpWord + ' <s>' + rs(mrp) + '</s></span>' +
        (el.classList.contains("mini-price") ? ' <span class="mini-save">' + save + '</span>' : "");
      var chip = host.querySelector("[data-save]");
      if (chip) { chip.innerHTML = save; chip.hidden = false; }
    });
    var n = Object.keys(onCodes).length, on = $('[data-offer-on="' + OFF.id + '"]'), off = $("[data-offer-off]");
    if (n && on && off) {
      var day = function (ms) { return new Date(ms).toLocaleDateString("en-IN", { day: "numeric", month: "short", timeZone: "Asia/Kolkata" }); };
      on.innerHTML = fill(on.innerHTML, { pct: pct, n: n, until: day(OFF.end - 1), from: day(OFF.start) });
      var tip = on.querySelector("[data-offer-tip]");
      if (tip) tip.hidden = !(OFF.tipUntil && now < OFF.tipUntil);
      on.hidden = false; off.hidden = true;
    }
  }
  var yr = d.getElementById("year");
  if (yr) yr.textContent = String(new Date().getFullYear());

  /* ---------- 2. video: poster first; src only near the screen; _port under 760 px, _land above (swapped when the window
     crosses 760 px); posters only under reduced motion, Save-Data or 2g/3g; pause when the tab is hidden; the video fades
     in only after a real decoded frame (requestVideoFrameCallback). Chained clips (no loop attr) play on desktop only. ---------- */
  var phone = matchMedia("(max-width: 759px)");
  var reduce = matchMedia("(prefers-reduced-motion: reduce)");
  var hoverDesk = matchMedia("(hover: hover) and (min-width: 760px)");
  var conn = navigator.connection || {};
  var slowNet = function () { return !!conn.saveData || /(^|-)2g|3g/.test(conn.effectiveType || ""); };
  var motionOK = function () { return !reduce.matches && !slowNet(); };
  var KIT = "/assets/video/home/";
  var heroReady = false;

  var boxes = $$(".vid[data-clips]").map(function (box) {
    var v = $("video", box);
    if (!v) return null;
    var st = { box: box, v: v, clips: box.getAttribute("data-clips").split(","), i: 0, src: "", visible: false,
      tile: box.hasAttribute("data-tile"), hero: box.hasAttribute("data-hero"), still: box.hasAttribute("data-phone-still") };
    v.muted = true; v.defaultMuted = true; v.playsInline = true;
    v.addEventListener("playing", function () {
      var show = function () { box.classList.add("is-playing"); };
      if (v.requestVideoFrameCallback) v.requestVideoFrameCallback(show); else setTimeout(show, 120);
    });
    v.addEventListener("ended", function () { next(st); });
    return st;
  }).filter(Boolean);

  var list = function (st) { return phone.matches ? st.clips.slice(0, 1) : st.clips; };
  function allowed(st) {
    if (!motionOK() || d.hidden) return false;
    if (st.hero && !heroReady) return false;
    if (st.still && phone.matches) return false;        // kitchen side tiles: posters on phones
    if (st.tile && !hoverDesk.matches) return false;     // shelf tiles: never on phones; hover/focus on desktop
    return true;
  }
  function load(st) {
    if (!allowed(st)) return;
    var l = list(st), s = KIT + l[st.i % l.length] + (phone.matches ? "_port" : "_land") + ".mp4";
    if (st.src === s) return;
    st.src = s;
    st.box.classList.remove("is-playing");
    st.v.loop = l.length === 1;
    st.v.preload = "auto";
    st.v.src = s;
  }
  function play(st) {
    if (!allowed(st)) return;
    load(st);
    var p = st.v.play();
    if (p && p.catch) p.catch(function () { /* autoplay refused (Low Power Mode, some in-app browsers): the poster stays */ });
  }
  function pause(st) { if (st.src && !st.v.paused) st.v.pause(); }
  function reset(st) {
    if (!st.src) return;
    st.v.pause(); st.box.classList.remove("is-playing");
    st.v.removeAttribute("src"); st.v.load(); st.src = ""; st.i = 0;
  }
  function next(st) {                                     // the chain wraps back to its first clip; never freezes
    var l = list(st);
    if (l.length < 2) return;
    st.i = (st.i + 1) % l.length;
    load(st);
    if (st.visible) play(st);
  }

  if (hasIO) {
    var byBox = new Map(boxes.map(function (s) { return [s.box, s]; }));
    var near = new IntersectionObserver(function (es) {
      es.forEach(function (e) { var st = byBox.get(e.target); if (e.isIntersecting && st && !st.hero) load(st); });
    }, { rootMargin: "200px 0px" });
    var seen = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var st = byBox.get(e.target);
        if (!st) return;
        st.visible = e.isIntersecting && e.intersectionRatio >= 0.25;
        if (st.visible) play(st); else pause(st);
      });
    }, { threshold: [0, 0.25, 0.5] });
    boxes.forEach(function (s) { if (!s.tile) { near.observe(s.box); seen.observe(s.box); } });
  }
  // The hero loop starts after 'load', so the poster, fonts and pouch photos get the bandwidth first.
  var startHero = function () { heroReady = true; boxes.forEach(function (s) { if (s.hero && s.visible) play(s); }); };
  if (d.readyState === "complete") startHero(); else window.addEventListener("load", startHero, { once: true });

  d.addEventListener("visibilitychange", function () {
    boxes.forEach(function (s) { if (d.hidden) pause(s); else if (s.visible) play(s); });
  });
  var onMotion = function () {
    boxes.forEach(function (s) { if (!motionOK()) reset(s); else if (s.visible) play(s); });
  };
  var onSize = function () {                              // crossing 760 px: _port <-> _land, chains on/off
    boxes.forEach(function (s) { reset(s); if (s.visible) play(s); });
  };
  [[reduce, onMotion], [phone, onSize]].forEach(function (p) {
    if (p[0].addEventListener) p[0].addEventListener("change", p[1]); else p[0].addListener(p[1]);
  });

  /* ---------- 3. hero reel: 5 progress bars + live place super, synced to the montage's 5 shots. ONE rAF loop:
     'playing' starts it only when it is not already running; it stops itself when the video pauses or ends. ---------- */
  var reel = $(".reel"), heroSt = boxes.filter(function (s) { return s.hero; })[0];
  if (reel && heroSt) {
    var bars = $$(".reel-bars b", reel), shots = $$(".reel-shots > span", reel), shot = 0, ticking = false;
    var tick = function () {
      var v = heroSt.v;
      if (v.paused || v.ended || d.hidden) { ticking = false; return; }
      var dur = v.duration || 10, seg = dur / 5, t = v.currentTime, i = Math.min(4, Math.floor(t / seg));
      for (var j = 0; j < bars.length; j++) bars[j].style.transform = "scaleX(" + (j < i ? 1 : j > i ? 0 : (t - i * seg) / seg) + ")";
      if (i !== shot && shots[i]) { shots[shot].classList.remove("is-on"); shots[i].classList.add("is-on"); shot = i; }
      requestAnimationFrame(tick);
    };
    heroSt.v.addEventListener("playing", function () {
      reel.classList.add("is-live");
      if (!ticking) { ticking = true; requestAnimationFrame(tick); }
    });
  }

  /* ---------- 4. header glass, pinned buy bar, chapter reveals, map ---------- */
  var hdr = $(".hdr"), hero = $(".cine"), rail = $(".rail"), bar = $("#buybar");
  if (hasIO) {
    if (hdr && hero) new IntersectionObserver(function (es) {
      hdr.classList.toggle("is-solid", !es[0].isIntersecting);
    }, { rootMargin: "-64px 0px 0px 0px" }).observe(hero);

    if (rail && bar) new IntersectionObserver(function (es) {
      var e = es[0], past = !e.isIntersecting && e.boundingClientRect.top < 0;
      bar.classList.toggle("is-on", past);
      bar.inert = !past;
      if (past) bar.removeAttribute("aria-hidden"); else bar.setAttribute("aria-hidden", "true");
    }).observe(rail);

    var rev = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("is-in"); rev.unobserve(e.target); } });
    }, { threshold: 0.2 });
    $$(".ch").forEach(function (c) { rev.observe(c); });

    var setPlace = function (id) {
      $$(".apmap .pl").forEach(function (g) { g.classList.toggle("is-on", g.getAttribute("data-place") === id); });
      $$("[data-place-link]").forEach(function (a) { a.classList.toggle("is-on", a.getAttribute("data-place-link") === id); });
    };
    var mapIO = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) setPlace(e.target.getAttribute("data-place")); });
    }, { rootMargin: "-45% 0px -45% 0px" });
    $$(".ch").forEach(function (c) { mapIO.observe(c); });
  } else {
    $$(".ch").forEach(function (c) { c.classList.add("is-in"); });
  }

  /* ---------- 5. one tap from a reel: /?p=SANN or /#sannam-chilli-powder rings that shelf card. Runs now (the script is
     deferred, so this is DOMContentLoaded time), not after 'load'. If the card already fits on the first screen the hero
     stays in view; otherwise the card is centred. The ring fades after 9 s. ---------- */
  var keepTop = false, touched = false, ringT = 0;
  ["wheel", "touchstart", "keydown"].forEach(function (t) { window.addEventListener(t, function () { touched = true; }, { once: true, passive: true }); });
  function ring(fromHash) {
    var q = (new URLSearchParams(location.search).get("p") || "").toUpperCase().replace(/[^A-Z]/g, "");
    var card = q ? $('.rail .pk[data-code="' + q + '"]') : null;
    if (!card && location.hash.length > 1) {
      var t = d.getElementById(decodeURIComponent(location.hash.slice(1)));
      if (t && t.classList.contains("pk")) card = t;
    }
    if (!card) return;
    $$(".pk.is-ring").forEach(function (c) { c.classList.remove("is-ring"); });
    var r = card.parentNode;
    if (r.scrollWidth > r.clientWidth) r.scrollLeft = card.offsetLeft - (parseFloat(getComputedStyle(r).paddingLeft) || 0);
    card.classList.add("is-ring");
    var bottom = card.getBoundingClientRect().bottom + window.scrollY;
    if (!fromHash && bottom <= window.innerHeight) { keepTop = true; window.scrollTo(0, 0); }
    else card.scrollIntoView({ block: "center" });
    clearTimeout(ringT);
    ringT = setTimeout(function () { card.classList.remove("is-ring"); }, 9000);
  }
  ring(false);
  window.addEventListener("load", function () {
    if (keepTop && !touched && window.scrollY > 0) window.scrollTo(0, 0);   // undo the browser's own #fragment jump
    requestAnimationFrame(function () { root.classList.add("is-ready"); });
  }, { once: true });
  window.addEventListener("hashchange", function () { ring(true); });

  /* ---------- 6. desktop: a shelf tile plays its ingredient loop while hovered or focused (one at a time) ---------- */
  var cur = null;
  boxes.filter(function (s) { return s.tile; }).forEach(function (st) {
    var card = st.box.closest(".pk");
    var on = function () { if (!hoverDesk.matches) return; if (cur && cur !== st) off(cur); cur = st; st.visible = true; play(st); };
    var off = function (s) { s = s && s.box ? s : st; s.visible = false; pause(s); s.box.classList.remove("is-playing"); };
    card.addEventListener("mouseenter", on);
    card.addEventListener("mouseleave", function () { off(st); });
    card.addEventListener("focusin", on);
    card.addEventListener("focusout", function (e) { if (!card.contains(e.relatedTarget)) off(st); });
  });

  /* ---------- 7. a refresh lands on the shop (Bhargava 09-12: "refreshing the site lands me on recipe instead of the packs").
     In-page links scroll without writing #section into the address bar; a reload starts at the top, where the hero and the
     7 packs are, instead of the browser restoring the old scroll spot or jumping to an old #section. A pack deep link
     (/#cashew-kernels or /?p=CASH, from reels and the language pages) still rings that pack (section 5). ---------- */
  var navEntry = (performance.getEntriesByType && performance.getEntriesByType("navigation")[0]) || {};
  var isReload = navEntry.type === "reload" || (!!performance.navigation && performance.navigation.type === 1);
  var packHash = function () {
    var t = location.hash.length > 1 ? d.getElementById(decodeURIComponent(location.hash.slice(1))) : null;
    return !!(t && t.classList.contains("pk"));
  };
  var dropHash = function () {
    if (location.hash && !packHash() && history.replaceState) history.replaceState(history.state, "", location.pathname + location.search);
  };
  if (isReload && !packHash() && !/[?&]p=/i.test(location.search)) {
    if ("scrollRestoration" in history) history.scrollRestoration = "manual";
    dropHash();
    window.scrollTo(0, 0);
    window.addEventListener("load", function () { if (!touched) window.scrollTo(0, 0); }, { once: true });
  } else {
    window.addEventListener("load", function () { setTimeout(dropHash, 0); }, { once: true });  // /#story from another page: go there, then drop the hash
  }
  d.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var id = decodeURIComponent((a.getAttribute("href") || "").slice(1));
    if (!id) return;
    var smooth = reduce.matches ? "auto" : "smooth";
    if (id === "top") { e.preventDefault(); window.scrollTo({ top: 0, behavior: smooth }); return; }
    var t = d.getElementById(id);
    if (!t) return;
    e.preventDefault();
    t.scrollIntoView({ behavior: smooth, block: "start" });
    if (!/^(A|BUTTON|INPUT|SELECT|TEXTAREA|SUMMARY)$/.test(t.tagName) && !t.hasAttribute("tabindex")) t.setAttribute("tabindex", "-1");
    try { t.focus({ preventScroll: true }); } catch (err) { /* old browsers */ }
  });
})();

/* phone menu extras (24-12-2026): loaded from here so every language copy of the home page gets them too */
{ const s = document.createElement("script"); s.src = "/phone.js"; document.head.append(s); }
