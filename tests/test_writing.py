"""Exercise the interfaces and design regressions, without judging prose quality."""

import json
import re
import unittest
from pathlib import Path
from typing import Any

from meshbrief import InvalidInput, finish, prepare, search
from meshbrief.library import LAYOUTS, catalog, color_hint

FIXTURES = Path(__file__).parent / "fixtures" / "briefs.json"


class LibraryTests(unittest.TestCase):
    def test_complete_library(self):
        data = catalog()
        studies, palettes = data["studies"], data["palettes"]
        self.assertEqual((len(studies), len(palettes)), (138, 132))
        self.assertEqual(len({row["id"] for row in studies + palettes}), len(studies + palettes))
        for row in studies + palettes:
            with self.subTest(code=row["id"]):
                self.assertRegex(row["id"], "^[a-z0-9-]+$")
                self.assertTrue(row["title"] and all(row["tags"]))
                self.assertEqual(len(set(row["tags"])), len(row["tags"]))
                if "kind" in row:
                    self.assertIn(row["kind"], ("object", "building", "scene"))
                    self.assertTrue(row["example"] and row["principle"])
                else:
                    self.assertEqual(len(row["colors"]), 4)
                    self.assertEqual(len(set(row["hex"])), 4)
                    self.assertIn(row["composition"], LAYOUTS)
                    for h in row["hex"]:
                        self.assertRegex(h, r"^#[A-F0-9]{6}$")
        self.assertEqual(len({r["family"] for r in palettes}), 12)
        self.assertEqual({r["composition"] for r in palettes}, set(LAYOUTS))

    def test_search_uses_ids_keywords_and_scope(self):
        self.assertEqual(search("floating island village")["items"][0]["id"], "island-settlement")
        self.assertEqual(search("floating island")["items"][0]["id"], "floating-underside")
        self.assertFalse(search("island-settlement", kind="object")["items"])
        self.assertEqual(search("P01", "palettes")["items"][0]["id"], "p01")
        self.assertTrue(search("ochre", "palettes")["items"])
        self.assertTrue(
            all(row["kind"] == "scene" for row in search("", "studies", "scene")["items"])
        )
        self.assertEqual(search("blorptostatic")["total"], 0)
        self.assertEqual(len(search(limit=1)["items"]), 1)

    def test_literal_palette_search_and_advisory_neighbors(self):
        exact = search("#85b9ca", "palettes", limit=1)["items"][0]
        self.assertEqual(exact["id"], "p113")
        self.assertTrue(exact["nearest"]["exact"])
        self.assertEqual(exact["nearest"]["distance"], 0.0)
        options = search("#844", "palettes", limit=12)["items"]
        self.assertEqual(options, search("#884444", "palettes", limit=12)["items"])
        distances = [r["nearest"]["distance"] for r in options]
        self.assertGreater(min(distances), 0)
        self.assertEqual(distances, sorted(distances))
        self.assertTrue(all(r["nearest"]["hex"] in r["hex"] for r in options))
        task = prepare("A lamp with #844 enamel.", palette=options[0]["id"])
        self.assertIn("#844", task["writer_input"])
        self.assertFalse(task["color"]["suggestions"])

    def test_results_are_independent(self):
        first = search("p01", "palettes")["items"][0]
        first["hex"][0] = "broken"
        self.assertNotIn("broken", search("p01", "palettes")["items"][0]["hex"])
        data = catalog()
        data["studies"][0]["tags"].clear()
        self.assertTrue(catalog()["studies"][0]["tags"])

    def test_detect_explicit_color_intent(self):
        for s in (
            "#e12",
            "#E1F1A3",
            "rgb(0,15,20)",
            "monochromatic",
            "clay render",
            "no neon",
            "retain the palette",
            "greybox",
            "keep existing colours",
            "unpainted",
            "avoid red",
            "black-and-white",
            "bronze",
            "oxblood",
            "warm ivory",
            "no added color",
        ):
            with self.subTest(brief=s):
                self.assertIsNotNone(color_hint(s))
        for s in ("a greenhouse", "an islander", "colorful", "the soundtrack", "a ghostly shadow"):
            self.assertIsNone(color_hint(s))


