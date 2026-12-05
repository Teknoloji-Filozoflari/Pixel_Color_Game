"""Translation data shape and coverage: malformed entries must never break the UI."""

import json
from pathlib import Path

import pytest

from pixel_coloring.services.packs import load_catalog, load_manifest
from pixel_coloring.ui import i18n

RESOURCES = Path(__file__).parents[1] / "src/pixel_coloring/resources"
FOREIGN = ("en", "az", "es", "ru")
# Faz 5 (B-07) fills these; the list may only shrink.
KNOWN_UNTRANSLATED_CATEGORIES: set[str] = set()  # B-07 closed in Faz 4


@pytest.fixture(autouse=True)
def restore_language():
    yield
    i18n.set_language("tr")


@pytest.mark.parametrize("name", ["painting_titles.json", "painting_meanings.json", "translations.json"])
def test_translation_files_are_language_dicts(name):
    data = json.loads((RESOURCES / name).read_text(encoding="utf-8"))
    # Titles may carry a display-only Turkish override (repeated titles, trademarks).
    allowed = (*FOREIGN, "tr") if name == "painting_titles.json" else FOREIGN
    bad = [key for key, entry in data.items()
           if not isinstance(entry, dict)
           or not all(lang in allowed and isinstance(text, str) and text for lang, text in entry.items())]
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


def _message_literals():
    """Every tr('...') literal in the UI and every user-facing pack error prefix."""
    import ast

    src = Path(__file__).parents[1] / "src/pixel_coloring"
    found = {}
    for path in src.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not node.args:
                continue
            name = getattr(node.func, "id", None)
            first = node.args[0]
            if name == "tr" and isinstance(first, ast.Constant) and isinstance(first.value, str):
                found.setdefault(first.value, f"{path.name}:{node.lineno}")
            elif name in ("PackError", "PackCancelled") and path.name == "pack_manager.py":
                if isinstance(first, ast.Constant):
                    found.setdefault(first.value, f"{path.name}:{node.lineno}")
                elif isinstance(first, ast.JoinedStr) and isinstance(first.values[0], ast.Constant):
                    found.setdefault(first.values[0].value.split(": ")[0].rstrip(": "), f"{path.name}:{node.lineno}")
    return found


def test_ui_messages_and_pack_errors_have_translations():
    translations = json.loads((RESOURCES / "translations.json").read_text(encoding="utf-8"))
    missing = {text: where for text, where in _message_literals().items()
               if any(not translations.get(text, {}).get(lang) for lang in FOREIGN)}
    assert missing == {}


def test_error_detail_keeps_known_prefix_translated():
    i18n.set_language("en")
    assert i18n.translate_error(Exception("Yeterli boş disk alanı yok: 120 MB")) == \
        "Not enough free disk space: 120 MB"


@pytest.mark.parametrize("language", ["tr", *FOREIGN])
def test_no_two_catalog_paintings_share_a_displayed_title(language):
    """Faz 5: repeated titles confused search and the collection; IDs stay, only the label differs."""
    i18n.set_language(language)
    seen = {}
    for item in load_catalog():
        title = i18n.painting_title(item["id"], item["title"]).casefold()
        assert title not in seen, (language, item["id"], seen.get(title))
        seen[title] = item["id"]


def test_trademark_titles_are_not_displayed():
    for language in ("tr", *FOREIGN):
        i18n.set_language(language)
        shown = " ".join(i18n.painting_title(item["id"], item["title"]) for item in load_catalog()
                         if item["category"] == "Spor").casefold()
        for word in ("ironman", "olimpiyat", "olympic", "olimpiya", "olímpic", "олимпи"):
            assert word not in shown, (language, word)


def test_turkish_override_changes_display_only(monkeypatch):
    monkeypatch.setitem(i18n.TITLE_TRANSLATIONS, "x-id", {"tr": "Yeni Ad", "en": "New Name"})
    assert i18n.painting_title("x-id", "Eski Ad") == "Yeni Ad"
    i18n.set_language("en")
    assert i18n.painting_title("x-id", "Eski Ad") == "New Name"
    assert i18n.painting_meaning("x-id", "Anlam") == "Anlam"


def test_missing_translation_is_logged_once_in_debug(caplog):
    import logging

    i18n.set_language("en")
    i18n._missing.clear()
    with caplog.at_level(logging.DEBUG, logger="pixel_coloring.ui.i18n"):
        assert i18n.tr("Hiç çevrilmemiş bir cümle") == "Hiç çevrilmemiş bir cümle"
        i18n.tr("Hiç çevrilmemiş bir cümle")
        assert i18n.painting_title("unknown-painting", "Başlık") == "Başlık"
    messages = [record.getMessage() for record in caplog.records]
    assert sum("Hiç çevrilmemiş" in m for m in messages) == 1
    assert any("unknown-painting" in m for m in messages)
    i18n.set_language("tr")
    i18n._missing.clear()
    with caplog.at_level(logging.DEBUG, logger="pixel_coloring.ui.i18n"):
        caplog.clear()
        i18n.tr("Hiç çevrilmemiş bir cümle")
    assert not caplog.records


def test_meanings_cover_every_language():
    meanings = json.loads((RESOURCES / "painting_meanings.json").read_text(encoding="utf-8"))
    catalog = {item["id"] for item in load_catalog()}
    assert set(meanings) <= catalog
    assert all(all(entry.get(lang) for lang in FOREIGN) for entry in meanings.values())
