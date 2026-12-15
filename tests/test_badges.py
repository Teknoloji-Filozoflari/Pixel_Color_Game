"""Category badges: a ring fills as pictures are finished; a full ring earns a gold badge, celebrated once."""

import time

import numpy as np
import pytest
from PySide6.QtWidgets import QWidget
from test_store_experience import GALLERY, register

from pixel_coloring.importer.level_writer import read_level
from pixel_coloring.persistence.database import Database
from pixel_coloring.ui import badges, i18n

ANIMALS = ["sample-easy-20260921-hayvanlar-1", "sample-easymid-20260921-hayvanlar-1"]
NATURE = ["sample-easy-20260921-doga-1"]


def finish(database, painting_id, percent=100.0):
    size = read_level(GALLERY / f"{painting_id}.pcolor").target_map.size
    blob = np.packbits(np.full(size, percent >= 100, dtype=bool)).tobytes()
    with database.connect() as con:
        con.execute(
            "INSERT OR REPLACE INTO progress VALUES (?,?,?,?,?,?,?,?)",
            (painting_id, percent, size if percent >= 100 else 0, 0, time.time(), 1, blob, 0),
        )


@pytest.fixture
def window(app, tmp_path):
    from pixel_coloring.ui.main_window import MainWindow

    (tmp_path / "paintings").mkdir()
    database = Database(tmp_path / "progress.sqlite3")
    register(database, ANIMALS + NATURE)
    win = MainWindow(tmp_path, database)
    yield win
    if win.badge_dialog is not None:
        win.badge_dialog.close()
    win.close()
    win.deleteLater()
    i18n.set_language("tr")


def test_only_fully_finished_categories_count():
    meta = {
        "a": ("A", "Hayvanlar"), "b": ("B", "Hayvanlar"),
        "c": ("C", "Doğa"), "d": ("D", "İçe aktarılan"),
    }
    progress = {"a": (100.0,), "b": (99.9,), "c": (100.0,), "d": (100.0,)}
    assert badges.completed_categories(meta, progress) == {"Doğa"}
    progress["b"] = (100.0,)
    assert badges.completed_categories(meta, progress) == {"Hayvanlar", "Doğa"}
    assert badges.completed_categories(meta, {}) == set()


def test_category_progress_counts_finished_pictures():
    meta = {"a": ("A", "Hayvanlar"), "b": ("B", "Hayvanlar"), "c": ("C", "Doğa"), "d": ("D", "İçe aktarılan")}
    progress = {"a": (100.0,), "b": (60.0,), "d": (100.0,)}
    assert badges.category_progress(meta, progress) == {"Hayvanlar": (1, 2), "Doğa": (0, 1)}


def test_untouched_categories_show_an_empty_ring_only_on_the_shelf(window):
    window.show_collection()
    tabs = window.category_buttons
    assert not any(tab.property("badge") or tab.property("ring") for tab in tabs.values())
    shelf = badges.BadgeShelf(window)
    assert (shelf.cards, shelf.rings) == (0, 2)
    shelf.close()


def test_ring_fills_as_pictures_are_finished(window):
    finish(window.database, ANIMALS[0])
    finish(window.database, ANIMALS[1], 50.0)
    window.show_collection()
    assert window.badge_dialog is None  # half a category is not celebrated
    tab = window.category_buttons["Hayvanlar"]
    assert tab.property("ring") == 0.5 and not tab.property("badge")
    assert tab.accessibleName() == "Hayvanlar, 1 / 2 resim"
    assert not window.category_buttons["Doğa"].property("ring")
    shelf = badges.BadgeShelf(window)
    assert (shelf.cards, shelf.rings) == (0, 2)
    names = [card.accessibleName() for card in shelf.findChildren(QWidget, "badgeCard")]
    assert "Hayvanlar rozeti, 1 / 2 resim" in names
    shelf.close()


def test_finishing_a_category_earns_and_celebrates_its_badge_once(app, window):
    for pid in ANIMALS:
        finish(window.database, pid)
    finish(window.database, NATURE[0], 40.0)
    window.show_collection()
    dialog = window.badge_dialog
    assert isinstance(dialog, badges.BadgeCelebration)
    assert dialog.categories == ["Hayvanlar"]
    dialog.close()

    tabs = window.category_buttons
    assert tabs["Hayvanlar"].property("badge") is True
    assert tabs["Hayvanlar"].accessibleName() == "Hayvanlar, tamamlandı"
    assert not tabs["Doğa"].property("badge")
    assert set(window.database.get_settings()["badges"]) == {"Hayvanlar"}

    window.badge_dialog = None
    window.show_collection()
    assert window.badge_dialog is None  # celebrated only once

    shelf = badges.BadgeShelf(window)
    assert (shelf.cards, shelf.rings) == (1, 1)
    shelf.close()


def test_restarting_a_picture_keeps_the_badge(window):
    for pid in ANIMALS:
        finish(window.database, pid)
    window.show_collection()
    window.badge_dialog.close()
    finish(window.database, ANIMALS[0], 0.0)
    window.badge_dialog = None
    window.show_collection()
    assert window.category_buttons["Hayvanlar"].property("badge") is True
    assert window.badge_dialog is None


def test_badges_earned_before_the_update_arrive_quietly(app, tmp_path):
    from pixel_coloring.ui.main_window import MainWindow

    (tmp_path / "paintings").mkdir()
    database = Database(tmp_path / "progress.sqlite3")
    register(database, ANIMALS)
    for pid in ANIMALS:
        finish(database, pid)
    win = MainWindow(tmp_path, database)
    try:
        assert win.badge_dialog is None
        assert win.category_buttons["Hayvanlar"].property("badge") is True
    finally:
        win.close()
        win.deleteLater()


def test_badge_texts_follow_the_language(window):
    for pid in ANIMALS:
        finish(window.database, pid)
    i18n.set_language("en")
    window.settings["language"] = "en"
    window.show_collection()
    assert window.badge_dialog.accessibleName() == "Animals completed!"
    window.badge_dialog.close()
