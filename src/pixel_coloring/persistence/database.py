import json
import math
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np

SCHEMA = """
CREATE TABLE IF NOT EXISTS paintings (
 id TEXT PRIMARY KEY, title TEXT NOT NULL, author TEXT, category TEXT,
 width INTEGER, height INTEGER, palette_size INTEGER, data_path TEXT, created_at REAL
);
CREATE TABLE IF NOT EXISTS progress (
 painting_id TEXT PRIMARY KEY REFERENCES paintings(id), completion_percentage REAL,
 painted_count INTEGER, elapsed_seconds REAL, last_played REAL,
 save_version INTEGER, progress_blob BLOB, selected_color INTEGER
);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS view_states (
 painting_id TEXT PRIMARY KEY REFERENCES paintings(id) ON DELETE CASCADE,
 zoom REAL NOT NULL, center_x REAL NOT NULL, center_y REAL NOT NULL,
 width INTEGER NOT NULL, height INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS statistics (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS achievements (id TEXT PRIMARY KEY, unlocked INTEGER, unlocked_at REAL);
-- Progress of removed packs, restored on reinstall. Additive table: older game versions ignore it,
-- so it does not need a user_version bump (downgrades keep working).
CREATE TABLE IF NOT EXISTS archived_progress (
 painting_id TEXT PRIMARY KEY, completion_percentage REAL,
 painted_count INTEGER, elapsed_seconds REAL, last_played REAL,
 save_version INTEGER, progress_blob BLOB, selected_color INTEGER, archived_at REAL
);
-- The player's own categories. Additive too: older game versions show these pictures under Yüklenenler.
CREATE TABLE IF NOT EXISTS user_categories (
 id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, created_at REAL
);
CREATE TABLE IF NOT EXISTS user_category_paintings (
 painting_id TEXT PRIMARY KEY REFERENCES paintings(id) ON DELETE CASCADE,
 category_id INTEGER NOT NULL REFERENCES user_categories(id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS bundle_cache (id TEXT PRIMARY KEY, signature TEXT);
"""

# Bump SCHEMA_VERSION and add MIGRATIONS[old] = upgrade(con) to change the schema.
# Each step runs in the same transaction as the version bump, after a pre-migration backup.
SCHEMA_VERSION = 1
MIGRATIONS = {}


class DatabaseTooNewError(ValueError):
    """The save file was written by a newer game version."""


def migrate(con, migrations=None, target=None):
    """Upgrade ``con`` step by step to ``target``; returns the version it started from."""
    migrations = MIGRATIONS if migrations is None else migrations
    target = SCHEMA_VERSION if target is None else target
    version = con.execute("PRAGMA user_version").fetchone()[0]
    if version > target:
        raise DatabaseTooNewError("Veritabanı daha yeni bir oyun sürümüyle oluşturulmuş")
    start = version
    con.executescript(SCHEMA)
    if version == 0:
        # Fresh file, or a pre-versioning save: SCHEMA is the version-1 layout.
        version = 1
    if version >= target:
        con.execute(f"PRAGMA user_version={int(version)}")
        return start
    # All steps and the version bump commit together, or not at all.
    con.execute("BEGIN IMMEDIATE")
    try:
        while version < target:
            step = migrations.get(version)
            if step is None:
                raise RuntimeError(f"Kayıt sürümü {version} için yükseltme adımı yok")
            step(con)
            version += 1
        con.execute(f"PRAGMA user_version={int(version)}")
        con.commit()
    except BaseException:
        con.rollback()
        raise
    return start


def schema_version(path):
    con = sqlite3.connect(path, timeout=15)
    try:
        return con.execute("PRAGMA user_version").fetchone()[0]
    finally:
        con.close()


