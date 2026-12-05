import logging
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import SimpleQueue
from threading import Event

from PySide6.QtCore import QIODevice, QSaveFile, Qt, QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QCheckBox,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QMainWindow,
    QMenu,
    QMessageBox,
    QProgressDialog,
    QScrollArea,
    QSlider,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from ..core.game_session import GameSession
from ..importer.image_importer import validate_dimensions
from ..importer.level_writer import read_level, read_thumbnail, write_level
from ..persistence.save_manager import SaveManager
from ..services.library import delete_imported
from .game import GameScreen
from .home_actions import HomeAction
from .i18n import LANGUAGES, painting_title, set_language, tr, translate_error
from .widgets import button, label

log = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    def __init__(self, data_dir, database, debug=False):
        super().__init__()
        self.data_dir, self.database, self.debug = data_dir, database, debug
        self.settings = {
            "grid": True,
            "numbers": True,
            "autosave": 300,
            "highlight": 0.75,
            "grid_opacity": 0.22,
            "sound": False,
            "language": "tr",
            "high_contrast": False,
            "ui_scale": 1.0,
        }
        self.settings.update(database.get_settings())
        # Keep persisted intervals in seconds; migrate older second-based choices.
        self.settings['autosave'] = min(
            (300, 600, 900, 1800), key=lambda seconds: abs(seconds - int(self.settings['autosave']))
        )
        self.settings['language'] = set_language(self.settings.get('language', 'tr'))
        if self.settings.get('high_contrast'):
            from .theme import apply_theme

            apply_theme(QApplication.instance(), high_contrast=True)
        self.saver = SaveManager(database)
        self.worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="levels")
        self.batch_cancel = Event()
        self.batch_progress = SimpleQueue()
        self.batch_dialog = None
        self.job = None
        self.job_kind = None
        self.game = None
        self.paths = {}
        self.metadata = {}
        self.thumbnail_cache = {}
        self.collection_category = "Tüm kategoriler"
        self.collection_selected = None
        self.collection_query = ""
        self.setWindowTitle("Piksel Atölyesi")
        self.resize(1280, 820)
        self.setMinimumSize(960, 640)
        root = QWidget()
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.stack = QStackedWidget()
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(root)
        self.statusBar().showMessage(tr("Hazır · Kayıtlar bu cihazda saklanır"))
        self.poll_timer = QTimer(self)
        self.poll_timer.timeout.connect(self.poll)
        self.poll_timer.start(150)
        self.autosave_timer = QTimer(self)
        self.autosave_timer.timeout.connect(self.save_game)
        self.autosave_timer.start(int(self.settings["autosave"]) * 1000)
        self.refresh_library()
        # Badges already earned before this version arrive quietly; only new ones are celebrated.
        from . import badges

        badges.award(self)
        self.badge_dialog = None
        self.show_collection()

    def showEvent(self, event):
        super().showEvent(event)
        from .window_chrome import apply_dark_titlebar

        apply_dark_titlebar(self)

    def error(self, text, exc):
        log.error("%s: %s", text, exc, exc_info=(type(exc), exc, exc.__traceback__))
        QMessageBox.warning(self, text, translate_error(exc))

    def refresh_library(self):
        with self.database.connect() as con:
            rows = con.execute(
                "SELECT id,title,category,width,height,palette_size,data_path FROM paintings "
                "ORDER BY width * height DESC,id"
            ).fetchall()
        self.metadata = {r[0]: r[1:6] for r in rows}
        from ..services.packs import load_catalog

        self.level_details = {item["id"]: item for item in load_catalog()}

        # Keep each revised category together and ordered from beginner to expert.
        progression = sorted(
            (r for r in rows if r[0] in self.level_details and self.level_details[r[0]].get("tier")),
            key=lambda r: (r[2], self.level_details[r[0]]["order"]),
        )
        progression_ids = {r[0] for r in progression}
        rows = progression + [r for r in rows if r[0] not in progression_ids]
        self.metadata = {r[0]: r[1:6] for r in rows}

        self.paths = {r[0]: Path(r[6]) for r in rows}
        for key, meta in list(self.metadata.items()):
            if not key.startswith('sample-'):
                self.metadata[key] = (meta[0], 'İçe aktarılan', *meta[2:])

    def leave_game(self):
        if self.game:
            self.game.exit_focus_mode()
            self.game.canvas.finish_stroke()
            self.save_game()
            try:
                self.saver.flush()
            except Exception as exc:
                self.error(tr("Son kayıt tamamlanamadı"), exc)
                return False
            self.game.dispose()
            self.stack.removeWidget(self.game)
            self.game.deleteLater()
            self.game = None
        return True

    def page(self, active, heading, subtitle):
        if not self.leave_game():
            return None
        while self.stack.count():
            widget = self.stack.widget(0)
            self.stack.removeWidget(widget)
            widget.deleteLater()
        page = QWidget()
        root = QVBoxLayout(page)
        root.setContentsMargins(34, 28, 34, 24)
        root.setSpacing(16)
        self.stack.addWidget(page)
        self.stack.setCurrentWidget(page)
        if active == "collection":
            return root
        back = HomeAction('collection', tr('Koleksiyona dön'), self.show_collection)
        back.setObjectName('collectionBackButton')
        root.addWidget(back, alignment=Qt.AlignmentFlag.AlignLeft)
        section = {
            "home": tr("ANA SAYFA"),
            "collection": tr("KOLEKSİYON"),
            "settings": tr("AYARLAR"),
            "store": tr("MAĞAZA"),
        }.get(active, active)
        root.addWidget(label("PİKSEL ATÖLYESİ  /  " + section, "eyebrow"))
        root.addWidget(label(heading, "heading"))
        root.addWidget(label(subtitle, "muted"))
        return root

    def thumbnail(self, id, width=260, height=190):
        if id not in self.thumbnail_cache:
            pixmap = QPixmap()
            pixmap.loadFromData(read_thumbnail(self.paths[id]))
            if pixmap.isNull():
                from ..rendering.tile_cache import rgb_image
                painting = read_level(self.paths[id])
                pixmap = QPixmap.fromImage(rgb_image(painting.palette[painting.target_map]))
            self.thumbnail_cache[id] = pixmap
        # Scaled copies are cached too, so scrolling a large collection back and forth never rescales.
        key = (id, width, height)
        if key not in self.thumbnail_cache:
            self.thumbnail_cache[key] = self.thumbnail_cache[id].scaled(
                width,
                height,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
                if max(self.metadata[id][2:4]) > 512
                else Qt.TransformationMode.FastTransformation,
            )
        return self.thumbnail_cache[key]

    def forget_thumbnail(self, id):
        for key in [key for key in self.thumbnail_cache if key == id or (isinstance(key, tuple) and key[0] == id)]:
            del self.thumbnail_cache[key]

    def change_language(self, language):
        if language not in LANGUAGES or language == self.settings['language']:
            return
        try:
            self.database.set_settings({'language': language})
        except Exception as exc:
            self.error(tr('Dil kaydedilemedi'), exc)
            self.language_combo.blockSignals(True)
            self.language_combo.setCurrentIndex(self.language_combo.findData(self.settings['language']))
            self.language_combo.blockSignals(False)
            return
        self.settings['language'] = set_language(language)
        # Rebuild the home page using stable category keys and selected painting ID.
        self.show_collection()
        self.statusBar().showMessage(tr('Hazır · Kayıtlar bu cihazda saklanır'))
        self.language_combo.setFocus()

    def show_collection(self):
        from .collection_browser import build_collection

        root = self.page("collection", "", "")
        if root is not None:
            build_collection(self, root)
            self.celebrate_badges()

    def celebrate_badges(self):
        from .badges import BadgeCelebration, award

        try:
            new = award(self)
        except Exception as exc:  # a badge must never stop the collection from opening
            log.warning("Rozetler güncellenemedi: %s", exc)
            return
        if new:
            from .collection_browser import build_collection

            # Rebuild the page so the new gold mark is already on its category tab.
            root = self.page("collection", "", "")
            if root is not None:
                build_collection(self, root)
            self.badge_dialog = BadgeCelebration(self, new)
            self.badge_dialog.open()

    def show_badges(self):
        from .badges import BadgeShelf

        self.badge_dialog = BadgeShelf(self)
        self.badge_dialog.open()

    def show_pack_store(self):
        from .pack_store import build_pack_store

        root = self.page(
            "store",
            tr("İçerik mağazası"),
            tr("Ek kategorileri indir. Çekirdek koleksiyon çevrimdışı kalır."),
        )
        if root is not None:
            build_pack_store(self, root)

    def preview_painting(self, id):
        from ..rendering.tile_cache import rgb_image

        try:
            painting = read_level(self.paths[id])
            pixmap = QPixmap.fromImage(rgb_image(painting.palette[painting.target_map]))
            dialog = QDialog(self)
            dialog.setWindowTitle(painting_title(painting.id, painting.title) + tr(" — Önizleme"))
            layout = QVBoxLayout(dialog)
            view = label("")
            view.setAlignment(Qt.AlignmentFlag.AlignCenter)
            available = self.screen().availableGeometry().size()
            view.setPixmap(pixmap.scaled(
                int(available.width() * 0.8), int(available.height() * 0.75),
                Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.FastTransformation,
            ))
            layout.addWidget(view)
            layout.addWidget(button(tr("Kapat"), dialog.accept))
            dialog.exec()
        except Exception as exc:
            self.error(tr("Önizleme açılamadı"), exc)

    def restart_painting(self, id):
        if self.job:
            return
        answer = QMessageBox.question(
            self, tr("Baştan başla"),
            tr("Bu resmin boyama ilerlemesi sıfırlanacak. Baştan başlamak istiyor musun?"),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            if not self.leave_game():
                return
            self.saver.flush()
            painting = read_level(self.paths[id])
            with self.database.connect() as con:
                con.execute("DELETE FROM progress WHERE painting_id=?", (id,))
                con.execute("DELETE FROM view_states WHERE painting_id=?", (id,))
                con.execute("DELETE FROM achievements WHERE id=?", ("complete:" + id,))
            self.show_game((painting, 0, None))
        except Exception as exc:
            self.error(tr("Resim yeniden başlatılamadı"), exc)

    def export_completed(self, id):
        from ..rendering.tile_cache import rgb_image

        try:
            self.saver.flush()
            painting = read_level(self.paths[id])
            self.database.load(painting)
            if painting.progress < 1:
                raise ValueError(tr("Yalnızca boyaması tamamlanan resimler indirilebilir."))
            name = ''.join(c for c in painting_title(painting.id, painting.title) if c not in '<>:"/\\|?*') or tr('Resim')
            path, _ = QFileDialog.getSaveFileName(self, tr("Tamamlanan resmi indir"), name + '.png', tr("PNG resim (*.png)"))
            if not path:
                return
            if not path.lower().endswith('.png'):
                path += '.png'
            output = QSaveFile(path)
            if not output.open(QIODevice.OpenModeFlag.WriteOnly):
                raise OSError(output.errorString())
            image = rgb_image(painting.palette[painting.target_map])
            if not image.save(output, 'PNG'):
                output.cancelWriting()
                raise OSError(tr("PNG oluşturulamadı"))
            if not output.commit():
                raise OSError(output.errorString())
            self.statusBar().showMessage(tr("Resim PNG olarak kaydedildi."), 5000)
        except Exception as exc:
            self.error(tr("Resim indirilemedi"), exc)

    def open_painting(self, id):
        if self.job:
            return
        if not self.leave_game():
            return
        self.statusBar().showMessage(tr("Resim yükleniyor…"))

        def load():
            painting = read_level(self.paths[id])
            _, selected = self.database.load(painting)
            return painting, selected, self.database.load_view(painting)

        self.job = self.worker.submit(load)
        self.job_kind = "load"

    def show_game(self, loaded):
        painting, selected, *view = loaded
        session = GameSession(painting, selected=selected, view_state=view[0] if view else None)
        self.game = GameScreen(session, self.settings, self.debug)
        self.game.back_requested.connect(self.show_collection)
        self.game.save_requested.connect(self.save_game)
        self.game.recording_export_requested.connect(self.export_recording)
        self.stack.addWidget(self.game)
        self.stack.setCurrentWidget(self.game)
        self.game.canvas.setFocus()
        self.statusBar().showMessage(tr("Boyamaya hazır · Ctrl+S: kaydet · Orta fare: taşı"))

    def delete_painting(self, id):
        if self.job:
            self.statusBar().showMessage(tr("Silmeden önce resim işleminin tamamlanmasını bekleyin."), 5000)
            return
        if id not in self.metadata or id.startswith("sample-"):
            return
        answer = QMessageBox.question(
            self,
            tr("Resmi sil"),
            tr('“{title}” ve boyama ilerlemesi silinsin mi?\nBilgisayarınızdaki özgün resim dosyası korunur.',
               title=self.metadata[id][0]),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            self.saver.flush()
            delete_imported(self.database, id, self.data_dir / "paintings")
            self.forget_thumbnail(id)
            self.refresh_library()
            self.show_collection()
            self.statusBar().showMessage(tr("Resim ve boyama ilerlemesi silindi."), 5000)
        except Exception as exc:
            self.error(tr("Resim silinemedi"), exc)

    def save_game(self):
        if self.game:
            # A single ordered writer means an older autosave cannot overwrite a newer one.
            self.game.canvas.remember_view()
            self.saver.save(self.game.session)
            self.statusBar().showMessage(tr("Kaydediliyor…"))

    def poll(self):
        while not self.batch_progress.empty():
            done, name = self.batch_progress.get_nowait()
            if self.batch_dialog is not None:
                self.batch_dialog.setValue(done)
                self.batch_dialog.setLabelText(tr('Ekleniyor: {name}', name=name))
        try:
            if self.saver.poll():
                self.statusBar().showMessage(tr("✓ İlerlemen bu cihaza kaydedildi"), 5000)
        except Exception as exc:
            self.error(tr("İlerleme kaydedilemedi"), exc)
        if self.job and self.job.done():
            job, kind = self.job, self.job_kind
            self.job = self.job_kind = None
            try:
                result = job.result()
                if kind == "load":
                    self.show_game(result)
                elif kind == 'gif':
                    self.statusBar().showMessage(tr('GIF kaydedildi: {path}', path=str(result)), 8000)
                elif kind == 'batch':
                    self.finish_batch(result)
                else:
                    self.refresh_library()
                    self.collection_selected = result
                    self.collection_category = 'İçe aktarılan'
                    self.show_collection()
                    self.statusBar().showMessage(tr("✓ Resim koleksiyonuna eklendi"), 8000)
            except Exception as exc:
                if kind == 'batch':
                    self.close_batch_dialog()
                title = tr('GIF kaydedilemedi') if kind == 'gif' else (
                    tr('Resim açılamadı') if kind == 'load' else tr('Resim içe aktarılamadı'))
                self.error(title, exc)

    def export_recording(self):
        if self.job or not self.game:
            return
        menu = self.game.recording_menu
        path, _ = QFileDialog.getSaveFileName(self, tr('GIF olarak kaydet'),
                                             'boyama.gif', 'GIF (*.gif)')
        if not path:
            return
        if not path.lower().endswith('.gif'):
            path += '.gif'
        menu.pause()
        from ..core.timelapse import export_gif

        self.job = self.worker.submit(export_gif, list(menu.recorder.frames), path)
        self.job_kind = 'gif'
        self.statusBar().showMessage(tr('GIF hazırlanıyor…'))

    def import_menu(self, parent):
        menu = QMenu(parent)
        menu.addAction(tr('Resim seç'), self.import_dialog)
        menu.addAction(tr('Toplu resim ekle'), self.import_multiple)
        menu.addAction(tr('Klasörden ekle'), self.import_folder)
        return menu

    def import_multiple(self):
        if self.job:
            return
        paths, _ = QFileDialog.getOpenFileNames(
            self, tr('Toplu resim ekle'), '',
            tr('Resimler (*.png *.jpg *.jpeg *.webp *.pcolor)'))
        self.begin_batch([Path(path) for path in paths])

    def import_folder(self):
        if self.job:
            return
        directory = QFileDialog.getExistingDirectory(self, tr('Klasörden ekle'))
        if not directory:
            return
        from ..importer.batch import folder_images

        try:
            paths = folder_images(directory)
        except OSError as exc:
            self.error(tr('Resim içe aktarılamadı'), exc)
            return
        if not paths:
            QMessageBox.information(self, tr('Klasörden ekle'), tr('Bu klasörde desteklenen resim bulunamadı.'))
            return
        self.begin_batch(paths)

    def begin_batch(self, paths):
        if not paths or self.job:
            return
        from ..importer.batch import import_batch
        from .batch_import import BatchImportDialog

        dialog = BatchImportDialog(paths, self)
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        bounds, colors = dialog.options()
        dialog.deleteLater()
        if not accepted:
            return
        self.batch_cancel.clear()
        self.batch_dialog = QProgressDialog(tr('Resimler hazırlanıyor…'), tr('İptal'), 0, len(paths), self)
        self.batch_dialog.setWindowTitle(tr('Toplu resim ekle'))
        self.batch_dialog.setMinimumDuration(0)
        self.batch_dialog.setAutoClose(False)
        self.batch_dialog.setAutoReset(False)
        self.batch_dialog.canceled.connect(self.batch_cancel.set)
        self.batch_dialog.show()
        self.job = self.worker.submit(import_batch, paths, bounds, colors, self.data_dir / 'paintings',
                                      self.database, self.batch_cancel, self.batch_progress)
        self.job_kind = 'batch'

    def close_batch_dialog(self):
        if self.batch_dialog is not None:
            self.batch_dialog.close()
            self.batch_dialog.deleteLater()
            self.batch_dialog = None

    def finish_batch(self, result):
        self.close_batch_dialog()
        if result.imported:
            self.refresh_library()
            self.collection_selected = result.imported[-1]
            self.collection_category = 'İçe aktarılan'
            self.show_collection()
        summary = tr('{count} resim eklendi.', count=len(result.imported))
        if result.cancelled:
            summary += ' ' + tr('İşlem iptal edildi; eklenen resimler korundu.')
        self.statusBar().showMessage(summary, 10000)
        if result.errors:
            details = '\n'.join(name + ': ' + error for name, error in result.errors)
            box = QMessageBox(QMessageBox.Icon.Warning, tr('Eklenemeyen dosyalar'), summary,
                              QMessageBox.StandardButton.Ok, self)
            box.setTextFormat(Qt.TextFormat.PlainText)
            box.setDetailedText(details)
            box.exec()
            box.deleteLater()

    def import_dialog(self):
        if self.job:
            return
        path, _ = QFileDialog.getOpenFileName(
            self, tr("Resmini seç"), "", tr("Resimler (*.png *.jpg *.jpeg *.webp);;Piksel seviyesi (*.pcolor)")
        )
        if not path:
            return
        from pathlib import Path

        path = Path(path)
        prepared = None
        if path.suffix.lower() != '.pcolor':
            from .import_preview import ImportPreviewDialog

            try:
                dialog = ImportPreviewDialog(path, self)
                if dialog.exec() != QDialog.DialogCode.Accepted:
                    dialog.deleteLater()
                    return
                prepared = dialog.painting
                dialog.deleteLater()
            except Exception as exc:
                self.error(tr('Resim içe aktarılamadı'), exc)
                return
        self.statusBar().showMessage(tr("Resim koleksiyona ekleniyor…"))

        def convert():
            import uuid

            painting = prepared
            if path.suffix.lower() == ".pcolor":
                painting = read_level(path)
                validate_dimensions(painting.width, painting.height)
                # Independent imported copies cannot overwrite existing painting progress.
                painting.id = str(uuid.uuid4())
            dest = self.data_dir / "paintings" / (painting.id + ".pcolor")
            write_level(painting, dest)
            try:
                self.database.register(painting, dest)
            except Exception:
                dest.unlink(missing_ok=True)
                raise
            return painting.id

        self.job = self.worker.submit(convert)
        self.job_kind = "import"

    def show_settings(self):
        root = self.page("settings", tr("Senin ritmin, senin atölyen."), tr("Tercihlerin bu cihazda saklanır."))
        if root is None:
            return
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        settings_layout = QVBoxLayout(body)
        settings_layout.setContentsMargins(0, 0, 10, 0)
        scroll.setWidget(body)
        root.addWidget(scroll, 1)
        root = settings_layout
        card = QFrame()
        card.setObjectName('settingsCard')
        card.setMaximumWidth(580)
        form = QVBoxLayout(card)
        form.setContentsMargins(24, 20, 24, 24)
        form.setSpacing(12)
        controls = {}
        for key, title in [
            ("grid", tr("Hücre ızgarası")),
            ("numbers", tr("Yakından bakarken numaralar")),
            ("sound", tr("Tamamlandığında sistem sesi")),
        ]:
            cb = QCheckBox(title)
            cb.setMinimumHeight(36)
            cb.setChecked(self.settings[key])
            controls[key] = cb
            form.addWidget(cb)
        form.addSpacing(8)
        form.addWidget(label(tr('Otomatik kayıt aralığı')))
        intervals = QButtonGroup(card)
        intervals.setExclusive(True)
        interval_row = QHBoxLayout()
        interval_row.setSpacing(8)
        for minutes in (5, 10, 15, 30):
            choice = button(str(minutes) + tr(' dk'), lambda: None)
            choice.setObjectName('intervalChoice')
            choice.setCheckable(True)
            choice.setMinimumWidth(72)
            choice.setFixedHeight(44)
            intervals.addButton(choice, minutes * 60)
            choice.setChecked(self.settings['autosave'] == minutes * 60)
            interval_row.addWidget(choice)
        interval_row.addStretch()
        form.addLayout(interval_row)
        sliders = {}
        for key, title in [("highlight", tr("Seçili renk vurgusu")), ("grid_opacity", tr("Izgara yoğunluğu"))]:
            form.addSpacing(10)
            heading = QHBoxLayout()
            heading.addWidget(label(title))
            heading.addStretch()
            value = label(f'{round(self.settings[key] * 100)}%')
            value.setObjectName('settingPercent')
            value.setAlignment(Qt.AlignmentFlag.AlignCenter)
            value.setFixedWidth(56)
            heading.addWidget(value)
            form.addLayout(heading)
            slider = QSlider(Qt.Orientation.Horizontal)
            slider.setObjectName('settingSlider')
            slider.setProperty('settingKey', key)
            slider.setAccessibleName(title)
            slider.setMinimumHeight(28)
            slider.setRange(0, 100)
            slider.setValue(round(self.settings[key] * 100))
            slider.valueChanged.connect(lambda amount, output=value: output.setText(f'{amount}%'))
            sliders[key] = slider
            form.addWidget(slider)
        form.addSpacing(10)
        form.addWidget(label(tr('Erişilebilirlik'), 'subheading'))
        contrast = QCheckBox(tr('Yüksek kontrast'))
        contrast.setMinimumHeight(36)
        contrast.setChecked(bool(self.settings.get('high_contrast')))
        controls['high_contrast'] = contrast
        form.addWidget(contrast)
        form.addWidget(label(tr('Arayüz boyutu (yeniden başlatınca uygulanır)')))
        scales = QButtonGroup(card)
        scales.setExclusive(True)
        scale_row = QHBoxLayout()
        scale_row.setSpacing(8)
        from .theme import UI_SCALES, apply_theme

        for scale in UI_SCALES:
            choice = button(f'{round(scale * 100)}%', lambda: None)
            choice.setObjectName('intervalChoice')
            choice.setCheckable(True)
            choice.setAccessibleName(tr('Arayüz boyutu') + f' {round(scale * 100)}%')
            choice.setMinimumWidth(72)
            choice.setFixedHeight(44)
            scales.addButton(choice, round(scale * 100))
            choice.setChecked(abs(float(self.settings.get('ui_scale') or 1.0) - scale) < 1e-6)
            scale_row.addWidget(choice)
        scale_row.addStretch()
        form.addLayout(scale_row)
        root.addWidget(card)

        def apply():
            updated = {key: cb.isChecked() for key, cb in controls.items()}
            updated.update({key: slider.value() / 100 for key, slider in sliders.items()})
            updated["autosave"] = intervals.checkedId()
            updated['ui_scale'] = (scales.checkedId() / 100) if scales.checkedId() > 0 else 1.0
            try:
                self.database.set_settings(updated)
                self.settings.update(updated)
                self.autosave_timer.start(updated["autosave"] * 1000)
                apply_theme(QApplication.instance(), high_contrast=updated['high_contrast'])
                self.statusBar().showMessage(tr("✓ Ayarlar kaydedildi"), 5000)
            except Exception as exc:
                self.error(tr("Ayarlar kaydedilemedi"), exc)

        root.addWidget(button(tr("Tercihleri kaydet"), apply, True), alignment=Qt.AlignmentFlag.AlignLeft)
        root.addWidget(
            button(tr("İçerik mağazası"), self.show_pack_store, False),
            alignment=Qt.AlignmentFlag.AlignLeft,
        )
        guide = QFrame()
        guide.setObjectName('importGuide')
        guide.setMaximumWidth(580)
        guide.setStyleSheet('QFrame#importGuide {background:#253B3B; border:1px solid #496B62; border-radius:14px;}')
        guide_box = QVBoxLayout(guide)
        guide_box.setContentsMargins(24, 20, 24, 20)
        guide_box.setSpacing(12)
        guide_box.addWidget(label(tr('Kendi resmini ekle'), 'subheading'))
        for text in (
            'Ana sayfadaki resim ekle simgesini kullan. PNG, JPG, JPEG, WEBP ve .pcolor dosyaları desteklenir.',
            'Boyama boyutu en fazla 1920 × 1080 piksel olabilir. Daha büyük resimleri önizlemede küçültebilirsin.',
            'Önizlemede piksel boyutunu ve renk sayısını ayarlayabilirsin. Her piksel bir boyama hücresi olur; küçük resimler daha kolay tamamlanır.',
            'Renk sayısını otomatik seçebilir veya 2–256 arasında ayarlayabilirsin. Özgün resim ve boyama önizlemesi yan yana gösterilir. Şeffaf alanlar beyaz olur. .pcolor dosyalarının hazır paleti korunur.',
            'Resmin Yüklenenler sekmesine eklenir. Buradan resmi ve boyama kaydını silebilirsin; bilgisayarındaki özgün dosya silinmez.',
        ):
            paragraph = label(tr(text), 'muted')
            paragraph.setWordWrap(True)
            guide_box.addWidget(paragraph)
        root.addWidget(guide)
        root.addWidget(
            label(
                tr("Kısayollar: Ctrl+S kaydet\n"
                "F sığdır · G ızgara · M mini harita · Ok tuşları: bir kare ilerle\n"
                "Sağ tık: hücrenin rengini seç · Toplu boya: bitişik alanı doldur\n"
                "Orta fare: taşı · Tekerlek: yakınlaştır"),
                "muted",
            )
        )
        root.addStretch()

    def closeEvent(self, event):
        try:
            if self.game:
                self.game.canvas.finish_stroke()
                # Synchronous final write follows every pending background save.
                self.save_game()
            self.saver.flush()
            self.database.set_settings(self.settings)
        except Exception as exc:
            log.exception("Shutdown save failed")
            QMessageBox.critical(
                self,
                tr("Kayıt hatası"),
                tr('Son kayıt tamamlanamadı:\n{error}\nDisk erişimini kontrol edip tekrar deneyin. Oyun açık tutuldu.',
                   error=translate_error(exc)),
            )
            event.ignore()
            return
        if self.game:
            self.game.dispose()
        self.batch_cancel.set()
        self.close_batch_dialog()
        self.saver.close()
        self.worker.shutdown(wait=True)
        # Stop a running pack download so the process can exit (B-18).
        pack_cancel = getattr(self, "pack_cancel", None)
        if pack_cancel is not None:
            pack_cancel.set()
        pack_worker = getattr(self, "pack_worker", None)
        if pack_worker is not None:
            pack_worker.shutdown(wait=False)
        self.autosave_timer.stop()
        self.poll_timer.stop()
        event.accept()
