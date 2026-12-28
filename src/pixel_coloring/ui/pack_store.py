"""In-app content store for optional category packs: searchable, filterable card grid."""

from __future__ import annotations

import logging
import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from PIL import Image
from PySide6.QtCore import QEvent, QObject, Qt, QTimer, Signal
from PySide6.QtGui import QImage, QKeySequence, QPixmap, QShortcut
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from ..services.pack_manager import PackCancelled, PackError, PackManager
from ..services.packs import format_bytes, load_catalog, pack_by_id, preview_paths
from ..services.store_previews import fetch_preview, preview_count, read_preview
from .i18n import number, search_key, tr, translate_error
from .widgets import button, label

STORE_COLUMNS = 2  # narrowest grid; wide windows get up to MAX_STORE_COLUMNS
MAX_STORE_COLUMNS = 4
CARD_WIDTH = 440
STATUS_FILTERS = [
    ("all", "Tüm paketler"),
    ("installed", "Yüklü"),
    ("available", "İndirilebilir"),
    ("update", "Güncelleme var"),
    ("new", "Yeni"),
]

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
        # Frames are laid out now; images load later (load_previews) so a store with dozens of
        # packs opens at once and only decodes what scrolls into view.
        self.preview_slots = []
        self._preview_limit = 4
        self._ready_previews = set()
        local = {path.name: path for path in preview_paths(pack["id"])}
        for slot in range(1, max(min(4, len(local)), preview_count(pack)) + 1):
            path = local.get(f"{slot:02}.webp")
            thumb = QLabel()
            thumb.setFixedSize(118, 92)
            thumb.setAlignment(Qt.AlignmentFlag.AlignCenter)
            thumb.setStyleSheet(
                "background:#263C3B; border-radius:8px; border:1px solid #3F5A54;"
            )
            thumb.setAccessibleName(tr("Örnek resim"))
            self.preview_slots.append((thumb, path))
            previews.addWidget(thumb)
        self.previews_loaded = not self.preview_slots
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
        self.is_new = False
        self.apply_status(pack.get("status", "available"))

    def fit_previews(self, width: int):
        """Show only the previews that fit a card this wide, so cards never push the grid past the window."""
        fits = max(1, (width - 32 + 8) // (118 + 8))
        self._preview_limit = fits
        for index, (thumb, _) in enumerate(self.preview_slots):
            thumb.setVisible(index < fits and (not self.previews_loaded or index in self._ready_previews))

    def show_preview(self, index, path):
        if not path:
            return False
        pixmap = QPixmap(str(path))
        if pixmap.isNull():
            # Some Qt distributions omit the WebP plugin. Pillow ships with the game.
            try:
                image = read_preview(path)
            except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
                return False
            pixels = image.tobytes()
            decoded = QImage(pixels, image.width, image.height, image.width * 3, QImage.Format.Format_RGB888)
            pixmap = QPixmap.fromImage(decoded.copy())
            if pixmap.isNull():
                return False
        thumb, _ = self.preview_slots[index]
        self.preview_slots[index] = (thumb, path)
        thumb.setPixmap(pixmap.scaled(118, 92, Qt.AspectRatioMode.KeepAspectRatio,
                                      Qt.TransformationMode.SmoothTransformation))
        self._ready_previews.add(index)
        thumb.setVisible(index < self._preview_limit)
        return True

    def load_previews(self, request=None):
        if self.previews_loaded:
            return
        self.previews_loaded = True
        for index, (thumb, path) in enumerate(self.preview_slots):
            if not self.show_preview(index, path):
                thumb.hide()
                if request and index < preview_count(self.pack):
                    request(self, index)

    def set_new(self, new: bool):
        self.is_new = new
        self.apply_status(self.pack.get("status", "available"))

    def search_text(self) -> str:
        parts = (self.pack["category"], tr(self.pack["category"]),
                 self.pack.get("description") or "", tr(self.pack.get("description") or ""))
        return search_key(" ".join(parts))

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
        if getattr(self, "is_new", False) and status in ("available", "update"):
            self.badge.setText(tr("Yeni") + " · " + self.badge.text())
        category = tr(self.pack["category"])
        self.action.setAccessibleName(f"{category}: {self.action.text()}")
        self.remove_button.setAccessibleName(tr("Paketi kaldır") + f": {category}")
        self.cancel_button.setAccessibleName(tr("İndirmeyi iptal et") + f": {category}")
        self.setAccessibleName(f"{category} · {self.badge.text()}")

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
    """Host widget for the pack card QGridLayout."""

    resized = Signal()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.resized.emit()


class ResizeWatch(QObject):
    """Calls back when the watched widget (the store's viewport) changes size."""

    def __init__(self, target, callback):
        super().__init__(target)
        self.callback = callback
        target.installEventFilter(self)

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.Resize:
            self.callback()
        return False


def store_columns(width: int) -> int:
    """Two cards on a narrow window, up to four on a wide one; never a one-column list."""
    return max(STORE_COLUMNS, min(MAX_STORE_COLUMNS, (width + 16) // CARD_WIDTH))


def matches_filter(card: PackCard, query: str, status: str) -> bool:
    if query and not all(word in card.search_text() for word in search_key(query).split()):
        return False
    current = card.pack.get("status", "available")
    if status == "new":
        return card.is_new
    if status == "installed":
        return current in ("installed", "update")
    if status in ("available", "update"):
        return current == status
    return True


def _store_settings(window) -> dict:
    settings = getattr(window, "settings", None)
    return settings if isinstance(settings, dict) else {}


def _remember_seen(window, pack_ids) -> set:
    """Packs listed before this visit; on the very first visit nothing counts as new."""
    settings = _store_settings(window)
    seen = settings.get("store_seen")
    known = set(seen) if isinstance(seen, list) else set(pack_ids)
    settings["store_seen"] = sorted(known | set(pack_ids))
    try:
        window.database.set_settings({"store_seen": settings["store_seen"]})
    except Exception:
        logging.getLogger(__name__).debug("Could not save store_seen", exc_info=True)
    return known


def build_pack_store(window, root):
    manager = PackManager(window.data_dir, window.database)
    window.pack_manager = manager
    settings = _store_settings(window)

    toolbar = QHBoxLayout()
    toolbar.setSpacing(10)
    search = QLineEdit()
    search.setObjectName("packSearch")
    search.setPlaceholderText(tr("Kategori ara"))
    search.setAccessibleName(tr("Kategori ara"))
    search.setClearButtonEnabled(True)
    search.setText(settings.get("store_query", "") if isinstance(settings.get("store_query"), str) else "")
    toolbar.addWidget(search, 1)
    find = QShortcut(QKeySequence(QKeySequence.StandardKey.Find), search)
    find.setContext(Qt.ShortcutContext.WindowShortcut)
    find.activated.connect(lambda: (search.setFocus(), search.selectAll()))
    status_filter = QComboBox()
    status_filter.setObjectName("packStatusFilter")
    status_filter.setAccessibleName(tr("Durum"))
    for key, caption in STATUS_FILTERS:
        status_filter.addItem(tr(caption), key)
    status_filter.setCurrentIndex(max(0, status_filter.findData(settings.get("store_status", "all"))))
    toolbar.addWidget(status_filter)
    download_all = button(tr("Görünenleri indir"), lambda: start_bulk(), False)
    download_all.setObjectName("packDownloadAll")
    toolbar.addWidget(download_all)
    root.addLayout(toolbar)

    summary = label("", "muted")
    summary.setObjectName("packSummary")
    summary.setWordWrap(True)
    root.addWidget(summary)
    notice = label(tr("Paketleri indirmek için internet gerekir. Çekirdek koleksiyon çevrimdışı çalışır."), "muted")
    notice.setObjectName("packNotice")
    notice.setWordWrap(True)
    root.addWidget(notice)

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
    scroll.setWidget(container)
    root.addWidget(scroll, 1)
    empty = label(tr("Bu aramayla eşleşen paket yok."), "subheading")
    empty.setObjectName("packEmpty")
    empty.hide()
    root.addWidget(empty)

    cards = {}
    packs = manager.list_downloadable()
    seen = _remember_seen(window, [pack["id"] for pack in packs])
    queue: list[str] = []
    window.pack_queue = queue
    worker = getattr(window, "pack_worker", None)
    if worker is None:
        worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="packs")
        window.pack_worker = worker

    def open_category(category: str):
        window.collection_category = category
        window.refresh_library()
        window.show_collection()

    def show_offline(exc):
        if "bağlantı" in str(exc):
            notice.setText(tr("İnternet bağlantısı yok gibi görünüyor. Çekirdek koleksiyon çevrimdışı "
                              "çalışmaya devam eder; bağlantı gelince yeniden dene."))
            notice.setProperty("offline", True)

    def on_action(pack_id: str):
        card = cards[pack_id]
        if card.pack.get("status") == "installed":
            open_category(card.pack["category"])
            return
        if getattr(window, "pack_job", None):
            if pack_id not in queue:
                queue.append(pack_id)
                window.statusBar().showMessage(tr("Sıraya eklendi"), 4000)
            return
        start_download(pack_id, open_after=not queue)

    def start_next():
        while queue:
            pack_id = queue.pop(0)
            if cards[pack_id].pack.get("status") in ("available", "update"):
                start_download(pack_id, open_after=False)
                return
        window.refresh_library()
        refresh_summary()

    def start_download(pack_id: str, open_after: bool):
        card = cards[pack_id]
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
                queue.clear()
                card.apply_status(previous)
                window.statusBar().showMessage(tr("İndirme iptal edildi"), 6000)
                refresh_summary()
                return
            except PackError as exc:
                queue.clear()
                card.apply_status(previous)
                show_offline(exc)
                QMessageBox.warning(window, tr("İndirme başarısız"), translate_error(exc))
                refresh_summary()
                return
            except Exception as exc:
                queue.clear()
                card.apply_status(previous)
                window.error(tr("İndirme başarısız"), exc)
                refresh_summary()
                return
            card.apply_status(manager.status(pack_id))
            window.thumbnail_cache.clear()
            window.statusBar().showMessage(
                tr("‘{category}’ paketi hazır", category=tr(card.pack["category"])),
                6000,
            )
            refresh_summary()
            if queue:
                start_next()
                return
            window.refresh_library()
            if open_after:
                open_category(card.pack["category"])

        timer.timeout.connect(poll)
        timer.start(100)
        window.pack_poll_timer = timer

    def start_bulk():
        if getattr(window, "pack_job", None):
            window.statusBar().showMessage(tr("Önce süren indirmenin bitmesini bekle."), 5000)
            return
        wanted = [pack_id for pack_id, card in cards.items()
                  if not card.isHidden() and card.pack.get("status") in ("available", "update")]
        if not wanted:
            window.statusBar().showMessage(tr("İndirilecek paket yok"), 5000)
            return
        size = format_bytes(sum(int(cards[p].pack.get("bytes") or 0) for p in wanted))
        answer = QMessageBox.question(
            window, tr("Görünenleri indir"),
            tr("{count} paket indirilsin mi? Toplam yaklaşık {size}.", count=number(len(wanted)), size=size))
        if answer != QMessageBox.StandardButton.Yes:
            return
        queue[:] = wanted
        start_next()

    def on_cancel(pack_id: str):
        cancel = getattr(window, "pack_cancel", None)
        if pack_id in queue:
            queue.remove(pack_id)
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
            window.forget_thumbnail(painting_id)
        window.refresh_library()
        card.apply_status(manager.status(pack_id))
        refresh_summary()
        window.statusBar().showMessage(tr("‘{category}’ paketi kaldırıldı", category=category), 6000)

    def on_open(pack_id: str):
        open_category(cards[pack_id].pack["category"])

    for pack in packs:
        card = PackCard(pack)
        card.download_requested.connect(on_action)
        card.cancel_requested.connect(on_cancel)
        card.remove_requested.connect(on_remove)
        card.open_requested.connect(on_open)
        card.set_new(pack["id"] not in seen)
        cards[pack["id"]] = card

    refresh_catalog(window, worker)
    preview_timer = QTimer(container)
    preview_timer.setSingleShot(True)
    last = {"layout": None}

    # Keep thumbnail I/O separate from the serial pack installation queue.
    preview_pool = ThreadPoolExecutor(max_workers=3, thread_name_prefix="store-preview")
    container.destroyed.connect(lambda *_: preview_pool.shutdown(wait=False, cancel_futures=True))
    pending = {}
    preview_poll = QTimer(container)

    def request_preview(card, index):
        if pack_by_id(card.pack["id"]) is None:
            return
        job = preview_pool.submit(fetch_preview, manager.data_dir, card.pack, index + 1)
        pending[job] = (card, index)
        preview_poll.start(80)

    def apply_previews():
        for job in list(pending):
            if not job.done():
                continue
            card, index = pending.pop(job)
            try:
                card.show_preview(index, job.result())
            except Exception:
                logging.debug("Store preview unavailable", exc_info=True)
        if not pending:
            preview_poll.stop()

    preview_poll.timeout.connect(apply_previews)

    def load_visible_previews():
        try:
            scroll.viewport()
        except RuntimeError:
            return
        viewport = scroll.viewport().rect().adjusted(0, -200, 0, 400)
        for card in cards.values():
            if card.previews_loaded or card.isHidden():
                continue
            top_left = card.mapTo(scroll.viewport(), card.rect().topLeft())
            if viewport.intersects(card.rect().translated(top_left)):
                card.load_previews(request_preview)

    preview_timer.timeout.connect(load_visible_previews)
    scroll.verticalScrollBar().valueChanged.connect(lambda _: preview_timer.start(30))

    def refresh_summary():
        statuses = Counter(card.pack.get("status", "available") for card in cards.values())
        installed = statuses["installed"] + statuses["update"]
        shown = sum(not card.isHidden() for card in cards.values())
        parts = [tr("{installed} / {total} paket yüklü", installed=number(installed), total=number(len(cards)))]
        if statuses["update"]:
            parts.append(tr("{count} güncelleme", count=number(statuses["update"])))
        new = sum(card.is_new for card in cards.values())
        if new:
            parts.append(tr("{count} yeni paket", count=number(new)))
        if shown != len(cards):
            parts.append(tr("{count} paket gösteriliyor", count=number(shown)))
        summary.setText(" · ".join(parts))
        download_all.setEnabled(any(not card.isHidden() and card.pack.get("status") in ("available", "update")
                                    for card in cards.values()))

    def arrange(force=False):
        try:
            query = search.text().strip()
        except RuntimeError:  # a resize arriving after the store page was replaced
            return
        status = status_filter.currentData()
        # The viewport, not the grid: the grid never gets narrower than its own cards, so its
        # width would keep a wide layout after the window shrinks and clip the right column.
        room = scroll.viewport().width() - 8  # the grid's right margin
        columns = store_columns(room)
        card_width = (room - 16 * (columns - 1)) // columns
        visible = [card for card in cards.values() if matches_filter(card, query, status)]
        for card in visible:
            card.fit_previews(card_width)
        layout_key = (columns, tuple(id(card) for card in visible))
        if force or layout_key != last["layout"]:
            last["layout"] = layout_key
            for card in cards.values():
                grid.removeWidget(card)
                card.hide()
            for index, card in enumerate(visible):
                grid.addWidget(card, index // columns, index % columns)
                card.show()
            for column in range(MAX_STORE_COLUMNS):
                grid.setColumnStretch(column, 1 if column < columns else 0)
            window.pack_store_columns = columns
        empty.setVisible(not visible)
        refresh_summary()
        preview_timer.start(0)

    def filters_changed():
        settings["store_query"] = search.text()
        settings["store_status"] = status_filter.currentData()
        try:
            window.database.set_settings({"store_status": settings["store_status"]})
        except Exception:
            pass
        arrange()

    search.textChanged.connect(lambda _: filters_changed())
    status_filter.currentIndexChanged.connect(lambda _: filters_changed())
    container.resized.connect(arrange)
    ResizeWatch(scroll.viewport(), arrange)
    arrange(force=True)
    QTimer.singleShot(0, arrange)
    window.pack_cards = cards
    window.pack_store_grid = container
    window.pack_store_search = search
    window.pack_store_status = status_filter
    window.pack_store_summary = summary
    window.pack_store_notice = notice
    window.pack_store_download_all = download_all
    window.pack_store_arrange = arrange
    window.pack_store_load_previews = load_visible_previews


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
