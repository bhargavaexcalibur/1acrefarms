#!/usr/bin/env python3
"""Finished-dish photos for the recipe pages (SEO audit R4, 11-12-2026).

Google's recipe results and the thumbnail beside a search result want a photo of the completed dish; until now the
pages only had the text recipe cards. Bhargava picked one stock photo per recipe from a picture sheet on 11-12-2026
("go with your picks"); they sit in docs/marketing/stills/recipe-dish-candidates/<slug>/ (docs/ is not in git).

For each recipe below this writes, in assets/recipes/:
  <slug>-dish-16x9.jpg  1600 x 900    Recipe image, og:image, video poster + VideoObject thumbnail
  <slug>-dish-4x3.jpg   1200 x 900    Recipe image
  <slug>-dish-1x1.jpg   1200 x 1200   Recipe image
  <slug>-dish-hero.jpg  960 x 720     the photo at the top of the page (4:3), with
  <slug>-dish-hero.webp               the same picture as WebP for browsers that take it
build_recipes.py switches a recipe to its dish photo when <slug>-dish-16x9.jpg exists.

Each crop is the largest box of that shape inside the photo, centred on the dish at (fx, fy) (fractions of the
photo's width and height) and pushed back inside the frame at the edges. Check every crop by eye: the dish must stay
whole. Nothing but pixels is written: no EXIF, GPS or colour profile (all sources are sRGB, the web default).

Usage, from the repo root:  python3 tools/make_recipe_dish_photos.py [slug ...]
"""
import io
import sys
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = Path("/Users/bhargava/1acrefarms/docs/marketing/stills/recipe-dish-candidates")
OUT = ROOT / "assets" / "recipes"
LIMIT = 250_000  # bytes per file
QUALITY = 80

# slug: (source photo, {crop: (fx, fy)}). Centres measured on the photo; "1x1" and "4x3" also feed the hero.
PHOTOS = {
    "palm-jaggery-coffee": ("A_6053e727-79e0-469c-9614-9b118ccebcd2.jpg",   # tumbler + davara on a mat
                            {"16x9": (0.5, 0.52), "4x3": (0.515, 0.5), "1x1": (0.515, 0.5)}),
    "paramannam": ("A_ece00c63-e048-4151-821b-6ff3dfe5bb29.jpg",            # brass bowl from above, handles to the sides
                   {"16x9": (0.5, 0.494), "4x3": (0.506, 0.5), "1x1": (0.506, 0.5)}),
    "chimmili": ("A_dd7ed96c-a238-45d5-91a7-f54a0dc1d681.jpg",              # sesame balls on a brass plate
                 {"16x9": (0.5, 0.485), "4x3": (0.49, 0.5), "1x1": (0.49, 0.5)}),
    # the mug, turmeric and grater sit on a tray at the right of the photo: the 4:3 and 1:1 crops hug the right edge
    "pasupu-paalu": ("B_f3cf01b2-0a16-4759-912a-b26dde7796ac.jpg",
                     {"16x9": (0.5, 0.487), "4x3": (1.0, 0.5), "1x1": (1.0, 0.5)}),
    "kobbari-undalu": ("A_ce141f9e-3390-4d1c-b407-4cb8ff55b581.jpg",        # coconut balls on a wooden dish
                       {"16x9": (0.5, 0.48), "4x3": (0.495, 0.5), "1x1": (0.495, 0.5)}),
}
SIZES = {"16x9": (1600, 900), "4x3": (1200, 900), "1x1": (1200, 1200), "hero": (960, 720)}


def crop(im, aspect_w, aspect_h, fx, fy):
    """The largest aspect_w:aspect_h box inside im, centred on (fx, fy) as far as the frame allows."""
    W, H = im.size
    w = min(W, H * aspect_w // aspect_h)
    h = w * aspect_h // aspect_w
    left = min(max(round(fx * W - w / 2), 0), W - w)
    top = min(max(round(fy * H - h / 2), 0), H - h)
    return im.crop((left, top, left + w, top + h)), (left, top, w, h)


def save(im, path, fmt):
    """Encode without any metadata; step the quality down (not below 70) until it is under LIMIT."""
    for q in range(QUALITY, 69, -2):
        buf = io.BytesIO()
        if fmt == "JPEG":
            im.save(buf, "JPEG", quality=q, optimize=True, progressive=True, subsampling="4:2:0")
        else:
            im.save(buf, "WEBP", quality=q, method=6)
        if buf.tell() <= LIMIT:
            break
    path.write_bytes(buf.getvalue())
    return q, buf.tell()


def make(slug):
    name, centres = PHOTOS[slug]
    src = Image.open(SRC / slug / name)
    src = ImageOps.exif_transpose(src).convert("RGB")  # upright, and drop every tag with it
    clean = Image.new("RGB", src.size)
    clean.paste(src)
    for tag, (w, h) in SIZES.items():
        fx, fy = centres["4x3" if tag == "hero" else tag]
        part, box = crop(clean, w, h, fx, fy)
        part = part.resize((w, h), Image.LANCZOS)
        for fmt, ext in (("JPEG", "jpg"),) + ((("WEBP", "webp"),) if tag == "hero" else ()):
            path = OUT / f"{slug}-dish-{tag}.{ext}"
            q, size = save(part, path, fmt)
            print(f"{path.relative_to(ROOT)}  {w}x{h}  q{q}  {size // 1024} KB  (crop {box} of {clean.size})")


def main():
    for slug in sys.argv[1:] or PHOTOS:
        make(slug)


if __name__ == "__main__":
    main()