class PrepareTests(unittest.TestCase):
    def test_regression_briefs(self):
        cases = json.loads(FIXTURES.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(cases), 50)
        for case in cases:
            with self.subTest(brief=case["brief"]):
                r = prepare(case["brief"])
                self.assertEqual(r["scope"]["kind"], case["kind"])
                if "study" in case:
                    self.assertEqual(r["study_used"], case["study"])
                self.assertEqual(r["brief"], case["brief"])
                self.assertTrue(r["writer_input"].endswith(case["brief"]))

    def test_agent_controls_scope_even_when_confident(self):
        for kind in ("building", "object", "scene"):
            r = prepare("A village on a floating island", kind=kind)
            self.assertEqual(r["scope"]["kind"], kind)
            self.assertEqual(r["scope"]["group"], kind == "scene")

    def test_group_and_exclusions(self):
        r = prepare("A floating village with 14 houses, no water, boats or docks.")
        self.assertTrue(r["scope"]["group"])
        self.assertEqual(r["study_used"], "island-settlement")
        self.assertNotIn("shore-platform", str(r["studies"]))
        self.assertFalse(prepare("A castle with three towers")["scope"]["group"])
        self.assertFalse(prepare("A city racing game")["scope"]["group"])
        self.assertTrue(prepare("A terrace of no more than 5 houses")["scope"]["group"])

    def test_finish_material_is_not_the_subject(self):
        for brief in (
            "A hillside museum made of glass",
            "A tower built from clockwork",
            "A pavilion constructed from glass",
        ):
            self.assertEqual(prepare(brief)["scope"]["kind"], "building")

    def test_unknown_brief_has_no_forced_template(self):
        r = prepare("An inexplicable presence, highly detailed")
        self.assertEqual(r["scope"]["kind"], "open")
        self.assertIsNone(r["study_used"])
        self.assertFalse(r["color"]["suggestions"])
        self.assertTrue(r["warnings"])

    def test_compact_default_avoids_example_and_palette_anchoring(self):
        brief = "A floating island village with many houses."
        light = prepare(brief)
        full = prepare(brief, references=True)
        self.assertEqual(light["writer_input"], full["writer_input"])
        study = full["studies"][0]
        self.assertIn(study["principle"], light["writer_input"])
        self.assertNotIn(study["example"], json.dumps(light))
        self.assertNotIn("hex", light["color"]["suggestions"][0])
        self.assertNotIn("example", light["studies"][0])
        self.assertEqual(light["color"]["strategy"], "agent")
        self.assertNotIn(full["color"]["suggestions"][0]["colors"][0], light["writer_input"])
        self.assertGreater(len(json.dumps(full)), len(json.dumps(light)))

    def test_direct_explore_and_off(self):
        brief = "A city skyline at night."
        direct = prepare(brief, mode="direct")
        self.assertFalse(direct["studies"])
        self.assertFalse(direct["color"]["suggestions"])
        self.assertEqual(direct["color"]["strategy"], "off")
        loose = prepare(brief, mode="explore")
        self.assertIsNone(loose["study_used"])
        self.assertNotIn("Optional design move", loose["writer_input"])
        off = prepare(brief, palette="off", study="off")
        self.assertFalse(off["studies"])
        self.assertFalse(off["color"]["suggestions"])
        self.assertNotIn("Relate colors", off["writer_input"])

    def test_pins_and_color_override(self):
        r = prepare("A teapot", study="clear-grip", palette="p01", mode="explore")
        self.assertEqual(r["color"]["strategy"], "pinned")
        self.assertEqual(r["study_used"], "clear-grip")
        self.assertIn("misty celadon", r["writer_input"])
        for brief in (
            "A red teapot",
            "An unpainted teapot",
            "A teapot, no blue.",
            "A #efee22 teapot",
        ):
            with self.subTest(brief=brief):
                r = prepare(brief, palette="p01")
                self.assertFalse(r["color"]["suggestions"])
                self.assertTrue(r["warnings"])
                self.assertEqual(r["color"]["strategy"], "brief")
                self.assertNotIn("misty celadon", r["writer_input"])

    def test_revision_is_surgical(self):
        original = "Create a 3D scene of a village with twelve clay houses."
        r = prepare("Put a window in the bakery.", draft=original, keep="The roof profiles.")
        self.assertEqual(r["mode"], "revision")
        self.assertEqual(r["scope"]["kind"], "scene")
        self.assertIn(original, r["writer_input"])
        self.assertIn("The roof profiles.", r["writer_input"])
        self.assertIsNone(r["study_used"])
        self.assertFalse(r["color"]["suggestions"])

    def test_repeatability_and_variation(self):
        a = prepare("A city at night")
        self.assertEqual(prepare(a["brief"]), a)
        b = prepare(a["brief"], variation=1)
        self.assertNotEqual(a["studies"][0]["id"], b["studies"][0]["id"])
        self.assertNotEqual(a["id"], b["id"])
        self.assertTrue(re.fullmatch("[0-9a-f]{20}", a["id"]))

    def test_incompatible_arguments(self):
        opts: dict[str, Any]
        for opts in (
            {"study": "not-a-study"},
            {"palette": "unknown"},
            {"study": "clear-grip", "kind": "building"},
            {"keep": "shape"},
            {"draft": "Existing", "palette": "p01"},
            {"mode": "direct", "study": "clear-grip"},
            {"variation": True},
            {"variation": 10000},
            {"kind": []},
            {"mode": "unlisted"},
            {"references": "false"},
        ):
            with self.subTest(opts=opts), self.assertRaises(InvalidInput):
                prepare("A castle", **opts)


