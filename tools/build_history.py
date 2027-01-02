#!/usr/bin/env python3
"""Writes /history/ (the hub), one page per story in tools/history_stories.py, and /history-sitemap.xml (24-12-2026).

Run by tools/build_pages.py main(); python3 tools/build_history.py alone also works (it writes only these files).
Data: tools/history_stories.py (text, checked against the approved captions) and tools/history_videos.json (YouTube id,
length, upload time). Covers: assets/history/<part>.webp (540x960); share pictures: assets/history/og-<slug>.jpg
(tools/make_history_og.py). English only for now: no hreflang until a language copy exists."""
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_guides as bg  # noqa: E402  (guide names, RISKY word filter)
import build_pages as bp  # noqa: E402
import build_recipes as br  # noqa: E402
from history_stories import SHARE, STORIES  # noqa: E402

ROOT, SITE, e = bp.ROOT, bp.SITE, br.e
UPDATED = "2026-12-24"  # change by hand when the text of the stories changes (sitemap lastmod, Article dateModified)
VIDEOS = json.loads((ROOT / "tools" / "history_videos.json").read_text(encoding="utf-8"))
PACK = {p["code"]: p for p in bp.PACKS}
RECIPE = {r["slug"]: r for r in br.RECIPES}
GUIDE = {g["slug"]: g for g in bg.GUIDES}
SA4, SA3 = ("CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0/"), ("CC BY-SA 3.0", "https://creativecommons.org/licenses/by-sa/3.0/")
BY4, YT = ("CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/"), ("CC BY, as YouTube grants it", "https://www.youtube.com/t/creative_commons")
C, Y = "https://commons.wikimedia.org/wiki/File:", "https://www.youtube.com/watch?v="
# Pictures of other people on our covers: (what it shows, by whom, licence, page, how it is shown)
CREDITS = {
    "narasaraopet-p1": ("Narasaraopet today", "K V K Ramarao", SA4, C + "Narasaraopet_Town_areal_view_at_Mallamma_center.jpg", "shown whole"),
    "narasaraopet-p2": ("A prabha goes up, Shivaratri 2015", "Pavuluri Satish Babu", SA4, C + "Prabha_05.jpg", "shown whole"),
    "narasaraopet-p3": ("Kotappakonda today", "యర్రా రామారావు", SA4, C + "Kotappakonada_Temple_-_2.jpg", "shown whole"),
    "narasaraopet-p4": ("Kondaveedu fort, from a video", "RideWithRam", YT, Y + "9FKWmGyW8FM", "cropped"),
    "teja-p3": ("Chillies drying at Grandhasiri, Palnadu, 2014", "Adityamadhav83", SA3, C + "Dried_Chillies_at_Grandhasiri_Village_in_Guntur_district.JPG", "shown whole"),
    "sannam-p2": ("The Karempudi festival, from a video", "Hari Vj", YT, Y + "geME-YQ9iQI", "cropped"),
    "hillturmeric-p2": ("A train in a tunnel on the KK line near Araku", "Drashokk", SA4, C + "Train_in_tunnel_on_KK_line_near_Araku.jpg", "shown whole"),
    "canejaggery-p2": ("A Bhogi fire, from a video", "sailaja dhoolipala", YT, Y + "a1DKB7VPwLw", "cropped"),
    "palmjaggery-p1": ("Munjalu being cut, from a video", "People’s Archive of Rural India", YT, Y + "3UWGoYMLWSg", "cropped"),
    "atreyapuram-p1": ("Putharekulu being made, from a video", "Elegant Corner", YT, Y + "Pg_ZlOAV2HY", "cropped"),
    "atreyapuram-p2": ("Putharekulu being folded, from a video", "Hue'Xposure By Krish Chaitanya", YT, Y + "64xe3ndeVUU", "cropped"),
    "rayalaseema-p2": ("Gandikota gorge", "Chvenkatesha", BY4, C + "Gandikota_side_view.jpg", "cropped"),
}
# Covers whose own words sit in the middle: how far down the play button goes, or (down, across), in per cent; all others: styles.css .reel-play.
# narasaraopet-p1 to -p3, teja-p3 and hillturmeric-p2 carry CC BY-SA photos: nothing may sit on the photo, the button neither.
PLAY_AT = {"narasaraopet-p1": 82.5, "narasaraopet-p2": (10.6, 82), "narasaraopet-p3": 79, "teja-p3": 85, "hillturmeric-p2": (9.5, 17),
           "canejaggery-p1": 40, "canejaggery-p2": 40, "palmjaggery-p1": 36, "palmjaggery-p2": 42,
           "turmeric-p2": 74, "teja-p1": 46, "teja-p2": 46, "nellore-p1": 50, "nellore-p2": 50}
