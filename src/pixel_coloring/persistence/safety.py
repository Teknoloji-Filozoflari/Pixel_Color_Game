"""Protect ``progress.sqlite3``: integrity checks, rotating backups and recovery.

The save database is the only copy of a player's progress, so every start:

1. checks the live file with ``PRAGMA integrity_check``;
2. if it is healthy, copies it with SQLite's online backup API (WAL safe) into
   ``backups/`` and keeps the newest ``KEEP_BACKUPS`` copies;
3. if it is damaged, raises :class:`CorruptDatabaseError` so the UI can offer
   "restore the newest good backup" or "start fresh"; either way the damaged
   file is renamed, never deleted.
"""

from __future__ import annotations

import logging
import os
import shutil
import sqlite3
import time
from dataclasses import dataclass, field
from pathlib import Path

log = logging.getLogger(__name__)

KEEP_BACKUPS = 5
BACKUP_DIR = "backups"
BACKUP_PREFIX = "progress-"
SIDE_FILES = ("-wal", "-shm", "-journal")


class CorruptDatabaseError(Exception):
    """The save database failed its integrity check."""

    def __init__(self, path: Path, detail: str, backups: list[Path]):
        super().__init__(detail)
        self.path = Path(path)
        self.detail = detail
        self.backups = backups


@dataclass
class CheckResult:
    ok: bool
    detail: str = ""
    backups: list[Path] = field(default_factory=list)


def integrity_problem(path: Path) -> str | None:
    """Return ``None`` for a healthy database, otherwise a short description."""
    try:
        # as_uri() percent-encodes spaces, "?" and "#" so unusual folder names still open read-only.
        con = sqlite3.connect(Path(path).resolve().as_uri() + "?mode=ro", uri=True, timeout=15)
        try:
            rows = [row[0] for row in con.execute("PRAGMA integrity_check")]
        finally:
            con.close()
    except sqlite3.DatabaseError as exc:
        return str(exc)
    if rows == ["ok"]:
        return None
    return "; ".join(str(row) for row in rows[:3]) or "integrity_check failed"


def backups(data_dir: Path) -> list[Path]:
    """Backups, newest first."""
    folder = Path(data_dir) / BACKUP_DIR
    if not folder.is_dir():
        return []
    return sorted(folder.glob(BACKUP_PREFIX + "*.sqlite3"), key=lambda p: p.name, reverse=True)


def create_backup(db_path: Path, data_dir: Path, keep: int = KEEP_BACKUPS, label: str = "") -> Path:
    """Copy the live database with the online backup API and prune old copies."""
    folder = Path(data_dir) / BACKUP_DIR
    folder.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S") + f"-{time.time_ns() % 1_000_000:06d}"
    suffix = f"-{label}" if label else ""
    target = folder / f"{BACKUP_PREFIX}{stamp}{suffix}.sqlite3"
    partial = target.with_suffix(".partial")
    source = sqlite3.connect(db_path, timeout=15)
    try:
        dest = sqlite3.connect(partial)
        try:
            source.backup(dest)
        finally:
            dest.close()
    finally:
        source.close()
    os.replace(partial, target)
    for old in backups(data_dir)[keep:]:
        old.unlink(missing_ok=True)
    return target


def check_and_backup(db_path: Path, data_dir: Path, keep: int = KEEP_BACKUPS) -> CheckResult:
    """Verify the live database; back it up when healthy, raise when damaged."""
    db_path = Path(db_path)
    if not db_path.exists():
        return CheckResult(ok=True, detail="new")
    problem = integrity_problem(db_path)
    if problem is not None:
        log.error("Save database failed integrity check: %s", problem)
        raise CorruptDatabaseError(db_path, problem, good_backups(data_dir))
    try:
        create_backup(db_path, data_dir, keep)
    except (OSError, sqlite3.Error):
        # A failed backup must never stop the game; the live file is still healthy.
        log.warning("Could not back up the save database", exc_info=True)
    return CheckResult(ok=True, backups=backups(data_dir))


def good_backups(data_dir: Path) -> list[Path]:
    return [path for path in backups(data_dir) if integrity_problem(path) is None]


def set_aside(db_path: Path) -> Path:
    """Rename a damaged database (and its WAL files) out of the way; never delete it."""
    db_path = Path(db_path)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    kept = db_path.with_name(f"{db_path.stem}.corrupt-{stamp}{db_path.suffix}")
    counter = 1
    while kept.exists():
        kept = db_path.with_name(f"{db_path.stem}.corrupt-{stamp}-{counter}{db_path.suffix}")
        counter += 1
    if db_path.exists():
        os.replace(db_path, kept)
    for side in SIDE_FILES:
        extra = Path(str(db_path) + side)
        if extra.exists():
            os.replace(extra, Path(str(kept) + side))
    return kept


def restore_backup(db_path: Path, backup: Path) -> Path:
    """Set the damaged file aside and put a verified backup in its place."""
    if integrity_problem(backup) is not None:
        raise ValueError("Yedek dosyası da bozuk")
    kept = set_aside(db_path)
    partial = Path(str(db_path) + ".restoring")
    shutil.copy2(backup, partial)
    os.replace(partial, db_path)
    return kept


def start_fresh(db_path: Path) -> Path:
    """Set the damaged file aside; the game creates a new empty database."""
    return set_aside(db_path)
