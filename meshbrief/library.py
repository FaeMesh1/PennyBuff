"""Search the bundled design library. No downloads, embeddings or saved preferences."""

from __future__ import annotations

import json
import math
import re
from copy import deepcopy
from functools import cache, lru_cache
from importlib.resources import files

from .scope import KINDS, lead_text, positive, subject_text, words
from .validation import MAX_BRIEF, InvalidInput, choice, integer, text

# A lone broad style word should never summon an unrelated motif.
_GENERIC = frozenset(
    words(
        "building architecture fantasy game toy magical stylized realistic environment "
        "design 3d model detailed beautiful concept art style rendering shape prop "
        "scene exterior architectural low poly medieval colorful landmark "
        "multiple view light wind warm dark bright form scale asset space set miniature "
        "sole single playful work small compact iconic abstract metal wooden"
    )
)
# Exclude pairs that have led to plausible-looking but irrelevant precedents.
_WATER = frozenset(
    words(
        "ocean sea harbor shore oceanfront riverside boat islander sand beach marina dock water "
        "shoreline tidal tide coast coastal lake river canal lagoon estuary coral seaside bay yacht"
    )
)
_SHORE = {
    "tidal-entrance",
    "shore-platform",
    "tide-mark",
    "dry-bank",
    "coastal-boulevard",
    "two-freight-routes",
    "marsh-sightline",
    "waterfall-crossing",
    "watershed",
}
_COLOR = re.compile(
    r"#[0-9a-f]{3,8}\b|\b(?:rgb|hsl|oklch|cmyk)a?\s*\(|"
    r"\b(?:no (?:added )?colou?rs?|colou?rless|unpainted|uncolou?red|untextured|"
    r"gr[ae]yscale|monochrom(?:atic|e)|achromatic|clay (?:model|render)|"
    r"gr[ae]ybox|whitebox|wireframe|blockout|gray model|grey model|"
    r"(?:original|existing|same|specified|fixed|unchanged|provided|reference|exact) "
    r"(?:paint|palette|colou?rs?)|(?:keep|preserve|retain|match|without|avoid|no) "
    r"(?:the |its |all |new |any )?(?:palette|colou?rs?|pigment|paint|textures?|hues?)|"
    r"red|crimson|vermilion|pink|rose|magenta|fuchsia|scarlet|coral|maroon|burgundy|"
    r"blue|cyan|turquoise|teal|aqua|aquamarine|azure|navy|ultramarine|cobalt|indigo|"
    r"orange|peach|amber|ochre|ocher|yellow|gold|golden|brass|lemon|saffron|"
    r"green|olive|emerald|lime|viridian|chartreuse|mint|sage|jade|"
    r"violet|mauve|lilac|lavender|purple|plum|black|charcoal|white|ivory|gr[ae]y|"
    r"silver|bronze|copper|brown|rust|umber|beige|tan|cream|chocolate|sienna|terracotta|"
    r"sepia|taupe|pearl|neon|pastels?|pantone|two[- ]tone|duotone|"
    r"celadon|oxblood|slate blue|ecru|carmine|cerulean|"
    r"periwinkle|aubergine|raspberry|sapphire|verdigris|"
    r"blush|moss green|colou?r swatch|gr[ae]ys|"
    r"(?:no|avoid|without) (?:additional|other|bright|more) colou?rs?|"
    r"unshaded|textureless)\b",
    re.I,
)
_FAMILY = {
    "coast": "coastal port seaside marina ocean fishing bay lagoon",
    "heritage": "historic heritage shrine temple porcelain pavilion ink",
    "garden": "garden tropical floral orchard botanical jungle flower foliage",
    "land": "landscape mountain alpine field country nature countryside valley",
    "industry": "industrial factory tool metal machinery mechanical workshop engine",
    "orbit": "orbital futuristic spacecraft science fiction scifi spaceship spaceport",
    "city": "city street boulevard urban neon racing storefront train skyline night",
    "folk": "handmade craft house bakery ceramic village town cottage cozy textile",
    "deco": "deco luxury theater ornamental glamorous elegant",
    "myth": "mythic magical castle citadel floating fortress fantasy ruins enchanted",
    "pop": "toy playful bright bold vivid colorful graphic cartoon candy",
    "modern": "contemporary modern minimal building interior apartment concrete",
}
LAYOUTS = {
    "split": "Break the color at a change of material or plane.",
    "twin": "Give two broad surfaces distinct identities.",
    "seam": "Trace an actual joint or moving edge.",
    "depth": "Separate the layers through their response to light.",
    "quiet": "Let gloss and surface angle separate close values.",
    "rhythm": "Repeat a color in clusters with quieter intervals.",
    "reverse": "Distinguish exposed faces from recessed ones.",
    "layer": "Shift the balance of color across near and distant forms.",
    "inlay": "Keep the sharpest contrast on an inset edge.",
    "grain": "Show a contrast in finish through the light on each surface.",
    "echo": "Repeat a hue where two parts serve a related purpose.",
}