# The prabha photo's page does not say where it was taken: never name a place for it.
ALT = {"narasaraopet-p2": "Reel: a prabha goes up, Shivaratri 2015"}
SPICES = ("Our town", "Turmeric", "Chilli", "Jaggery", "Cashew")


AUTHOR = {"@type": "Organization", "@id": f"{SITE}/#business", "name": "1acrefarms", "url": f"{SITE}/"}  # the same form as the guides


def ga_tag():
    """The Google tag, copied from the checkout page (the same three lines every page carries)."""
    src = (ROOT / "checkout" / "index.html").read_text(encoding="utf-8")
    m = re.search(r'  <script async src="https://www\.googletagmanager\.com/.*?</script>\n  <script>window\.dataLayer.*?</script>\n'
                  r'  <script>if .*?</script>\n', src)
    if not m:
        sys.exit("build_history: the Google tag was not found in checkout/index.html")
    return m.group(0)


def head(*a, **k):
    page = br.head(*a, **k)
    return page.replace(bp.HEAD_ASSETS, ga_tag() + bp.HEAD_ASSETS, 1)


HEADER = bp.HEADER.replace("      <!--LANG-->\n", "", 1)  # no language copies of these pages yet


def url_of(s):
    return f"{SITE}/history/{s['slug']}/"


def iso(secs):
    return f"PT{secs}S"


def say(title, line):
    """The reel's title and its line as one description: no full stop after a question mark."""
    return f"{title}{'' if title[-1] in '?!.' else '.'} {line}"


def cover_of(s):
    return s.get("cover", s["parts"][0][0])


def video_ld(part, url):
    name, vid, title, line = part
    v = VIDEOS[name]
    return {"@type": "VideoObject", "@id": f"{url}#{name}", "name": title, "description": say(title, line),
            "thumbnailUrl": [f"{SITE}/assets/history/{name}.webp"], "uploadDate": v["date"], "duration": iso(v["secs"]),
            "embedUrl": f"https://www.youtube.com/embed/{vid}", "url": f"https://www.youtube.com/shorts/{vid}",
            "publisher": {"@id": f"{SITE}/#business"}}


def reel(part, i, n, first):
    name, vid, title, line = part
    label = f"Part {i} of {n}"
    load = 'fetchpriority="high"' if first else 'loading="lazy"'
    at = PLAY_AT.get(name, "")
    if at:
        at = f' style="top:{at[0]}%;left:{at[1]}%"' if isinstance(at, tuple) else f' style="top:{at}%"'
    return f"""        <li class="reel-card">
          <a class="hr-reel" href="https://www.youtube.com/shorts/{vid}" data-yt="{vid}" data-title="{e(title)}" target="_blank" rel="noopener">
            <img src="/assets/history/{name}.webp" alt="{e(ALT.get(name, "Reel: " + title))}" width="540" height="960" {load} decoding="async" />
            <span class="reel-play"{at} aria-hidden="true"></span>
          </a>
          <p class="reel-t"><span class="reel-n">{label} · {VIDEOS[name]['secs']} seconds</span><a href="/videos/{bp.VIDEO_PAGES['history'][name]['slug']}/">{e(title)}</a></p>
          <p class="reel-l">{e(line)}</p>
        </li>"""


