"""Translation data shape and coverage: malformed entries must never break the UI."""

import json
from pathlib import Path

import pytest

from pixel_coloring.services.packs import load_catalog, load_manifest
from pixel_coloring.ui import i18n

RESOURCES = Path(__file__).parents[1] / "src/pixel_coloring/resources"
FOREIGN = ("en", "az", "es", "ru")
# Faz 5 (B-07) fills these; the list may only shrink.
KNOWN_UNTRANSLATED_CATEGORIES = {"Masallar ve Efsaneler", "Mitoloji", "Keşifler"}


@pytest.fixture(autouse=True)
def restore_language():
    yield
    i18n.set_language("tr")


@pytest.mark.parametrize("name", ["painting_titles.json", "painting_meanings.json", "translations.json"])
def test_translation_files_are_language_dicts(name):
    data = json.loads((RESOURCES / name).read_text(encoding="utf-8"))
    bad = [key for key, entry in data.items()
           if not isinstance(entry, dict)
           or not all(lang in FOREIGN and isinstance(text, str) and text for lang, text in entry.items())]
    assert bad == [], f"{name}: malformed entries {bad[:5]}"


@pytest.mark.parametrize("language", ["tr", *FOREIGN])
def test_every_catalog_title_renders_in_every_language(language):
    i18n.set_language(language)
    for item in load_catalog():
        assert isinstance(i18n.painting_title(item["id"], item["title"]), str)
        assert isinstance(i18n.painting_meaning(item["id"], ""), str)


def test_malformed_entries_fall_back_to_original(monkeypatch):
    monkeypatch.setitem(i18n.TITLE_TRANSLATIONS, "broken-string", "Kral Tacı")
    monkeypatch.setitem(i18n.TITLE_TRANSLATIONS, "broken-value", {"en": None})
    monkeypatch.setitem(i18n.MEANING_TRANSLATIONS, "broken-meaning", ["x"])
    monkeypatch.setitem(i18n.TRANSLATIONS, "Bozuk anahtar", "x")
    i18n.set_language("en")
    assert i18n.painting_title("broken-string", "Orijinal") == "Orijinal"
    assert i18n.painting_title("broken-value", "Orijinal") == "Orijinal"
    assert i18n.painting_meaning("broken-meaning", "Anlam") == "Anlam"
    assert i18n.tr("Bozuk anahtar") == "Bozuk anahtar"


def test_title_coverage_gaps_only_in_known_categories():
    titles = json.loads((RESOURCES / "painting_titles.json").read_text(encoding="utf-8"))
    missing = {item["category"] for item in load_catalog()
               if any(not titles.get(item["id"], {}).get(lang) for lang in FOREIGN)}
    assert missing <= KNOWN_UNTRANSLATED_CATEGORIES


def test_category_names_and_pack_descriptions_are_translated():
    translations = json.loads((RESOURCES / "translations.json").read_text(encoding="utf-8"))
    keys = {item["category"] for item in load_catalog()}
    keys |= {pack["description"] for pack in load_manifest()["packs"] if pack.get("description")}
    missing = sorted(key for key in keys if any(not translations.get(key, {}).get(lang) for lang in FOREIGN))
    assert missing == []
