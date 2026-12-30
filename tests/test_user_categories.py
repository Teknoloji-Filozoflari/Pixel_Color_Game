"""The player's own categories: pictures and progress must survive every category change."""

import time
from queue import SimpleQueue
from threading import Event

import numpy as np
import pytest
from PIL import Image

from pixel_coloring.core.painting import Painting
from pixel_coloring.importer.batch import import_batch
from pixel_coloring.importer.level_writer import write_level
from pixel_coloring.persistence.database import Database
from pixel_coloring.services import user_categories as uc


def add_picture(tmp_path, database, id='mine'):
    folder = tmp_path / 'paintings'
    folder.mkdir(exist_ok=True)
    painting = Painting(id, 'Kedi', np.array([[255, 0, 0], [0, 0, 255]]), np.array([[0, 1], [1, 0]]),
                        'İçe aktarılan')
    path = folder / (id + '.pcolor')
    write_level(painting, path)
    database.register(painting, path)
    return painting


def save_progress(database, painting):
    painting.painted_mask[0, 0] = True
    blob = np.packbits(painting.painted_mask).tobytes()
    database.save((painting.id, 25.0, 1, 0, time.time(), 1, blob, 0))


@pytest.fixture
def database(tmp_path):
    return Database(tmp_path / 'save.sqlite3')


@pytest.fixture
def window(app, tmp_path, database):
    from pixel_coloring.ui.main_window import MainWindow

    save_progress(database, add_picture(tmp_path, database))
    win = MainWindow(tmp_path, database)
    yield win
    win.close()


def answer(monkeypatch, *replies):
    """Script the name dialog; a None reply cancels it."""
    from PySide6.QtWidgets import QInputDialog

    replies = list(replies)

    def get_text(*args):
        reply = replies.pop(0)
        return (reply or '', reply is not None)

    monkeypatch.setattr(QInputDialog, 'getText', get_text)
    return replies


def test_deleting_a_category_keeps_pictures_and_progress(tmp_path, database):
    painting = add_picture(tmp_path, database)
    save_progress(database, painting)
    family = uc.create(database, 'Ailem')
    uc.assign(database, 'mine', family)
    assert uc.memberships(database) == {'mine': family}
    uc.delete(database, family)
    assert uc.memberships(database) == {} and uc.list_categories(database) == []
    assert database.progress_map()['mine'][1] == 1
    # An id is never reused, so a stale reference cannot point at a different category.
    assert uc.create(database, 'Yeni') != family


def test_deleting_a_picture_clears_its_membership(tmp_path, database):
    from pixel_coloring.services.library import delete_imported

    add_picture(tmp_path, database)
    uc.assign(database, 'mine', uc.create(database, 'Ailem'))
    delete_imported(database, 'mine', tmp_path / 'paintings')
    assert uc.memberships(database) == {}


def test_assign_moves_and_ignores_a_category_deleted_meanwhile(tmp_path, database):
    add_picture(tmp_path, database)
    first, second = uc.create(database, 'Bir'), uc.create(database, 'İki')
    uc.assign(database, 'mine', first)
    uc.assign(database, 'mine', second)
    assert uc.memberships(database) == {'mine': second}
    uc.delete(database, first)
    uc.assign(database, 'mine', first)
    assert uc.memberships(database) == {}
    with pytest.raises(ValueError):
        uc.assign(database, 'sample-1', second)


def test_names_are_cleaned_and_checked():
    assert uc.clean_name('  Kedi   lerim ') == 'Kedi lerim'
    for bad in ('', '   ', 'x' * (uc.MAX_NAME_LENGTH + 1), 'AILEM'):
        with pytest.raises(ValueError):
            uc.clean_name(bad, ['ailem'])


def test_batch_import_places_pictures_in_the_category(tmp_path, database):
    source = tmp_path / 'a.png'
    Image.new('RGB', (4, 4), '#ff0000').save(source)
    family = uc.create(database, 'Ailem')
    result = import_batch([source], (10, 10), None, tmp_path, database, Event(), SimpleQueue(), family)
    assert result.errors == [] and uc.memberships(database) == {result.imported[0]: family}


def test_batch_import_survives_a_failing_category(tmp_path, database, monkeypatch):
    source = tmp_path / 'a.png'
    Image.new('RGB', (4, 4), '#ff0000').save(source)

    def fail(*args):
        raise OSError('disk')

    monkeypatch.setattr(uc, 'assign', fail)
    result = import_batch([source], (10, 10), None, tmp_path, database, Event(), SimpleQueue(), 1)
    assert (tmp_path / (result.imported[0] + '.pcolor')).is_file()


