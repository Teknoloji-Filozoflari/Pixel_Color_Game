"""Content pipeline: raw PNGs of one category -> checked, measured .pcolor levels.

    python tools/content/pipeline.py build packaging/sources/sualti            # convert + report
    python tools/content/pipeline.py build packaging/sources/sualti --install  # also add to the game
    python tools/content/pipeline.py check packaging/sources/sualti            # metadata only
    python tools/content/pipeline.py check packaging/sources/sualti --without-images   # plan stage
    python tools/content/pipeline.py prompts packaging/sources/sualti          # write image prompts

``build`` writes to ``work/content/<folder>/``: ``levels/*.pcolor``, ``catalog.json``,
``titles.json``, ``facts.json``, ``report.json``, ``report.md``, ``contact-sheet.png`` and
four store thumbnails in ``previews/``.
A level that misses its tier's quality gate is left out and listed in the report.
``--install`` copies passing levels into ``src/pixel_coloring/resources/`` (levels,
``catalog.json``, ``painting_titles.json``, ``artwork_facts.json``, store previews); it never touches the
store manifest. Steps and thresholds: docs/STIL-REHBERI.md.

Exit codes: 0 all passed, 1 metadata errors (nothing converted), 2 some levels rejected.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from content_meta import LANGUAGES, check_package, load_package, today  # noqa: E402
from content_prompts import (  # noqa: E402
    subject_legibility_problems,
    subject_problems,
    subject_scope_problems,
    write_prompts,
)
from content_report import contact_sheet, markdown_report, store_previews  # noqa: E402
from PIL import Image  # noqa: E402

from pixel_coloring.core.painting import Painting  # noqa: E402
from pixel_coloring.importer.image_importer import load_image  # noqa: E402
from pixel_coloring.importer.level_writer import read_level, write_level  # noqa: E402
from pixel_coloring.importer.pipeline import complexity, convert, plan_grid  # noqa: E402
from pixel_coloring.importer.quality import DIFFICULTY_BY_TIER  # noqa: E402

POLICY = "content-pipeline-v1"
MAX_SOURCE_PIXELS = 4096 * 4096


def resources(root: Path) -> Path:
    return root / "src/pixel_coloring/resources"


def read_json(path: Path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def write_json(path: Path, data) -> None:
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, path)


def existing_categories(root: Path) -> dict:
    catalog = read_json(resources(root) / "paintings/catalog.json", [])
    return {entry["id"]: entry["category"] for entry in catalog}


def check(package, root: Path, require_files: bool = True):
    errors, warnings = check_package(package, existing_categories(root), require_files)
    for item in package.items:
        bad = subject_problems(item.subject)
        if bad:
            errors.append(f"{item.id}: subject korumalı içerik çağrıştırıyor ({', '.join(bad)})")
        crowded = subject_scope_problems(item.subject)
        if crowded:
            errors.append(f"{item.id}: subject kalabalık, tek konuya indir ({', '.join(crowded)})")
        small = subject_legibility_problems(item.subject, item.tier)
        if small:
            errors.append(f"{item.id}: subject küçük boyutta okunmaz ({', '.join(small)})")
    return errors, warnings


def load_source(path: Path):
    with Image.open(path) as probe:
        if probe.width * probe.height > MAX_SOURCE_PIXELS:
            raise ValueError(f"{path.name}: {probe.width}x{probe.height} çok büyük")
    return load_image(path)


def build(package, out: Path, progress=print):
    """Convert every item; returns the report dict. Levels land in ``out/levels``."""
    levels = out / "levels"
    levels.mkdir(parents=True, exist_ok=True)
    sources, digests, scores = {}, {}, {}
    for item in package.items:
        path = package.root / item.file
        sources[item.id] = load_source(path)
        digests[item.id] = hashlib.sha256(path.read_bytes()).hexdigest()
        scores[item.id] = complexity(sources[item.id])

    # Inside each tier, calmer pictures come first and get the smaller grid (KOLEKSIYON.md).
    ordered = sorted(package.items, key=lambda item: (item.tier, scores[item.id], item.id))
    by_tier: dict[int, list] = {}
    for item in ordered:
        by_tier.setdefault(item.tier, []).append(item)

    results, catalog, titles, facts = [], [], {}, []
    for order, item in enumerate(ordered, start=1):
        group = by_tier[item.tier]
        fraction = group.index(item) / (len(group) - 1) if len(group) > 1 else 0.5
        width, height, colors = plan_grid(item.tier, fraction)
        if item.grid:
            width, height = item.grid
        if item.colors:
            colors = int(item.colors)
        result = convert(sources[item.id], item.tier, width, height, colors)
        entry = {
            "id": item.id, "title": item.titles["tr"], "tier": item.tier,
            "difficulty": DIFFICULTY_BY_TIER[item.tier], "order": order, "file": item.file,
            "source_sha256": digests[item.id], "complexity_score": scores[item.id],
            "grid": [width, height], "color_budget": result.budget,
            "aspect_error": round(result.aspect_error, 4),
            "quality": result.quality.as_dict(), "problems": result.problems,
            "passed": not result.problems,
        }
        if result.aspect_error > 0.02:
            entry["warning"] = "kaynak ızgaranın oranında değil; kenarlar yansıtılarak dolduruldu"
        results.append(entry)
        progress(f"[{'ok' if entry['passed'] else 'RED'}] {item.id} tier {item.tier} "
                 f"{width}x{height} {result.quality.colors} renk"
                 + ("" if entry["passed"] else " — " + "; ".join(result.problems)))
        if not entry["passed"]:
            continue
        painting = Painting(item.id, item.titles["tr"], result.palette, result.target, package.category)
        target = levels / f"{item.id}.pcolor"
        write_level(painting, target)
        restored = read_level(target)
        assert np.array_equal(restored.target_map, painting.target_map)
        catalog.append({
            "id": item.id, "title": item.titles["tr"], "category": package.category,
            "width": painting.width, "height": painting.height, "colors": len(painting.palette),
            "cells": int(painting.target_map.size), "tier": item.tier,
            "difficulty": DIFFICULTY_BY_TIER[item.tier], "order": order, "revision": 1,
            "color_budget": result.budget, "complexity_score": scores[item.id],
            "conversion_policy": POLICY, "source_sha256": digests[item.id], "source_generated": True,
            "interpretation": package.interpretation, "tags": item.tags,
        })
        titles[item.id] = {lang: item.titles[lang] for lang in LANGUAGES if lang != "tr"}
        if item.fact:
            facts.append(dict(item.fact, paintings=[item.id]))

    report = {
        "category": package.category, "source": str(package.root), "policy": POLICY, "date": today(),
        "total": len(results), "passed": sum(r["passed"] for r in results),
        "rejected": [r["id"] for r in results if not r["passed"]], "items": results,
    }
    write_json(out / "catalog.json", catalog)
    write_json(out / "titles.json", titles)
    write_json(out / "facts.json", facts)
    write_json(out / "report.json", report)
    (out / "report.md").write_text(markdown_report(report), encoding="utf-8")
    contact_sheet(levels, [entry["id"] for entry in catalog], out / "contact-sheet.png")
    store_previews(levels, catalog, out / "previews")
    write_json(out / "pack.json", {"pack_id": package.pack_id, "category": package.category})
    return report


def install(out: Path, root: Path, replace: bool = False) -> list[str]:
    """Merge a finished build into the game's resources. Returns installed IDs."""
    res = resources(root)
    gallery = res / "paintings"
    new_entries = read_json(out / "catalog.json", [])
    catalog = read_json(gallery / "catalog.json", [])
    known = {entry["id"]: entry for entry in catalog}
    incoming = {entry["id"] for entry in new_entries}
    # A partial update (some pictures of a shipped category) keeps the category's order and previews.
    partial = any(entry["category"] == item["category"] and entry["id"] not in incoming
                  for entry in catalog for item in new_entries[:1])
    for entry in new_entries:
        old = known.get(entry["id"])
        if old is None:
            continue
        if old["category"] != entry["category"]:
            raise SystemExit(f"{entry['id']}: başka kategoride var ({old['category']})")
        if not replace:
            raise SystemExit(f"{entry['id']}: zaten kurulu; güncellemek için --replace")
        # Same ID, new pixels: bump the revision so saved progress is migrated, never mixed.
        same = old.get("source_sha256") == entry["source_sha256"]
        entry["revision"] = int(old.get("revision", 1) or 1) + (0 if same else 1)
        if partial:
            entry["order"] = old.get("order", entry["order"])
    for entry in new_entries:
        source = out / "levels" / f"{entry['id']}.pcolor"
        staged = gallery / f"{entry['id']}.pcolor.tmp"
        staged.write_bytes(source.read_bytes())
        os.replace(staged, gallery / f"{entry['id']}.pcolor")
    merged = {entry["id"]: entry for entry in new_entries}
    catalog = [merged.pop(entry["id"], entry) for entry in catalog] + list(merged.values())
    write_json(gallery / "catalog.json", catalog)

    pack = read_json(out / "pack.json", {})
    previews = sorted((out / "previews").glob("*.webp"))
    if pack.get("pack_id") and previews and not partial:
        folder = res / "packs/previews" / pack["pack_id"]
        folder.mkdir(parents=True, exist_ok=True)
        for old in folder.glob("*.webp"):
            old.unlink()
        for preview in previews:
            (folder / preview.name).write_bytes(preview.read_bytes())

    title_data = read_json(res / "painting_titles.json", {})
    title_data.update(read_json(out / "titles.json", {}))
    write_json(res / "painting_titles.json", title_data)

    new_facts = read_json(out / "facts.json", [])
    if new_facts:
        ids = {pid for fact in new_facts for pid in fact["paintings"]}
        facts = [fact for fact in read_json(res / "artwork_facts.json", [])
                 if not ids.intersection(fact.get("paintings", []))]
        write_json(res / "artwork_facts.json", facts + new_facts)
    return [entry["id"] for entry in new_entries]


