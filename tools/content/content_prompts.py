"""One base prompt + a category block + a difficulty variable (docs/STIL-REHBERI.md §4).

The pipeline only *writes* prompts; it never calls an image service. The prompts go
to whichever tool the artist uses, and the PNGs come back into the source package.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from pixel_coloring.importer.pipeline import plan_grid
from pixel_coloring.importer.quality import DIFFICULTY_BY_TIER

TEMPLATE = Path(__file__).resolve().parent / "templates/base-prompt.txt"

# Difficulty variable: how much happens in the picture (Çok Kolay: 1–2 big objects; Uzman: rich scene).
COMPOSITION = {
    1: "one or two large objects on a plain, single-color background; no small parts at all.",
    2: "one main subject with two or three large supporting shapes and a simple two-tone background.",
    3: "a main subject in a simple scene with a few supporting elements and a clear ground line.",
    4: "a small scene: main subject plus three to five secondary elements and two background layers.",
    5: "a scene with several elements, a layered background and some medium-sized details.",
    6: "a detailed scene with many elements and a clear foreground, middle ground and background.",
    7: "a rich, full scene with many details across the whole frame, still built from flat color areas.",
}

# Words that must never appear in a subject line: they ask for protected or real-person content.
FORBIDDEN_SUBJECT_WORDS = ("logo", "brand", "trademark", "portrait of", "celebrity", "in the style of",
                           "disney", "pixar", "marvel", "pokemon", "nintendo", "fifa", "uefa", "nba")


def subject_problems(subject: str) -> list[str]:
    lowered = subject.lower()
    return [word for word in FORBIDDEN_SUBJECT_WORDS if word in lowered]


def render(package, item, template: str | None = None) -> str:
    template = template if template is not None else TEMPLATE.read_text(encoding="utf-8")
    width, height, colors = plan_grid(item.tier, 0.5)
    if item.grid:
        width, height = item.grid
    if item.colors:
        colors = item.colors
    block = package.prompt_block.strip() or "No extra category rules."
    text = template.format(
        category=package.category, subject=item.subject or item.titles.get("en") or item.titles.get("tr"),
        difficulty=DIFFICULTY_BY_TIER[item.tier], tier=item.tier, composition=COMPOSITION[item.tier],
        width=width, height=height, colors=colors, category_block=block,
    )
    return text.strip() + "\n"


def write_prompts(package, out_dir: Path) -> list[tuple[str, str]]:
    """Write ``<id>.txt`` for every item; returns ``(id, sha256)`` so notes can cite the prompt."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for item in package.items:
        text = render(package, item)
        (out_dir / f"{item.id}.txt").write_text(text, encoding="utf-8")
        written.append((item.id, hashlib.sha256(text.encode("utf-8")).hexdigest()))
    return written
