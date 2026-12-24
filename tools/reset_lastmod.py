#!/usr/bin/env python3
"""Gives pages whose own text did not change their earlier <lastmod> back (24-12-2026).

  python3 tools/reset_lastmod.py <commit>    then build again: python3 tools/build_pages.py

<commit> = the last one whose dates in tools/lastmod.json are right. A page that has the same body_hash there and now gets
that commit's date; a page whose text differs keeps the date it has. Needed once after a change of bp.body_hash(), or when
only the shared header or footer changed under an older body_hash()."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pages as bp  # noqa: E402


def main(commit):
    show = lambda path: subprocess.run(["git", "show", f"{commit}:{path}"], cwd=bp.ROOT, capture_output=True, text=True, encoding="utf-8")
    old = json.loads(show("tools/lastmod.json").stdout)["urls"]
    kept = changed = 0
    for url, row in bp.LASTMOD["urls"].items():
        f = bp.page_file(url)
        if not f.exists():
            continue
        h = bp.body_hash(f.read_text(encoding="utf-8"))
        row["hash"] = h
        before = show(f.relative_to(bp.ROOT).as_posix()) if url in old else None
        if before and before.returncode == 0 and bp.body_hash(before.stdout) == h:
            row["date"], kept = old[url]["date"], kept + 1
        else:
            changed += 1
    bp.save_lastmod()
    print(f"{kept} pages have the text they had at {commit}: their dates are back. {changed} changed since.")


if __name__ == "__main__":
    main(sys.argv[1]) if len(sys.argv) == 2 else sys.exit(__doc__)
