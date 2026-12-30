"""Choosing, naming and deleting the player's own categories."""

from PySide6.QtWidgets import QComboBox, QInputDialog, QLineEdit, QMenu, QMessageBox

from ..services import user_categories
from ..services.packs import category_order
from .i18n import search_key, tr, translate_error

IMPORTED = 'İçe aktarılan'
_NEW = 'new'


def plain(text):
    """Buttons and menus read "&" as a shortcut marker; show the player's text as typed."""
    return text.replace('&', '&&')


def caption(window, key):
    """What a category is called on screen."""
    if key == IMPORTED:
        return tr('Yüklenenler')
    if user_categories.is_user_category(key):
        return window.user_categories.get(user_categories.category_id(key), '')
    return tr(key)


def ask_name(window, title, current='', parent=None):
    """Ask until the name is valid; returns None when the player cancels."""
    taken = [name for name in window.user_categories.values() if name != current]
    for key in (*category_order(), IMPORTED):
        taken += [key, caption(window, key)]
    taken.append(tr('Tümü'))
    text, hint = current, tr('Kategori adı')
    while True:
        text, accepted = QInputDialog.getText(parent or window, title, hint, QLineEdit.EchoMode.Normal, text)
        if not accepted:
            return None
        try:
            return user_categories.clean_name(text, taken, search_key)
        except ValueError as exc:
            hint = translate_error(exc) + '\n' + tr('Kategori adı')


def create_category(window, parent=None):
    """Returns the new category's id, or None."""
    name = ask_name(window, tr('Yeni kategori'), parent=parent)
    if name is None:
        return None
    try:
        created = user_categories.create(window.database, name)
    except Exception as exc:
        window.error(tr('Kategori kaydedilemedi'), exc)
        return None
    window.user_categories[created] = name
    return created


def open_new_category(window):
    created = create_category(window)
    if created is not None:
        window.collection_category = user_categories.category_key(created)
        window.show_collection()


def rename_category(window, id):
    name = ask_name(window, tr('Kategoriyi yeniden adlandır'), window.user_categories[id])
    if name is None or name == window.user_categories[id]:
        return
    try:
        user_categories.rename(window.database, id, name)
    except Exception as exc:
        window.error(tr('Kategori kaydedilemedi'), exc)
        return
    window.user_categories[id] = name
    window.show_collection()


def delete_category(window, id):
    answer = QMessageBox.question(
        window, tr('Kategoriyi sil'),
        tr('“{name}” kategorisi silinsin mi?\nİçindeki resimler ve boyama ilerlemen silinmez; '
           'resimler Yüklenenler sekmesine döner.', name=window.user_categories[id]),
        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No,
    )
    if answer != QMessageBox.StandardButton.Yes:
        return
    try:
        user_categories.delete(window.database, id)
        window.refresh_library()
    except Exception as exc:
        window.error(tr('Kategori silinemedi'), exc)
        return
    window.collection_category = IMPORTED
    window.show_collection()


def move_painting(window, painting_id, id):
    try:
        user_categories.assign(window.database, painting_id, id)
        window.refresh_library()
    except Exception as exc:
        window.error(tr('Resim taşınamadı'), exc)
        return
    window.show_collection()
    window.statusBar().showMessage(
        tr('Resim taşındı: {category}', category=caption(window, window.metadata[painting_id][1])), 5000)


def move_menu(window, painting_id, parent):
    """Every place an imported picture can go; its current place is checked."""
    menu = QMenu(parent)
    current = user_categories.category_id(window.metadata[painting_id][1])
    for id, name in [(None, tr('Yüklenenler')), *window.user_categories.items()]:
        action = menu.addAction(plain(name))
        action.setCheckable(True)
        action.setChecked(id == current)
        action.triggered.connect(lambda checked=False, target=id: move_painting(window, painting_id, target))
    menu.addSeparator()

    def move_to_new():
        created = create_category(window)
        if created is not None:
            move_painting(window, painting_id, created)

    menu.addAction(tr('Yeni kategori…'), move_to_new)
    return menu


class CategoryCombo(QComboBox):
    """Where a new import goes; starts on the user category that is open in the collection."""

    def __init__(self, window):
        super().__init__()
        self.window_ = window
        self.setObjectName('importCategory')
        self.setAccessibleName(tr('Kategori'))
        self.addItem(tr('Yüklenenler'), None)
        for id, name in window.user_categories.items():
            self.addItem(name, id)
        self.addItem(tr('Yeni kategori…'), _NEW)
        self.chosen = 0
        self.choose(user_categories.category_id(window.collection_category))
        self.activated.connect(self.picked)

    def choose(self, id):
        self.chosen = max(0, self.findData(id)) if id is not None else 0
        self.setCurrentIndex(self.chosen)

    def picked(self, index):
        if self.itemData(index) != _NEW:
            self.chosen = index
            return
        created = create_category(self.window_, self)
        if created is not None:
            self.insertItem(self.count() - 1, self.window_.user_categories[created], created)
            self.chosen = self.count() - 2
        self.setCurrentIndex(self.chosen)

    def category_id(self):
        return self.itemData(self.chosen)