def watch_on(words):
    return f"""        <p class="hs-watch">{words}</p>
        <p class="hs-on"><a href="https://www.youtube.com/@1acrefarms" target="_blank" rel="noopener">YouTube</a> <a href="https://www.instagram.com/1acrefarms/" target="_blank" rel="noopener">Instagram</a> <a href="https://www.facebook.com/1acrefarmsindia" target="_blank" rel="noopener">Facebook</a></p>"""


def buy_href(p):
    return f"/checkout/?buy={p['code']}" if bp.direct(p) else f"/{p['slug']}/"


def price(p):
    """Today's website price, switched by date like on the pack page (bp.short_price); nothing while a pack is not on sale."""
    return f"{bp.short_price(p)} " if bp.shows_price(p) else ""


def pack_block(s):
    if s["buy"] == "ALL":
        seven = "\n".join(f"""          <li><a href="/{p['slug']}/"><img src="/assets/packs/{p['pack']}" alt="" width="800" height="1122" loading="lazy" decoding="async" /><span>{p['name']}</span></a></li>""" for p in bp.PACKS if bp.is_live(p))
        n = sum(1 for p in bp.PACKS if bp.is_live(p))
        return f"""      <section class="hs-packs" aria-label="Our packs">
        <div class="hs-pack hs-all">
          <p class="eyebrow">Packed in this town</p>
          <h2 class="hs-name">Our {n} packs</h2>
          <p class="hs-sub">540 g each · Free delivery</p>
          <ul class="hs-seven">
{seven}
          </ul>
          <p class="hs-acts"><a class="btn btn-green hs-buy" href="/#spices">Shop all packs</a></p>
        </div>
      </section>"""
    p, others = PACK[s["buy"]], [PACK[c] for c in s["packs"] if c != s["buy"]]
    free = " · Free delivery" if bp.direct(p) else ""
    rows = "\n".join(f"""        <li><a class="hs-o" href="/{q['slug']}/"><img src="/assets/packs/{q['pack']}" alt="" width="800" height="1122" loading="lazy" decoding="async" /><span><b>{q['name']}</b><small>{q['origin']}</small>{price(q)}</span></a><a class="btn btn-ghost" href="{buy_href(q)}" rel="nofollow" aria-label="Buy now: {q['name']}">Buy now</a></li>""" for q in others)
    also = f'\n        <ul class="hs-also">\n{rows}\n        </ul>' if others else ""
    return f"""      <section class="hs-packs" aria-label="Packs for this story">
        <div class="hs-pack">
          <a href="/{p['slug']}/"><img src="/assets/packs/{p['pack']}" alt="{p['name']} {p['g']} g pack" width="800" height="1122" loading="lazy" decoding="async" /></a>
          <div>
            <p class="eyebrow">{e(s.get('packs_title', 'For your kitchen'))}</p>
            <h2 class="hs-name">{p['name']}</h2>
            <p class="hs-te"><span lang="te">{p['te']}</span> · {p['local']}</p>
            <p class="hs-sub">{price(p)}{p['g']} g{free}</p>
            <p class="hs-or">{p['origin']}. Packed in Narasaraopet.</p>
            <p class="hs-acts"><a class="btn btn-green hs-buy" href="{buy_href(p)}" rel="nofollow">Buy now</a> <a class="hs-see" href="/{p['slug']}/">See the pack</a></p>
          </div>
        </div>{also}
      </section>"""


