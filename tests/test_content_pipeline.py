"""Faz 2 content pipeline: cleanup, quality gate, metadata, prompts and the CLI end to end."""

import json
import shutil
import sys
from collections import deque
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, ImageDraw, ImageFilter

from pixel_coloring.importer.cleanup import label_regions, merge_close_colors, merge_small_regions
from pixel_coloring.importer.level_writer import read_level
from pixel_coloring.importer.pipeline import convert, plan_grid, tier_bounds
from pixel_coloring.importer.quality import GATES, LADDER, measure, problems

ROOT = Path(__file__).parents[1]
TOOLS = ROOT / "tools/content"
sys.path.insert(0, str(TOOLS))

import content_meta  # noqa: E402
import content_prompts  # noqa: E402
import export_prompts_md  # noqa: E402
import pipeline as cli  # noqa: E402

RES = ROOT / "src/pixel_coloring/resources"
COLORS = ["#1E90FF", "#FFD23F", "#E4572E", "#2E8B57", "#7B3F00", "#F5F5F5", "#222831", "#9B5DE5",
          "#00BBF9", "#F15BB5", "#8AC926", "#FF924C", "#6A4C93", "#C0C0C0", "#3D5A80", "#EE6C4D",
          "#98C1D9", "#293241", "#E0FBFC", "#FFB703", "#219EBC", "#023047", "#FB8500", "#8ECAE6"]


def artwork(seed=0, size=(400, 300), shapes=24, blur=1.5, noise=5):
    """A raw-looking picture: flat shapes, soft edges and a little noise, like a generator PNG."""
    rng = np.random.default_rng(seed)
    image = Image.new("RGB", size, COLORS[0])
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, size[1] * 2 // 3, size[0], size[1]), fill=COLORS[3])
    for index in range(shapes):
        x, y = rng.integers(0, size[0] - 60), rng.integers(0, size[1] - 60)
        w, h = rng.integers(30, 120), rng.integers(30, 120)
        color = COLORS[1 + index % (len(COLORS) - 1)]
        (draw.ellipse if index % 2 else draw.rectangle)((x, y, x + w, y + h), fill=color)
    image = image.filter(ImageFilter.GaussianBlur(blur))
    pixels = np.asarray(image).astype(np.int16) + rng.integers(-noise, noise + 1, (size[1], size[0], 3))
    return Image.fromarray(np.clip(pixels, 0, 255).astype(np.uint8))


def bfs_regions(target):
    seen = np.zeros(target.shape, bool)
    sizes = []
    for y, x in np.ndindex(target.shape):
        if seen[y, x]:
            continue
        queue, count = deque([(y, x)]), 0
        seen[y, x] = True
        while queue:
            cy, cx = queue.popleft()
            count += 1
            for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                if 0 <= ny < target.shape[0] and 0 <= nx < target.shape[1] and not seen[ny, nx] \
                        and target[ny, nx] == target[cy, cx]:
                    seen[ny, nx] = True
                    queue.append((ny, nx))
        sizes.append(count)
    return sorted(sizes)


# ----------------------------------------------------------------- cleanup
@pytest.mark.parametrize("seed", range(4))
def test_region_labels_match_flood_fill(seed):
    target = np.random.default_rng(seed).integers(0, 3, (23, 31)).astype(np.uint8)
    labels, sizes = label_regions(target)
    assert sorted(sizes.tolist()) == bfs_regions(target)
    for label in range(len(sizes)):
        assert len(np.unique(target[labels == label])) == 1


def test_small_regions_merge_but_every_color_survives():
    target = np.zeros((20, 20), np.uint8)
    target[5, 5] = 1          # lone speck of a color that also has a big region
    target[10:15, 10:15] = 1
    target[2, 17] = 2         # the only cell of color 2: kept, the artist chose it
    result = merge_small_regions(target, 3)
    assert result[5, 5] == 0 and (result[10:15, 10:15] == 1).all()
    assert result[2, 17] == 2


def test_close_colors_fold_into_the_common_one():
    palette = np.array([[200, 30, 30], [201, 31, 30], [20, 20, 200]], np.uint8)
    target = np.array([[0, 0, 0, 1], [2, 2, 0, 0]], np.uint8)
    new_palette, new_target = merge_close_colors(palette, target, 0.02)
    assert len(new_palette) == 2
    assert (new_palette[new_target[0, 3]] == [200, 30, 30]).all()


# ------------------------------------------------------------ grid and gate
@pytest.mark.parametrize("tier", range(1, 8))
def test_planned_grids_stay_on_the_difficulty_ladder(tier):
    name = next(name for name, (t, _, _) in LADDER.items() if t == tier)
    _, (low, high), (cmin, cmax) = LADDER[name]
    for fraction in (0, 0.25, 0.5, 0.75, 1):
        width, height, colors = plan_grid(tier, fraction)
        assert low <= width * height <= high and cmin <= colors <= cmax
        assert abs(width / height - 4 / 3) < 0.03


