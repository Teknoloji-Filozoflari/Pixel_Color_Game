"""Startup dialog for a damaged save database (shown before the UI language is known)."""

from __future__ import annotations

import time
from pathlib import Path

from PySide6.QtWidgets import QMessageBox

from ..persistence.safety import CorruptDatabaseError, restore_backup, start_fresh


def _backup_time(path: Path) -> str:
    return time.strftime("%d.%m.%Y %H:%M", time.localtime(path.stat().st_mtime))


def ask_recovery(error: CorruptDatabaseError, parent=None) -> str | None:
    """Ask how to continue; returns ``'restore'``, ``'fresh'`` or ``None`` (quit). Performs the action."""
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Warning)
    box.setWindowTitle("Kayıt dosyası bozuk")
    newest = error.backups[0] if error.backups else None
    text = ("Boyama kayıtlarının bulunduğu dosya okunamıyor.\n"
            "Bozuk dosya silinmeyecek; yanına saklanacak.")
    if newest is not None:
        text += f"\n\nEn yeni sağlam yedek: {_backup_time(newest)}"
    box.setText(text)
    box.setDetailedText(f"{error.path}\n{error.detail}")
    restore = None
    if newest is not None:
        restore = box.addButton("Yedekten geri yükle", QMessageBox.ButtonRole.AcceptRole)
    fresh = box.addButton("Yeni başla (eskisi saklanır)", QMessageBox.ButtonRole.DestructiveRole)
    box.addButton("Çık", QMessageBox.ButtonRole.RejectRole)
    box.setDefaultButton(restore or fresh)
    box.exec()
    clicked = box.clickedButton()
    if restore is not None and clicked is restore:
        restore_backup(error.path, newest)
        return "restore"
    if clicked is fresh:
        start_fresh(error.path)
        return "fresh"
    return None
