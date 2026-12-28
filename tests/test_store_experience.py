"""Faz 5: the store and the collection stay usable with 30+ categories and thousands of pictures."""

import json
import time
import zipfile
from pathlib import Path
from types import SimpleNamespace

import pytest
from PySide6.QtWidgets import QScrollArea

from pixel_coloring.persistence.database import Database
from pixel_coloring.services import packs
from pixel_coloring.ui import i18n

GALLERY = Path(__file__).parents[1] / "src/pixel_coloring/resources/paintings"


@pytest.fixture(autouse=True)
def turkish():
    yield
    i18n.set_language("tr")


def many_packs(count):
    base = next(p for p in packs.embedded_manifest()["packs"] if not p.get("bundled"))
    return [{**base, "id": f"cat-test-{n}", "category": f"Deneme Kategorisi {n}",
             "description": f"Açıklama {n}", "painting_ids": [], "painting_count": 91}
            for n in range(count)]


def register(database, ids):
    entries = []
    for pid in ids:
        path = GALLERY / f"{pid}.pcolor"
        with zipfile.ZipFile(path) as archive:
            meta = json.loads(archive.read("metadata.json"))
            palette = json.loads(archive.read("palette.json"))
        entries.append((SimpleNamespace(id=meta["id"], title=meta["title"], author=meta.get("author", ""),
                                        category=meta["category"], width=meta["width"], height=meta["height"],
                                        palette=palette), path))
    database.register_many(entries)


def wait_until(app, condition, seconds=5.0):
    deadline = time.monotonic() + seconds
    while not condition() and time.monotonic() < deadline:
        app.processEvents()
        time.sleep(0.02)
    app.processEvents()


@pytest.fixture
def window(app, tmp_path, monkeypatch):
    from pixel_coloring.ui.main_window import MainWindow

    (tmp_path / "paintings").mkdir()
    database = Database(tmp_path / "store.sqlite3")
    win = MainWindow(tmp_path, database)
    yield win
    win.close()
    win.deleteLater()


def test_store_scales_to_many_packs_with_search_and_filters(app, window, monkeypatch):
    from pixel_coloring.services.pack_manager import PackManager
    from pixel_coloring.ui import pack_store

    fake = many_packs(34)
    real = packs.preview_paths(next(p["id"] for p in packs.embedded_manifest()["packs"] if not p.get("bundled")))
    assert real
    monkeypatch.setattr(pack_store, "preview_paths", lambda pack_id: real)
    monkeypatch.setattr(PackManager, "list_downloadable", lambda self: [dict(p, status="available") for p in fake])
    monkeypatch.setattr(pack_store, "refresh_catalog", lambda *args: None)
    window.resize(1900, 1000)
    window.show_pack_store()
    window.show()
    app.processEvents()
    cards = window.pack_cards
    assert len(cards) == 34
    assert pack_store.STORE_COLUMNS <= window.pack_store_columns <= pack_store.MAX_STORE_COLUMNS
    assert window.pack_store_columns >= 3  # a wide window uses the room
    assert pack_store.store_columns(500) == pack_store.STORE_COLUMNS  # never a one-column list

    # Shrinking the window drops columns and previews; nothing is cut off on the right.
    window.resize(980, 700)
    app.processEvents()
    app.processEvents()
    scroll = window.findChild(QScrollArea, "packStoreScroll")
    assert window.pack_store_columns == pack_store.STORE_COLUMNS
    assert scroll.widget().width() <= scroll.viewport().width()
    assert scroll.horizontalScrollBar().maximum() == 0
    window.resize(1900, 1000)
    app.processEvents()
    app.processEvents()
    assert window.pack_store_columns >= 3

    # Previews load lazily, from the event loop: visible cards decode theirs, cards far below do not.
    wait_until(app, lambda: any(card.previews_loaded for card in cards.values()))
    assert any(card.previews_loaded for card in cards.values())
    assert not all(card.previews_loaded for card in cards.values())

    window.pack_store_search.setText("kategorisi 12")
    app.processEvents()
    shown = [pid for pid, card in cards.items() if not card.isHidden()]
    assert shown == ["cat-test-12"]
    assert "1" in window.pack_store_summary.text()

    window.pack_store_search.setText("yok böyle bir şey")
    app.processEvents()
    assert all(card.isHidden() for card in cards.values())
    assert not window.pack_store_download_all.isEnabled()

    window.pack_store_search.setText("")
    cards["cat-test-3"].apply_status("installed")
    window.pack_store_status.setCurrentIndex(window.pack_store_status.findData("installed"))
    app.processEvents()
    assert [pid for pid, card in cards.items() if not card.isHidden()] == ["cat-test-3"]


