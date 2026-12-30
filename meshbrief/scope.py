"""Conservative English subject hints. The writer can override every guess."""

import re
from dataclasses import dataclass

from .validation import choice

KINDS = ("auto", "object", "building", "scene")

_SCENE = """village town city cityscape street neighborhood neighbourhood district hamlet settlement
skyline metropolis township plaza alley crossroads complex campus market square boulevard airport
interchange park landscape environment streetscape scene countryside riverfront archipelago harbor
harbour waterfront townscape outpost railway raceway circuit racetrack arena festival alleyway
marketplace valley canyon grotto interior bedroom bathroom kitchen courtyard garden room forest
wedding path trail orchard farm campsite cavern wilderness downtown intersection fairground beach
swamp battlefield bayou marina meadow woodland habitat cave marsh bazaar subway kingdom port
piazza level dungeon glade island citycenter dockyard portscape
site canal streetmarket parkland lakeside seafront wetland marshland lake coast dock
river coastland dune delta fair""".split()
_BUILDING = """building house home villa cabin temple church cathedral chapel shop store tower
skyscraper cottage lighthouse apartment barn windmill mill fortress castle hall monastery
shrine mosque citadel palace keep boathouse station greenhouse hotel library theater theatre
factory inn bakery warehouse museum pavilion kiosk cafe restaurant storefront garage shed
shelter bridge residence bungalow office observatory hut gatehouse amphitheater
pergola rotunda dome gate facade blacksmith courthouse manor hangar terminal cinema
school depot teahouse mansion pagoda fort workshop watchtower clocktower bookstore
diner bathhouse laboratory clinic firehouse conservatory brewery arch farmhouse bookshop
lodge watermill belfry townhouse duplex forge pub tavern chapelhouse""".split()
_OBJECT = """object prop artifact item tool teapot pot pan vase kettle mug cup pitcher glass
lantern lamp chair stool sofa table cabinet dresser drawer wardrobe shelf bookshelf watch
clock radio camera phone instrument clockwork drill motor compass switch device figurine
sculpture statue toy mask helmet shuttle vehicle locomotive tram train airplane aircraft
car truck ship boat sailboat tugboat spacecraft van bicycle motorcycle drone robot mech
character creature dragon pedestal ring box bottle bowl plate tray axe hammer sword bow
backpack garment boot shoe bench chest telescope wheel key automaton pendant
lighter flashlight kit chess chessboard chesspiece book coin coinage bus
medallion container cannon desk fountain sign mailbox briefcase grip typewriter windchime
submarine satellite stylus necklace suitcase lock mechanism bracket thermometer paperweight
atomizer flask airship motorbike cart glider engine violin gear chandelier cuff bracelet
statuette globe wheelchair die earring fan projector""".split()

_INDEX = {
    w: k
    for k, items in (("object", _OBJECT), ("building", _BUILDING), ("scene", _SCENE))
    for w in items
}
_PLURALS = {
    "cities": "city",
    "villages": "village",
    "shelves": "shelf",
    "leaves": "leaf",
    "houses": "house",
    "churches": "church",
    "bridges": "bridge",
    "buses": "bus",
    "clusters": "cluster",
    "facades": "facade",
    "glasses": "glass",
    "cases": "case",
    "boxes": "box",
    "watches": "watch",
    "benches": "bench",
    "axes": "axe",
}
_NEGATIVE = re.compile(
    r"\b(?:no(?!\s+(?:more|fewer|less)\s+than)|avoid|without|exclude|excluding|omit|"
    r"remove|never|do not add|don't add)\b[^.;,!\n]*?"
    r"(?=\b(?:but|instead|with|include|add|except|featuring)\b|[.;,!\n]|$)"
)
_TOKENS = re.compile(r"[a-z0-9]+")
_SURROUNDINGS = re.compile(
    r"\b(?:depicting|resembling|engraved with|carved with|painted with|illustrating|showing a picture of|"
    r"in the shape of|shaped like|patterned with|against|in front of|inspired by|overlooking|"
    r"with a view of|in the background|in the distance|decorated with|facing)\b"
)
_RELATION = re.compile(
    r"\b(?:next to|beside|across from|opposite|between|adjacent to|alongside|connected to)\b"
)
_DETAIL = re.compile(
    r"[,.;]|\b(?:with|on|by|in|at|near|under|within|for|beside|against|surrounded by|"
    r"through|along|above|below|featuring|overlooking|facing|made of|made from|built from|"
    r"built of|constructed from|clad in|finished in)\b"
)
_PLURAL_BUILDINGS = re.compile(
    r"\b(?:buildings|houses|dwellings|cottages|cabins|towers|shops|temples|homes|huts|"
    r"stalls|lighthouses|windmills|villages|warehouses|pavilions|tents|bakeries)\b"
)
_DISTRICT = re.compile(
    r"\b(?:village|hamlet|town|settlement|district|neighborhood|neighbourhood|street scene|"
    r"streetscape|cityscape|residential block|campus|city block|skyline|city|metropolis)\b"
)
_COUNT = re.compile(
    r"\b(?:[2-9]|\d{2,}|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|dozen|"
    r"several|many|numerous|multiple|cluster of|group of|row of|collection of|set of)\b"
    r"(?:\s+[a-z]+){0,4}\s+(?:buildings|houses|dwellings|huts|shops|homes|cabins|cottages|temples)\b"
)