def credits_html(s):
    out = []
    for name, *_ in s["parts"]:
        if name in CREDITS:
            what, who, (lic, lic_url), page, how = CREDITS[name]
            out.append(f'<li><a href="{e(page)}" rel="noopener">{e(what)}</a>: {e(who)}, <a href="{lic_url}" rel="license noopener">{lic}</a>, {how}</li>')
    out.append(f"<li>{'Other cover' if out else 'Cover'} pictures are representative footage. Each reel names its own pictures on screen.</li>")
    return "\n".join("          " + x for x in out)


def cook_html(s):
    """The green "Tonight" box: the dish links to its recipe."""
    words, slug = s.get("dish", ("", ""))
    return e(s["cook"]).replace(e(words), f'<a href="/recipes/{slug}/">{e(words)}</a>', 1) if words else e(s["cook"])


def next_card(s):
    return f"""      <section class="hs-next" aria-label="Next story">
        <a class="hs-nx" href="/history/{s['slug']}/">
          <img src="/assets/history/{cover_of(s)}.webp" alt="" width="540" height="960" loading="lazy" decoding="async" />
          <span><span class="hs-place">Next story · {e(s['place'])}</span><b>{e(s['h1'])}</b><small>{len(s['parts'])} reels</small></span>
        </a>
      </section>"""


def story_page(s, i, live):
    url, n = url_of(s), len(s["parts"])
    nxt = STORIES[(i + 1) % len(STORIES)]
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "@id": url + "#article", "headline": s["h1"], "description": s["desc"], "inLanguage": "en-IN",
         "mainEntityOfPage": url, "image": [f"{SITE}/assets/history/og-{s['slug']}.jpg"], "datePublished": "2026-12-24",
         "dateModified": UPDATED, "author": AUTHOR, "publisher": {"@id": f"{SITE}/#business"},
         "video": [{"@id": f"{url}#{p[0]}"} for p in s["parts"]]},
        *[video_ld(p, url) for p in s["parts"]],
        br.crumbs_ld(("Home", f"{SITE}/"), ("History", f"{SITE}/history/"), (s["h1"], url)),
    ]}, ensure_ascii=False, indent=2)
    reels = "\n".join(reel(p, k, n, k == 1) for k, p in enumerate(s["parts"], 1))
    text = "\n".join(f"        <h2>{e(h)}</h2>\n" + "\n".join(f"        <p>{e(t)}</p>" for t in ps) for h, ps in s["text"])
    recipes = "\n".join(br.tile(RECIPE[r]) for r in s["recipes"])
    guides = "\n".join(f'          <li><a href="/learn/{g}/">{e(GUIDE[g]["name"])}</a></li>' for g in s["guides"])
    sources = "\n".join("          <li>" + (f'<a href="{e(u)}" rel="noopener">{e(t)}</a>' if u else e(t)) + "</li>" for t, u in s["sources"])
    msg = quote(f"{s['h1']}\n{url}")
    return head(s["title"], s["desc"], url, "article", s["h1"], f"{SITE}/assets/history/og-{s['slug']}.jpg", ld, s["h1"]) + f"""
<body class="pdp-page rcp-page hs-page">
{HEADER}

  <main class="container">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <a href="/history/">History</a> <span aria-hidden="true">›</span> <span aria-current="page">{e(s['place'])}</span></nav>

    <article>
      <header class="hs-head">
        <p class="eyebrow">{e(s['place'])}</p>
        <h1>{e(s['h1'])}</h1>
      </header>

      <ul class="reels" aria-label="The reels of this story">
{reels}
      </ul>

      <div class="hs-text">
        <p class="hs-lede">{e(s['lede'])} <span lang="te">{s['te']}</span></p>
{text}
        <p class="hs-cook">{cook_html(s)}</p>
      </div>

{pack_block(s)}

      <section class="hs-share" aria-label="Share this story">
        <h2>{e(s.get('share', SHARE))}</h2>
        <p class="hs-acts"><a class="btn btn-green" href="https://wa.me/?text={msg}" target="_blank" rel="noopener">Share on WhatsApp</a>
          <a class="btn btn-ghost" href="https://www.facebook.com/sharer/sharer.php?u={quote(url, safe='')}" target="_blank" rel="noopener">Facebook</a>
          <button class="btn btn-ghost" type="button" data-copy="{url}" hidden>Copy link</button></p>
{watch_on("More reels on")}
      </section>

{next_card(nxt)}

    <section class="rcp-more">
      <h2>Cook from this story</h2>
      <div class="rcp-grid">
{recipes}
      </div>
      <h2 class="hs-gh">Read next</h2>
      <ul class="hs-guides">
{guides}
          <li><a href="/history/">All {len(STORIES)} stories</a></li>
      </ul>
    </section>

      <section class="hs-src">
        <h2>Where this comes from</h2>
        <ul>
{sources}
        </ul>
        <h3>Pictures</h3>
        <ul>
{credits_html(s)}
        </ul>
      </section>
    </article>
  </main>

{bp.footer(live)}
{bp.OFFER_JS if s["buy"] != "ALL" and any(bp.offer_states(PACK[c]) for c in {s["buy"], *s["packs"]}) else ""}
  <script src="/reels.js" defer></script>
</body>
</html>
"""


