"""Advisory checks for explicit English requirements. Never rewrite the author's draft."""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field

from .scope import singular

_HEX = re.compile(r"#(?:[0-9a-f]{8}|[0-9a-f]{6}|[0-9a-f]{4}|[0-9a-f]{3})\b", re.I)
_LABEL = re.compile(
    r"\b(?:label(?:ed|led)?|read(?:ing|s)?|says?|text|sign|lettering|inscription|engraved|marked|spells?)\b"
    r"(?:\s+(?:to|is|as|must|should|read|say|exactly|with)){0,3}(?:\s*[:=])?\s*"
    r"""(?:["“]([^”"\n]{1,100})[”"]|['‘]([^’'\n]{1,100})[’'])""",
    re.I,
)
_COUNTS = {
    word: str(i)
    for i, word in enumerate(
        "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
    )
}
_UNITS = {
    "mm": "millimeter millimetre mm",
    "cm": "centimeter centimetre cm",
    "m": "meter metre m",
    "km": "kilometer kilometre km",
    "in": "inch inches",
    "ft": "foot feet ft",
    "px": "pixel px",
    "kg": "kilogram kg",
}
_ALIASES = {word: code for code, group in _UNITS.items() for word in group.split()}
_VALUE = re.compile(
    r"(?<![\w.])(?P<number>\d+(?:\.\d+)?|" + "|".join(_COUNTS) + r")"
    r"(?:(?:\s*[-‐‑])?\s*(?P<unit>" + "|".join(_ALIASES) + r")s?\b|(?P<inch>in)\b|\b)"
)
_WORD = re.compile(r"\s+([a-z]+(?:[-‐‑][a-z]+)*)\b")
_STOP = set(
    "a an the of from on in under over by with at into beside for to and or plus per each along "
    "are is near around above below across between behind through only while that which must".split()
)
_GROUND = re.compile(r"\b(?:(?:ground|street)[ -](?:floor|level)|at grade)\b")
_ACCESS = re.compile(
    r"\b(?:entrances?|entr(?:y|ies|yways?)|door(?:s|ways?)?|exits?|passages?|paths?|"
    r"aisles?|routes?|walkways?|corridors?|access|gateways?|ramps?)\b"
)
_CLEAR = re.compile(r"\b(?:clear|unobstructed|unblocked|open|accessible|free of obstructions)\b")
_BLOCKED = re.compile(r"\b(?:block|obstruct|clog|seal)(?:s|ing|ed)?\b")
_NEGATED = re.compile(
    r"\b(?:not|never|avoid|without|don['’]t|no|nothing|free of)\b(?:\s+\w+){0,3}\s+$"
)
_ROUTE = re.compile(
    r"\b(?:routes?|paths?|passages?|approaches|access|aisles?|entrances?|exits?|walkways?|"
    r"wheelchairs?|step[- ]free|without crossing|must (?:reach|connect|avoid)|clear of)\b"
)
_MECHANISM = re.compile(
    r"\b(?:folding|hinge[ds]?|pivots?|joints?|latch(?:es)?|levers?|locks|unfolds?)\b"
)
_REPLACE = re.compile(r"\b(?:replace|swap|exchange)\s+[^.!?;\n]{1,180}?\s+(?:with|for)\s+", re.I)
_CHANGE = re.compile(
    r"\b(?:change|reduce|increase|resize|move)\b[^.!?;\n]{0,80}?\bfrom\s+[^.!?;\n]{1,80}?\s+to\s+",
    re.I,
)
_CLAUSE = re.compile(r"(?<!\d)\.|\.(?!\d)|,(?!\s*all\b)|[;:!?\n]|\b(?:and|but|while|whereas)\b")
_POSITIONS = {
    "ground floor": _GROUND,
    "upper floor": re.compile(r"\b(?:(?:upper|top|second|third)[ -](?:floor|level)|upstairs)\b"),
    "left": re.compile(r"\bleft(?:-hand)?\b"),
    "right": re.compile(r"\bright(?:-hand)?\b"),
}
_EXCLUDED = re.compile(
    r"\b(?:no|without|exclude|excluding|omit|avoid|do not (?:add|include))\s+"
    r"(?:any\s+)?(people|humans?|figures?|passengers?|vehicles?|cars?|text|lettering|decals?|"
    r"logos?|signage|watermarks?|furniture|neon|trees?|boats?|crowds?)\b"
)
_ACROSS = re.compile(
    r"\b(?:across|in front of)\s+(?:the\s+)?(?:only\s+|sole\s+|entire\s+)?"
    r"(?:entrance|doorway|exit|path|aisle|route|passage|corridor)\b"
)


