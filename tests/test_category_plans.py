"""Faz 4: source plans of downloadable categories.

Each plan is a complete content.json: 91 items on the 7-tier ladder, titles in five
languages, committed prompts, and a store registration.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

import pytest

from pixel_coloring.services.packs import CATEGORY_ORDER, REMOTE_CATEGORIES

ROOT = Path(__file__).parents[1]
SOURCES = ROOT / "packaging/sources"
RES = ROOT / "src/pixel_coloring/resources"
sys.path.insert(0, str(ROOT / "tools/content"))

import content_meta  # noqa: E402
import content_prompts  # noqa: E402

PLANS = {
    "bilim": "Bilim Dünyası",
    "meslek": "Meslekler",
    "dinozor": "Dinozorlar ve Tarih Öncesi",
    "mutfak": "Dünya Mutfağı",
    "mandala": "Mandala ve Desenler",
    "muzik": "Müzik ve Enstrümanlar",
    "mevsim": "Mevsimler ve Özel Günler",
    "minyatur": "Minyatür Dünyalar",
    "cyberpunk": "Cyberpunk",
    "mikro": "Mikro Dünya",
    "dunyamimari": "Dünya Mimarisi",
    "harita": "Bayraklar ve Haritalar",
}
SHIPPED = {"bilim", "mutfak"}
PLANNED = (*(slug for slug in PLANS if slug not in SHIPPED), "sualti")


def package(slug):
    return content_meta.load_package(SOURCES / slug)


@pytest.mark.parametrize("slug", PLANS)
def test_plan_has_91_items_on_the_ladder(slug):
    plan = package(slug)
    assert plan.category == PLANS[slug] and plan.pack_id == f"cat-{slug}"
    assert [item.id for item in plan.items] == [f"sample-{slug}-{n:03d}" for n in range(1, 92)]
    assert Counter(item.tier for item in plan.items) == {tier: 13 for tier in range(1, 8)}
    errors, _ = content_meta.check_package(plan, require_files=False)
    assert errors == []


@pytest.mark.parametrize("slug", PLANS)
def test_titles_are_unique_within_the_plan(slug):
    plan = package(slug)
    for lang in content_meta.LANGUAGES:
        assert len({item.titles[lang] for item in plan.items}) == 91, lang


def test_titles_do_not_repeat_other_categories_or_plans():
    catalog = json.loads((RES / "paintings/catalog.json").read_text("utf-8"))
    titles = json.loads((RES / "painting_titles.json").read_text("utf-8"))
    for lang in ("tr", "en"):
        owner = {}
        for entry in catalog:
            names = {titles.get(entry["id"], {}).get(lang)}
            if lang == "tr":
                names.add(entry["title"])  # the level file's own title, plus any display override
            for name in names - {None}:
                owner.setdefault(name.casefold(), entry["category"])
        for slug in PLANNED:
            for item in package(slug).items:
                key = item.titles[lang].casefold()
                assert key not in owner, (lang, item.id, owner.get(key))
                owner[key] = slug


@pytest.mark.parametrize("slug", PLANS)
def test_prompts_are_committed_and_safe(slug):
    plan = package(slug)
    files = sorted(path.name for path in (SOURCES / slug / "prompts").glob("*.txt"))
    assert files == sorted(f"{item.id}.txt" for item in plan.items)
    for item in plan.items:
        text = (SOURCES / slug / "prompts" / f"{item.id}.txt").read_text(encoding="utf-8")
        assert text == content_prompts.render(plan, item)
        assert content_prompts.subject_problems(item.subject) == [], item.id
        words = {word for title in item.titles.values() for word in re.findall(r"\w+", title.casefold())}
        assert not words & {"lego", "barbie", "disney", "pixar", "marvel", "pokemon", "fifa", "nba"}, item.id


@pytest.mark.parametrize("slug", PLANS)
def test_category_registration_translation_and_release_status(slug):
    name = PLANS[slug]
    assert name in REMOTE_CATEGORIES and name in CATEGORY_ORDER
    translations = json.loads((RES / "translations.json").read_text("utf-8"))
    entry = json.loads((SOURCES / slug / "pack-entry.json").read_text("utf-8"))
    assert entry["id"] == f"cat-{slug}" and entry["category"] == name and not entry["bundled"]
    for key in (name, entry["description"]):
        assert all(translations[key][lang] for lang in ("en", "az", "es", "ru")), key
    shipped = json.loads((RES / "packs/manifest.json").read_text("utf-8"))
    packs = {pack["id"]: pack for pack in shipped["packs"]}
    if slug in SHIPPED:
        pack = packs[entry["id"]]
        assert not pack["bundled"] and pack["category"] == name
        assert pack["painting_count"] == 91
        assert set(pack["painting_ids"]) == {item.id for item in package(slug).items}
    else:
        assert entry["id"] not in packs


def test_category_order_is_unique_and_covers_all_packs():
    from pixel_coloring.services.packs import BUNDLED_CATEGORIES

    assert len(CATEGORY_ORDER) == len(set(CATEGORY_ORDER))
    assert set(CATEGORY_ORDER) == BUNDLED_CATEGORIES | REMOTE_CATEGORIES


def test_map_plan_avoids_political_borders():
    assert "no political borders" in package("harita").prompt_block


LADDER = [(500, 400, 44), (800, 640, 52), (1080, 864, 60), (1280, 800, 60), (1280, 800, 60),
          (1440, 960, 60), *[(1600, 1000, 60)] * 4, *[(1920, 1080, 60)] * 3]


@pytest.mark.parametrize("slug", PLANNED)
def test_subjects_pass_both_checks(slug):
    for item in package(slug).items:
        assert content_prompts.subject_scope_problems(item.subject) == [], item.id
        assert content_prompts.subject_legibility_problems(item.subject, item.tier) == [], item.id


@pytest.mark.parametrize("slug", PLANNED)
def test_subjects_are_unique_within_the_plan(slug):
    assert len({item.subject.casefold() for item in package(slug).items}) == 91


@pytest.mark.parametrize("slug", PLANNED)
def test_rich_tier_follows_the_shipped_ladder(slug):
    rich = [item for item in package(slug).items if item.tier == 7]
    assert [(*item.grid, item.colors) for item in rich] == LADDER
    assert all(item.grid is None and item.colors is None for item in package(slug).items if item.tier < 7)


def test_spec_examples_are_applied():
    assert package("sualti").items[90].subject.startswith("a manta ray gliding along a coral reef wall")


def test_world_cuisine_ends_with_turkish_cuisine():
    last = package("mutfak").items[-1]
    assert last.id == "sample-mutfak-091"
    assert last.titles["tr"] == "Türk Mutfağı"
