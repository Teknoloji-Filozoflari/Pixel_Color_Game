import argparse
import logging
import logging.handlers
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Empty, SimpleQueue
from time import perf_counter

from PySide6.QtCore import QCoreApplication, QLockFile, QStandardPaths, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication, QMessageBox

from .ui.startup import StartupScreen

LOG_BYTES = 1024 * 1024
LOG_BACKUPS = 3


def configure_logging(data_dir, debug=False):
    """Rotate game.log (1 MB × 3) so long-lived installs never grow it without bound."""
    handlers = [logging.handlers.RotatingFileHandler(
        data_dir / "game.log", maxBytes=LOG_BYTES, backupCount=LOG_BACKUPS, encoding="utf-8")]
    if sys.stderr is not None:
        handlers.append(logging.StreamHandler())
    logging.basicConfig(
        level=logging.DEBUG if debug else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=handlers,
        force=True,
    )


def prepare_data(data_dir, report=None):
    """Background start-up work: verify and back up saves, then install the core collection."""
    from .persistence.database import Database
    from .persistence.safety import check_and_backup
    from .services.catalog_index import load_cached
    from .services.pack_manager import PackManager, sweep_staging
    from .services.samples import ensure_samples

    db_path = data_dir / "progress.sqlite3"
    load_cached(data_dir)  # verified remote catalog from an earlier store visit, if any
    check_and_backup(db_path, data_dir)
    sweep_staging(data_dir)
    database = Database(db_path)
    try:
        manager = PackManager(data_dir, database)
        manager.remove_orphans()
        manager.migrate_space_pack()
    except Exception:
        logging.warning("Could not complete pack maintenance", exc_info=True)
    skipped = ensure_samples(data_dir / "paintings", database, report)
    if skipped:
        logging.warning("%d paintings could not be prepared: %s", len(skipped), ", ".join(skipped[:10]))
    return database


def main():
    started = perf_counter()
    parser = argparse.ArgumentParser(description="Piksel Atölyesi")
    parser.add_argument("--debug", action="store_true")
    parser.add_argument("--data-dir", type=Path)
    parser.add_argument("--smoke-test", action="store_true")
    args = parser.parse_args()
    if sys.platform == "win32":
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PixelColoring.PikselAtolyesi")
    QCoreApplication.setApplicationName("PikselAtolyesi")
    QCoreApplication.setOrganizationName("PixelColoring")
    if "QT_SCALE_FACTOR" not in os.environ:
        # Interface size (Settings > Accessibility) applies to every widget, so it is set before Qt starts.
        from .ui.theme import saved_ui_scale

        early_dir = args.data_dir or Path(
            QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation))
        scale = saved_ui_scale(early_dir)
        if scale != 1.0:
            os.environ["QT_SCALE_FACTOR"] = str(scale)
    app = QApplication(sys.argv[:1])
    app.setApplicationName("PikselAtolyesi")
    app.setOrganizationName("PixelColoring")
    app.setWindowIcon(QIcon(str(Path(__file__).parent / "resources/icons/piksel-atolyesi.png")))
    data_dir = args.data_dir or Path(
        QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppLocalDataLocation)
    )
    try:
        data_dir.mkdir(parents=True, exist_ok=True)
        (data_dir / "paintings").mkdir(exist_ok=True)
    except OSError as exc:
        QMessageBox.critical(None, "Piksel Atölyesi açılamadı", str(exc))
        return 1
    # One game per save folder: two writers would overwrite each other's progress.
    instance_lock = QLockFile(str(data_dir / "instance.lock"))
    instance_lock.setStaleLockTime(0)
    if not instance_lock.tryLock(300):
        QMessageBox.information(None, "Piksel Atölyesi", "Piksel Atölyesi zaten açık.")
        return 0
    try:
        return _run(app, args, data_dir, started)
    finally:
        instance_lock.unlock()


def _run(app, args, data_dir, started):
    splash = StartupScreen()
    splash.show()
    app.processEvents()
    from .ui.theme import apply_theme
    apply_theme(app)
    try:
        configure_logging(data_dir, args.debug)
        updates = SimpleQueue()

        def report(done, total):
            updates.put((5 + 85 * done / max(total, 1), f'Koleksiyon hazırlanıyor · {done} / {total}'))

        executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix='startup')
        state = {"future": executor.submit(prepare_data, data_dir, report), "window": None}
        timer = QTimer()

        def finish():
            try:
                while True:
                    value, message = updates.get_nowait()
                    splash.set_progress(value, message)
            except Empty:
                pass
            future = state["future"]
            if not future.done():
                return
            timer.stop()
            from .persistence.safety import CorruptDatabaseError

            try:
                database = future.result()
            except CorruptDatabaseError as exc:
                from .ui.recovery import ask_recovery

                splash.hide()
                try:
                    choice = ask_recovery(exc)
                except Exception as recovery_error:
                    logging.exception('Recovery failed')
                    QMessageBox.critical(None, 'Piksel Atölyesi açılamadı', str(recovery_error))
                    app.exit(1)
                    return
                if choice is None:
                    app.exit(1)
                    return
                logging.warning('Save database recovered with option: %s', choice)
                splash.show()
                state["future"] = executor.submit(prepare_data, data_dir, report)
                timer.start(40)
                return
            except Exception as exc:
                logging.exception('Startup failed')
                splash.hide()
                QMessageBox.critical(None, 'Piksel Atölyesi açılamadı', str(exc))
                app.exit(1)
                return
            try:
                splash.set_progress(95, 'Atölye açılıyor…')
                app.processEvents()
                from .ui.main_window import MainWindow
                window = MainWindow(data_dir, database, args.debug)
                state["window"] = window
                window.show()
                splash.close()
                logging.info('Startup ready in %.2f seconds', perf_counter() - started)
                if args.smoke_test:
                    QTimer.singleShot(500, window.close)
            except Exception as exc:
                logging.exception('Startup failed')
                splash.hide()
                QMessageBox.critical(None, 'Piksel Atölyesi açılamadı', str(exc))
                app.exit(1)

        timer.timeout.connect(finish)
        timer.start(40)
        try:
            return app.exec()
        finally:
            executor.shutdown(wait=True)
    except Exception as exc:
        logging.exception("Startup failed")
        splash.hide()
        QMessageBox.critical(None, "Piksel Atölyesi açılamadı", str(exc))
        return 1