@pytest.mark.parametrize("tier", [1, 2, 4])
def test_clean_artwork_passes_its_tier(tier):
    width, height, colors = plan_grid(tier, 0.5)
    result = convert(artwork(tier), tier, width, height, colors)
    assert result.problems == []
    assert (result.quality.width, result.quality.height) == (width, height)
    (_, _), (cmin, cmax) = tier_bounds(tier)
    assert cmin <= result.quality.colors <= cmax + 12
    assert result.quality.single_ratio <= GATES[tier]["max_single"]


def test_conversion_is_deterministic():
    image = artwork(7)
    first = convert(image, 3, *plan_grid(3, 0.3))
    second = convert(image, 3, *plan_grid(3, 0.3))
    assert np.array_equal(first.target, second.target) and np.array_equal(first.palette, second.palette)


def test_gate_names_each_problem():
    noise = np.random.default_rng(1).integers(0, 12, (55, 73)).astype(np.uint8)
    palette = np.array([[100 + i, 100 + i, 100 + i] for i in range(12)], np.uint8)
    found = problems(measure(palette, noise), 1)
    assert any("tek hücrelik" in line for line in found)
    assert any("ayırt edilemeyecek" in line for line in found)
    tiny = measure(palette[:2], np.zeros((10, 10), np.uint8))
    assert any("hücre" in line and "aralığı" in line for line in problems(tiny, 1))


def test_shipped_level_measures_without_error():
    level = read_level(RES / "paintings/sample-uzay-001.pcolor")
    quality = measure(level.palette, level.target_map)
    assert quality.cells == level.width * level.height and quality.colors == len(level.palette)


# ---------------------------------------------------------------- metadata
def item(**overrides):
    data = dict(id="sample-deneme-001", file="001.png", tier=1, subject="a red kite",
                titles={"tr": "Uçurtma", "en": "Kite", "az": "Çərpələng", "es": "Cometa", "ru": "Воздушный змей"},
                note={"tool": "test"})
    data.update(overrides)
    return data


