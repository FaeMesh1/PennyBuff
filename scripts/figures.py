"""Rebuild the README score plots with Python 3.11+ and the standard library."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from html import escape
from pathlib import Path
from statistics import mean

DOCS = Path(__file__).resolve().parents[1] / "docs"
SERIES = (
    ("DeepSeek V4.1 Flash-1214 High", "flash_high"),
    ("DeepSeek V4.1 Flash-1214 Max", "flash_max"),
    ("GPT-6.2 Sol High", "sol_high"),
    ("GPT-6.3 Astra Max", "astra_max"),
)
# Final preference counts in the two independent head-to-head reviews.
# These counts never enter the eight-way score calculation.
PAIRS = {"High": (26, 4, 10), "Max": (14, 11, 15)}


@dataclass(frozen=True)
class Theme:
    ink: str
    gray: str
    accent: str
    rule: str
    tint: str
    paper: str
    neutral: str


LIGHT = Theme("#112F37", "#536774", "#00786F", "#D9E4E5", "#E3F6F1", "#FFFFFF", "#E9AB1C")
DARK = Theme("#EBF6F7", "#AFBFCB", "#54E4CA", "#33464F", "#103A39", "#0D1117", "#FFD260")


class Drawing:
    """Small vocabulary shared by the two kinds of plot."""

    def __init__(self, title: str, w: int, h: int):
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img">',
            f"<title>{escape(title)}</title>",
            '<g font-family="Arial, Helvetica, sans-serif">',
        ]

    def label(
        self,
        x: float,
        y: float,
        body: str,
        size: float,
        fill: str,
        anchor: str = "start",
        bold: bool = False,
    ) -> None:
        self.parts.append(
            f'<text x="{x:.2f}" y="{y + size * 0.345:.2f}" text-anchor="{anchor}" '
            f'font-size="{size}" font-weight="{700 if bold else 400}" '
            f'fill="{fill}">{escape(body)}</text>'
        )

    def box(self, x: float, y: float, w: float, h: float, fill: str, radius: float = 0) -> None:
        self.parts.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'rx="{radius}" fill="{fill}"/>'
        )

    def dot(self, x: float, y: float, fill: str, stroke: str) -> None:
        self.parts.append(
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="2.6"/>'
        )

    def svg(self) -> str:
        return "\n".join([*self.parts, "</g>", "</svg>", ""])


def averages() -> dict[str, float]:
    with (DOCS / "scores.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 40 or len({r["id"] for r in rows}) != 40:
        raise ValueError("Expected the 40 distinct briefs in the eight-way review.")
    return {
        col: mean(float(r[col]) for r in rows)
        for col in rows[0]
        if col.endswith(("_direct", "_pennybuff", "_reference"))
    }


def scores(data: dict[str, float], narrow: bool, t: Theme) -> str:
    width, height = (360, 404) if narrow else (840, 304)
    x0, x1 = (19, 341) if narrow else (307, 744)
    chart = Drawing("Mean English prompt scores out of 10 across 40 briefs", width, height)
    chart.dot(15, 17, t.paper, t.gray)
    chart.label(29, 17, "Direct", 15, t.gray)
    chart.dot(110, 17, t.accent, t.accent)
    chart.label(124, 17, "With PennyBuff", 15, t.accent, bold=True)
    if not narrow:
        chart.label(796, 17, "Gain", 14, t.gray, "middle", True)

    def axis(score: float) -> float:
        if not 7 <= score <= 10:
            raise ValueError("Expand the visible score range to include this value.")
        return x0 + (x1 - x0) * (score - 7) / 3

    for n in range(7):
        value = 7 + n / 2
        x = axis(value)
        if not narrow:
            chart.box(x - 0.5, 37, 1, 249, t.rule)
        chart.label(x, height - 14 if narrow else 17, f"{value:g}", 13, t.gray, "middle")
    for index, (label, key) in enumerate(SERIES):
        active = key == "flash_max"
        y = 85 + 85 * index if narrow else 61 + 66 * index
        if active:
            chart.box(1, y - (47 if narrow else 26), width - 2, 81 if narrow else 61, t.tint, 10)
        ref = key == "astra_max"
        direct = data[key + ("_reference" if ref else "_direct")]
        x = axis(direct)
        chart.label(
            9 if narrow else 10,
            y - 29 if narrow else y + 5,
            label,
            15 if narrow else 16,
            t.ink,
            bold=active,
        )
        if not ref:
            assisted = data[key + "_pennybuff"]
            end = axis(assisted)
            chart.label(
                350 if narrow else 796,
                y - 29 if narrow else y + 5,
                f"+{assisted - direct:.2f}",
                15 if narrow else 17,
                t.accent,
                "end" if narrow else "middle",
                True,
            )
        chart.box(x0, y - 1, x1 - x0, 2, t.rule, 1)
        if narrow:
            for n in range(7):
                chart.box(axis(7 + n / 2) - 0.75, y - 3.5, 1.5, 7, t.rule, 0.75)
        if not ref:
            chart.box(x, y - 2, end - x, 4, t.accent, 2)
            chart.dot(end, y, t.accent, t.accent)
            chart.label(
                end, y + 19, f"{assisted:.2f}", 15 if narrow else 16, t.accent, "middle", True
            )
        chart.dot(x, y, t.tint if active else t.paper, t.gray)
        chart.label(x, y + 19, f"{direct:.2f}", 15 if narrow else 16, t.gray, "middle", True)
    return chart.svg()


def votes(level: str, narrow: bool, t: Theme) -> str:
    a, b, c = PAIRS[level]
    if a + b + c != 40:
        raise ValueError("Expected 40 pairwise judgments.")
    w = 360 if narrow else 840
    chart = Drawing(f"GPT-6.3 Astra {level} · 40 head-to-head decisions", w, 85 if narrow else 82)
    for i in range(40):
        step = (w - 8) / 40
        fill = t.accent if i < a else t.neutral if i < a + b else t.gray
        chart.box(4 + step * i, 7, step - (2 if narrow else 3), 23, fill, 2.5)
    counts = (
        ("PennyBuff wins", a, t.accent),
        ("No winner", b, t.neutral),
        ("Direct wins", c, t.gray),
    )
    for i, (label, num, mark) in enumerate(counts):
        x = (0.179, 0.525, 0.841)[i] * w
        if narrow:
            chart.label(x, 49, str(num), 18, t.ink, "middle", True)
            chart.box(x - len(label) * 3.13 - 9, 65, 6, 6, mark, 2)
            chart.label(x + 4, 68, label, 12.5, t.ink, "middle")
        else:
            chart.box(x - 75, 51, 10, 10, mark, 3)
            chart.label(x - 56, 56, f"{num}  {label}", 17, t.ink, bold=True)
    return chart.svg()


def figures() -> dict[str, str]:
    data = averages()
    drawings = {}
    for narrow in (False, True):
        for theme in (LIGHT, DARK):
            suffix = ("-narrow" if narrow else "") + ("-dark" if theme == DARK else "") + ".svg"
            drawings["scores" + suffix] = scores(data, narrow, theme)
            for level in PAIRS:
                drawings["astra-" + level.lower() + suffix] = votes(level, narrow, theme)
    return drawings


if __name__ == "__main__":
    for name, svg in figures().items():
        (DOCS / "assets" / name).write_text(svg, encoding="utf-8", newline="\n")
