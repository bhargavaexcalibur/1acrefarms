#!/usr/bin/env python3
"""Writes /videos/ (the list) and one page per reel, /videos/<slug>/ (Bhargava, 02-01-2027: "lets do video indexing also").

Why these pages exist: Google shows a video as a video result only when the video is the main thing on its page (a "watch page").
Our recipe, pack and history pages are about the dish, the pack or the story, so Search Console said "Video isn't on a watch
page" for 613 of them. Here the video is the page: the player loads at once and needs no tap to appear, the words stay few, and
the order button stands right under it. Keep it that way: no second video on a page, no recipe text, no loading="lazy" on the player.

Data: tools/videos.json ("shelves": reels with their own words; "history": address and search title of every history reel) and
tools/history_stories.py + tools/history_videos.json for the history reels. Only reels Bhargava approved and that are public on
YouTube. English only for now, like the reels on the history pages. An address never changes once it is live.
Run by tools/build_pages.py main()."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_guides as bg  # noqa: E402
import build_history as bh  # noqa: E402
import build_pages as bp  # noqa: E402
import build_recipes as br  # noqa: E402

ROOT, SITE, e = bp.ROOT, bp.SITE, br.e
DATA = bp.VIDEO_PAGES
PACK, RECIPE = bh.PACK, bh.RECIPE
COUNT = {1: "this pack", 2: "both packs", 3: "all three packs"}


def videos():
    """Every reel as one dict, in the order of the list page."""
    out = []
    for s in DATA["shelves"]:
        for v in s["videos"]:
            more = (f"/recipes/{v['recipe']}/", f"Full recipe: {RECIPE[v['recipe']]['name']}") if v.get("recipe") else None
            note = "" if v.get("real") else "Clips and photos are representative. The pack is ours."
            out.append({**v, "shelf": s["id"], "h1": v["title"], "cover": f"/assets/videos/{v['slug']}.webp", "more": more, "note": note,
                        "eyebrow": s["name"]})
    for s in bh.STORIES:
        n = len(s["parts"])
        for i, (name, vid, title, line) in enumerate(s["parts"], 1):
            x, h = bh.VIDEOS[name], DATA["history"][name]
            credit = ""
            if name in bh.CREDITS:
                what, who, (lic, lic_url), page, how = bh.CREDITS[name]
                credit = (f'Cover picture: <a href="{e(page)}" rel="noopener">{e(what)}</a>, {e(who)}, '
                          f'<a href="{lic_url}" rel="license noopener">{lic}</a>, {how}.')
            out.append({"slug": h["slug"], "yt": vid, "title": h["title"], "h1": title, "te": "", "shelf": "history", "secs": x["secs"], "date": x["date"],
                        "desc": f"{bh.say(title, line)} {x['secs']}-second reel, part {i} of {n}: {s['place']}.", "text": [line],
                        "packs": [] if s["buy"] == "ALL" else [s["buy"]], "cover": f"/assets/history/{name}.webp", "credit": credit, "note": "",
                        "more": (f"/history/{s['slug']}/", f"The whole story, with its sources: {s['h1']}"), "eyebrow": f"{s['place']} · part {i} of {n}"})
    return out


def url_of(v):
    return f"{SITE}/videos/{v['slug']}/"


def video_ld(v):
    return {"@type": "VideoObject", "@id": url_of(v) + "#video", "name": v["title"], "description": v["desc"], "thumbnailUrl": [SITE + v["cover"]],
            "uploadDate": v["date"], "duration": bh.iso(v["secs"]), "embedUrl": f"https://www.youtube.com/embed/{v['yt']}",
            "url": url_of(v), "mainEntityOfPage": url_of(v), "publisher": {"@id": f"{SITE}/#business"}}


def buy_html(v):
    """The button first, then the packs it puts in the cart."""
    packs = [PACK[c] for c in v["packs"]]
    if not packs:
        return """        <p class="vw-go"><a class="btn btn-green" href="/#spices">See our packs</a></p>"""
    direct = all(bp.direct(p) for p in packs)
    total = bp.short_price(packs[0]) if len(packs) == 1 else bp.short_total(packs)
    href = "/checkout/?buy=" + ",".join(v["packs"]) if direct else f"/{packs[0]['slug']}/"
    label = f"Buy {COUNT[len(packs)]} · {total}" if direct else f"See {COUNT[len(packs)]}"
    rows = "\n".join(f"""          <li><a href="/{p['slug']}/"><img src="/assets/packs/{p['pack']}" alt="" width="800" height="1122" loading="lazy" decoding="async" /><span><b>{p['name']}</b><small>{p['g']} g</small></span></a></li>""" for p in packs)
    free = "Free delivery when you order here. " if direct else ""
    return f"""        <p class="vw-go"><a class="btn btn-green" href="{href}" rel="nofollow">{label}</a></p>
        <p class="vw-free">{free}Also on Amazon.in, Flipkart, Meesho and JioMart.</p>
        <ul class="vw-packs">
{rows}
        </ul>"""


def page(v, nxt, live):
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        video_ld(v), br.crumbs_ld(("Home", f"{SITE}/"), ("Videos", f"{SITE}/videos/"), (v["h1"], url_of(v)))]}, ensure_ascii=False, indent=2)
    te = f' <span lang="te">{v["te"]}</span>' if v["te"] else ""
    text = "\n".join(f"          <p>{e(t)}</p>" for t in v["text"])
    more = f'\n          <p><a class="hs-see" href="{v["more"][0]}">{e(v["more"][1])}</a></p>' if v["more"] else ""
    small = " ".join(x for x in (e(v["note"]), v.get("credit", "")) if x)
    small = f'\n          <p class="vw-small">{small}</p>' if small else ""
    offer = bp.OFFER_JS if any(bp.offer_states(PACK[c]) for c in v["packs"]) else ""
    return bh.head(v["title"] + (" | 1acrefarms" if len(v["title"]) <= 52 else ""), v["desc"], url_of(v), "video.other", v["title"], SITE + v["cover"], ld, v["title"]) + f"""
