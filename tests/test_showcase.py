"""Keep the gallery, prompt archive and benchmark charts tied to their sources."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import unittest
from pathlib import Path
from statistics import mean
from urllib.parse import urlsplit
from xml.etree import ElementTree

from examples import replay
from meshbrief import finish, prepare, search
from scripts import distribute, figures

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


def records(name: str) -> list[dict[str, str]]:
    with (DOCS / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def anchors(text: str) -> set[str]:
    """Our linked headings use simple GitHub fragments."""
    headings = re.findall(r"^#{1,6} (.+)$", text, re.MULTILINE)
    result = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
    result.update(re.findall(r'<a (?:name|id)="([^"]+)"', text))
    return result


class ShowcaseTests(unittest.TestCase):
    def test_chinese_page_shares_gallery_and_original_english_prompts(self) -> None:
        en = (ROOT / "README.md").read_text(encoding="utf-8")
        zh = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")
        self.assertIn(distribute.LANGUAGE_LINK, en)
        self.assertIn('href="README.md"', zh)
        for pattern in (
            r"```text\n((?:Use Blender\.|Create a )[^`]+)\n```",
            r"docs/assets/[\w-]+\.(?:webp|jpg|blend\?raw=1)",
            r"docs/assets/scores[\w-]*\.svg",
        ):
            with self.subTest(pattern=pattern):
                originals = re.findall(pattern, en)
                self.assertTrue(originals)
                self.assertCountEqual(re.findall(pattern, zh), originals)
        self.assertIn("downloads/pennybuff.zip?raw=1", zh)

    def test_shipyard_request_matches_the_download(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        feature = readme.split("\n## Inside PennyBuff\n")[0]
        intro, scene = feature.split("**Input:**")
        self.assertEqual(intro.count("**DeepSeek V4.1 Flash-1214 Max**"), 1)
        self.assertIn("English 3D modeling prompt in chat", intro)
        self.assertIn("wrote these prompts with **PennyBuff**", intro)
        self.assertIn("separate Blender session", intro)
        self.assertNotRegex(intro.lower(), "100%|no follow-up|one[- ]shot|one round")
        self.assertNotIn("recommended", intro.lower())
        brief, result = scene.split("**Final work:**")
        notes = (DOCS / "shipyard.md").read_text(encoding="utf-8")
        self.assertIn("> " + brief.split(" *(Translated")[0].strip(), notes)
        self.assertLess(result.index("shipyard.webp"), result.index("<details>"))
        request = (DOCS / "shipyard-request.txt").read_text(encoding="utf-8").strip()
        self.assertTrue(request.startswith("Use Blender.\n\n"))
        self.assertEqual(len(request.removeprefix("Use Blender.\n\n").split()), 448)
        self.assertIn("docs/shipyard-request.txt?raw=1", result)
        (shown,) = re.findall(r"```text\n(.+?)\n```", result, re.DOTALL)
        self.assertEqual(re.sub(r"(?<!\n)\n(?!\n)", " ", shown), request)
        self.assertIn("one fluke finished in blue and the other still bare truss.", request)

    def test_shipyard_motion_has_still_alternatives(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for name in ("shipyard", "shipyard-lookup", "shipyard-palette"):
            with self.subTest(name=name):
                path = f"docs/assets/{name}"
                self.assertEqual(readme.count(f'src="{path}.webp"'), 1)
                self.assertIn(
                    f'media="(prefers-reduced-motion: reduce)" srcset="{path}-still.webp"',
                    readme,
                )
                self.assertIn(b"ANIM", (ROOT / f"{path}.webp").read_bytes()[:64])
                self.assertNotIn(b"ANIM", (ROOT / f"{path}-still.webp").read_bytes()[:64])

    def test_shipyard_lookup_examples(self) -> None:
        notes = (DOCS / "shipyard.md").read_text(encoding="utf-8")
        examples = notes.split("### Find a study")[1].split("### Check a color")[0]
        briefs = re.findall(r'agent\.py prepare "(.+?)" --kind scene', examples)
        advice = re.findall(r"^> (.+)$", examples, re.MULTILINE)
        for brief, study, quote in zip(
            briefs, ["construction-horizon", "two-freight-routes"], advice, strict=True
        ):
            task = prepare(brief, kind="scene")
            self.assertEqual(task["study_used"], study)
            self.assertIn(quote, task["writer_input"])
        palette = search("#1561B7", "palettes", limit=1)["items"][0]
        self.assertEqual(palette["id"], "p117")
        self.assertEqual(palette["hex"][2], "#1561B7")
        for color in palette["hex"]:
            self.assertIn(color, notes)
        request = "Use #1561B7 for the armor."
        draft = "Create a 3D model of a mechanical whale with blue armor."
        self.assertEqual(
            finish(request, draft)["flags"], ["Check the missing literal color values: #1561b7."]
        )
        self.assertFalse(finish(request, draft.replace("blue", "#1561B7"))["flags"])

    def test_each_original_input_is_followed_only_by_its_render(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        gallery = readme.split("\n## More scenes\n")[1].split("\n## The prompts\n")[0]
        entries = gallery.split("**Input:**")[1:]
        self.assertEqual(len(entries), 4)
        for block, (brief, expected) in zip(
            entries,
            [
                ("I want a seaside town built on the skeleton of a giant whale.", ["whalebone"]),
                (
                    "A toy railway that spirals up a stack of blueberry pancakes.",
                    ["blueberry-express"],
                ),
                (
                    "An expedition crossing a mountain range made entirely of folded paper.",
                    ["paper-pass"],
                ),
                (
                    "A tiny walking greenhouse carried by a mechanical snail.",
                    ["greenhouse", "raindrop"],
                ),
            ],
            strict=True,
        ):
            with self.subTest(brief=brief):
                request, result = block.split("**Final work:**")
                self.assertEqual(request.strip(), brief + "<br>")
                self.assertEqual(re.findall(r"docs/assets/([\w-]+)\.jpg", result), expected)
                text = re.sub(r"!\[.*?\]\(.*?\)|<[^>]+>", "", result)
                self.assertFalse(text.strip())

    def test_prompts_review_scenes_and_setup_follow_the_gallery(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        parts = re.split(r"^## (.+)\n", readme, flags=re.MULTILINE)
        self.assertEqual(
            parts[1::2],
            [
                "Inside PennyBuff",
                "More scenes",
                "The prompts",
                "Blind review",
                "Blender files",
                "Try it",
                "What it costs",
            ],
        )
        sections = dict(zip(parts[1::2], parts[2::2], strict=True))
        prompts, review = sections["The prompts"], sections["Blind review"]
        blender, setup = sections["Blender files"], sections["Try it"]
        self.assertIn("GPT-6.3 Astra High served as the judge", review)
        self.assertIn("anonymous", review)
        self.assertIn("**Max** is the recommended reasoning setting", setup)
        self.assertEqual(review.count("<picture>"), 3)
        self.assertLess(review.index("astra-high.svg"), review.index("astra-max.svg"))
        self.assertIn("Use Blender.", blender)
        self.assertEqual(blender.count(".blend?raw=1"), 4)
        self.assertEqual(prompts.count("<details>"), 4)

    def test_prompt_text_and_unassisted_answers_match_the_archive(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        archive = (DOCS / "flash-max.md").read_text(encoding="utf-8")
        gallery, rest = readme.split("\n## More scenes\n")[1].split("\n## The prompts\n", 1)
        briefs = re.findall(r"^\*\*Input:\*\* (.+)<br>$", gallery, re.MULTILINE)
        panels = re.findall(
            r"<details>\n(.+?)\n</details>", rest.split("\n## Blind review")[0], re.DOTALL
        )
        self.assertEqual(len(panels), 4)
        for index, (asset, words, brief_id) in enumerate(
            [
                ("whalebone", 431, ""),
                ("blueberry-express", 305, ""),
                ("paper-pass", 277, "37"),
                ("greenhouse", 459, "11"),
            ]
        ):
            with self.subTest(asset=asset):
                self.assertIn(f"docs/assets/{asset}.blend?raw=1", rest)
                prompts = re.findall(r"```text\n(.+?)\n```", panels[index], flags=re.DOTALL)
                self.assertEqual(len(prompts), 2 if brief_id else 1)
                self.assertEqual(len(prompts[0].split()), words)
                if brief_id:
                    pair = archive.split(f"\n## {brief_id}\n")[1].split("\n## ")[0]
                    self.assertIn(f"> {briefs[index]}\n", pair)
                    entries = re.findall(
                        r"</summary>\n\n(.+?)\n\n</details>", pair, flags=re.DOTALL
                    )
                    self.assertEqual(
                        [p.split() for p in prompts], [p.split() for p in entries[::-1]]
                    )

    def test_prompt_archive_and_usage_stay_in_sync(self) -> None:
        page = (DOCS / "flash-max.md").read_text(encoding="utf-8")
        panels = re.split(r"^## (\d{2})\n", page, flags=re.MULTILINE)
        scores = records("scores.csv")
        usage = records("flash-usage.csv")
        self.assertEqual(len(usage), 80)
        self.assertEqual(len(scores), 40)
        self.assertEqual(panels[1::2], [f"{i:02}" for i in range(1, 41)])
        for i, row in enumerate(scores):
            self.assertEqual(row["id"], panels[2 * i + 1])
            content = panels[2 * i + 2]
            self.assertTrue(content.startswith("\n> "))
            entries = re.findall(
                r"<summary>(.*?)</summary>\n\n(.*?)\n\n</details>", content, re.DOTALL
            )
            self.assertEqual(len(entries), 2)
            for j, (label, prompt) in enumerate(entries):
                condition, title = (("direct", "Direct"), ("pennybuff", "With PennyBuff"))[j]
                stats = usage[2 * i + j]
                self.assertEqual((stats["id"], stats["condition"]), (row["id"], condition))
                self.assertEqual(len(prompt.split()), int(stats["words"]))
                self.assertGreater(int(stats["api_calls"]), 0)
                number = float(row["flash_max_" + condition])
                self.assertEqual(label, f"{title} · {number:.2f}/10 · {len(prompt.split())} words")

    def test_replay_uses_the_archived_prompts_and_original_inputs(self) -> None:
        archive = json.loads((DOCS / "gallery.json").read_text(encoding="utf-8"))
        self.assertEqual(archive["writer"], "DeepSeek V4.1 Flash-1214 Max")
        self.assertEqual(archive["pennybuff_version"], "0.1.0")
        scenes = archive["scenes"]
        self.assertEqual(
            list(scenes), ["whalebone", "blueberry-express", "paper-pass", "greenhouse"]
        )
        self.assertEqual(
            [item["study_used"] for item in scenes.values()],
            ["many-roofs", None, "valley-bend", "lever-travel"],
        )
        readme = (ROOT / "README.md").read_text(encoding="utf-8").split("\n## More scenes\n")[1]
        inputs = re.findall(r"^\*\*Input:\*\* (.+)<br>$", readme, re.MULTILINE)
        prompts = re.findall(r"\x60{3}text\n(.+?)\n\x60{3}", readme, re.DOTALL)
        for (name, row), brief, shown in zip(
            scenes.items(), inputs, [prompts[i] for i in (0, 1, 2, 4)], strict=True
        ):
            with self.subTest(scene=name):
                self.assertEqual(row["prepare"]["brief"], brief)
                self.assertEqual(row["prompt"].split(), shown.split())
                self.assertIn(row["prompt"], replay.replay(name, row))
        comparison = readme.split("| Source | Exact wording |")[1].split("\n\n")[0]
        quotes = re.findall("“([^”]+)”", comparison)
        self.assertEqual(len(quotes), 3)
        self.assertIn(quotes[0], " ".join(prompts[3].split()))
        self.assertIn(quotes[1], scenes["paper-pass"]["writer_input"])
        self.assertIn(quotes[2], scenes["paper-pass"]["prompt"])

    def test_scores_use_one_panel(self) -> None:
        data = figures.averages()
        for key, expected in (
            ("flash_high_direct", "7.50"),
            ("flash_high_pennybuff", "8.43"),
            ("flash_max_direct", "7.81"),
            ("flash_max_pennybuff", "9.00"),
            ("sol_high_direct", "8.62"),
            ("sol_high_pennybuff", "9.06"),
            ("astra_max_reference", "9.66"),
        ):
            self.assertEqual(f"{data[key]:.2f}", expected)
        direct = data["flash_max_direct"]
        gain = data["flash_max_pennybuff"] - direct
        self.assertEqual(f"{gain / (data['astra_max_reference'] - direct):.2%}", "64.37%")
        for kind, wins, before, after in (
            ("short", 19, "7.79", "9.06"),
            ("specific", 17, "7.82", "8.94"),
        ):
            rows = [r for r in records("scores.csv") if r["brief_type"] == kind]
            self.assertEqual(len(rows), 20)
            self.assertEqual(sum(r["flash_max_preference"] == "PennyBuff" for r in rows), wins)
            ready = [
                sum(int(r["flash_max_" + condition + "_ready"]) for r in rows)
                for condition in ("direct", "pennybuff")
            ]
            self.assertEqual(ready, [20, 20] if kind == "short" else [18, 17])
            for condition, expected in (("direct", before), ("pennybuff", after)):
                score = mean(float(r["flash_max_" + condition]) for r in rows)
                self.assertEqual(f"{score:.2f}", expected)

    def test_difficult_archived_briefs_prompt_specific_design_checks(self) -> None:
        archive = (DOCS / "flash-max.md").read_text(encoding="utf-8")
        for number, issue in (
            ("08", "pivot axes"),
            ("20", "4 m"),
            ("38", "Trace each required route"),
        ):
            with self.subTest(brief=number):
                pair = archive.split(f"\n## {number}\n")[1].split("\n## ")[0]
                brief = pair.splitlines()[1].removeprefix("> ")
                draft = re.findall(r"</summary>\n\n(.*?)\n\n</details>", pair, re.DOTALL)[1]
                self.assertIn(issue, prepare(brief)["writer_input"])
                result = finish(brief, draft)
                self.assertIn(issue, " ".join(result["checks"]))
                self.assertEqual(result["prompt"], draft)

    def test_published_charts_are_reproducible(self) -> None:
        self.assertEqual(figures.PAIRS, {"High": (26, 4, 10), "Max": (14, 11, 15)})
        charts = figures.figures()
        self.assertEqual(len(charts), 12)
        for name, source in charts.items():
            path = DOCS / "assets" / name
            self.assertIn(path.relative_to(ROOT).as_posix(), distribute.SOURCE)
            self.assertEqual(source, path.read_text(encoding="utf-8"), name)
            self.assertEqual(ElementTree.fromstring(source).tag, "{http://www.w3.org/2000/svg}svg")

    def test_artwork_is_pinned_and_the_skill_stays_small(self) -> None:
        for path, checksum in distribute.ART_SHA256.items():
            self.assertIn(path, distribute.SOURCE)
            self.assertEqual(path in distribute.SKILL, path == distribute.SKILL_IMAGE)
            raw = (ROOT / path).read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), checksum)
            self.assertEqual(distribute.safe_bytes(path, raw), raw)
            with self.assertRaises(ValueError):
                distribute.safe_bytes(path, raw + b"unreviewed")
            with self.assertRaises(ValueError):
                distribute.safe_bytes("unexpected.png", raw)

    def test_html_assets_and_link_fragments_exist_in_the_release(self) -> None:
        for name in distribute.SOURCE:
            if not name.endswith(".md"):
                continue
            page = ROOT / name
            source = page.read_text(encoding="utf-8")
            links = re.findall(r'\b(?:href|srcset|src)="([^"]+)"', source)
            links += re.findall(r"\]\(([^)]+)\)", source)
            for link in links:
                parsed = urlsplit(link)
                if parsed.scheme == "https":
                    continue
                with self.subTest(page=name, link=link):
                    self.assertFalse(parsed.scheme or parsed.netloc)
                    dest = (page.parent / parsed.path).resolve() if parsed.path else page
                    self.assertIn(dest.relative_to(ROOT).as_posix(), distribute.SOURCE)
                    self.assertTrue(dest.is_file())
                    if parsed.fragment:
                        self.assertIn(parsed.fragment, anchors(dest.read_text(encoding="utf-8")))
