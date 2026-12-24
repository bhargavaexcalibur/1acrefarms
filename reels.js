/* Tap-to-play reels (24-12-2026): /history/ pages and the "Watch the reel" block on recipe pages. Each reel is a plain
   link to the Short on YouTube with our own cover, so nothing loads from YouTube before a tap and the link still works
   without this file. On tap the player opens in the same place; one reel plays at a time. */
(function () {
  "use strict";
  let on = null;  // { link, box, x }
  const close = (back) => {
    if (!on) return;
    on.box.replaceWith(on.link);
    on.x.remove();
    if (back) on.link.focus();
    on = null;
  };
  document.addEventListener("click", (e) => {
    const a = e.target.closest && e.target.closest("a.hr-reel[data-yt]");
    if (!a || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    close(false);
    const box = document.createElement("span"), f = document.createElement("iframe"), x = document.createElement("button");
    box.className = "hr-reel reel-on";
    f.src = "https://www.youtube-nocookie.com/embed/" + a.dataset.yt + "?autoplay=1&playsinline=1&rel=0";
    f.title = a.dataset.title || "Reel";
    f.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
    f.allowFullscreen = true;
    f.referrerPolicy = "strict-origin-when-cross-origin";
    x.type = "button";
    x.className = "reel-x";
    x.setAttribute("aria-label", "Close the reel");
    x.textContent = "\u00d7";
    x.addEventListener("click", () => close(true));
    box.append(f);
    a.replaceWith(box);
    box.after(x);  // under the picture, so it never covers the player's own title or buttons
    on = { link: a, box, x };
    if (box.closest(".reels")) box.closest(".reel-card").scrollIntoView({ block: "nearest", inline: "start", behavior: "smooth" });  // a reel that only peeked in slides fully into view
    f.focus();
  });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") close(true); });

  document.querySelectorAll("button[data-copy]").forEach((b) => {
    const word = b.textContent;
    b.hidden = !navigator.clipboard;
    b.addEventListener("click", () => navigator.clipboard.writeText(b.dataset.copy).then(() => {
      b.textContent = "Link copied";
      setTimeout(() => { b.textContent = word; }, 2200);
    }));
  });
})();
