"""Faz 5: names for assistive technology, keyboard play, high contrast and interface size."""

import json
import sqlite3

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (
    QAbstractButton,
    QAbstractSlider,
    QAbstractSpinBox,
    QApplication,
    QComboBox,
    QLineEdit,
    QWidget,
)
from test_store_experience import register

from pixel_coloring.importer.level_writer import read_level
from pixel_coloring.persistence.database import Database
from pixel_coloring.ui import i18n, theme

INTERACTIVE = (QAbstractButton, QComboBox, QLineEdit, QAbstractSpinBox, QAbstractSlider)
PAINTING = "sample-gallery-86-v1"


@pytest.fixture
def window(app, tmp_path):
    from pixel_coloring.ui.main_window import MainWindow

    (tmp_path / "paintings").mkdir()
    database = Database(tmp_path / "progress.sqlite3")
    register(database, [PAINTING])
    win = MainWindow(tmp_path, database)
    win.refresh_library()
    win.resize(1280, 820)
    yield win
    if win.game is not None:
        win.game.dispose()
    win.close()
    win.deleteLater()
    theme.apply_theme(app)
    i18n.set_language("tr")


def unnamed(app, win):
    win.show()
    app.processEvents()
    missing = []
    for widget in win.findChildren(QWidget):
        if not isinstance(widget, INTERACTIVE) or not widget.isVisible():
            continue
        text = widget.text().strip() if isinstance(widget, QAbstractButton) else ""
        if not (widget.accessibleName().strip() or text):
            missing.append((type(widget).__name__, widget.objectName(), widget.toolTip()))
    return missing


@pytest.mark.parametrize("language", ["tr", "en", "ru"])
def test_every_visible_control_has_a_name(app, window, language):
    i18n.set_language(language)
    window.settings["language"] = language
    window.show_collection()
    assert unnamed(app, window) == []
    window.show_pack_store()
    assert unnamed(app, window) == []
    window.show_settings()
    assert unnamed(app, window) == []
    window.show_game((read_level(window.paths[PAINTING]), None))
    assert unnamed(app, window) == []


def test_keyboard_alone_can_choose_a_color_and_paint(app, window):
    window.show_game((read_level(window.paths[PAINTING]), None))
    window.show()
    app.processEvents()
    game = window.game
    canvas = game.canvas
    canvas.setFocus()
    app.processEvents()

    cell = canvas.center_cell()
    assert cell is not None
    painting = game.session.painting
    wanted = int(painting.target_map[cell[1], cell[0]])
    order = list(game.session.palette_order)
    for _ in range(len(order)):  # ] steps through the palette until the needed color is chosen
        if game.session.selected == wanted:
            break
        QTest.keyClick(canvas, Qt.Key.Key_BracketRight)
    assert game.session.selected == wanted
    assert str(game.session.color_numbers[wanted]) in game.palette.accessibleName()

    before = int(painting.painted_count)
    QTest.keyClick(canvas, Qt.Key.Key_Space)
    assert painting.painted_mask[cell[1], cell[0]]
    assert int(painting.painted_count) == before + 1
    assert canvas.keyboard_cell == cell

    QTest.keyClick(canvas, Qt.Key.Key_BracketLeft)
    assert game.session.selected == order[(order.index(wanted) - 1) % len(order)]


def test_ctrl_f_jumps_to_search(app, window):
    window.show_collection()
    window.show()
    app.processEvents()
    QTest.keyClick(window, Qt.Key.Key_F, Qt.KeyboardModifier.ControlModifier)
    assert QApplication.focusWidget() is window.collection_search
    window.show_pack_store()
    app.processEvents()
    QTest.keyClick(window, Qt.Key.Key_F, Qt.KeyboardModifier.ControlModifier)
    assert QApplication.focusWidget() is window.pack_store_search


def test_high_contrast_and_interface_size_are_saved(app, window, tmp_path):
    window.show_settings()
    window.show()
    app.processEvents()
    contrast = next(w for w in window.findChildren(QAbstractButton) if w.text() == "Yüksek kontrast")
    contrast.setChecked(True)
    larger = next(w for w in window.findChildren(QAbstractButton) if w.accessibleName() == "Arayüz boyutu 130%")
    larger.setChecked(True)
    save = next(w for w in window.findChildren(QAbstractButton) if w.text() == "Tercihleri kaydet")
    save.click()
    assert theme.HIGH_CONTRAST in app.styleSheet()
    saved = window.database.get_settings()
    assert saved["high_contrast"] is True and saved["ui_scale"] == 1.3
    assert theme.saved_ui_scale(tmp_path) == 1.3


def test_saved_ui_scale_ignores_missing_or_odd_values(tmp_path):
    assert theme.saved_ui_scale(tmp_path) == 1.0
    Database(tmp_path / "progress.sqlite3").set_settings({"ui_scale": 7})
    assert theme.saved_ui_scale(tmp_path) == 1.0
    with sqlite3.connect(tmp_path / "progress.sqlite3") as con:
        con.execute("INSERT OR REPLACE INTO settings VALUES ('ui_scale', ?)", ("not json",))
    assert theme.saved_ui_scale(tmp_path) == 1.0
    Database(tmp_path / "progress.sqlite3").set_settings({"ui_scale": json.loads("1.15")})
    assert theme.saved_ui_scale(tmp_path) == 1.15


def test_settings_use_two_columns_when_wide_and_one_when_narrow(app, window):
    window.resize(1600, 900)
    window.show_settings()
    window.show()
    app.processEvents()
    assert window.settings_columns.side_by_side
    save = next(w for w in window.findChildren(QAbstractButton) if w.text() == "Tercihleri kaydet")
    assert save.isVisible()  # outside the scroll area
    window.settings_columns.arrange(600)  # the window's minimum width is wider than this
    assert not window.settings_columns.side_by_side
    window.settings_columns.arrange(1200)
    assert window.settings_columns.side_by_side


def test_check_boxes_have_a_visible_box(app):
    sheet = app.styleSheet()
    assert "QCheckBox::indicator" in sheet
    assert "check.svg" in sheet and "CHECK_ICON" not in sheet