@dataclass(frozen=True)
class Scope:
    kind: str
    reason: str
    assembly: bool = False


def positive(brief: str) -> str:
    """Remove common exclusions for matching only. Never change the user's text."""
    s = brief.casefold().replace("ç", "c").replace("é", "e").replace("’", "'").replace("-", " ")
    return " ".join(_NEGATIVE.sub(" ", s).split())


def subject_text(brief: str) -> str:
    """A motif painted on an object or visible in the distance is usually secondary."""
    s = positive(brief)
    before = _SURROUNDINGS.split(s, 1)[0]
    return before.strip() or s


def lead_text(subject: str) -> str:
    return _DETAIL.split(subject, 1)[0].strip()


def singular(w: str) -> str:
    if w in _PLURALS:
        return _PLURALS[w]
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us", "is", "ous", "as")):
        return w[:-1]
    return w


def words(s: str) -> tuple[str, ...]:
    return tuple(singular(t) for t in _TOKENS.findall(s.casefold()))


def infer_scope(brief: str, kind: str = "auto") -> Scope:
    choice(kind, "kind", KINDS)
    subject = subject_text(brief)
    lead = lead_text(subject)
    nouns = [w for w in words(lead) if w in _INDEX]
    all_nouns = [w for w in words(subject) if w in _INDEX]
    if not nouns:
        nouns = all_nouns
    head = nouns[-1] if nouns else None
    # Look for multiple buildings, without assuming a castle's towers are separate buildings.
    grouped = bool(
        _COUNT.search(subject)
        or _PLURAL_BUILDINGS.search(lead)
        or (
            _DISTRICT.search(lead)
            and not re.search(r"\b(?:race|circuit|racing|raceway|racetrack|track)\b", lead)
        )
    )
    if kind != "auto":
        return Scope(kind, "Selected explicitly.", kind == "scene" and grouped)
    if not subject:
        return Scope("open", "No clear subject. The agent can choose the scope.")
    if re.search(
        r"\b(?:toy|figurine|model kit|snow globe|souvenir|paperweight|sculpture of)\b", lead
    ) and not re.search(r"\btoy (?:shop|store|factory)\b", lead):
        return Scope("object", "A physical object frames the subject.")
    if re.search(r"\b(?:interior|indoors|inside|street view|living room)\b", lead) or re.match(
        r"^(?:a |the )?(?:view |scene )?(?:from )?(?:inside|within)\b", subject
    ):
        if not re.search(r"\b(?:cutaway|dollhouse|removable roof)\b", subject):
            return Scope("scene", "The brief describes a space from within.")
    if _COUNT.search(subject):
        return Scope("scene", "The brief calls for a group of buildings.", True)
    if _RELATION.search(subject) and len(all_nouns) >= 2:
        return Scope("scene", "The placement of separate subjects matters.", grouped)
    if _PLURAL_BUILDINGS.search(lead) and not re.search(
        r"\b(?:castle|palace|fortress|keep)\b", lead
    ):
        return Scope("scene", "The brief describes multiple structures.", True)
    if re.search(
        r"\b(?:racing game|race track|town square|street corner|city block|railway platform|cluster of|sky island|floating island)\b$",
        lead,
    ):
        return Scope("scene", "A place or route is the subject.", grouped)
    if head:
        target = _INDEX[head]
        return Scope(target, f"The main subject suggests {head}.", target == "scene" and grouped)
    if re.search(r"\b(?:diorama|island|village|landscape)\b", subject):
        return Scope("scene", "The brief suggests a complete setting.", grouped)
    return Scope("open", "No confident match. Leave scale to the writer.")
