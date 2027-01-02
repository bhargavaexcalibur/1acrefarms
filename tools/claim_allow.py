#!/usr/bin/env python3
"""The one narrow door in the word checks, for the answer pages (Shiva, 02-01-2027).

People search "organic turmeric", "original thati bellam", "pure jaggery". Our packs do not carry these words and our own
copy never does (build_recipes.CLAIMS, build_guides.RISKY, build_pages.BANNED stay exactly as they are). A guide that
EXPLAINS such a word must be able to write it. So a guide may carry

    allow=["Is this jaggery organic?", "Our packs are not certified organic.", ...]

a list of exact English sentences. A claim word is excused only when
  1. it stands inside one of these sentences, word for word, and
  2. for a translation: it belongs to the same family as a claim word of that English sentence ("organic" may come back
     as జైవిక / సేంద్రియ / जैविक / "organic", never as "healthy"), and
  3. a "not" in the English is still a "not" in the back-translation.
Every other sentence of the same page is checked as before. An empty or missing list changes nothing.

check_lists() stops the build when a listed sentence sells: with a price or an order word, or with our own name or "our"
and no "not". Nobody can open the door for "our organic turmeric".
"""
import html
import json
import re
import sys

# family: (the English word that opens it, the forms it may take in a translation or a back-translation)
FAMILIES = {
    "organic": (r"\borganic", r"organic|ఆర్గానిక్|సేంద్రి|సేంద్రీ|जैविक|ऑर्गेनिक"),
    "natural": (r"\bnatural", r"natural|సహజ|నేచురల్|प्राकृतिक|नेचुरल"),
    "pure": (r"\bpure", r"pure|శుద్ధ|స్వచ్ఛ|शुद्ध"),
    "original": (r"\boriginal|\bgenuine|\breal\b", r"original|genuine|authentic|\breal\b|అసలైన|असली"),
    "certified": (r"\bcertified", r"certified"),
    "chemical": (r"\bchemical", r"chemical|రసాయన|केमिकल|रसायन"),
}
FAMILIES = {k: (re.compile(a, re.I), re.compile(b, re.I)) for k, (a, b) in FAMILIES.items()}
NOT = re.compile(r"\b(?:not|no|never|nor|neither|without|cannot|none|nothing)\b|n[’']t\b", re.I)
SELLS = re.compile(r"₹|\bRs\b|\bMRP\b|\bbuy\b|\border\b|\bcart\b|\bcheckout\b|free delivery", re.I)
OURS = re.compile(r"\bour\b|\bours\b|\bwe\b|1acrefarms", re.I)
MARK = re.compile(r"⟦[^⟧]*⟧")


def norm(s):
    """Plain text: no tags, no translation markers, one space between words."""
    return re.sub(r"\s+", " ", MARK.sub("", re.sub(r"<[^>]+>", "", html.unescape(s)))).strip()


def sentences(guides):
    """Every allowed sentence of every guide, normalised."""
    return [norm(s) for g in guides for s in g.get("allow", ())]


def families(src, allowed):
    """The families the English piece src may use in translation: those of the allowed sentences found in it."""
    text = norm(src)
    hit = [s for s in allowed if s and s in text]
    return {f for s in hit for f, (en, _) in FAMILIES.items() if en.search(s)}


def excused(word, fams):
    """True when this claim word belongs to a family the line may use."""
    return any(FAMILIES[f][1].search(word) for f in fams)


def lost_not(src, back, allowed):
    """True when fewer sentences of the back-translation say "not" than allowed sentences with a "not" stand in src."""
    text = norm(src)
    need = sum(1 for s in set(allowed) if s and s in text and NOT.search(s))
    return need > sum(1 for s in re.split(r"(?<=[.!?।])\s+", back) if NOT.search(s))


def without(page, guide):
    """The page text with this guide's allowed sentences and its own address taken out, for the English checks."""
    for s in sorted(guide.get("allow", ()), key=len, reverse=True):
        for form in {s, html.escape(s), html.escape(s, quote=False), json.dumps(s, ensure_ascii=False)[1:-1]}:
            page = page.replace(form, " ")
    return page.replace(f"/learn/{guide['slug']}/", "/learn/-/")


def check_lists(guides):
    """Stop the build on a listed sentence that sells, or that holds no such word (a leftover)."""
    for g in guides:
        for s in g.get("allow", ()):
            text = norm(s)
            if len(text.split()) < 3:
                sys.exit(f"{g['slug']}: allow= takes whole sentences, not single words: {s!r}")
            if not any(en.search(text) for en, _ in FAMILIES.values()):
                sys.exit(f"{g['slug']}: this sentence in allow= needs no exception: {s!r}")
            if SELLS.search(text):
                sys.exit(f"{g['slug']}: a sentence in allow= has a price or an order word: {s!r}")
            if OURS.search(text) and not NOT.search(text):
                sys.exit(f"{g['slug']}: a sentence in allow= speaks about us without a 'not': {s!r}")