def _target(text: str) -> str:
    """Ignore a superseded value in common edit phrases when checking the revised draft."""
    return _CHANGE.sub("", _REPLACE.sub("", text))


def review_questions(brief: str) -> list[str]:
    """Separate reasoning tasks for the writer from literal discrepancies."""
    questions = []
    request = _target(brief).casefold()
    if _VALUE.search(request):
        questions.append(
            "Which part does each number describe? Check counts, units and totals against the brief."
        )
        dimensions = _quantities(_HEX.sub(" ", request)).dimensions
        if dimensions:
            questions.append(
                "Name the measured object next to each dimension. Check that a nearby feature "
                "has not inherited its size (" + ", ".join(sorted(dimensions)) + ")."
            )
    if _ROUTE.search(request):
        questions.append(
            "Trace each required route from start to finish. Name the side, opening or crossing "
            "that makes it possible. If it crosses a forbidden area, change the layout."
        )
    if _MECHANISM.search(request):
        questions.append(
            "Trace the moving parts through their travel. Check the pivot axes and how "
            "any lock engages and releases in the stated position."
        )
    if re.search(r"\b(?:closed|open|shut|empty|occupied|lit|unlit|transparent|opaque)\b", request):
        questions.append(
            "Match each requested state to its part. Check openings, contents and what is visible."
        )
    return questions


def _subject(text: str, pos: int, value: str) -> str:
    """Look for a nearby plural noun or a simple singular such as 'one chair'."""
    first = ""
    for _ in range(4):
        match = _WORD.match(text, pos)
        if not match or (word := match[1]) in _STOP or word in _COUNTS:
            break
        first = first or word
        noun = singular(word)
        if noun != word:
            return first if value == "1" else noun
        pos = match.end()
    return first if value == "1" else ""


@dataclass
class _Quantities:
    numbers: set[str] = field(default_factory=set)
    counts: dict[str, set[str]] = field(default_factory=lambda: defaultdict(set))
    dimensions: set[str] = field(default_factory=set)
    owners: dict[str, set[str]] = field(default_factory=lambda: defaultdict(set))


def _quantities(text: str) -> _Quantities:
    data = _Quantities()
    for match in _VALUE.finditer(text):
        token = match["number"]
        value = _COUNTS.get(token, token)
        if "." in value:
            value = value.rstrip("0").rstrip(".")
        data.numbers.add(value)
        if unit := match["unit"] or match["inch"]:
            measure = f"{value} {_ALIASES.get(unit, unit)}"
            data.dimensions.add(measure)
            # Match "an 8 m tower" and "the tower is 8 m tall".
            before = re.search(
                r"\b([a-z]+)\s+(?:is|stands|measures|measuring|at)\s+$",
                text[max(0, match.start() - 64) : match.start()],
            )
            after = re.match(
                r"[ -]+(?:(?:high|tall|wide|long|deep|thick)[ -]+)?([a-z]+)\b",
                text[match.end() : match.end() + 64],
            )
            for owner in (before, after):
                if owner and owner[1] not in _STOP:
                    data.owners[singular(owner[1])].add(measure)
        elif noun := _subject(text, match.end(), value):
            data.counts[noun].add(value)
    return data


def _placed_subjects(text: str) -> set[str]:
    # Include unnumbered parts when the brief ties them directly to a side or floor.
    names = re.findall(
        r"\b([a-z]{3,})\s+(?:(?:is|sits|stands|stays|remains)\s+)?"
        r"(?:on|at|to|along)\s+(?:the\s+)?(?:left|right|ground|upper|top)\b",
        text,
    )
    return {singular(noun) for noun in names if noun not in _STOP}


def _places(text: str, subjects: set[str]) -> dict[str, set[str]]:
    """Associate positions and counted subjects only within the same short clause."""
    places: dict[str, set[str]] = defaultdict(set)
    for clause in _CLAUSE.split(text):
        if len(clause) > 150:
            continue
        nouns = subjects.intersection(singular(w) for w in re.findall(r"[a-z]+", clause))
        if not nouns:
            continue
        locations = {name for name, pattern in _POSITIONS.items() if pattern.search(clause)}
        if not locations:
            continue
        counts = _quantities(clause).counts
        for noun in nouns:
            places[noun].update(locations)
            for count in counts.get(noun, set()):
                places[f"{noun}, count {count}"].update(locations)
    return places


