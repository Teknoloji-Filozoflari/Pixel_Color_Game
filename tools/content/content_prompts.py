"""One base prompt + a category block + a difficulty variable (docs/STIL-REHBERI.md §4).

The pipeline only *writes* prompts; it never calls an image service. The prompts go
to whichever tool the artist uses, and the PNGs come back into the source package.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from pixel_coloring.importer.pipeline import plan_grid
from pixel_coloring.importer.quality import DIFFICULTY_BY_TIER

TEMPLATE = Path(__file__).resolve().parent / "templates/base-prompt.txt"

# Difficulty variable: how much happens in the picture (Çok Kolay: 1–2 big objects; Uzman: rich scene).
COMPOSITION = {
    1: "one big object filling most of the frame on a plain single-color background that contrasts strongly "
       "with it; bold shapes, no thin lines, no tiny dots or marks, no small parts at all. "
       "It must read clearly as a small icon.",
    2: "one main subject filling most of the frame with two or three large supporting shapes and a simple "
       "two-tone background; bold shapes, no thin lines or tiny details.",
    3: "a main subject in a simple scene with a few supporting elements and a clear ground line.",
    4: "a small scene: main subject plus three to five secondary elements and two background layers.",
    5: "a scene around one main subject with a few supporting elements, a layered background and some "
       "medium-sized details.",
    6: "a detailed full-frame scene around one main subject or one place, with a clear foreground, middle "
       "ground and background; the detail belongs to that subject and its own setting, not to extra "
       "separate subjects.",
    7: "a wallpaper-quality, full-frame scene built around one main subject or one single place, rich in "
       "detail across the whole frame from its own setting: sky, landscape, architecture, textures and "
       "patterns. At most two or three kinds of supporting elements, one moment and one season. No collage, "
       "panels, split views, timelines or everything-at-once scenes; still built from flat color areas.",
}

# Words that must never appear in a subject line: they ask for protected or real-person content.
FORBIDDEN_SUBJECT_WORDS = ("logo", "brand", "trademark", "portrait of", "celebrity", "in the style of",
                           "disney", "pixar", "marvel", "pokemon", "nintendo", "fifa", "uefa", "nba")


def subject_problems(subject: str) -> list[str]:
    lowered = subject.lower()
    return [word for word in FORBIDDEN_SUBJECT_WORDS if word in lowered]


# One picture, one subject: crowded "everything at once" subjects make muddy pictures at any tier.
SCOPE_PATTERNS = (
    r"\bfinale\b", r"\bgrand (scene|panorama|finale)\b", r"\bcombining\b", r"\bcollage\b",
    r"\bof every kind\b", r"\bfrom everywhere\b",
    r"\bevery (friend|character|region|level|kind|color|flower)\b", r"\ball the friends\b",
    r"\bdozens of\b", r"\bfour (panels|parts|skies)\b", r"\bfour seasons\b", r"\bfrom spring to winter\b",
    r"\bin one (landscape|scene|mountain panorama)\b", r"\bfrom many (lands|countries|cultures)\b",
)

# Tiers 1-2 end up around 70x55 and 120x90 cells: thin, tiny, faint or far things vanish there.
LEGIBILITY_PATTERNS = (
    r"\bmany\b", r"\bthin\b", r"\bfaint\b", r"\btiny\b", r"\bdozens\b",
    r"\bfar (away|over)\b", r"\bdistant\b", r"\bmist rising\b", r"\btexture\b",
)
LEGIBLE_TIERS = (1, 2)

ASPECTS = {"4:3": 4 / 3, "5:4": 5 / 4, "3:2": 3 / 2, "16:10": 16 / 10, "16:9": 16 / 9}
MIN_ARTWORK_WIDTH = 1448

# Tiers 1-6 keep a centered subject with a margin; tier 7 is a wallpaper that fills the frame.
FRAMING = ("Keep the main subject large, centered and entirely inside the frame, with breathing space on every "
           "side (about 6 percent margin). Simple, readable silhouette that stays recognizable at {width}x{height}.")
WALLPAPER_FRAMING = ("The scene fills the frame edge to edge like a wallpaper; the main subject stays large and "
                     "clearly readable at {width}x{height}.")
BACKGROUND = " Background calmer and less detailed than the subject."
WALLPAPER_BACKGROUND = " The setting is detailed across the whole frame, calmer in contrast than the main subject."


def _matches(patterns, text: str) -> list[str]:
    return [pattern for pattern in patterns if re.search(pattern, text, re.IGNORECASE)]


def subject_scope_problems(subject: str) -> list[str]:
    return _matches(SCOPE_PATTERNS, subject)


def subject_legibility_problems(subject: str, tier: int) -> list[str]:
    return _matches(LEGIBILITY_PATTERNS, subject) if tier in LEGIBLE_TIERS else []


def output_size(width: int, height: int) -> tuple[str, int, int]:
    """Aspect wording and artwork size for a grid: the artwork must have the grid's own shape."""
    long_side, short_side = max(width, height), min(width, height)
    name = min(ASPECTS, key=lambda key: abs(ASPECTS[key] - long_side / short_side))
    orientation = "portrait" if height > width else "landscape"
    if width >= MIN_ARTWORK_WIDTH:
        return f"{orientation} {name}", width, height
    ratio = ASPECTS[name] if width >= height else 1 / ASPECTS[name]
    return f"{orientation} {name}", MIN_ARTWORK_WIDTH, round(MIN_ARTWORK_WIDTH / ratio)


def render(package, item, template: str | None = None) -> str:
    template = template if template is not None else TEMPLATE.read_text(encoding="utf-8")
    width, height, colors = plan_grid(item.tier, 0.5)
    if item.grid:
        width, height = item.grid
    if item.colors:
        colors = item.colors
    aspect, px_width, px_height = output_size(width, height)
    block = package.prompt_block.strip() or "No extra category rules."
    text = template.format(
        category=package.category, subject=item.subject or item.titles.get("en") or item.titles.get("tr"),
        difficulty=DIFFICULTY_BY_TIER[item.tier], tier=item.tier, composition=COMPOSITION[item.tier],
        width=width, height=height, colors=colors, category_block=block,
        aspect=aspect, px_width=px_width, px_height=px_height,
        framing=(WALLPAPER_FRAMING if item.tier == 7 else FRAMING).format(width=width, height=height),
        background=WALLPAPER_BACKGROUND if item.tier == 7 else BACKGROUND,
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