<body class="pdp-page rcp-page hs-page vw-page">
{bh.HEADER}

  <main class="container">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <a href="/videos/">Videos</a> <span aria-hidden="true">›</span> <span aria-current="page">{e(v['h1'])}</span></nav>

    <article class="vw">
      <h1>{e(v['h1'])}{te}</h1>
      <div class="vw-player"><iframe src="https://www.youtube-nocookie.com/embed/{v['yt']}?playsinline=1&amp;rel=0" title="{e(v['title'])}" width="360" height="640" allow="encrypted-media; picture-in-picture; web-share; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>
      <div class="vw-side">
{buy_html(v)}
        <div class="vw-text">
          <p class="eyebrow">{e(v['eyebrow'])} · {v['secs']} seconds</p>
{text}{more}{small}
        </div>
        <a class="hs-nx vw-next" href="/videos/{nxt['slug']}/">
          <img src="{nxt['cover']}" alt="" width="540" height="960" loading="lazy" decoding="async" />
          <span><span class="hs-place">Next video</span><b>{e(nxt['h1'])}</b><small>{nxt['secs']} seconds</small></span>
        </a>
        <p><a class="hs-see" href="/videos/">All videos</a></p>
      </div>
    </article>
  </main>

{bp.footer(live)}
{offer}
</body>
</html>
"""


def tile(v):
    return f"""          <li><a href="/videos/{v['slug']}/"><img src="{v['cover']}" alt="" width="540" height="960" loading="lazy" decoding="async" /><b>{e(v['h1'])}</b><small>{v['secs']} seconds</small></a></li>"""


def hub(vs, live):
    url = f"{SITE}/videos/"
    shelves = [(s["id"], s["name"]) for s in DATA["shelves"]] + [("history", "Food history")]
    ld = json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url + "#page", "name": "1acrefarms videos", "url": url, "publisher": {"@id": f"{SITE}/#business"},
         "mainEntity": {"@type": "ItemList", "itemListElement": [
             {"@type": "ListItem", "position": i, "url": url_of(v), "name": v["title"]} for i, v in enumerate(vs, 1)]}},
        br.crumbs_ld(("Home", f"{SITE}/"), ("Videos", url))]}, ensure_ascii=False, indent=2)
    jump = "\n".join(f'        <li><a href="#{i}">{e(n)}</a></li>' for i, n in shelves)
    body = "\n".join(f"""      <h2 id="{i}">{e(n)}</h2>
      <ul class="vw-grid">