def card(s, first):
    n = len(s["parts"])
    load = 'fetchpriority="high"' if first else 'loading="lazy"'
    return f"""        <a class="hs-card" id="{s['slug']}" href="/history/{s['slug']}/">
          <span class="hs-cover"><img src="/assets/history/{cover_of(s)}.webp" alt="" width="540" height="960" {load} decoding="async" /></span>
          <span class="hs-place">{e(s['place'])} · {n}&nbsp;reels</span>
          <span class="hs-title">{e(s['h1'])}</span>
        </a>"""


def hub_page(live):
    url = f"{SITE}/history/"
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url + "#page", "name": "Andhra and Telangana food history", "url": url,
         "publisher": {"@id": f"{SITE}/#business"},
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i, "url": url_of(s), "name": s["h1"]} for i, s in enumerate(STORIES, 1)]}},
        br.crumbs_ld(("Home", f"{SITE}/"), ("History", url)),
    ]}, ensure_ascii=False, indent=2)
    cards = "\n".join(card(s, i == 0) for i, s in enumerate(STORIES))
    towns = "\n".join(f'        <li><a href="/history/{s["slug"]}/">{e(s["town"])}</a></li>' for s in STORIES if "town" in s)
    rows = "\n".join(f"        <h3>{g}</h3>\n        <ul>\n" + "\n".join(
        f'          <li><a href="/history/{s["slug"]}/">{e(s["h1"])}</a></li>' for s in STORIES if s["spice"] == g) + "\n        </ul>" for g in SPICES)
    reels = sum(len(s["parts"]) for s in STORIES)
    desc = f"{len(STORIES)} stories in {reels} short reels: Nizamabad, Narasaraopet, Rayalaseema, Nellore, Araku and more, and how chilli, turmeric, bellam and cashew reached our kitchens."
    return head("Andhra and Telangana Food History in Short Reels | 1acrefarms", desc, url, "website", "Andhra and Telangana food history, in short reels",
                f"{SITE}/assets/history/og-history.jpg", ld, "Andhra and Telangana food history, in short reels") + f"""
<body class="pdp-page rcp-page hs-page">
{HEADER}

  <main class="container">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <span aria-current="page">History</span></nav>

    <section class="hs-hub">
      <h1>Andhra and Telangana food history, told in short reels</h1>
      <p class="hs-lede">Where a town’s name came from, how a spice crossed an ocean, why Amma puts pasupu first. {len(STORIES)} stories, {reels} reels, about half a minute each.</p>
      <ul class="hs-towns" aria-label="Find your town">
{towns}
      </ul>
      <div class="hs-grid">
{cards}
      </div>
      <h2>Stories by spice</h2>
      <div class="hs-by">
{rows}
      </div>
      <p><a class="hs-see" href="/videos/">All our videos</a></p>
{watch_on("New reels go up on")}
    </section>
  </main>

{bp.footer(live)}
</body>
</html>
"""


