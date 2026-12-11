#!/usr/bin/env python3
"""Tell Bing (and the other IndexNow engines: Yandex, Seznam, Naver, Yep) which pages of 1acrefarms.co.in changed.

Bing's index feeds Copilot, DuckDuckGo and part of ChatGPT search; one IndexNow ping is shared by every engine that takes
part. Google does not use IndexNow (it reads sitemap.xml).

The key is public by design: it only proves that we own the site. It lives in KEY_FILE at the site root (a file named
<key>.txt that holds the key), published with the site like any other page.

Run it AFTER the push has deployed (GitHub Pages), never before, or the engines fetch the old pages:
  python3 tools/indexnow.py --dry-run               show what would be sent; sends nothing
  python3 tools/indexnow.py                         every sitemap.xml URL whose <lastmod> is today (IST)
  python3 tools/indexnow.py --date 2026-12-11       every sitemap.xml URL with that <lastmod>
  python3 tools/indexnow.py URL [URL ...]           just these URLs (on https://1acrefarms.co.in)
Before sending it checks that the key file is live on the site (so a run before deploy stops, sending nothing).
Answers: 200/202 = received; 400 bad request; 403 key not valid / not found; 422 URL not on this host; 429 too many.
"""
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOST = "1acrefarms.co.in"
SITE = f"https://{HOST}"
KEY = "bed93e566a1fc7593f78ea12babb7f56"
KEY_FILE = ROOT / f"{KEY}.txt"
KEY_URL = f"{SITE}/{KEY}.txt"
ENDPOINT = "https://api.indexnow.org/indexnow"
BATCH = 100  # the protocol allows 10,000, but on 11-12-2026 a new host got 403 after the first ~100 URLs a day
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
UA = "1acrefarms-indexnow/1.0"


def check_key_file():
    if not re.fullmatch(r"[0-9a-f]{32}", KEY):
        sys.exit("KEY must be 32 lowercase hex characters")
    if not KEY_FILE.exists() or KEY_FILE.read_text(encoding="utf-8").strip() != KEY:
        sys.exit(f"{KEY_FILE.name} is missing at the site root or does not hold the key")


def sitemap_urls(day):
    """Every <loc> in sitemap.xml whose <lastmod> is `day` (YYYY-MM-DD)."""
    xml = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    return [loc for loc, mod in re.findall(r"<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>", xml) if mod.strip() == day]


def key_is_live():
    req = urllib.request.Request(KEY_URL, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status == 200 and r.read().decode("utf-8", "replace").strip() == KEY
    except (urllib.error.URLError, OSError):
        return False


def submit(urls):
    """POST the URLs in batches; returns True when every batch got 200 or 202."""
    ok = True
    for i in range(0, len(urls), BATCH):
        chunk = urls[i:i + BATCH]
        body = json.dumps({"host": HOST, "key": KEY, "keyLocation": KEY_URL, "urlList": chunk}).encode("utf-8")
        req = urllib.request.Request(ENDPOINT, data=body, method="POST",
                                     headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                status = r.status
        except urllib.error.HTTPError as ex:
            status = ex.code
        except (urllib.error.URLError, OSError) as ex:
            print(f"IndexNow: could not reach {ENDPOINT}: {ex}")
            return False
        print(f"IndexNow: {len(chunk)} URLs -> HTTP {status}")
        if status == 403 and i > 0:
            print(f"IndexNow: 403 after {i} accepted URLs = the daily quota for this host; the rest reach Bing through "
                  "the sitemap, or send them again tomorrow")
            return False
        ok = ok and status in (200, 202)
    return ok


def main(argv):
    check_key_file()
    dry = "--dry-run" in argv
    args = [a for a in argv if a != "--dry-run"]
    day = dt.datetime.now(IST).date().isoformat()
    if "--date" in args:
        i = args.index("--date")
        if i + 1 >= len(args) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args[i + 1]):
            sys.exit("--date needs YYYY-MM-DD")
        day = args[i + 1]
        del args[i:i + 2]
    if args:
        bad = [u for u in args if not u.startswith(SITE + "/")]
        if bad:
            sys.exit(f"only URLs on {SITE}/ can be sent: {bad[:5]}")
        urls = list(dict.fromkeys(args))
    else:
        urls = sitemap_urls(day)
    if not urls:
        print(f"IndexNow: nothing to send (no sitemap.xml URL has lastmod {day})" if not args else "IndexNow: no URLs")
        return 0
    if dry:
        print(f"IndexNow DRY RUN: would send {len(urls)} URLs for {HOST} (key file {KEY_URL}), e.g.:")
        for u in urls[:10]:
            print("  ", u)
        return 0
    if not key_is_live():
        sys.exit(f"IndexNow: {KEY_URL} is not live yet (deploy first); nothing sent")
    return 0 if submit(urls) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
