#!/usr/bin/env python3
"""Share pictures for the History pages: assets/history/og-<slug>.jpg (1200x630), the whole cover beside the title with the
official logo. Run by hand after adding a story: python3 tools/make_history_og.py (needs Playwright and Chrome)."""
import asyncio
import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from history_stories import STORIES  # noqa: E402
from playwright.async_api import async_playwright  # noqa: E402

A = Path(__file__).resolve().parent.parent / "assets"
PAGE = """<!DOCTYPE html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Inter:wght@500;600&display=swap" rel="stylesheet">
<style>*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;background:#f7f4ec;color:#1f2419;display:flex;font-family:Inter;overflow:hidden}}
.t{{flex:1;padding:58px 50px 54px 64px;display:flex;flex-direction:column}}.t img{{height:58px;align-self:flex-start}}
h1{{font:400 {size}px/1.12 "DM Serif Display";margin:auto 0;letter-spacing:-.01em}}p{{font:600 24px/1.4 Inter;color:#8a5f22}}
.c{{width:{cw}px;position:relative;background:#1b2618;display:flex;align-items:center;justify-content:center;gap:14px}}.c img{{height:566px;width:auto;border-radius:12px}}</style>
<div class="t"><img src="{logo}"><h1>{h1}</h1><p>{sub}</p></div><div class="c">{covers}</div>"""


async def one(b, slug, h1, sub, covers):
    page = await b.new_page(viewport={"width": 1200, "height": 630})
    f = A / "history" / f".og-{slug}.html"
    f.write_text(PAGE.format(size=60 if len(h1) < 52 else 52, cw=400 if len(covers) == 1 else 690, logo="../logo-lockup.svg", h1=html.escape(h1), sub=html.escape(sub),
                             covers="".join(f'<img src="{c}.webp">' for c in covers)), encoding="utf-8")
    try:
        await page.goto(f.as_uri())
        await page.evaluate("document.fonts.ready")
        await page.screenshot(path=str(A / "history" / f"og-{slug}.jpg"), type="jpeg", quality=84)
    finally:
        f.unlink()
        await page.close()


async def main():
    jobs = [(s["slug"], s["h1"], f"{s['place']} · {len(s['parts'])} short reels", [s.get("cover", s["parts"][0][0])]) for s in STORIES]
    jobs.append(("history", "Andhra and Telangana food history", "Told in short reels", ["nellore-p2", "narasaraopet-p2"]))
    async with async_playwright() as pw:
        b = await pw.chromium.launch(channel="chrome")
        for i in range(0, len(jobs), 4):
            await asyncio.gather(*[one(b, *j) for j in jobs[i:i + 4]])
        await b.close()

asyncio.run(main())
