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
    "oyuncak": "Oyuncaklar ve Oyunlar",
    "bilim": "Bilim Dünyası",
    "meslek": "Meslekler",
    "antik": "Antik Dünya",
    "dinozor": "Dinozorlar ve Tarih Öncesi",
    "mutfak": "Dünya Mutfağı",
    "mandala": "Mandala ve Desenler",
    "muzik": "Müzik ve Enstrümanlar",
    "mevsim": "Mevsimler ve Özel Günler",
    "mimari": "Mimari ve Köprüler",
    "dostlar": "Sevimli Dostlar",
    "harita": "Bayraklar ve Haritalar",
    "kus": "Kuşlar ve Böcekler",
    "hava": "Gökyüzü ve Hava Olayları",
    "dunyamasal": "Dünya Masalları",
    "ortacag": "Orta Çağ Dünyası",
    "astronomi": "Astronomi",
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


def test_ancient_world_does_not_repeat_tarih_monuments():
    """Antik Dünya fills gaps; Egyptian, Greek and Roman monuments stay in Tarih ve Uygarlıklar."""
    words = ("egypt", "pharaoh", "pyramid of giza", "roman", "greek", "parthenon", "colosseum", "acropolis")
    for item in package("antik").items:
        assert not any(word in item.subject.lower() for word in words), item.id


def test_risky_plans_carry_their_safety_rules():
    """Sevimli Dostlar and Bayraklar ve Haritalar need extra checks before any picture is made."""
    assert "must not resemble any existing mascot" in package("dostlar").prompt_block
    assert "no political borders" in package("harita").prompt_block
    assert "Not based on any film" in package("dunyamasal").prompt_block
    assert "No portraits or recognizable historical people" in package("ortacag").prompt_block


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
    assert package("hava").items[71].titles["tr"] == "Sonbahar Gökyüzü"
    assert package("astronomi").items[86].titles["en"] == "Butterfly Nebula"
    assert package("antik").items[4].subject.startswith("one quipu: a thick main cord")


def test_world_cuisine_ends_with_turkish_cuisine():
    last = package("mutfak").items[-1]
    assert last.id == "sample-mutfak-091"
    assert last.titles["tr"] == "Türk Mutfağı"