def test_create_move_rename_and_delete_in_the_collection(window, database, monkeypatch):
    from PySide6.QtWidgets import QMessageBox, QPushButton

    from pixel_coloring.ui import badges, category_picker

    # Taken and empty names are asked again; "doga" is the built-in Doğa.
    left = answer(monkeypatch, ' ', 'doga', 'Kedi & Köpek')
    category_picker.open_new_category(window)
    assert left == []
    (family, name), = uc.list_categories(database)
    key = uc.category_key(family)
    assert name == 'Kedi & Köpek' and window.collection_category == key
    assert window.category_buttons[key].text() == 'Kedi && Köpek'

    window.collection_category = category_picker.IMPORTED
    window.collection_selected = 'mine'
    window.show_collection()
    menu = window.stack.currentWidget().findChild(QPushButton, 'moveToCategory').menu()
    next(a for a in menu.actions() if a.text() == 'Kedi && Köpek').trigger()
    assert window.metadata['mine'][1] == key
    assert badges.category_progress(window.metadata, {'mine': (100,)}) == {}

    answer(monkeypatch, 'Dostlar')
    category_picker.rename_category(window, family)
    assert window.category_buttons[key].text() == 'Dostlar'
    answer(monkeypatch, None)
    category_picker.rename_category(window, family)
    assert uc.list_categories(database) == [(family, 'Dostlar')]

    monkeypatch.setattr(QMessageBox, 'question', lambda *args: QMessageBox.StandardButton.No)
    category_picker.delete_category(window, family)
    assert key in window.category_buttons
    monkeypatch.setattr(QMessageBox, 'question', lambda *args: QMessageBox.StandardButton.Yes)
    category_picker.delete_category(window, family)
    assert key not in window.category_buttons
    assert window.metadata['mine'][1] == window.collection_category == category_picker.IMPORTED
    assert database.progress_map()['mine'][1] == 1


def test_rename_and_delete_show_only_on_own_categories(app, window, database):
    from PySide6.QtWidgets import QPushButton

    family = uc.create(database, 'Ailem')
    window.refresh_library()
    window.show_collection()
    window.show()

    def visible():
        app.processEvents()
        return [b.text() for b in window.stack.currentWidget().findChildren(QPushButton)
                if b.isVisible() and b.text() in ('Yeniden adlandır', 'Kategoriyi sil')]

    assert visible() == []
    window.category_buttons[uc.category_key(family)].click()
    assert len(visible()) == 2
    window.category_buttons['Doğa'].click()
    assert visible() == []


def test_import_dialog_category_choice(window, tmp_path, monkeypatch):
    from pixel_coloring.ui.batch_import import BatchImportDialog

    answer(monkeypatch, 'Ailem', None)
    dialog = BatchImportDialog([tmp_path / 'a.png'], window)
    combo = dialog.category
    assert dialog.category_id() is None
    combo.picked(combo.count() - 1)
    created = dialog.category_id()
    assert window.user_categories == {created: 'Ailem'} and combo.currentText() == 'Ailem'
    combo.setCurrentIndex(combo.count() - 1)
    combo.picked(combo.count() - 1)  # cancelled: the earlier choice comes back
    assert dialog.category_id() == created and combo.currentText() == 'Ailem'
    dialog.deleteLater()
    # The next import starts on the category that is open.
    window.collection_category = uc.category_key(created)
    again = BatchImportDialog([tmp_path / 'a.png'], window)
    assert again.category_id() == created
    again.deleteLater()


def test_window_batch_import_opens_the_chosen_category(window, tmp_path, database, monkeypatch):
    from PySide6.QtWidgets import QDialog

    from pixel_coloring.ui.batch_import import BatchImportDialog

    source = tmp_path / 'a.png'
    Image.new('RGB', (4, 4), '#00ff00').save(source)
    family = uc.create(database, 'Ailem')
    window.refresh_library()
    window.collection_category = uc.category_key(family)
    monkeypatch.setattr(BatchImportDialog, 'exec', lambda self: QDialog.DialogCode.Accepted)
    window.begin_batch([source])
    result = window.job.result(timeout=5)
    window.poll()
    assert uc.memberships(database) == {result.imported[0]: family}
    assert window.collection_category == uc.category_key(family)


def test_older_save_gains_the_tables(tmp_path):
    import sqlite3

    path = tmp_path / 'old.sqlite3'
    add_picture(tmp_path, Database(path))
    con = sqlite3.connect(path)
    con.executescript('DROP TABLE user_category_paintings; DROP TABLE user_categories;')
    con.close()
    database = Database(path)
    uc.assign(database, 'mine', uc.create(database, 'Ailem'))
    assert len(uc.memberships(database)) == 1
