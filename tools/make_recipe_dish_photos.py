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

from PIL import Image, ImageFilter, ImageOps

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
    # 11-12-2026 batch 2 (Bhargava: "also start the 19 recipe dish photos"; picks by Narada, real photos, Envato)
    "andhra-kodi-kura": ("A_6e5e398d-bd87-4adf-9c45-5a998a86f578.jpg",  # clay bowl of chicken curry
                        {"16x9": (0.5, 0.45), "4x3": (0.48, 0.47), "1x1": (0.48, 0.47)}),
    "chepala-pulusu": ("A_df58d743-429c-4b0b-9eb4-08b9794674bb.jpg",  # fish steaks in red gravy, black pan
                      {"16x9": (0.5, 0.5), "4x3": (0.45, 0.5), "1x1": (0.42, 0.5)}),
    "gongura-mamsam": ("D_a3b8c826-c6c1-4cc2-bae9-40d44f2365e3.jpg",  # dark mutton curry in a kadai (stand-in: no gongura curry on Envato)
                      {"16x9": (0.5, 0.55), "4x3": (0.5, 0.55), "1x1": (0.5, 0.55)}),
    "guddu-pulusu": ("A_66f84b36-1df7-45ab-9902-382c318b382e.jpg",  # halved boiled eggs in red gravy (portrait)
                    {"16x9": (0.5, 0.47), "4x3": (0.45, 0.47), "1x1": (0.43, 0.47)}),
    "gutti-vankaya-kura": ("A_a88598be-e3d5-4fe0-a7ff-6c5880515012.jpg",  # small stuffed brinjals in a brass pan
                          {"16x9": (0.5, 0.48), "4x3": (0.48, 0.48), "1x1": (0.47, 0.48)}),
    "jeedipappu-pakodi": ("A_1b7fbc7e-b8ff-4bc2-8642-18e508a5b677.jpg",  # batter-fried cashews on a steel plate
                         {"16x9": (0.5, 0.5), "4x3": (0.55, 0.5), "1x1": (0.56, 0.52)}),
    "kaju-upma": ("A_29553cf8-1669-4544-8544-4c0aac64a366.jpg",  # rava upma on a green plate
                 {"16x9": (0.5, 0.45), "4x3": (0.42, 0.45), "1x1": (0.4, 0.45)}),
    # 01-01-2027 (Narada): small repairs in Narada's crop; never cut wider from the original (loose string, lime, chutney)
    "kodi-vepudu": ("E_61cc3f03_cleaned.jpg",  # bone-in chicken fry with curry leaves and green chillies, wooden board
                   {"16x9": (0.5, 0.5), "4x3": (0.46, 0.5), "1x1": (0.51, 0.5)}),
    "nimmakaya-pulihora": ("A_110de375-2f2c-480e-b1fc-7056949f7121.jpg",  # yellow rice with peanuts and curry leaf, clay bowl
                          {"16x9": (0.5, 0.45), "4x3": (0.45, 0.45), "1x1": (0.45, 0.45)}),
    "pasupu-annam": ("A_1b719dee-2b78-49ae-a73a-8716b7f8380b.jpg",  # plain yellow turmeric rice, white bowl
                    {"16x9": (0.5, 0.5), "4x3": (0.45, 0.5), "1x1": (0.45, 0.5)}),
    "ragi-java": ("A_a34aecc5-b043-4070-b179-7a2e8f8fdff8.jpg",  # ragi dish with ragi flour and grains around (portrait)
                 {"16x9": (0.5, 0.55), "4x3": (0.5, 0.5), "1x1": (0.5, 0.5)}),
    # 01-01-2027: two better photos (Narada). The sources are Narada's 16:9 boxes, cut from the originals at full size;
    # do not cut wider: in the prawn original some rice at the lower left is smeared. Two thin lines removed.
    "royyala-iguru": ("E_774b0b17_cleaned2.jpg",  # prawns in red-brown masala with curry leaves, on rice
                     {"16x9": (0.5, 0.5), "4x3": (0.46, 0.5), "1x1": (0.44, 0.5)}),
    # 02-01-2027 (Narada): brown laddus like the recipe's, from our own sunnundalu reel (put together from two licensed Envato
    # photos); the golden ones with sesame on them (A_3e2fa6a3) were another laddu
    "sunnundalu": ("/Users/bhargava/1acrefarms/docs/marketing/video/stock/envato/sankranti_p2/"
                   "SNK2v3_two-bowls_3e88bac8-7c52240f_9x16warm_nf5_054.png",
                   {"16x9": (0.5, 0.625), "4x3": (0.5, 0.645), "1x1": (0.5, 0.71)}),
    "tomato-pachadi": ("A_c7efd7a1-1725-4901-aca7-a5aa454a386c.jpg",  # tomato chutney with curry leaves and mustard
                      {"16x9": (0.5, 0.5), "4x3": (0.5, 0.5), "1x1": (0.5, 0.5)}),
    "tomato-pappu": ("E_af99de22_narada-crop.jpg",  # yellow dal with tomato pieces, steel kadai, from above
                    {"16x9": (0.5, 0.5), "4x3": (0.5, 0.5), "1x1": (0.5, 0.5)}),
    "vellulli-kaaram": ("A_12befcd7-6303-46f9-afed-57fcd759bd7d.jpg",  # red garlic-chilli podi in a clay pot with garlic
                       {"16x9": (0.5, 0.45), "4x3": (0.5, 0.45), "1x1": (0.5, 0.45)}),
    # 02-01-2027: recipes with the coming 270 g packs (Envato picks by Narada)
    "avise-ginjala-karam-podi": ("A_70a84c6d.jpg",  # red-brown podi in a clay bowl, flax seeds, garlic and chillies around
                                 {"16x9": (0.5, 0.45), "4x3": (0.47, 0.5), "1x1": (0.47, 0.5)}),
    "chia-milk-palm-jaggery": ("A_1f23b70e.jpg",  # two glasses of chia milk with mango, wooden board
                               {"16x9": (0.53, 0.5), "4x3": (0.52, 0.5), "1x1": (0.52, 0.5)}),
    # part of the photo only: the rest shows almonds, which the recipe does not have
    "semiya-payasam": ("A_a9a4132a_no_almond.jpg",  # vermicelli in milk with a fried cashew and raisins, close
                       {"16x9": (0.5, 0.4), "4x3": (0.5, 0.5), "1x1": (0.5, 0.5)}),
}
# Two over-sharpened stock photos: a slight blur takes the grain out, so the files stay small enough for WhatsApp's
# share picture (under 300 KB) and for a slow phone. Pixels of blur at 1200 px width.
SOFT = {"kodi-vepudu": 0.8, "royyala-iguru": 0.5}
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
    """Encode without any metadata; step the quality down (not below 64) until it is under LIMIT."""
    for q in range(QUALITY, 63, -2):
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
        if slug in SOFT:
            part = part.filter(ImageFilter.GaussianBlur(SOFT[slug] * w / 1200))
        for fmt, ext in (("JPEG", "jpg"),) + ((("WEBP", "webp"),) if tag == "hero" else ()):
            path = OUT / f"{slug}-dish-{tag}.{ext}"
            q, size = save(part, path, fmt)
            print(f"{path.relative_to(ROOT)}  {w}x{h}  q{q}  {size // 1024} KB  (crop {box} of {clean.size})")


def main():
    for slug in sys.argv[1:] or PHOTOS:
        make(slug)


if __name__ == "__main__":
    main()