def color_hint(brief: str) -> str | None:
    """Conservative detector, never used to infer permission to replace a color."""
    m = _COLOR.search(brief)
    return m.group(0) if m else None


@cache
def _load(section: str) -> tuple[dict, ...]:
    # Callers never pass filenames here.
    filename = {"studies": "studies.json", "palettes": "palettes.json"}[section]
    rows = json.loads(files("meshbrief.data").joinpath(filename).read_text(encoding="utf-8"))
    if section == "palettes":
        for row in rows:
            row["application"] = LAYOUTS[row["composition"]]
    return tuple(rows)


def catalog() -> dict:
    """Independent copies for applications that implement their own selectors."""
    return {name: deepcopy(list(_load(name))) for name in ("studies", "palettes")}


def find(section: str, code: str) -> dict:
    if isinstance(code, str):
        for item in _load(section):
            if item["id"] == code:
                return deepcopy(item)
    raise InvalidInput(f"Unknown {section} ID. Use search to list available choices.")


@cache
def _index(section: str):
    result = []
    for rec in _load(section):
        # Singular and plural aliases must not count twice.
        unique: dict[tuple[str, ...], str] = {}
        for term in rec["tags"]:
            unique.setdefault(words(term), term)
        tags = {v: k for k, v in unique.items()}
        result.append((rec, tags))
    return result


@lru_cache(maxsize=768)
def _oklab(hexcode: str) -> tuple[float, float, float]:
    """Convert an opaque six-digit sRGB swatch to Oklab coordinates."""

    def linear(v):
        c = v / 255.0
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = (linear(x) for x in bytes.fromhex(hexcode[1:]))
    long = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    medium = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    short = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (
        0.2104542553 * long + 0.793617785 * medium - 0.0040720468 * short,
        1.9779984951 * long - 2.428592205 * medium + 0.4505937099 * short,
        0.0259040371 * long + 0.7827717662 * medium - 0.808675766 * short,
    )


def _nearest_palettes(query: str) -> list[dict]:
    """Find useful neighbors for an exact user color. Never substitute them in a brief."""
    digits = query[1:].upper()
    target = "#" + ("".join(v * 2 for v in digits) if len(digits) == 3 else digits)
    coords = _oklab(target)
    matches = []
    for row in _load("palettes"):
        distance, idx = min((math.dist(coords, _oklab(h)), i) for i, h in enumerate(row["hex"]))
        sample = row["hex"][idx]
        item = deepcopy(row)
        item["matched"] = [sample]
        item["nearest"] = {
            "query": target,
            "hex": sample,
            "name": row["colors"][idx],
            "distance": round(distance, 6),
            "exact": sample == target,
        }
        matches.append((distance, row["id"], item))
    return [item for _, _, item in sorted(matches)]


def _mood(row: dict, terms: set[str]) -> float:
    samples = [_oklab(h) for h in row["hex"]]
    avg_l = sum(lum for lum, _, _ in samples) / len(samples)
    avg_c = sum(math.hypot(a, b) for _, a, b in samples) / len(samples)
    value = 0.0
    if terms.intersection({"bright", "light", "airy", "sunlit", "pale"}):
        value += 2 * avg_l
    if terms.intersection({"dark", "moody", "gloomy", "midnight"}):
        value += 2 * (1 - avg_l)
    if terms.intersection(
        {"vivid", "vibrant", "saturated", "colourful", "colorful", "bold", "cheerful"}
    ):
        value += 12 * avg_c
    if terms.intersection({"quiet", "muted", "subdued", "dusty", "desaturated", "soft"}):
        value -= 12 * avg_c
    return value


