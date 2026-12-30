"""Review fixtures simulate a vote to exercise mapping, without grading any draft."""

import json
import math
import unittest
from copy import deepcopy
from typing import Any

from meshbrief import InvalidInput, blind, tally
from meshbrief.review import AXES, PREFERENCES

DRAFTS = {
    "writer-oak": "Create a 3D scene of a lane bending around a market.",
    "writer-elm": "Create a 3D scene of a straight lane leading into the market.",
    "writer-ash": "Create a 3D market with a stepped lane and footbridge.",
    "writer-pear": "Create a 3D market intersected by two lanes.",
}


def fixture(size=2):
    names = list(DRAFTS)[:size]
    panel = blind("A lane through a market", {k: DRAFTS[k] for k in names})
    ballots = []
    for packet in panel["packets"]:
        pk = packet["packet_id"]
        slots = panel["key"][pk]
        best = next(k for k, v in slots.items() if v == names[0])
        rows = {
            slot: {
                **dict.fromkeys(AXES, 8.5 if slot == best else 7),
                "ready": True,
                "note": "Fixture for the bend in the lane.",
            }
            for slot in slots
        }
        ballots.append(
            {
                "packet_id": pk,
                "rows": rows,
                "pick": best,
                "shape": "tie",
                "space": best,
                "color": "tie",
                "idea": best,
            }
        )
    return panel, ballots


class PanelTests(unittest.TestCase):
    def test_anonymity_and_complete_rotations(self):
        for n in range(2, 5):
            with self.subTest(n=n):
                panel, _ = fixture(n)
                candidates = set(list(DRAFTS)[:n])
                self.assertEqual(len(panel["packets"]), n)
                for record in panel["packets"]:
                    self.assertEqual(set(record), {"packet_id", "brief", "drafts"})
                    self.assertFalse(any(name in json.dumps(record) for name in candidates))
                    mapping = panel["key"][record["packet_id"]]
                    self.assertEqual(set(mapping.values()), candidates)
                    for slot, name in mapping.items():
                        self.assertEqual(record["drafts"][slot], DRAFTS[name])
                for slot in "ABCD"[:n]:
                    self.assertEqual({m[slot] for m in panel["key"].values()}, candidates)

    def test_roundtrip_reports_the_winner_in_any_order(self):
        for size in (2, 3, 4):
            panel, votes = fixture(size)
            report = tally(panel["key"], votes[::-1])
            self.assertEqual(report["decision"], "writer-oak")
            self.assertEqual(report["briefs"], 1)
            self.assertEqual(report["readings"], size)
            self.assertEqual(set(report["preferences"]), set(PREFERENCES))
            self.assertEqual(report["preferences"]["color"], {"tie": size})
            self.assertEqual(report["results"]["writer-oak"]["means"]["fidelity"], 8.5)
            self.assertEqual(report["results"]["writer-elm"]["ready_votes"], size)

    def test_unresolved_disagreement(self):
        p, votes = fixture()
        for v in votes:
            v["pick"] = "A"
        self.assertEqual(tally(p["key"], votes)["decision"], "split")
        for v in votes:
            v["pick"] = "tie"
        self.assertEqual(tally(p["key"], votes)["decision"], "tie")
        for v in votes:
            for row in v["rows"].values():
                row["ready"] = False
            v["pick"] = "none"
        self.assertEqual(tally(p["key"], votes)["decision"], "none")

    def test_validate_eligibility(self):
        for pick, readies in [("B", ("A",)), ("tie", ("A",)), ("A", ()), ("none", ("A", "B"))]:
            p, ballots = fixture()
            ballots[0]["pick"] = pick
            for slot, row in ballots[0]["rows"].items():
                row["ready"] = slot in readies
            with self.subTest(pick=pick), self.assertRaises(InvalidInput):
                tally(p["key"], ballots)

    def test_refuse_ambiguous_names_or_text(self):
        drafts: Any
        for drafts in (
            {"a": "one"},
            {"a": "one", "b": " ONE "},
            {"Tie": "one", "b": "two"},
            {"One": "a", "one": "b"},
            {"a ": "one", "b": "two"},
            {"a": "same text", "b": "same   text"},
            {"a": "1", "b": "2", "c": "3", "d": "4", "e": "5"},
            [],
            None,
        ):
            with self.subTest(drafts=drafts), self.assertRaises(InvalidInput):
                blind("An object", drafts)

    def test_refuse_duplicate_or_mislabelled_votes(self):
        panel, ballots = fixture()
        votes: list[dict]
        for votes in (
            [],
            ballots[:1],
            [ballots[0]] * 2,
            [{}, {}],
            [{**ballots[0], "packet_id": "0" * 24}, ballots[1]],
        ):
            with self.assertRaises(InvalidInput):
                tally(panel["key"], votes)
        second = next(reversed(panel["key"]))
        panel["key"][second] = next(iter(panel["key"].values()))
        with self.assertRaises(InvalidInput):
            tally(panel["key"], ballots)

    def test_refuse_malformed_rows_and_preferences(self):
        p, v = fixture()
        for bad in [False, 0, -2, 8.3, "9", 10.5, math.inf, math.nan, None]:
            changed = deepcopy(v)
            changed[0]["rows"]["A"]["fidelity"] = bad
            with self.subTest(bad=bad), self.assertRaises(InvalidInput):
                tally(p["key"], changed)
        invalid: dict[str, Any]
        for invalid in (
            {"idea": "none"},
            {"color": "C"},
            {"rows": {}},
            {"space": {}},
            {"unknown": 0},
        ):
            with self.assertRaises(InvalidInput):
                tally(p["key"], [{**v[0], **invalid}, v[1]])
        for field, value in (("ready", 1), ("note", " "), ("note", None), ("note", "x" * 1201)):
            changed = deepcopy(v)
            changed[0]["rows"]["B"][field] = value
            with self.assertRaises(InvalidInput):
                tally(p["key"], changed)