def test_store_marks_only_packs_added_after_the_first_visit_as_new(app, window, monkeypatch):
    from pixel_coloring.services.pack_manager import PackManager
    from pixel_coloring.ui import pack_store

    fake = many_packs(3)
    listed = fake[:2]
    monkeypatch.setattr(PackManager, "list_downloadable", lambda self: [dict(p, status="available") for p in listed])
    monkeypatch.setattr(pack_store, "refresh_catalog", lambda *args: None)
    window.show_pack_store()
    assert not any(card.is_new for card in window.pack_cards.values())

    listed = fake
    window.show_pack_store()
    assert {pid for pid, card in window.pack_cards.items() if card.is_new} == {"cat-test-2"}
    assert window.pack_cards["cat-test-2"].badge.text().startswith("Yeni")
    assert window.database.get_settings()["store_seen"] == sorted(p["id"] for p in fake)


def test_bulk_download_queues_shown_packs_in_order(app, window, monkeypatch):
    from PySide6.QtWidgets import QMessageBox

    from pixel_coloring.services.pack_manager import PackManager
    from pixel_coloring.ui import pack_store

    fake = many_packs(3)
    monkeypatch.setattr(PackManager, "list_downloadable", lambda self: [dict(p, status="available") for p in fake])
    monkeypatch.setattr(PackManager, "status", lambda self, pack_id: "installed")
    order = []
    monkeypatch.setattr(PackManager, "download_and_install",
                        lambda self, pack_id, progress=None, cancel=None: order.append(pack_id) or {})
    monkeypatch.setattr(pack_store, "refresh_catalog", lambda *args: None)
    monkeypatch.setattr(QMessageBox, "question", lambda *args, **kwargs: QMessageBox.StandardButton.Yes)
    window.show_pack_store()
    window.pack_cards["cat-test-1"].apply_status("installed")
    window.pack_store_download_all.click()
    wait_until(app, lambda: not window.pack_queue and window.pack_job is None and len(order) == 2)
    assert order == ["cat-test-0", "cat-test-2"]
    assert all(card.pack["status"] == "installed" for card in window.pack_cards.values())


def test_offline_download_explains_that_the_core_collection_still_works(app, window, monkeypatch):
    from PySide6.QtWidgets import QMessageBox

    from pixel_coloring.services.pack_manager import PackError, PackManager
    from pixel_coloring.ui import pack_store

    fake = many_packs(1)
    monkeypatch.setattr(PackManager, "list_downloadable", lambda self: [dict(p, status="available") for p in fake])

    def offline(self, pack_id, progress=None, cancel=None):
        raise PackError("İndirme sırasında bağlantı kesildi. İnternet bağlantını kontrol edip tekrar dene.")

    monkeypatch.setattr(PackManager, "download_and_install", offline)
    monkeypatch.setattr(pack_store, "refresh_catalog", lambda *args: None)
    warnings = []
    monkeypatch.setattr(QMessageBox, "warning", lambda *args: warnings.append(args[2]))
    window.show_pack_store()
    window.pack_cards["cat-test-0"].action.click()
    wait_until(app, lambda: warnings)
    assert warnings and "bağlantı" in warnings[0]
    assert "çevrimdışı" in window.pack_store_notice.text()
    assert window.pack_cards["cat-test-0"].pack["status"] == "available"


