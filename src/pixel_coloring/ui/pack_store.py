"""In-app content store for optional category packs — dense 2-up card grid."""

from __future__ import annotations

import logging
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QProgressBar,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ..services.pack_manager import PackCancelled, PackError, PackManager
from ..services.packs import format_bytes, load_catalog, preview_paths
from .i18n import number, tr, translate_error
from .widgets import button, label

STORE_COLUMNS = 2

DIFFICULTY_ORDER = [
    "Çok Kolay",
    "Kolay",
    "Kolay-Orta",
    "Orta",
    "Orta-Zor",
    "Zor",
    "Uzman",
]


def _pack_stats(pack: dict) -> dict:
    catalog = {item["id"]: item for item in load_catalog()}
    difficulties = Counter()
    for painting_id in pack.get("painting_ids") or []:
        item = catalog.get(painting_id)
        if item and item.get("difficulty"):
            difficulties[item["difficulty"]] += 1
    count = pack.get("painting_count") or len(pack.get("painting_ids") or [])
    return {
        "count": count,
        "bytes": int(pack.get("bytes") or 0),
        "difficulties": difficulties,
    }


def _difficulty_summary(difficulties: Counter) -> str:
    parts = []
    for name in DIFFICULTY_ORDER:
        amount = difficulties.get(name, 0)
        if amount:
            parts.append(f"{tr(name)} {number(amount)}")
    if not parts:
        return ""
    if len(parts) <= 3:
        return " · ".join(parts)
    easiest = next((n for n in DIFFICULTY_ORDER if difficulties.get(n)), None)
    hardest = next((n for n in reversed(DIFFICULTY_ORDER) if difficulties.get(n)), None)
    if easiest and hardest and easiest != hardest:
        return tr("{easy} – {hard}", easy=tr(easiest), hard=tr(hardest))
    return parts[0]


class PackCard(QFrame):
    """One downloadable pack tile used in the store grid."""

    download_requested = Signal(str)
    open_requested = Signal(str)
    cancel_requested = Signal(str)
    remove_requested = Signal(str)

    def __init__(self, pack: dict, parent=None):
        super().__init__(parent)
        self.pack = pack
        self.setObjectName("packCard")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.setMinimumHeight(260)
        self.setStyleSheet(
            """
            QFrame#packCard {background:#1C2928; border:1px solid #496B62; border-radius:14px;}
            QLabel#packTitle {color:#F0F5F3; font-size:18px; font-weight:800;}
            QLabel#packMeta {color:#AEB9C4; font-size:12px;}
            QLabel#packDesc {color:#D4E8E2; font-size:13px;}
            QLabel#statChip {background:#263C3B; color:#D4E8E2; border-radius:8px;
                padding:6px 10px; font-size:12px; font-weight:600;}
            """
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)

        title_row = QHBoxLayout()
        title = label(tr(pack["category"]), None)
        title.setObjectName("packTitle")
        title.setWordWrap(False)
        title.setTextFormat(Qt.TextFormat.PlainText)
        title_row.addWidget(title, 1)
        self.badge = label("", None)
        self.badge.setObjectName("packMeta")
        self.badge.setWordWrap(False)
        title_row.addWidget(self.badge, alignment=Qt.AlignmentFlag.AlignRight)
        layout.addLayout(title_row)

        stats = _pack_stats(pack)
        chips = QHBoxLayout()
        chips.setSpacing(8)
        for text in (
            tr("{count} resim", count=number(stats["count"])),
            format_bytes(stats["bytes"]),
        ):
            chip = label(text, None)
            chip.setObjectName("statChip")
            chip.setWordWrap(False)
            chips.addWidget(chip)
        chips.addStretch()
        layout.addLayout(chips)

        description = pack.get("description") or ""
        if description:
            desc = label(tr(description), None)
            desc.setObjectName("packDesc")
            desc.setWordWrap(True)
            layout.addWidget(desc)

        mix = _difficulty_summary(stats["difficulties"])
        if mix:
            difficulty = label(tr("Zorluk: {mix}", mix=mix), None)
            difficulty.setObjectName("packMeta")
            difficulty.setWordWrap(False)
            layout.addWidget(difficulty)

        previews = QHBoxLayout()
        previews.setSpacing(8)
        for path in preview_paths(pack["id"])[:4]:
            thumb = QLabel()
            thumb.setFixedSize(118, 92)
            thumb.setAlignment(Qt.AlignmentFlag.AlignCenter)
            thumb.setStyleSheet(
                "background:#263C3B; border-radius:8px; border:1px solid #3F5A54;"
            )
            pixmap = QPixmap(str(path))
            if not pixmap.isNull():
                thumb.setPixmap(
                    pixmap.scaled(
                        118,
                        92,
                        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                        Qt.TransformationMode.SmoothTransformation,
                    )
                )
            previews.addWidget(thumb)
        previews.addStretch()
        layout.addLayout(previews)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setTextVisible(True)
        self.progress.setFixedHeight(16)
        self.progress.hide()
        layout.addWidget(self.progress)

        actions = QHBoxLayout()
        self.action = button(tr("İndir"), lambda: self.download_requested.emit(pack["id"]), True)
        self.action.setMinimumWidth(140)
        self.action.setFixedHeight(40)
        actions.addWidget(self.action)
        self.open_button = button(tr("Boyamaya git"), lambda: self.open_requested.emit(pack["id"]))
        self.open_button.setFixedHeight(40)
        actions.addWidget(self.open_button)
        self.cancel_button = button(tr("İptal"), lambda: self.cancel_requested.emit(pack["id"]))
        self.cancel_button.setFixedHeight(40)
        actions.addWidget(self.cancel_button)
        actions.addStretch()
        self.remove_button = button(tr("Kaldır"), lambda: self.remove_requested.emit(pack["id"]))
        self.remove_button.setFixedHeight(40)
        self.remove_button.setAccessibleName(tr("Paketi kaldır"))
        actions.addWidget(self.remove_button)
        layout.addLayout(actions)
        self.apply_status(pack.get("status", "available"))

    def apply_status(self, status: str):
        self.pack["status"] = status
        size = format_bytes(int(self.pack.get("bytes") or 0))
        downloading = status == "downloading"
        self.progress.setVisible(downloading)
        self.cancel_button.setVisible(downloading)
        self.cancel_button.setEnabled(downloading)
        self.remove_button.setVisible(status in ("installed", "update"))
        self.open_button.setVisible(status == "update")
        self.action.setEnabled(not downloading)
        if status == "installed":
            self.badge.setText(tr("Yüklü"))
            self.action.setText(tr("Boyamaya git"))
        elif status == "update":
            self.badge.setText(tr("Güncelleme var"))
            self.action.setText(tr("Güncelle (~{size})", size=size))
        elif downloading:
            self.badge.setText(tr("İndiriliyor…"))
            self.action.setText(tr("İndiriliyor…"))
        else:
            self.badge.setText(tr("İndirilebilir"))
            self.action.setText(tr("İndir (~{size})", size=size))
        self.action.setAccessibleName(self.action.text())

    def set_progress(self, done: int, total: int, phase: str):
        if not total:
            return
        percent = max(0, min(100, int(100 * done / total)))
        labels = {
            "download": tr("İndiriliyor… %{percent}", percent=number(percent)),
            "verify": tr("Doğrulanıyor…"),
            "extract": tr("Açılıyor… %{percent}", percent=number(percent)),
            "install": tr("Kuruluyor… %{percent}", percent=number(percent)),
        }
        self.progress.show()
        self.progress.setValue(percent)
        self.progress.setFormat(labels.get(phase, tr("İndiriliyor… %{percent}", percent=number(percent))))