def package(tmp_path, items, **extra):
    folder = tmp_path / "deneme"
    folder.mkdir(exist_ok=True)
    for index, entry in enumerate(items):
        if not (folder / entry["file"]).exists():
            artwork(index).save(folder / entry["file"])
    data = {"schema": 1, "category": "Deneme", "id_prefix": "sample-deneme-",
            "interpretation": "Deneme.", "prompt_block": "Kites only.", "items": items}
    data.update(extra)
    (folder / "content.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return folder


def errors_for(tmp_path, entry, existing=None):
    loaded = content_meta.load_package(package(tmp_path, [entry]))
    return content_meta.check_package(loaded, existing)[0]


def test_complete_metadata_has_no_errors(tmp_path):
    assert errors_for(tmp_path, item()) == []


@pytest.mark.parametrize("lang", content_meta.LANGUAGES)
def test_every_language_title_is_required(tmp_path, lang):
    titles = dict(item()["titles"], **{lang: " "})
    assert any(lang in line for line in errors_for(tmp_path, item(titles=titles)))


def test_fact_needs_a_source(tmp_path):
    fact = {"place": "Kapadokya", "text": "Bir iddia.", "language": "tr", "source_name": "x", "checked": "2027-01-01"}
    assert any("fact.source" in line for line in errors_for(tmp_path, item(fact=fact)))
    fact["source"] = "http://example.org"
    assert any("https" in line for line in errors_for(tmp_path, item(fact=fact)))
    fact["source"] = "https://example.org"
    assert errors_for(tmp_path, item(fact=fact)) == []


def test_ids_are_checked(tmp_path):
    assert any("ile başlamalı" in line for line in errors_for(tmp_path, item(id="sample-baska-001")))
    assert any("başka bir kategoride" in line
               for line in errors_for(tmp_path, item(), {"sample-deneme-001": "Uzay"}))
    assert any("güvenli" in line for line in errors_for(tmp_path, item(file="../x.png")))


def test_legacy_inventory_is_read():
    loaded = content_meta.load_package(ROOT / "packaging/sources/uzay")
    assert loaded.legacy and loaded.category == "Uzay" and len(loaded.items) == 91
    assert loaded.items[0].titles["tr"] == "Hilal Ay" and loaded.items[0].titles["en"] == "Crescent Moon"


# ------------------------------------------------------------------ prompts
def test_prompt_has_fixed_rules_and_difficulty(tmp_path):
    loaded = content_meta.load_package(package(tmp_path, [item(), item(id="sample-deneme-002", file="002.png", tier=7)]))
    easy, rich = (content_prompts.render(loaded, entry) for entry in loaded.items)
    for text in (easy, rich):
        assert "a red kite" in text and "Kites only." in text
        for rule in ("writing", "logos", "watermarks", "real or identifiable people", "living artist"):
            assert rule in text
    assert content_prompts.COMPOSITION[1] in easy and content_prompts.COMPOSITION[7] in rich
    assert "{" not in easy


def test_protected_subjects_are_refused(tmp_path):
    folder = package(tmp_path, [item(subject="a Marvel hero holding a FIFA trophy")])
    assert cli.main(["check", str(folder), "--root", str(fake_root(tmp_path))]) == 1



@pytest.mark.parametrize("subject", [
    "grand underwater scene combining reef, kelp, wreck, whales and divers",
    "a grand finale scene with every friend character together",
    "a collage of world, island, city, star and sea maps, no text",
    "one garden in four panels from spring to winter",
    "musicians and instruments from everywhere",
    "dozens of instruments arranged by family on a big table",
])
def test_crowded_subjects_are_refused(subject):
    assert content_prompts.subject_scope_problems(subject)


@pytest.mark.parametrize("subject", [
    "grandparents, parents and children together around a festive table",
    "a mandala in four quarters: blossoms, sun, leaves and snow",
    "a dense ball of thousands of stars",
    "one tree split into four quarters: spring, summer, autumn and winter",
    "cumulus, stratus and cirrus at different heights in one sky",
])
def test_scope_rules_allow_ordinary_subjects(subject):
    assert content_prompts.subject_scope_problems(subject) == []


@pytest.mark.parametrize("subject", [
    "one quipu: a main cord with many hanging knotted colored strings",
    "a thin lightning bolt far over the sea at night",
    "a plate of tiny mantı with yogurt",
    "one bright star above a dark horizon with faint stars around it",
])
def test_illegible_small_subjects_are_refused(subject):
    assert content_prompts.subject_legibility_problems(subject, 1)


def test_legibility_applies_only_to_low_tiers():
    assert content_prompts.subject_legibility_problems("a plate of tiny mantı", 3) == []


@pytest.mark.parametrize("grid, expected", [
    ((1920, 1080), ("landscape 16:9", 1920, 1080)),
    ((1600, 1000), ("landscape 16:10", 1600, 1000)),
    ((1440, 960), ("landscape 3:2", 1448, 965)),
    ((500, 400), ("landscape 5:4", 1448, 1158)),
    ((73, 55), ("landscape 4:3", 1448, 1086)),
])
def test_output_size_follows_the_grid(grid, expected):
    assert content_prompts.output_size(*grid) == expected


def test_rich_tier_prompt_asks_for_the_grid_aspect(tmp_path):
    loaded = content_meta.load_package(package(tmp_path, [item(tier=7, grid=[1920, 1080], colors=60)]))
    text = content_prompts.render(loaded, loaded.items[0])
    assert "1920x1080 cells and 60 colors" in text and "landscape 16:9, about 1920x1080 pixels" in text
    assert "wallpaper" in text and "one main subject" in text


def test_check_reports_crowded_and_illegible_subjects(tmp_path):
    loaded = content_meta.load_package(package(tmp_path, [
        item(subject="a grand finale scene of kites"),
        item(id="sample-deneme-002", file="002.png", subject="many tiny kites far away"),
    ]))
    errors, _ = cli.check(loaded, tmp_path, require_files=False)
    assert any("sample-deneme-001" in e and "kalabalık" in e for e in errors)
    assert any("sample-deneme-002" in e and "küçük boyutta" in e for e in errors)

# ------------------------------------------------------------------- CLI
def fake_root(tmp_path):
    root = tmp_path / "root"
    res = root / "src/pixel_coloring/resources"
    if not res.exists():
        (res / "paintings").mkdir(parents=True)
        shutil.copyfile(RES / "paintings/catalog.json", res / "paintings/catalog.json")
        for name in ("painting_titles.json", "artwork_facts.json"):
            shutil.copyfile(RES / name, res / name)
    return root


def test_build_and_install_end_to_end(tmp_path, capsys):
    fact = {"place": "Gökyüzü", "text": "Uçurtmalar rüzgârla uçar.", "language": "tr",
            "source": "https://example.org/ucurtma", "source_name": "Örnek", "checked": "2027-01-01"}
    entries = [item(), item(id="sample-deneme-002", file="002.png", tier=2, fact=fact),
               item(id="sample-deneme-003", file="003.png", tier=2)]
    folder = package(tmp_path, entries)
    root, out = fake_root(tmp_path), tmp_path / "out"
    assert cli.main(["build", str(folder), "--out", str(out), "--root", str(root), "--install"]) == 0

    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    assert report["passed"] == 3 and report["rejected"] == []
    assert (out / "report.md").read_text(encoding="utf-8").startswith("# Kalite raporu")
    assert (out / "contact-sheet.png").is_file()
    # Calmer pictures come first inside a tier; order runs across the whole category.
    assert sorted(entry["order"] for entry in report["items"]) == [1, 2, 3]

    res = root / "src/pixel_coloring/resources"
    catalog = {entry["id"]: entry for entry in json.loads((res / "paintings/catalog.json").read_text("utf-8"))}
    titles = json.loads((res / "painting_titles.json").read_text("utf-8"))
    facts = json.loads((res / "artwork_facts.json").read_text("utf-8"))
    for entry in entries:
        level = read_level(res / "paintings" / f"{entry['id']}.pcolor")
        listed = catalog[entry["id"]]
        assert (level.width, level.height, len(level.palette)) == (listed["width"], listed["height"], listed["colors"])
        assert level.category == "Deneme" and listed["conversion_policy"] == cli.POLICY
        assert titles[entry["id"]] == {lang: entry["titles"][lang] for lang in ("en", "az", "es", "ru")}
    assert [fact["paintings"] for fact in facts if fact.get("source") == "https://example.org/ucurtma"] == [
        ["sample-deneme-002"]]

    # A second install must not silently overwrite progress-bearing IDs.
    with pytest.raises(SystemExit):
        cli.main(["build", str(folder), "--out", str(out), "--root", str(root), "--install"])
    assert cli.main(["build", str(folder), "--out", str(out), "--root", str(root), "--install", "--replace"]) == 0
    catalog = json.loads((res / "paintings/catalog.json").read_text("utf-8"))
    assert [entry["revision"] for entry in catalog if entry["id"] == "sample-deneme-001"] == [1]
    assert len([entry for entry in catalog if entry["category"] == "Deneme"]) == 3


def test_rejected_level_blocks_install(tmp_path):
    folder = package(tmp_path, [item(), item(id="sample-deneme-002", file="002.png")])
    noisy = np.random.default_rng(3).integers(0, 256, (300, 400, 3)).astype(np.uint8)
    Image.fromarray(noisy).save(folder / "002.png")
    root, out = fake_root(tmp_path), tmp_path / "out"
    before = (root / "src/pixel_coloring/resources/paintings/catalog.json").read_bytes()
    assert cli.main(["build", str(folder), "--out", str(out), "--root", str(root), "--install"]) == 2
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    assert report["rejected"] == ["sample-deneme-002"]
    assert "Öneri:" in (out / "report.md").read_text(encoding="utf-8")
    assert not (out / "levels/sample-deneme-002.pcolor").exists()
    assert (root / "src/pixel_coloring/resources/paintings/catalog.json").read_bytes() == before


def test_missing_translation_stops_before_conversion(tmp_path):
    titles = dict(item()["titles"], ru="")
    folder = package(tmp_path, [item(titles=titles)])
    out = tmp_path / "out"
    assert cli.main(["build", str(folder), "--out", str(out), "--root", str(fake_root(tmp_path))]) == 1
    assert not out.exists()


def test_export_matches_committed_prompts():
    text = export_prompts_md.export(ROOT / "packaging/sources/sualti")
    assert text.startswith("# Su Altı: 91 görsel istemi\n")
    assert "## sample-sualti-091 · Su Altı Dünyası · kademe 7 · `091-" in text
    committed = (ROOT / "packaging/sources/sualti/prompts/sample-sualti-091.txt").read_text("utf-8")
    assert "```\n" + committed + "```\n" in text


def test_rich_tier_prompt_never_mentions_another_aspect(tmp_path):
    loaded = content_meta.load_package(package(tmp_path, [item(tier=7, grid=[1920, 1080], colors=60)]))
    text = content_prompts.render(loaded, loaded.items[0])
    assert "4:3" not in text and text.count("landscape 16:9") == 2


def test_rich_tier_prompt_fills_the_frame(tmp_path):
    loaded = content_meta.load_package(package(tmp_path, [item(), item(id="sample-deneme-002", file="002.png",
                                                                       tier=7, grid=[1920, 1080], colors=60)]))
    easy, rich = (content_prompts.render(loaded, entry) for entry in loaded.items)
    assert "6 percent margin" in easy and "Background calmer and less detailed than the subject" in easy
    assert "6 percent margin" not in rich and "Background calmer" not in rich
    assert "edge to edge" in rich


def test_aspect_error_is_measured_against_the_grid():
    wide = Image.new("RGB", (192, 108), "white")
    assert convert(wide, 7, 1920, 1080, 60).aspect_error < 0.01
    assert convert(Image.new("RGB", (160, 120), "white"), 7, 1920, 1080, 60).aspect_error > 0.2


def test_export_heading_counts_the_items():
    text = export_prompts_md.export(ROOT / "packaging/sources/masallar-yenileme")
    assert text.startswith("# Masallar ve Efsaneler: 4 görsel istemi\n")