def _position_flags(request: str, draft: str, subjects: set[str]) -> list[str]:
    subjects = subjects | _placed_subjects(request)
    if not subjects:
        return []
    wanted, found = _places(request, subjects), _places(draft, subjects)
    for noun in sorted(wanted.keys() & found.keys()):
        for pair in ({"ground floor", "upper floor"}, {"left", "right"}):
            original, current = wanted[noun] & pair, found[noun] & pair
            if len(original) == len(current) == 1 and original != current:
                return [
                    f"Check position ({noun}). The brief says {next(iter(original))} and the draft says {next(iter(current))}."
                ]
    return []


def _excluded_flags(request: str, draft: str) -> list[str]:
    excluded = set(_EXCLUDED.findall(request))
    if not excluded:
        return []
    if "vehicles" in excluded:
        excluded.update(("cars", "trucks", "vans", "buses", "motorcycles"))
    if "people" in excluded or "humans" in excluded:
        excluded.update(("people", "humans", "passengers", "pedestrians", "crowds"))
    for clause in re.split(r"[.;!?\n]|\bbut\b", draft):
        positive = re.split(
            r"\b(?:no|never|not|omit|exclude|excluding|avoid|without|free of|empty of|devoid of|clear of|keep out)\b",
            clause,
            maxsplit=1,
        )[0]
        for match in re.finditer(r"[a-z]+", positive):
            if match[0] in excluded and not positive.startswith("-free", match.end()):
                return [f"Check the exclusion of {match[0]} against the draft."]
    return []


def _access_flags(request: str, draft: str) -> list[str]:
    flags = []
    if _GROUND.search(request) and not _GROUND.search(draft):
        flags.append("Check which items must stay on the ground floor.")
    require_access = any(
        _ACCESS.search(clause)
        and (
            _CLEAR.search(clause)
            or any(_NEGATED.search(clause[: m.start()]) for m in _BLOCKED.finditer(clause))
        )
        for clause in re.split(r"[.!?;\n]", request)
    )
    if not require_access:
        return flags
    for clause in re.split(r"[.!?;\n]", draft):
        if not _ACCESS.search(clause):
            continue
        for conflict in (*_BLOCKED.finditer(clause), *_ACROSS.finditer(clause)):
            if not _NEGATED.search(clause[: conflict.start()]):
                flags.append("Check the requested access against a possible obstruction.")
                return flags
    if not _ACCESS.search(draft):
        flags.append("Check that the draft describes the requested access.")
    return flags


def literal_flags(brief: str, draft: str) -> list[str]:
    """Point out small, inspectable discrepancies. Flags are questions for the writer."""
    flags = []
    target = _target(brief)
    labels = [a or b for a, b in _LABEL.findall(target)]
    if any(not re.search(r"(?<!\w)" + re.escape(label) + r"(?!\w)", draft) for label in labels):
        flags.append("Check the exact quoted lettering, including capitalization.")
    request, result = target.casefold(), draft.casefold()
    colors = sorted(set(_HEX.findall(request)) - set(_HEX.findall(result)))
    if colors:
        flags.append("Check the missing literal color values: " + ", ".join(colors) + ".")
    request, result = (
        re.sub(r"\bwashing machines\b", "washers", _HEX.sub(" ", item))
        for item in (request, result)
    )
    expected, actual = _quantities(request), _quantities(result)
    missing = sorted(expected.numbers - actual.numbers)
    if missing:
        flags.append(
            "Check quantities or dimensions absent in this form: " + ", ".join(missing) + "."
        )
    changed = sorted(
        measure
        for measure in expected.dimensions - actual.dimensions
        if measure.split()[0] in actual.numbers
    )
    if changed:
        flags.append("Check the original units for " + ", ".join(changed) + ".")
    for part, required in expected.owners.items():
        if (
            required <= actual.dimensions
            and part in actual.owners
            and required.isdisjoint(actual.owners[part])
        ):
            flags.append(
                f"Check which measurement belongs to {part} ({', '.join(sorted(required))})."
            )
    for noun, wanted in expected.counts.items():
        if noun in actual.counts and wanted <= actual.numbers and not wanted <= actual.counts[noun]:
            flags.append(
                f"Check the {noun} count (requested {', '.join(sorted(wanted))}, "
                f"found {', '.join(sorted(actual.counts[noun]))})."
            )
    flags.extend(_position_flags(request, result, set(expected.counts)))
    flags.extend(_access_flags(request, result))
    flags.extend(_excluded_flags(request, result))
    return flags
