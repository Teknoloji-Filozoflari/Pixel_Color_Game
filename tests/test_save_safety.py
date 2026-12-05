"""Save database integrity, backups, recovery and migrations (Faz 1: B-02, B-19)."""

import json
import sqlite3

import pytest

from pixel_coloring.persistence import database as database_module
from pixel_coloring.persistence import safety
from pixel_coloring.persistence.database import Database, DatabaseTooNewError, migrate, schema_version


def make_db(tmp_path, settings=None):
    db = Database(tmp_path / "progress.sqlite3")
    db.set_settings(settings or {"language": "en", "favorites": ["a"]})
    return db


def corrupt(path):
    con = sqlite3.connect(path, isolation_level=None)
    con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    con.close()
    raw = bytearray(path.read_bytes())
    raw[100:4096 * 2] = b"\xab" * (4096 * 2 - 100)
    path.write_bytes(bytes(raw))


def test_healthy_database_is_backed_up_and_rotated(tmp_path):
    make_db(tmp_path)
    for _ in range(safety.KEEP_BACKUPS + 2):
        result = safety.check_and_backup(tmp_path / "progress.sqlite3", tmp_path)
        assert result.ok
    backups = safety.backups(tmp_path)
    assert len(backups) == safety.KEEP_BACKUPS
    assert all(safety.integrity_problem(path) is None for path in backups)
    restored = Database(backups[0])
    assert restored.get_settings()["language"] == "en"


def test_missing_database_needs_no_check(tmp_path):
    assert safety.check_and_backup(tmp_path / "progress.sqlite3", tmp_path).detail == "new"
    assert safety.backups(tmp_path) == []


@pytest.mark.parametrize("damage", ["garbage", "pages"])
def test_damaged_database_is_detected(tmp_path, damage):
    make_db(tmp_path)
    safety.check_and_backup(tmp_path / "progress.sqlite3", tmp_path)
    path = tmp_path / "progress.sqlite3"
    if damage == "garbage":
        path.write_bytes(b"not a database" * 400)
    else:
        corrupt(path)
    with pytest.raises(safety.CorruptDatabaseError) as info:
        safety.check_and_backup(path, tmp_path)
    assert len(info.value.backups) == 1


def test_restore_keeps_damaged_file_and_brings_back_progress(tmp_path):
    make_db(tmp_path, {"language": "ru"})
    safety.check_and_backup(tmp_path / "progress.sqlite3", tmp_path)
    path = tmp_path / "progress.sqlite3"
    path.write_bytes(b"broken" * 1000)
    try:
        safety.check_and_backup(path, tmp_path)
    except safety.CorruptDatabaseError as exc:
        kept = safety.restore_backup(path, exc.backups[0])
    assert kept.exists() and kept.read_bytes().startswith(b"broken")
    assert Database(path).get_settings()["language"] == "ru"


def test_start_fresh_sets_damaged_file_aside(tmp_path):
    make_db(tmp_path)
    path = tmp_path / "progress.sqlite3"
    path.write_bytes(b"broken")
    kept = safety.start_fresh(path)
    assert not path.exists() and kept.read_bytes() == b"broken"
    assert Database(path).get_settings() == {}


def test_restore_refuses_a_damaged_backup(tmp_path):
    bad = tmp_path / "backups" / "progress-x.sqlite3"
    bad.parent.mkdir()
    bad.write_bytes(b"junk")
    with pytest.raises(ValueError):
        safety.restore_backup(tmp_path / "progress.sqlite3", bad)


def test_backup_failure_never_blocks_start(tmp_path, monkeypatch):
    make_db(tmp_path)

    def fail(*args, **kwargs):
        raise OSError("read-only")

    monkeypatch.setattr(safety, "create_backup", fail)
    assert safety.check_and_backup(tmp_path / "progress.sqlite3", tmp_path).ok


# ------------------------------------------------------------------ migrations
def test_newer_schema_is_refused_without_touching_file(tmp_path):
    path = tmp_path / "progress.sqlite3"
    con = sqlite3.connect(path)
    con.execute("PRAGMA user_version=99")
    con.close()
    before = path.read_bytes()
    with pytest.raises(DatabaseTooNewError):
        Database(path)
    assert path.read_bytes() == before


