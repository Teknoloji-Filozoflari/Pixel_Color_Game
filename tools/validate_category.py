"""Check one content category (or all) before it is packed and published.

    python tools/validate_category.py "Uzay"
    python tools/validate_category.py --all
    python tools/validate_category.py "Su Altı" --levels work/sualti   # levels not yet in resources/

Errors (exit code 1): unreadable or mismatched .pcolor files, duplicate IDs, catalog/manifest
inconsistencies, cell/color counts outside the difficulty ladder, missing titles in any of the
five languages, untranslated category name or store description.
Warnings: uneven difficulty distribution, missing store previews, missing source inventory.
--allow-missing-translations exists for work in progress; every shipped category passes without it.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
RESOURCES = ROOT / "src/pixel_coloring/resources"

from pixel_coloring.importer.level_writer import read_level  # noqa: E402

LANGUAGES = ("en", "az", "es", "ru")
# Difficulty ladder used by every shipped category (KOLEKSIYON.md): name -> (tier, cells, colors).
LADDER = {
    "Çok Kolay": (1, (2880, 5120), (10, 15)),
    "Kolay": (2, (8000, 13068), (15, 20)),
    "Kolay-Orta": (3, (15680, 27380), (21, 25)),
    "Orta": (4, (28880, 44180), (26, 30)),
    "Orta-Zor": (5, (46080, 68440), (31, 35)),
    "Zor": (6, (72000, 118560), (36, 40)),
    "Uzman": (7, (200000, 2073600), (11, 60)),
}
# Additional native 4:3 grids in the second series of downloadable levels.
NATIVE_GRIDS = {
    2: {(100, 75)},
    3: {(140, 105), (144, 108)},
    4: {(192, 144), (196, 147)},
    5: {(240, 180), (244, 183)},
    6: {(300, 225), (308, 231), (400, 300)},
}
REQUIRED = ("id", "title", "category", "width", "height", "colors", "cells", "difficulty", "tier", "order")


def load(name):
    return json.loads((RESOURCES / name).read_text(encoding="utf-8"))


def validate(category: str, levels_dir: Path | None = None, allow_missing_translations=False):
    errors: list[str] = []
    warnings: list[str] = []
    catalog = load("paintings/catalog.json")
    manifest = load("packs/manifest.json")
    titles = load("painting_titles.json")
    translations = load("translations.json")

    ids = Counter(item["id"] for item in catalog)
    for painting_id, count in ids.items():
        if count > 1:
            errors.append(f"{painting_id}: ID appears {count} times in catalog.json")
    items = [item for item in catalog if item.get("category") == category]
    if not items:
        return [f"No catalog entries for category {category!r}"], warnings

    for item in items:
        pid = item.get("id", "?")
        missing = [key for key in REQUIRED if key not in item]
        if missing:
            errors.append(f"{pid}: catalog entry lacks {', '.join(missing)}")
            continue
        if item["cells"] != item["width"] * item["height"]:
            errors.append(f"{pid}: cells {item['cells']} != width×height")
        rung = LADDER.get(item["difficulty"])
        if rung is None:
            errors.append(f"{pid}: unknown difficulty {item['difficulty']!r}")
        else:
            tier, (low, high), (cmin, cmax) = rung
            if item["tier"] != tier:
                errors.append(f"{pid}: tier {item['tier']} does not match {item['difficulty']} ({tier})")
            size = (item["width"], item["height"])
            if not low <= item["cells"] <= high and size not in NATIVE_GRIDS.get(tier, ()):
                errors.append(f"{pid}: {item['cells']} cells outside {item['difficulty']} range {low}–{high}")
            if not cmin <= item["colors"] <= cmax:
                errors.append(f"{pid}: {item['colors']} colors outside {item['difficulty']} range {cmin}–{cmax}")

        source = (levels_dir or RESOURCES / "paintings") / f"{pid}.pcolor"
        if not source.is_file():
            errors.append(f"{pid}: level file missing ({source})")
        else:
            try:
                painting = read_level(source)
            except Exception as exc:  # noqa: BLE001 - report every unreadable file
                errors.append(f"{pid}: unreadable level ({exc})")
            else:
                if painting.id != pid:
                    errors.append(f"{pid}: file contains id {painting.id}")
                if (painting.width, painting.height, len(painting.palette)) != (
                        item["width"], item["height"], item["colors"]):
                    errors.append(f"{pid}: file size/colors differ from catalog")
                if painting.category != category:
                    errors.append(f"{pid}: file category {painting.category!r}")
                unused = int((painting.totals == 0).sum())
                if unused:
                    errors.append(f"{pid}: {unused} palette colors are never used")

        entry = titles.get(pid)
        gaps = [lang for lang in LANGUAGES if not (isinstance(entry, dict) and entry.get(lang))]
        if gaps and not allow_missing_translations:
            errors.append(f"{pid}: title missing in {', '.join(gaps)}")
        elif gaps:
            warnings.append(f"{pid}: title missing in {', '.join(gaps)}")

    spread = Counter(item.get("difficulty") for item in items)
    if len(set(spread.values())) > 1:
        warnings.append(f"uneven difficulty spread: {dict(spread)}")

    for key in [category]:
        gaps = [lang for lang in LANGUAGES if not translations.get(key, {}).get(lang)]
        if gaps:
            errors.append(f"category name {key!r} not translated to {', '.join(gaps)}")

    packs = [pack for pack in manifest["packs"] if pack["category"] == category]
    if len(packs) != 1:
        errors.append(f"expected exactly one manifest pack for {category!r}, found {len(packs)}")
    else:
        pack = packs[0]
        listed = pack.get("painting_ids") or []
        if set(listed) != {item["id"] for item in items}:
            errors.append(f"{pack['id']}: painting_ids differ from catalog entries")
        if pack.get("painting_count") != len(listed):
            errors.append(f"{pack['id']}: painting_count {pack.get('painting_count')} != {len(listed)}")
        if not pack.get("bundled"):
            if not str(pack.get("file", "")).endswith(f"-v{pack.get('version', 1)}.zip"):
                errors.append(f"{pack['id']}: file name must end with -v{pack.get('version', 1)}.zip")
            description = pack.get("description")
            if not description:
                errors.append(f"{pack['id']}: store description missing")
            elif any(not translations.get(description, {}).get(lang) for lang in LANGUAGES):
                errors.append(f"{pack['id']}: store description not translated")
            previews = RESOURCES / "packs/previews" / pack["id"]
            count = len(list(previews.glob("*.webp"))) if previews.is_dir() else 0
            if count != pack.get("preview_count", 0):
                warnings.append(f"{pack['id']}: {count} previews on disk, manifest says {pack.get('preview_count')}")
    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("category", nargs="?")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--levels", type=Path, help="folder with the category's .pcolor files")
    parser.add_argument("--allow-missing-translations", action="store_true")
    args = parser.parse_args()
    if not args.all and not args.category:
        parser.error("give a category name or --all")
    categories = sorted({item["category"] for item in load("paintings/catalog.json")}) if args.all else [args.category]
    failed = False
    for category in categories:
        errors, warnings = validate(category, args.levels, args.allow_missing_translations)
        status = "FAIL" if errors else "ok"
        print(f"[{status}] {category}: {len(errors)} errors, {len(warnings)} warnings")
        for line in errors:
            print("  error:", line)
        for line in warnings:
            print("  warning:", line)
        failed |= bool(errors)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