""" + "\n".join(tile(v) for v in vs if v["shelf"] == i) + "\n      </ul>" for i, n in shelves)
    desc = f"{len(vs)} short videos from 1acrefarms: Andhra recipes to cook along with, Ammamma’s stories, how jaggery is made, and the history of our food."
    return bh.head("Andhra Recipe and Food History Videos | 1acrefarms", desc, url, "website", "Short videos from 1acrefarms", f"{SITE}/assets/og-image.jpg", ld) + f"""
<body class="pdp-page rcp-page hs-page">
{bh.HEADER}

  <main class="container">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">›</span> <span aria-current="page">Videos</span></nav>

    <section class="hs-hub">
      <h1>Short videos from our kitchen and our villages</h1>
      <p class="hs-lede">{len(vs)} videos, each under {(max(v["secs"] for v in vs) // 5 + 1) * 5} seconds.</p>
      <ul class="hs-towns" aria-label="Jump to">
{jump}
      </ul>
{body}
{bh.watch_on("New videos go up on")}
    </section>
  </main>

{bp.footer(live)}
</body>
</html>
"""


def sitemap_rows():
    return [(f"{SITE}/videos/", "weekly", "0.5")] + [(url_of(v), "monthly", "0.5") for v in videos()]


def check(vs):
    for key in ("slug", "yt", "title", "desc"):
        if len({v[key] for v in vs}) != len(vs):
            sys.exit(f"build_videos: two videos share the same {key}")
    if set(DATA["history"]) != set(bh.VIDEOS):
        sys.exit(f"build_videos: tools/videos.json and tools/history_videos.json differ: {sorted(set(DATA['history']) ^ set(bh.VIDEOS))}")
    for v in vs:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", v["slug"]) or not re.fullmatch(r"[A-Za-z0-9_-]{11}", v["yt"]):
            sys.exit(f"build_videos: bad address or YouTube id: {v['slug']} {v['yt']}")
        if not (ROOT / v["cover"].lstrip("/")).exists():
            sys.exit(f"build_videos: no cover {v['cover']}")
        if len(v["title"]) > 62 or len(v["desc"]) > 165:
            sys.exit(f"build_videos: {v['slug']}: title {len(v['title'])} (62) or description {len(v['desc'])} (165) too long")
        said = re.search(r"(\d+) seconds", v["desc"])
        if said and int(said[1]) != v["secs"]:
            sys.exit(f"build_videos: {v['slug']} says {said[0]}, the video is {v['secs']}")
        for c in v["packs"]:
            if not bp.is_live(PACK[c]):
                sys.exit(f"build_videos: {v['slug']} shows a pack that is not live: {c}")


def build(live):
    vs = videos()
    check(vs)
    pages = {ROOT / "videos" / "index.html": hub(vs, live)}
    for i, v in enumerate(vs):
        pages[ROOT / "videos" / v["slug"] / "index.html"] = page(v, vs[(i + 1) % len(vs)], live)
    for path, body in pages.items():
        bg.check_copy(path.relative_to(ROOT), body)
        br.check_copy(str(path.relative_to(ROOT)), re.sub(r"<footer.*?</footer>", " ", body, flags=re.S))
        text = re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>|<footer.*?</footer>", " ", body, flags=re.S))
        if bp.BANNED.search(text):
            sys.exit(f"Banned word in {path.relative_to(ROOT)}: {bp.BANNED.search(text).group(0)!r}")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
    print(f"wrote videos/: {len(pages)} pages")