class Database:
    def __init__(self, path):
        self.path = path
        if Path(path).exists():
            version = schema_version(path)
            if version > SCHEMA_VERSION:
                raise DatabaseTooNewError("Veritabanı daha yeni bir oyun sürümüyle oluşturulmuş")
            if 0 < version < SCHEMA_VERSION:
                from .safety import create_backup

                create_backup(path, Path(path).parent, label=f"before-v{SCHEMA_VERSION}")
        with self.connect() as con:
            con.execute("PRAGMA journal_mode=WAL")
            migrate(con)
            con.execute("DELETE FROM statistics")
            con.execute("DELETE FROM achievements")
            # Duration stats stay unused; last_played still powers collection sorting.
            con.execute("UPDATE progress SET elapsed_seconds=0")

    @contextmanager
    def connect(self):
        con = sqlite3.connect(self.path, timeout=15)
        con.execute("PRAGMA foreign_keys=ON")
        try:
            with con:
                yield con
        finally:
            con.close()

    def register(self, painting, path):
        self.register_many([(painting, path)])

    def register_many(self, entries):
        """Register a collection in one transaction without touching saved masks."""
        with self.connect() as con:
            con.executemany(
                """INSERT INTO paintings VALUES (?,?,?,?,?,?,?,?,?)
                ON CONFLICT(id) DO UPDATE SET data_path=excluded.data_path""",
                [(
                    painting.id,
                    painting.title,
                    painting.author,
                    painting.category,
                    painting.width,
                    painting.height,
                    len(painting.palette),
                    str(path),
                    time.time(),
                ) for painting, path in entries],
            )

    def save(self, snapshot, view_state=None):
        # Keep elapsed unused (always 0) while preserving caller-provided last_played.
        snapshot = (*snapshot[:3], 0, snapshot[4], *snapshot[5:])
        with self.connect() as con:
            con.execute("INSERT OR REPLACE INTO progress VALUES (?,?,?,?,?,?,?,?)", snapshot)
            if view_state is not None:
                con.execute(
                    "INSERT OR REPLACE INTO view_states VALUES (?,?,?,?,?,?)",
                    (snapshot[0], view_state['zoom'], view_state['center_x'], view_state['center_y'],
                     view_state['width'], view_state['height']),
                )

    def load_view(self, painting):
        with self.connect() as con:
            row = con.execute(
                "SELECT zoom,center_x,center_y,width,height FROM view_states WHERE painting_id=?",
                (painting.id,),
            ).fetchone()
        if row is None or row[3:] != (painting.width, painting.height):
            return None
        zoom, x, y, width, height = row
        if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in (zoom, x, y)):
            return None
        if not .05 <= zoom <= 10000:
            return None
        return dict(zoom=zoom, center_x=x, center_y=y, width=width, height=height)

    def load(self, painting):
        with self.connect() as con:
            row = con.execute(
                "SELECT save_version,progress_blob,elapsed_seconds,selected_color "
                "FROM progress WHERE painting_id=?",
                (painting.id,),
            ).fetchone()
        if row is None:
            return 0.0, None
        version, blob, elapsed, selected = row
        expected = (painting.target_map.size + 7) // 8
        if version != 1 or len(blob) != expected:
            raise ValueError("Kayıt bozuk veya kayıt sürümü desteklenmiyor")
        bits = np.unpackbits(np.frombuffer(blob, dtype=np.uint8), count=painting.target_map.size)
        painting.restore(bits.reshape(painting.target_map.shape).astype(bool))
        return max(0, elapsed), max(0, min(len(painting.palette) - 1, selected))

    def progress_map(self):
        with self.connect() as con:
            rows = con.execute(
                "SELECT painting_id,completion_percentage,painted_count,elapsed_seconds,"
                "last_played FROM progress ORDER BY last_played DESC"
            ).fetchall()
        return {r[0]: r[1:] for r in rows}

    def get_settings(self):
        with self.connect() as con:
            return {k: json.loads(v) for k, v in con.execute("SELECT key,value FROM settings")}

    def set_settings(self, settings):
        with self.connect() as con:
            con.executemany(
                "INSERT OR REPLACE INTO settings VALUES (?,?)",
                [(k, json.dumps(v)) for k, v in settings.items()],
            )