def test_migration_steps_run_in_order_and_atomically(tmp_path):
    path = tmp_path / "m.sqlite3"
    Database(path)
    calls = []

    def step1(con):
        calls.append(1)
        con.execute("ALTER TABLE settings ADD COLUMN note TEXT")

    def step2(con):
        calls.append(2)
        con.execute("CREATE TABLE extra (x)")

    con = sqlite3.connect(path)
    assert migrate(con, {1: step1, 2: step2}, target=3) == 1
    con.close()
    assert calls == [1, 2] and schema_version(path) == 3

    path2 = tmp_path / "n.sqlite3"
    Database(path2)

    def broken(con):
        con.execute("CREATE TABLE half (x)")
        raise RuntimeError("boom")

    con = sqlite3.connect(path2)
    with pytest.raises(RuntimeError):
        migrate(con, {1: step1, 2: broken}, target=3)
    con.close()
    con = sqlite3.connect(path2)
    tables = {row[0] for row in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    columns = {row[1] for row in con.execute("PRAGMA table_info(settings)")}
    con.close()
    assert schema_version(path2) == 1 and "half" not in tables and "note" not in columns


def test_upgrade_takes_a_backup_first(tmp_path, monkeypatch):
    path = tmp_path / "progress.sqlite3"
    Database(path).set_settings({"language": "az"})
    monkeypatch.setattr(database_module, "SCHEMA_VERSION", 2)
    monkeypatch.setattr(database_module, "MIGRATIONS", {1: lambda con: con.execute("CREATE TABLE v2 (x)")})
    Database(path)
    assert schema_version(path) == 2
    backups = safety.backups(tmp_path)
    assert len(backups) == 1 and "before-v2" in backups[0].name
    assert schema_version(backups[0]) == 1


def test_existing_saves_open_unchanged(tmp_path):
    path = tmp_path / "progress.sqlite3"
    con = sqlite3.connect(path)
    con.executescript(database_module.SCHEMA.replace("CREATE TABLE IF NOT EXISTS archived_progress", "CREATE TABLE IF NOT EXISTS _skip"))
    con.execute("INSERT INTO settings VALUES ('language', ?)", (json.dumps("es"),))
    con.execute("PRAGMA user_version=1")
    con.commit()
    con.close()
    db = Database(path)
    assert db.get_settings() == {"language": "es"}
    assert schema_version(path) == 1


# ------------------------------------------------------------- start-up flow
def test_prepare_data_reports_corruption_and_recovers(tmp_path, app):
    from pixel_coloring.app import prepare_data

    db = prepare_data(tmp_path)
    db.set_settings({"language": "en"})
    prepare_data(tmp_path)  # second start backs up the healthy file
    (tmp_path / "progress.sqlite3").write_bytes(b"x" * 5000)
    for side in ("-wal", "-shm"):
        (tmp_path / ("progress.sqlite3" + side)).unlink(missing_ok=True)
    with pytest.raises(safety.CorruptDatabaseError) as info:
        prepare_data(tmp_path)
    safety.restore_backup(info.value.path, info.value.backups[0])
    assert prepare_data(tmp_path).get_settings()["language"] == "en"


def test_one_bad_level_does_not_stop_start_up(tmp_path, monkeypatch):
    from pixel_coloring.services import samples

    real = samples.load_catalog
    catalog = real()
    victim = next(item for item in catalog if item["id"] in samples.bundled_painting_ids())
    broken = [dict(item, colors=item["colors"] + 1) if item["id"] == victim["id"] else item for item in catalog]
    monkeypatch.setattr(samples, "load_catalog", lambda: broken)
    (tmp_path / "paintings").mkdir()
    db = Database(tmp_path / "p.sqlite3")
    skipped = samples.ensure_samples(tmp_path / "paintings", db)
    assert skipped == [victim["id"]]
    with db.connect() as con:
        assert con.execute("SELECT COUNT(*) FROM paintings").fetchone()[0] == 454


def test_second_instance_is_refused(tmp_path):
    from PySide6.QtCore import QLockFile

    first = QLockFile(str(tmp_path / "instance.lock"))
    first.setStaleLockTime(0)
    assert first.tryLock(100)
    second = QLockFile(str(tmp_path / "instance.lock"))
    second.setStaleLockTime(0)
    assert not second.tryLock(100)
    first.unlock()
    assert second.tryLock(100)
    second.unlock()


def test_log_rotates(tmp_path):
    import logging

    from pixel_coloring.app import LOG_BACKUPS, configure_logging

    configure_logging(tmp_path)
    try:
        handler = next(h for h in logging.getLogger().handlers if isinstance(h, logging.handlers.RotatingFileHandler))
        assert handler.maxBytes == 1024 * 1024 and handler.backupCount == LOG_BACKUPS
    finally:
        for h in list(logging.getLogger().handlers):
            logging.getLogger().removeHandler(h)
            h.close()


def test_integrity_check_handles_unusual_folder_names(tmp_path):
    folder = tmp_path / "Kayıt #1 100% &x"  # characters valid on every OS but special in URIs
    folder.mkdir()
    Database(folder / "progress.sqlite3").set_settings({"a": 1})
    assert safety.integrity_problem(folder / "progress.sqlite3") is None
    assert safety.check_and_backup(folder / "progress.sqlite3", folder).ok