def sitemap():
    rows = [f"  <url>\n    <loc>{SITE}/history/</loc>\n    <lastmod>{UPDATED}</lastmod>\n  </url>"]
    for s in STORIES:
        vids = "".join(f"""
    <video:video>
      <video:thumbnail_loc>{SITE}/assets/history/{name}.webp</video:thumbnail_loc>
      <video:title>{e(title)}</video:title>
      <video:description>{e(say(title, line))}</video:description>
      <video:player_loc>https://www.youtube.com/embed/{vid}</video:player_loc>
      <video:duration>{VIDEOS[name]['secs']}</video:duration>
      <video:publication_date>{VIDEOS[name]['date']}</video:publication_date>
    </video:video>""" for name, vid, title, line in s["parts"])
        rows.append(f"  <url>\n    <loc>{url_of(s)}</loc>\n    <lastmod>{UPDATED}</lastmod>{vids}\n  </url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">\n' + "\n".join(rows) + "\n</urlset>\n")


def check():
    seen = set()
    for s in STORIES:
        for name, vid, *_ in s["parts"]:
            if VIDEOS.get(name, {}).get("id") != vid or name in seen:
                sys.exit(f"build_history: {name} does not match tools/history_videos.json, or is used twice")
            seen.add(name)
            if not (ROOT / "assets" / "history" / f"{name}.webp").exists():
                sys.exit(f"build_history: no cover for {name}")
        for c in s["packs"]:
            if not bp.is_live(PACK[c]):
                sys.exit(f"build_history: {s['slug']} shows a pack that is not live: {c}")
        words = len(" ".join([s["lede"], s["cook"]] + [t for _, ps in s["text"] for t in ps]).split())
        if not 200 <= words <= 450:
            sys.exit(f"build_history: {s['slug']} has {words} words (200-450)")
        if len(s["title"]) > 65 or len(s["desc"]) > 160:
            sys.exit(f"build_history: {s['slug']}: title or description too long")
        for r in s["recipes"]:
            RECIPE[r]
        if s["spice"] not in SPICES or cover_of(s) not in [p[0] for p in s["parts"]]:
            sys.exit(f"build_history: {s['slug']}: unknown spice or cover")
        if s.get("dish") and (s["dish"][0] not in s["cook"] or s["dish"][1] not in RECIPE):
            sys.exit(f"build_history: {s['slug']}: the dish is not in the cook line, or has no recipe")
        for g in s["guides"]:
            GUIDE[g]
    if seen != set(VIDEOS):
        sys.exit(f"build_history: reels without a story: {sorted(set(VIDEOS) - seen)}")


def build(live):
    check()
    for r in RECIPE.values():  # tile sizes, when build_recipes.build() has not run in this process
        if "_w" not in r:
            r["_w"], r["_h"] = br.png_size(ROOT / "assets" / "recipes" / f"{r['slug']}.png")
    pages = {ROOT / "history" / "index.html": hub_page(live)}
    for i, s in enumerate(STORIES):
        pages[ROOT / "history" / s["slug"] / "index.html"] = story_page(s, i, live)
    for path, body in pages.items():
        bg.check_copy(path.relative_to(ROOT), body)
        text = re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<footer.*?</footer>", " ", body, flags=re.S))
        if bp.BANNED.search(text):
            sys.exit(f"Banned word in {path.relative_to(ROOT)}: {bp.BANNED.search(text).group(0)!r}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    (ROOT / "history-sitemap.xml").write_text(sitemap(), encoding="utf-8")
    print(f"wrote history/: {len(pages)} pages, {len(VIDEOS)} reels, history-sitemap.xml")


if __name__ == "__main__":
    build([p for p in bp.PACKS if bp.is_live(p)])