def _rank(query: str, kind: str, section: str, *, browsing: bool = False) -> list[dict]:
    source = positive(query) if browsing else subject_text(query)
    subject_words = words(lead_text(source))
    head = subject_words[-1] if subject_words else ""
    seq = words(source)
    terms = set(seq)
    phrase = " " + " ".join(seq) + " "
    ranked = []
    for row, tags in _index(section):
        if section == "studies" and kind not in ("auto", "open", row["kind"]):
            continue
        if query and browsing and query.casefold() == row["id"]:
            return [dict(deepcopy(row), matched=[row["id"]])]
        # "Island" alone is weak evidence for water, especially when it floats.
        if (
            not browsing
            and row["id"] in _SHORE
            and not terms.intersection(_WATER | {"waterfall", "pier", "quay", "port", "stilt"})
        ):
            continue
        hits = [
            tag for tag, tokens in tags.items() if tokens and " " + " ".join(tokens) + " " in phrase
        ]
        strong = [tag for tag in hits if len(tags[tag]) > 1 or tags[tag][0] not in _GENERIC]
        score = sum(
            4 * len(tags[t]) if len(tags[t]) > 1 else (1.8 if t in strong else 0.4) for t in hits
        )
        if section == "studies":
            if browsing:
                title_terms = terms.intersection(words(row["title"]))
                score += len(title_terms)
                hits += sorted(title_terms - set(hits))
            elif not strong:
                continue
            else:
                if any(head in tags[t] for t in strong):
                    score += 3
                if row["id"] == "many-roofs":
                    if not terms.intersection(
                        {"village", "town", "hamlet", "settlement", "cluster", "rooftop"}
                    ) and not re.search(r"\b(?:houses|buildings|cottages|dwellings)\b", source):
                        continue
                    score += 2
                if row["id"] == "desert-settlement" and not terms.intersection(
                    {"desert", "oasis", "farm", "drought", "rural", "pasture", "homestead"}
                ):
                    continue
                if (
                    row["id"] in {"body-and-seat", "drawer-clearance"}
                    and "lamp" in terms
                    and set(strong) <= {"desk", "table"}
                ):
                    continue
                if row["id"] == "island-settlement":
                    if not terms.intersection(
                        {
                            "village",
                            "town",
                            "hamlet",
                            "settlement",
                            "building",
                            "house",
                            "home",
                            "dwelling",
                            "hut",
                            "cottage",
                        }
                    ):
                        continue
                    score += 4
                if row["id"] == "railway-storefront" and not terms.intersection(
                    {"shop", "store", "storefront", "stall", "vendor", "kiosk"}
                ):
                    continue
        else:
            family = sorted(terms.intersection(words(_FAMILY[row["family"]])))
            if row["family"] == "coast" and "floating" in terms and not terms.intersection(_WATER):
                continue
            score += min(2.5, 1.1 * len(family))
            hits += sorted(set(family) - set(hits))
            if browsing:
                for token in sorted(
                    terms.intersection(
                        words(" ".join(row["colors"] + [row["family"], row["composition"]]))
                    )
                ):
                    score += 1.5
                    if token not in hits:
                        hits.append(token)
            score += _mood(row, terms)
        if not hits and query:
            continue
        ranked.append((-score, row["id"], dict(deepcopy(row), matched=hits)))
    return [match for _, _, match in sorted(ranked)]


def search(query: str = "", section: str = "studies", kind: str = "auto", limit: int = 6) -> dict:
    """Find design moves or palette families. Search does not alter the active brief."""
    query = text(query, "query", MAX_BRIEF, optional=True)
    choice(section, "section", ("studies", "palettes"))
    choice(kind, "kind", KINDS)
    integer(limit, "limit", 1, 24)
    if section == "palettes" and re.fullmatch(r"#[A-Fa-f0-9]{3}(?:[A-Fa-f0-9]{3})?", query):
        options = _nearest_palettes(query)
    else:
        options = _rank(query, kind, section, browsing=True)
    return {"section": section, "total": len(options), "items": options[:limit]}


def suggestions(brief: str, kind: str, section: str, setting: str, variation: int) -> list[dict]:
    if setting == "off":
        return []
    if setting != "auto":
        card = find(section, setting)
        if section == "studies" and kind not in ("open", card["kind"]):
            raise InvalidInput("The study is for another scope. Choose its scope or another study.")
        return [dict(card, matched=["pinned"])]
    if kind == "open":
        return []
    options = _rank(brief, kind, section)
    if not options:
        return []
    # Rotate only through the best-supported candidates, with a stable first choice.
    candidates = options[:6]
    pos = variation % len(candidates)
    return (candidates[pos:] + candidates[:pos])[:3]