def test_collection_search_matches_displayed_titles_in_any_language(app, window):
    ids = ["sample-gallery-86-v1", "sample-gallery-189-v1", "sample-gallery-101-v1"]
    register(window.database, ids)
    window.refresh_library()
    window.show_collection()
    window.show()
    app.processEvents()
    search = window.collection_search
    tiles = [w for w in window.findChildren(type(window.category_buttons["Tüm kategoriler"]).__mro__[0])
             if w.property("search_text") is not None]
    assert len(tiles) == 3

    def shown():
        wait_until(app, lambda: not window.collection_search_timer.isActive())
        return sorted(t.property("search_text") for t in tiles if not t.isHidden())

    search.setText("çiçekli")  # the display-only Turkish title of a former duplicate
    assert len(shown()) == 1
    search.setText("CICEKLI KAPLUMBAGA")  # case, accents and dotless i do not matter
    assert len(shown()) == 1
    search.setText("kaplumbağa")
    assert len(shown()) == 2
    search.setText("")
    assert len(shown()) == 3


def test_category_bar_wraps_many_categories_into_rows(app, window, monkeypatch):
    from pixel_coloring.ui import collection_browser

    names = [f"Uzun Bir Kategori Adı {n}" for n in range(34)]
    monkeypatch.setattr(collection_browser, "category_order", lambda: names)
    monkeypatch.setattr(collection_browser, "is_bundled_category", lambda name: True)
    window.resize(1280, 820)
    window.show_collection()
    window.show()
    app.processEvents()
    tabs = list(window.category_buttons.values())
    assert len(tabs) == 36
    rows = {tab.y() for tab in tabs}
    assert len(rows) >= 3  # several rows instead of two overflowing ones
    bar = tabs[0].parentWidget()
    assert all(tab.geometry().right() <= bar.width() for tab in tabs)


def test_scaled_thumbnails_are_cached(app, window):
    register(window.database, ["sample-gallery-86-v1"])
    window.refresh_library()
    first = window.thumbnail("sample-gallery-86-v1", 78, 72)
    assert ("sample-gallery-86-v1", 78, 72) in window.thumbnail_cache
    assert window.thumbnail("sample-gallery-86-v1", 78, 72).cacheKey() == first.cacheKey()
    window.forget_thumbnail("sample-gallery-86-v1")
    assert not window.thumbnail_cache


def test_store_fetches_new_previews_once_and_reuses_offline(app, window, monkeypatch):
    from io import BytesIO
    from unittest.mock import Mock

    from pixel_coloring.services.pack_manager import PackManager
    from pixel_coloring.ui import pack_store

    pack = dict(many_packs(1)[0], preview_count=4, status="available")
    data = packs.preview_paths(next(p["id"] for p in packs.embedded_manifest()["packs"]
                                    if not p.get("bundled")))[0].read_bytes()
    get = Mock(side_effect=lambda *args, **kwargs: BytesIO(data))
    monkeypatch.setattr("urllib.request.urlopen", get)
    monkeypatch.setattr(pack_store, "pack_by_id", lambda key: pack)
    monkeypatch.setattr(pack_store, "refresh_catalog", lambda *args: None)
    monkeypatch.setattr(PackManager, "list_downloadable", lambda self: [pack.copy()])
    for _ in range(2):
        window.show_pack_store()
        window.show()
        app.processEvents()
        card = window.pack_cards[pack["id"]]
        wait_until(app, lambda: len(card._ready_previews) == 4)
        assert len(card._ready_previews) == 4
        assert all(not thumb.pixmap().isNull() for thumb, _ in card.preview_slots)
        assert get.call_count == 4
        get.side_effect = OSError("offline")