class StoreGrid(QWidget):
    """Host widget for the pack card QGridLayout (always 2 columns)."""

    resized = Signal()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.resized.emit()


def build_pack_store(window, root):
    manager = PackManager(window.data_dir, window.database)
    window.pack_manager = manager

    scroll = QScrollArea()
    scroll.setObjectName("packStoreScroll")
    scroll.setWidgetResizable(True)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    container = StoreGrid()
    container.setObjectName("packStoreGrid")
    grid = QGridLayout(container)
    grid.setContentsMargins(0, 0, 8, 8)
    grid.setHorizontalSpacing(16)
    grid.setVerticalSpacing(16)
    grid.setAlignment(Qt.AlignmentFlag.AlignTop)
    grid.setColumnStretch(0, 1)
    grid.setColumnStretch(1, 1)
    scroll.setWidget(container)
    root.addWidget(scroll, 1)

    cards = {}
    packs = manager.list_downloadable()
    worker = getattr(window, "pack_worker", None)
    if worker is None:
        worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="packs")
        window.pack_worker = worker

    def open_category(category: str):
        window.collection_category = category
        window.refresh_library()
        window.show_collection()

    def on_action(pack_id: str):
        card = cards[pack_id]
        if card.pack.get("status") == "installed":
            open_category(card.pack["category"])
            return
        if getattr(window, "pack_job", None):
            window.statusBar().showMessage(tr("Önce süren indirmenin bitmesini bekle."), 5000)
            return
        previous = card.pack.get("status", "available")
        card.apply_status("downloading")
        card.set_progress(0, 100, "download")
        updates = []
        cancel = threading.Event()
        window.pack_cancel = cancel

        def report(done, total, phase):
            updates.append((done, total, phase))

        def work():
            return manager.download_and_install(pack_id, progress=report, cancel=cancel)

        window.pack_job = worker.submit(work)
        window.pack_job_pack_id = pack_id
        timer = QTimer(window)

        def poll():
            while updates:
                done, total, phase = updates.pop(0)
                card.set_progress(done, total, phase)
            job = getattr(window, "pack_job", None)
            if job is None or not job.done():
                return
            timer.stop()
            window.pack_job = None
            window.pack_cancel = None
            try:
                job.result()
            except PackCancelled:
                card.apply_status(previous)
                window.statusBar().showMessage(tr("İndirme iptal edildi"), 6000)
                return
            except PackError as exc:
                card.apply_status(previous)
                QMessageBox.warning(window, tr("İndirme başarısız"), translate_error(exc))
                return
            except Exception as exc:
                card.apply_status(previous)
                window.error(tr("İndirme başarısız"), exc)
                return
            card.apply_status(manager.status(pack_id))
            window.thumbnail_cache.clear()
            window.refresh_library()
            window.statusBar().showMessage(
                tr("‘{category}’ paketi hazır", category=tr(card.pack["category"])),
                6000,
            )
            open_category(card.pack["category"])

        timer.timeout.connect(poll)
        timer.start(100)
        window.pack_poll_timer = timer

    def on_cancel(pack_id: str):
        cancel = getattr(window, "pack_cancel", None)
        if cancel is not None and getattr(window, "pack_job_pack_id", None) == pack_id:
            cancel.set()
            cards[pack_id].cancel_button.setEnabled(False)

    def on_remove(pack_id: str):
        card = cards[pack_id]
        if getattr(window, "pack_job", None):
            window.statusBar().showMessage(tr("Önce süren indirmenin bitmesini bekle."), 5000)
            return
        category = tr(card.pack["category"])
        saved = manager.saved_progress_count(pack_id)
        box = QMessageBox(window)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle(tr("Paketi kaldır"))
        text = tr("‘{category}’ paketinin resimleri bu cihazdan silinsin mi?", category=category)
        if saved:
            text += "\n\n" + tr("{count} resimde boyama ilerlemen var.", count=number(saved))
        box.setText(text)
        keep = box.addButton(tr("Kaldır, ilerlemeyi sakla"), QMessageBox.ButtonRole.AcceptRole)
        wipe = None
        if saved:
            wipe = box.addButton(tr("Kaldır ve ilerlemeyi sil"), QMessageBox.ButtonRole.DestructiveRole)
        dismiss = box.addButton(QMessageBox.StandardButton.Cancel)
        box.setDefaultButton(dismiss)
        box.exec()
        clicked = box.clickedButton()
        if clicked is None or clicked not in (keep, wipe):
            return
        try:
            window.saver.flush()
            manager.uninstall(pack_id, keep_progress=clicked is keep)
        except Exception as exc:
            window.error(tr("Paket kaldırılamadı"), exc)
            return
        for painting_id in card.pack.get("painting_ids") or []:
            window.thumbnail_cache.pop(painting_id, None)
        window.refresh_library()
        card.apply_status(manager.status(pack_id))
        window.statusBar().showMessage(tr("‘{category}’ paketi kaldırıldı", category=category), 6000)

    def on_open(pack_id: str):
        open_category(cards[pack_id].pack["category"])

    for pack in packs:
        card = PackCard(pack)
        card.download_requested.connect(on_action)
        card.cancel_requested.connect(on_cancel)
        card.remove_requested.connect(on_remove)
        card.open_requested.connect(on_open)
        cards[pack["id"]] = card

    refresh_catalog(window, worker)

    def arrange():
        # Desktop store is always a composed 2-up grid — never a 1-column list.
        columns = STORE_COLUMNS
        for card in cards.values():
            grid.removeWidget(card)
            card.hide()
        for index, card in enumerate(cards.values()):
            grid.addWidget(card, index // columns, index % columns)
            card.show()
        for column in range(STORE_COLUMNS):
            grid.setColumnStretch(column, 1)

    container.resized.connect(arrange)
    arrange()
    QTimer.singleShot(0, arrange)
    window.pack_cards = cards
    window.pack_store_grid = container
    window.pack_store_columns = STORE_COLUMNS


def refresh_catalog(window, worker):
    """Once per session, fetch the signed catalog in the background; rebuild the store if it changed."""
    if getattr(window, "catalog_refresh_started", False):
        return
    window.catalog_refresh_started = True
    from ..services import catalog_index

    job = worker.submit(catalog_index.refresh, window.data_dir)
    timer = QTimer(window)

    def poll():
        if not job.done():
            return
        timer.stop()
        try:
            result = job.result()
        except Exception as exc:
            logging.getLogger(__name__).info("Catalog refresh skipped: %s", exc)
            return
        grid = getattr(window, "pack_store_grid", None)
        if result != "updated" or getattr(window, "pack_job", None) or grid is None:
            return
        try:
            visible = grid.isVisible()
        except RuntimeError:  # store page already closed
            return
        if visible:
            window.show_pack_store()

    timer.timeout.connect(poll)
    timer.start(200)
    window.catalog_poll_timer = timer