def summarize(lines: list[str], limit: int = 3) -> list[str]:
    """Collapse "<id>: same message" lines so a 91-item package stays readable."""
    groups: dict[str, list[str]] = {}
    for line in lines:
        key, _, message = line.partition(": ")
        groups.setdefault(message if message else line, []).append(key)
    out = []
    for message, keys in groups.items():
        if len(keys) > limit:
            out.append(f"{message} ({len(keys)} öğe: {', '.join(keys[:limit])}, …)")
        else:
            out += [f"{key}: {message}" if key != message else message for key in keys]
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("build", "check", "prompts"))
    parser.add_argument("source", type=Path, help="source package folder")
    parser.add_argument("--out", type=Path, help="output folder (default work/content/<folder>)")
    parser.add_argument("--install", action="store_true", help="add passing levels to the game resources")
    parser.add_argument("--replace", action="store_true", help="with --install: update existing IDs")
    parser.add_argument("--allow-rejected", action="store_true",
                        help="with --install: install the passing levels even if some were rejected")
    parser.add_argument("--without-images", action="store_true",
                        help="check/prompts: plan stage, PNGs not produced yet")
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)

    package = load_package(args.source)
    if args.without_images and args.command == "build":
        parser.error("--without-images only works with check and prompts")
    errors, warnings = check(package, args.root, not args.without_images)
    for line in summarize(warnings):
        print("uyarı:", line)
    for line in summarize(errors, limit=5):
        print("hata:", line)
    if errors:
        print(f"{len(errors)} meta veri hatası; dönüşüm yapılmadı.")
        return 1
    if args.command == "check":
        print(f"{package.category}: {len(package.items)} öğe, meta veri tamam (5 dilde başlık).")
        return 0
    out = args.out or args.root / "work/content" / args.source.name
    if args.command == "prompts":
        written = write_prompts(package, out / "prompts")
        print(f"{len(written)} istem yazıldı: {out / 'prompts'}")
        return 0
    report = build(package, out)
    print(f"{report['passed']}/{report['total']} seviye geçti. Rapor: {out / 'report.md'}")
    if args.install:
        if report["rejected"] and not args.allow_rejected:
            print("Elenen seviye var; kurulum yapılmadı (--allow-rejected ile yalnız geçenleri kur).")
            return 2
        installed = install(out, args.root, args.replace)
        print(f"{len(installed)} seviye oyuna eklendi. Sonra: python tools/validate_category.py "
              f"\"{package.category}\"")
    return 2 if report["rejected"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
