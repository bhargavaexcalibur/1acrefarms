#!/usr/bin/env python3
"""Small square pack pictures for the checkout list (assets/packs/thumb/<name>.webp).

The list shows each pack at 56x56 CSS px. It used to load the full 800x1122 picture for that, so on a slow phone the
customer saw plain green squares for some seconds. 168 px = 56 px on a 3x phone screen. The cut is the one the page's
CSS makes (object-fit: cover; object-position: center 30%), so the picture looks the same as before, only lighter.
Run again when a pack picture in assets/packs/ changes or a new one is added:  python3 tools/make_pack_thumbs.py
"""
import pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "packs"
OUT = SRC / "thumb"
SIZE = 168


def main():
    OUT.mkdir(exist_ok=True)
    before = after = 0
    for f in sorted(SRC.glob("*.jpg")):
        im = Image.open(f).convert("RGB")
        side = min(im.size)
        x, y = (im.width - side) // 2, round((im.height - side) * 0.30)
        out = OUT / (f.stem + ".webp")
        im.crop((x, y, x + side, y + side)).resize((SIZE, SIZE), Image.LANCZOS).save(out, quality=84, method=6)
        before += f.stat().st_size
        after += out.stat().st_size
        print(f"{f.name}: {f.stat().st_size // 1024} KB -> {out.stat().st_size / 1024:.1f} KB")
    print(f"all: {before // 1024} KB -> {after // 1024} KB")


if __name__ == "__main__":
    main()