class FinishTests(unittest.TestCase):
    def test_swapped_counts_do_not_cancel_each_other_out(self):
        for brief, wrong, right in (
            ("Six washers and two dryers.", "Two washers, six dryers.", "2 dryers, 6 washers."),
            (
                "6 windows and 2 doors.",
                "6 doors and 2 windows.",
                "Two oak doors and six tall windows.",
            ),
            (
                "Twelve benches, four tables.",
                "12 tables with 4 benches.",
                "4 tables and 12 benches.",
            ),
            ("One shelf, 3 chairs.", "Three shelves and one chair.", "One shelf and three chairs."),
        ):
            with self.subTest(brief=brief):
                draft = "Create a 3D scene. " + wrong
                result = finish(brief, draft)
                self.assertEqual(draft, result["prompt"])
                self.assertEqual(sum("count" in f for f in result["flags"]), 2)
                self.assertFalse(finish(brief, right)["flags"])

    def test_counts_per_side_and_unnumbered_locations(self):
        brief = "Three windows on the left, two windows on the right."
        bad = "Two windows on the left and three windows on the right."
        self.assertIn("position", str(finish(brief, bad)["flags"]))
        good = "Two windows on the right wall and three windows on the left."
        self.assertFalse(finish(brief, good)["flags"])
        moved = finish("A ticket window on the right.", "The window on the left is open.")
        self.assertIn("position", str(moved["flags"]))

    def test_exact_sign_on_edits_and_alternate_introductions(self):
        for brief in (
            'Change the sign to "TIDE".',
            'Only visible text: "TIDE".',
            "Change the lettering to read “TIDE”.",
            "The sign must say 'TIDE'.",
        ):
            with self.subTest(brief=brief):
                self.assertIn("lettering", str(finish(brief, "A sign reads TIDELINE.")["flags"]))
                self.assertFalse(finish(brief, "A sign reads TIDE.")["flags"])
        self.assertFalse(finish('A sign reading "Mabel’s Tea".', "Show “Mabel’s Tea”.")["flags"])

    def test_distinguish_original_units(self):
        brief = "A 6 m ramp with a 2 cm lip."
        for draft in ("A 6 cm ramp with a 2 m lip.", "Make a 6 m ramp and a 2 mm lip."):
            with self.subTest(draft=draft):
                self.assertIn("units", str(finish(brief, draft)["flags"]))
        for draft in ("A six-metre ramp and a 2 cm lip.", "A 6.0m ramp with a two-centimeter lip."):
            with self.subTest(draft=draft):
                self.assertFalse(finish(brief, draft)["flags"])

    def test_floor_and_access(self):
        brief = "Six washing machines on the ground floor. Keep the entrance clear."
        flags = finish(brief, "Six washers on the top floor block the only entrance.")["flags"]
        self.assertIn("ground floor", str(flags))
        self.assertIn("obstruction", str(flags))
        for detail in (
            "Leave the doorway unobstructed.",
            "Avoid blocking the entrance.",
            "Nothing obstructs the entrance.",
            "Do not block the only door.",
            "Place the machines without blocking the exit.",
        ):
            draft = "Place 6 washers at ground level. " + detail
            with self.subTest(detail=detail):
                self.assertFalse(finish(brief, draft)["flags"])
        self.assertFalse(finish("Seal the door.", "A sealed door.")["flags"])
        self.assertIn("access", str(finish("Leave the path clear.", "Build a tall desk.")["flags"]))

    def test_keep_is_independent_of_the_requested_change(self):
        edit = "Change the door to copper."
        keep = '6 washers and 2 dryers. Keep the doorway clear. A sign reads "BAY 07".'
        wrong = "Create a 3D room with 2 washers and 6 dryers blocking the copper door."
        self.assertFalse(finish(edit, wrong)["flags"])
        flags = finish(edit, wrong, keep=keep)["flags"]
        for marker in ("washer", "dryer", "access", "lettering"):
            self.assertIn(marker, str(flags))
        right = 'Create a 3D room with 6 washers, 2 dryers, a clear copper doorway and "BAY 07".'
        self.assertFalse(finish(edit, right, keep=keep)["flags"])
        self.assertEqual(finish(edit, wrong, keep=edit), finish(edit, wrong))

    def test_replacement_retires_only_the_old_requirements(self):
        edit = "Replace the two ticket machines with one red vending machine."
        keep = 'Three benches on the left wall. No people. A sign reads "TIDE".'
        ok = 'One red vending machine. Three benches along the left wall. A sign reads "TIDE".'
        self.assertFalse(finish(edit, ok, keep=keep)["flags"])
        rejected = ok.replace("left", "right") + " Two people sit there."
        flags = finish(edit, rejected, keep=keep)["flags"]
        self.assertIn("position", str(flags))
        self.assertIn("exclusion", str(flags))
        self.assertNotIn("position", str(finish(edit, ok, keep=keep)["flags"]))
        self.assertFalse(
            finish("Reduce the count from 6 chairs to 3 chairs.", "Three chairs.")["flags"]
        )
        self.assertFalse(finish("Replace #ff0000 with #008800.", "Use #008800.")["flags"])
        self.assertIn(
            "#008800", str(finish("Replace #ff0000 with #008800.", "Use #ff0000.")["flags"])
        )

    def test_counted_objects_must_stay_in_place(self):
        brief = "Keep six washers, all on the ground floor, and a clear path to the door."
        wrong = "Six washers upstairs. A bench on the ground floor. A cabinet across the only path."
        flags = finish(brief, wrong)["flags"]
        self.assertIn("position", str(flags))
        self.assertIn("obstruction", str(flags))
        right = "Place six washers on the ground floor. Keep the doorway clear. A bench upstairs."
        self.assertFalse(finish(brief, right)["flags"])

    def test_assign_measurements_to_their_owners(self):
        brief = "An 8 m tower and a 3 m bridge."
        for wrong in (
            "A 3 m tower and an 8 m bridge.",
            "The bridge is 8 m long. The tower stands 3 m tall.",
        ):
            with self.subTest(draft=wrong):
                flags = finish(brief, wrong)["flags"]
                self.assertIn("bridge", str(flags))
                self.assertIn("tower", str(flags))
        self.assertFalse(finish(brief, "A three-metre bridge under an eight-meter tower.")["flags"])

    def test_exclusions_allow_negative_and_related_mentions(self):
        cases = (
            ("No passengers.", "Keep the depot empty of passengers."),
            ("Two vehicle bays, without vehicles.", "Two vehicle bays. No vehicles."),
            ("No people.", "Keep the coast free of people."),
            ("No signage.", "A signage-free facade."),
        )
        for brief, draft in cases:
            with self.subTest(brief=brief):
                self.assertFalse(finish(brief, draft)["flags"])
        self.assertIn("exclusion", str(finish("No people.", "Show two people.")["flags"]))
        self.assertIn("exclusion", str(finish("No vehicles.", "Three cars, no people.")["flags"]))
        self.assertIn("exclusion", str(finish("No people.", "Two passengers.")["flags"]))

    def test_route_and_count_guidance_is_targeted(self):
        brief = "Two tracks. A staff route to the pit must avoid both."
        task = prepare(brief)
        self.assertIn("Trace each required route", task["writer_input"])
        self.assertIn("Which part does each number", task["writer_input"])
        self.assertNotIn("Trace each required route", prepare("A teapot.")["writer_input"])
        direct = prepare(brief, mode="direct")
        self.assertNotIn("Trace each required route", direct["writer_input"])
        edit = prepare("Change the lighting.", draft="An old station.", keep=brief)
        self.assertIn("Trace each required route", edit["writer_input"])

    def test_prefix_once_and_lossless(self):
        s = "A kettle with an open handle.\nLeave space for a hand."
        result = finish("A kettle", s)
        self.assertTrue(result["added_prefix"])
        self.assertTrue(result["prompt"].endswith(s))
        again = finish("A kettle", result["prompt"])
        self.assertFalse(again["added_prefix"])
        self.assertEqual(result["id"], again["id"])
        self.assertEqual(result["prompt"], again["prompt"])
        self.assertNotIn("score", again)

    def test_already_framed(self):
        for draft in (
            "Model a teapot in 3D.",
            "Create a 3D model of a lighthouse.",
            "Build a three-tier 3D scene of a terraced town.",
            "Design a 3D lamp.",
            "Generate a 3-D asset of a shelf.",
            "Sculpt a stone face in 3D.",
        ):
            with self.subTest(draft=draft):
                self.assertEqual(finish("A thing", draft)["prompt"], draft)

    def test_literal_checks_are_advisory(self):
        b = 'Three 4.5m towers, trim #AB1234. The label reads "LIFT 7".'
        ok = "Create a 3D scene of 3 towers, each 4.5 m tall. Use #ab1234 trim and the sign LIFT 7."
        self.assertFalse(finish(b, ok)["flags"])
        r = finish(b, "Two low towers with an elevator sign.")
        self.assertEqual(len(r["flags"]), 3)
        self.assertIn("4.5", str(r["flags"]))
        self.assertIn("#ab1234", str(r["flags"]))
        self.assertTrue(finish("A stool", "Here is the draft. A stool.")["flags"])
        self.assertTrue(finish("A stove", "Generate an image of a stove.")["flags"])

    def test_no_tool_or_reasoning_markup(self):
        for raw in (
            "<analysis>hidden</analysis>",
            "<think>",
            "<|end|>",
            "<tool_call>",
            chr(96) * 3,
        ):
            with self.subTest(raw=raw), self.assertRaises(InvalidInput):
                finish("A stove", raw)
