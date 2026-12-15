"""Download, verify, install, update and remove optional category packs.

Safety rules (Faz 1, B-01/B-03/B-04/B-13/B-14/B-18/B-20):
- a pack counts as installed only when its marker exists and *every* level is on disk;
- a newer manifest ``version`` than the installed one offers an update that keeps progress;
- downloads retry with exponential back-off, resume with HTTP Range, can be cancelled and
  check free disk space first; a short body is reported as a broken connection, not as a bad hash;
- installation is staged: nothing reaches ``paintings/`` until the whole archive verified, and a
  failure removes every newly placed file again;
- staging folders left by a crash are swept on the next start.
"""

from __future__ import annotations

import hashlib
import http.client
import json
import logging
import os
import shutil
import tempfile
import threading
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from types import SimpleNamespace

from .. import __version__
from .packs import downloadable_packs, load_manifest, pack_by_id, pack_download_url

log = logging.getLogger(__name__)

USER_AGENT = f"PikselAtolyesi/{__version__}"
# Source checkouts can install locally built packs before a release is published.
LOCAL_PACKS = Path(__file__).resolve().parents[3] / "dist" / "content-packs"
STAGING_PREFIXES = ("dl-", "pack-")
# Limits for untrusted archive contents (manifest hashes make abuse unlikely; this is defence in depth).
MAX_LEVEL_BYTES = 600 * 1024 * 1024
MAX_PACK_UNCOMPRESSED = 4 * 1024 * 1024 * 1024
MAX_HEADER_BYTES = {"metadata.json": 16384, "palette.json": 2_000_000}
DISK_HEADROOM = 64 * 1024 * 1024
DOWNLOAD_ATTEMPTS = 4
READ_TIMEOUT = 30


class PackError(Exception):
    """User-facing pack install failure."""


class PackCancelled(PackError):
    """The player cancelled the download."""


class _ShortRead(Exception):
    """The connection closed before the announced size arrived."""


def sweep_staging(data_dir: Path) -> int:
    """Remove download/extract folders and partial files left by a crash. Returns how many."""
    data_dir = Path(data_dir)
    removed = 0
    if not data_dir.is_dir():
        return 0
    for entry in data_dir.iterdir():
        if entry.is_dir() and entry.name.startswith(STAGING_PREFIXES):
            shutil.rmtree(entry, ignore_errors=True)
            removed += 1
    paintings = data_dir / "paintings"
    if paintings.is_dir():
        for pattern in ("*.partial", "*.updating", "*.deleted"):
            for leftover in paintings.glob(pattern):
                leftover.unlink(missing_ok=True)
                removed += 1
    if removed:
        log.info("Removed %d leftover staging entries", removed)
    return removed


class PackManager:
    def __init__(self, data_dir: Path, database, gallery: Path | None = None):
        self.data_dir = Path(data_dir)
        self.database = database
        self.paintings_dir = self.data_dir / "paintings"
        self.packs_dir = self.data_dir / "packs"
        self.packs_dir.mkdir(parents=True, exist_ok=True)
        self.paintings_dir.mkdir(parents=True, exist_ok=True)
        if gallery is None:
            gallery = Path(__file__).resolve().parents[1] / "resources/paintings"
        self.gallery = Path(gallery)
        self.manifest = load_manifest()

    # ------------------------------------------------------------------ state
    def installed_meta(self, pack_id: str) -> dict | None:
        meta_path = self.packs_dir / pack_id / "pack.meta.json"
        if not meta_path.is_file():
            return None
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
        return meta if isinstance(meta, dict) else None

    def missing_levels(self, pack_id: str) -> list[str]:
        pack = pack_by_id(pack_id) or {}
        return [pid for pid in pack.get("painting_ids") or []
                if not (self.paintings_dir / f"{pid}.pcolor").is_file()]

    def is_installed(self, pack_id: str) -> bool:
        """True when the pack marker exists and every level file is present (any version)."""
        pack = pack_by_id(pack_id)
        if pack is None:
            return False
        if pack.get("bundled"):
            return True
        meta = self.installed_meta(pack_id)
        if meta is None:
            return False
        return not self.missing_levels(pack_id)

    def installed_version(self, pack_id: str) -> int | None:
        meta = self.installed_meta(pack_id)
        if meta is None:
            return None
        try:
            return int(meta.get("version", 1))
        except (TypeError, ValueError):
            return 1

    def needs_update(self, pack_id: str) -> bool:
        pack = pack_by_id(pack_id)
        if pack is None or pack.get("bundled"):
            return False
        # A newer pack can add levels that did not exist in the installed version.
        installed = self.installed_version(pack_id)
        return installed is not None and int(pack.get("version", 1)) > installed

    def status(self, pack_id: str) -> str:
        """``installed``, ``update``, ``available`` or ``unknown``."""
        pack = pack_by_id(pack_id)
        if pack is None:
            return "unknown"
        if pack.get("bundled"):
            return "installed"
        if self.needs_update(pack_id):
            return "update"
        return "installed" if self.is_installed(pack_id) else "available"

    def list_downloadable(self) -> list[dict]:
        return [{**pack, "status": self.status(pack["id"])} for pack in downloadable_packs()]

    def saved_progress_count(self, pack_id: str) -> int:
        ids = (pack_by_id(pack_id) or {}).get("painting_ids") or []
        if not ids:
            return 0
        with self.database.connect() as con:
            return sum(
                con.execute(
                    f"SELECT COUNT(*) FROM progress WHERE painted_count>0 AND painting_id IN ({','.join('?' * len(chunk))})",
                    chunk,
                ).fetchone()[0]
                for chunk in _chunks(ids, 500)
            )

    # ---------------------------------------------------------------- install
    def install_from_zip(self, pack_id: str, archive_path: Path, progress=None, cancel=None) -> dict:
        """Verify and install a local pack ZIP (used by tests and the downloader)."""
        pack = pack_by_id(pack_id)
        if pack is None:
            raise PackError(f"Bilinmeyen paket: {pack_id}")
        if pack.get("bundled"):
            raise PackError("Bu paket uygulamaya dahildir")

        archive_path = Path(archive_path)
        digest = _sha256_file(archive_path)
        expected = (pack.get("sha256") or "").lower()
        if expected and digest != expected:
            raise PackError("Paket bütünlük kontrolü başarısız (SHA-256)")

        staging_root = Path(tempfile.mkdtemp(prefix=f"pack-{pack_id}-", dir=self.data_dir))
        extract_dir = staging_root / "extract"
        extract_dir.mkdir()
        placed: list[Path] = []
        try:
            extracted = self._extract(archive_path, extract_dir, progress, cancel)
            painting_ids = pack.get("painting_ids") or []
            missing = [pid for pid in painting_ids if pid not in extracted]
            if missing:
                raise PackError(f"Pakette eksik seviye var: {missing[0]}")
            if painting_ids and set(extracted) - set(painting_ids):
                raise PackError("Paket katalogda olmayan seviyeler içeriyor")
            install_ids = painting_ids or sorted(extracted)

            # Validate every level header before anything touches paintings/.
            headers = {pid: _read_header(extracted[pid]) for pid in install_ids}
            for pid, (meta, _palette) in headers.items():
                if str(meta.get("id")) != pid:
                    raise PackError(f"Seviye kimliği dosya adıyla eşleşmiyor: {pid}")

            _check_cancel(cancel)
            registrations = []
            total = max(len(install_ids), 1)
            for index, painting_id in enumerate(install_ids):
                dest = self.paintings_dir / f"{painting_id}.pcolor"
                existed = dest.exists()
                _install_pcolor(extracted[painting_id], dest, self.database, registrations,
                                header=headers[painting_id])
                if not existed and dest.exists():
                    placed.append(dest)
                if progress:
                    progress(index + 1, total, "install")
            if registrations:
                self.database.register_many(registrations)
            self._restore_archived_progress(install_ids)

            pack_home = self.packs_dir / pack_id
            pack_home.mkdir(parents=True, exist_ok=True)
            meta = {
                "id": pack_id,
                "category": pack["category"],
                "version": int(pack.get("version", 1)),
                "sha256": digest,
                "installed_at": time.time(),
                "painting_count": len(install_ids),
            }
            if pack_id == "cat-uzay" and meta["version"] >= 4:
                # v4 retires the first series. Never reuse its IDs for different artwork.
                retired = [f"sample-uzay-{n:03}" for n in range(1, 92)]
                self._remove_levels([pid for pid in retired if pid not in extracted], keep_progress=True)
            _write_json_atomic(pack_home / "pack.meta.json", meta)
            placed.clear()
            return meta
        finally:
            # Roll back files placed by this attempt if we did not reach the marker.
            for path in placed:
                path.unlink(missing_ok=True)
            if placed:
                _unregister_missing(self.database, [p.stem for p in placed])
            shutil.rmtree(staging_root, ignore_errors=True)

    def _extract(self, archive_path: Path, extract_dir: Path, progress, cancel) -> dict[str, Path]:
        try:
            archive = zipfile.ZipFile(archive_path)
        except zipfile.BadZipFile as exc:
            raise PackError("Paket dosyası bozuk") from exc
        extracted: dict[str, Path] = {}
        with archive:
            members = [info for info in archive.infolist() if not info.is_dir()]
            if sum(info.file_size for info in members) > MAX_PACK_UNCOMPRESSED:
                raise PackError("Paket beklenenden büyük")
            total = max(len(members), 1)
            for index, info in enumerate(members):
                _check_cancel(cancel)
                parts = Path(info.filename).parts
                if ".." in parts or Path(info.filename).is_absolute() or "\\" in info.filename:
                    raise PackError("Paket yolu güvenli değil")
                name = Path(info.filename).name
                if not name.endswith(".pcolor"):
                    raise PackError("Paket beklenmeyen dosyalar içeriyor")
                if info.file_size > MAX_LEVEL_BYTES:
                    raise PackError("Paket beklenenden büyük")
                stem = name[: -len(".pcolor")]
                if stem in extracted:
                    raise PackError("Pakette aynı seviye iki kez var")
                target = extract_dir / name
                with archive.open(info) as source, open(target, "wb") as dest:
                    _copy_limited(source, dest, MAX_LEVEL_BYTES)
                extracted[stem] = target
                if progress:
                    progress(index + 1, total, "extract")
        return extracted

    def _restore_archived_progress(self, painting_ids) -> None:
        """Bring back progress kept when the pack was removed with "keep progress"."""
        if not painting_ids:
            return
        with self.database.connect() as con:
            for chunk in _chunks(list(painting_ids), 500):
                marks = ",".join("?" * len(chunk))
                rows = con.execute(
                    f"SELECT a.painting_id, a.progress_blob, p.width, p.height FROM archived_progress a "
                    f"JOIN paintings p ON p.id=a.painting_id WHERE a.painting_id IN ({marks})", chunk,
                ).fetchall()
                for painting_id, blob, width, height in rows:
                    if blob is None or len(blob) != (width * height + 7) // 8:
                        continue  # level changed shape; keep the archive untouched
                    if con.execute("SELECT 1 FROM progress WHERE painting_id=?", (painting_id,)).fetchone():
                        continue
                    con.execute(
                        "INSERT INTO progress SELECT painting_id,completion_percentage,painted_count,"
                        "elapsed_seconds,last_played,save_version,progress_blob,selected_color "
                        "FROM archived_progress WHERE painting_id=?", (painting_id,))
                    con.execute("DELETE FROM archived_progress WHERE painting_id=?", (painting_id,))

    # --------------------------------------------------------------- download
    def download_and_install(self, pack_id: str, progress=None, cancel: threading.Event | None = None) -> dict:
        pack = pack_by_id(pack_id)
        if pack is None:
            raise PackError(f"Bilinmeyen paket: {pack_id}")
        if self.is_installed(pack_id) and not self.needs_update(pack_id):
            return self.installed_meta(pack_id) or {"id": pack_id, "status": "installed"}

        expected_bytes = int(pack.get("bytes") or 0) or None
        self._check_disk_space(expected_bytes)
        local = LOCAL_PACKS / Path(pack["file"]).name
        if local.is_file() and _sha256_file(local) == pack.get("sha256"):
            return self.install_from_zip(pack_id, local, progress=progress, cancel=cancel)
        url = pack_download_url(pack, load_manifest())  # current catalog, may be refreshed mid-session
        staging = Path(tempfile.mkdtemp(prefix=f"dl-{pack_id}-", dir=self.data_dir))
        archive_path = staging / Path(pack["file"]).name
        try:
            _download(url, archive_path, expected_bytes=expected_bytes, progress=progress, cancel=cancel)
            if progress:
                progress(1, 1, "verify")
            return self.install_from_zip(pack_id, archive_path, progress=progress, cancel=cancel)
        except PackError:
            raise
        except OSError as exc:
            raise PackError(f"Kurulum başarısız: {exc.strerror or exc}") from exc
        except Exception as exc:
            raise PackError(str(exc)) from exc
        finally:
            shutil.rmtree(staging, ignore_errors=True)

    def _check_disk_space(self, expected_bytes: int | None) -> None:
        if not expected_bytes:
            return
        # Archive + extracted copy + installed copy.
        needed = expected_bytes * 3 + DISK_HEADROOM
        free = shutil.disk_usage(self.data_dir).free
        if free < needed:
            raise PackError(f"Yeterli boş disk alanı yok: {needed // (1024 * 1024)} MB")

    # ------------------------------------------------------------------ remove
    def uninstall(self, pack_id: str, keep_progress: bool = True) -> int:
        """Remove a downloaded pack. Progress is archived (default) or deleted. Returns levels removed."""
        pack = pack_by_id(pack_id)
        if pack is None:
            raise PackError(f"Bilinmeyen paket: {pack_id}")
        if pack.get("bundled"):
            raise PackError("Çekirdek koleksiyon kaldırılamaz")
        removed = self._remove_levels(pack.get("painting_ids") or [], keep_progress)
        shutil.rmtree(self.packs_dir / pack_id, ignore_errors=True)
        return removed

    def _remove_levels(self, ids: list[str], keep_progress: bool) -> int:
        staged: list[tuple[Path, Path]] = []
        try:
            for pid in ids:
                path = self.paintings_dir / f"{pid}.pcolor"
                if path.exists():
                    hidden = path.with_name(f"{pid}.{time.time_ns()}.deleted")
                    path.rename(hidden)
                    staged.append((hidden, path))
            with self.database.connect() as con:
                for chunk in _chunks(ids, 500):
                    marks = ",".join("?" * len(chunk))
                    if keep_progress:
                        con.execute(
                            f"INSERT OR REPLACE INTO archived_progress SELECT painting_id,completion_percentage,"
                            f"painted_count,elapsed_seconds,last_played,save_version,progress_blob,"
                            f"selected_color,? FROM progress WHERE painting_id IN ({marks})",
                            [time.time(), *chunk],
                        )
                    else:
                        con.execute(f"DELETE FROM archived_progress WHERE painting_id IN ({marks})", chunk)
                    con.execute(f"DELETE FROM view_states WHERE painting_id IN ({marks})", chunk)
                    con.execute(f"DELETE FROM progress WHERE painting_id IN ({marks})", chunk)
                    con.execute(f"DELETE FROM achievements WHERE id IN ({marks})", ["complete:" + i for i in chunk])
                    con.execute(f"DELETE FROM paintings WHERE id IN ({marks})", chunk)
                    con.execute(f"DELETE FROM bundle_cache WHERE id IN ({marks})", chunk)
        except Exception:
            for hidden, path in staged:
                if hidden.exists():
                    hidden.rename(path)
            raise
        for hidden, _path in staged:
            hidden.unlink(missing_ok=True)
        return len(staged)

    def migrate_space_pack(self) -> None:
        """Upgrade the installed dual-series pack offline when a local v4 archive exists."""
        if self.installed_version("cat-uzay") != 3:
            return
        pack = pack_by_id("cat-uzay")
        if pack and pack["version"] == 4:
            archive = LOCAL_PACKS / Path(pack["file"]).name
            if archive.is_file():
                self.install_from_zip(pack["id"], archive)

    def remove_orphans(self) -> int:
        """Delete optional level files that no installed pack and no database row claims."""
        with self.database.connect() as con:
            registered = {row[0] for row in con.execute("SELECT id FROM paintings")}
        removed = 0
        for pack in downloadable_packs():
            if self.installed_meta(pack["id"]) is not None:
                continue
            for pid in pack.get("painting_ids") or []:
                path = self.paintings_dir / f"{pid}.pcolor"
                if pid not in registered and path.is_file():
                    path.unlink(missing_ok=True)
                    removed += 1
        return removed


# --------------------------------------------------------------------- helpers
def _chunks(items, size):
    for start in range(0, len(items), size):
        yield items[start:start + size]


def _check_cancel(cancel) -> None:
    if cancel is not None and cancel.is_set():
        raise PackCancelled("İndirme iptal edildi")


def _write_json_atomic(path: Path, data: dict) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _copy_limited(source, dest, limit: int) -> None:
    written = 0
    while True:
        chunk = source.read(1024 * 1024)
        if not chunk:
            return
        written += len(chunk)
        if written > limit:
            raise PackError("Paket beklenenden büyük")
        dest.write(chunk)


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def _read_header(path: Path) -> tuple[dict, list]:
    try:
        with zipfile.ZipFile(path) as archive:
            for name, limit in MAX_HEADER_BYTES.items():
                if archive.getinfo(name).file_size > limit:
                    raise PackError("Seviye dosyası beklenen boyutu aşıyor")
            meta = json.loads(archive.read("metadata.json"))
            palette = json.loads(archive.read("palette.json"))
    except (KeyError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        raise PackError(f"Seviye dosyası okunamadı: {path.name}") from exc
    if not isinstance(meta, dict) or not isinstance(palette, list):
        raise PackError(f"Seviye dosyası okunamadı: {path.name}")
    return meta, palette


def _retryable(exc: Exception) -> bool:
    if isinstance(exc, urllib.error.HTTPError):
        return exc.code in (408, 425, 429) or exc.code >= 500
    return isinstance(exc, (urllib.error.URLError, TimeoutError, ConnectionError,
                            http.client.HTTPException, _ShortRead))


def _download(url: str, destination: Path, expected_bytes=None, progress=None, cancel=None,
              attempts: int = DOWNLOAD_ATTEMPTS, backoff: float = 1.0, timeout: float = READ_TIMEOUT) -> None:
    """Fetch ``url`` with retries and Range resume; raise PackError/PackCancelled on failure."""
    tmp = destination.with_name(destination.name + ".part")
    last_error: Exception | None = None
    for attempt in range(attempts):
        _check_cancel(cancel)
        offset = tmp.stat().st_size if tmp.exists() else 0
        if expected_bytes and offset > expected_bytes:
            tmp.unlink()
            offset = 0
        headers = {"User-Agent": USER_AGENT}
        if offset:
            headers["Range"] = f"bytes={offset}-"
        try:
            request = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(request, timeout=timeout) as response:
                if offset and getattr(response, "status", 200) != 206:
                    offset = 0  # server ignored Range: start over
                length = int(response.headers.get("Content-Length") or 0)
                total = expected_bytes or (offset + length if length else None)
                done = offset
                with open(tmp, "ab" if offset else "wb") as handle:
                    while True:
                        _check_cancel(cancel)
                        chunk = response.read(256 * 1024)
                        if not chunk:
                            break
                        handle.write(chunk)
                        done += len(chunk)
                        if progress and total:
                            progress(min(done, total), total, "download")
            size = tmp.stat().st_size
            if expected_bytes and size < expected_bytes:
                raise _ShortRead(f"{size}/{expected_bytes}")
            if expected_bytes and size > expected_bytes:
                tmp.unlink(missing_ok=True)
                raise PackError("İndirilen dosya beklenenden büyük")
            os.replace(tmp, destination)
            return
        except PackError:
            raise
        except Exception as exc:
            if not _retryable(exc):
                if isinstance(exc, urllib.error.HTTPError):
                    raise PackError(f"İndirme başarısız: HTTP {exc.code}") from exc
                raise
            last_error = exc
            log.warning("Download attempt %d/%d failed: %s", attempt + 1, attempts, exc)
            if attempt + 1 < attempts:
                delay = backoff * (2 ** attempt)
                if cancel is not None:
                    if cancel.wait(delay):
                        _check_cancel(cancel)
                elif delay:
                    time.sleep(delay)
    raise PackError("İndirme sırasında bağlantı kesildi. İnternet bağlantını kontrol edip tekrar dene.") from last_error


def _unregister_missing(database, painting_ids) -> None:
    """Drop rows for files this attempt registered but then rolled back (never rows with progress)."""
    with database.connect() as con:
        for pid in painting_ids:
            if con.execute("SELECT 1 FROM progress WHERE painting_id=?", (pid,)).fetchone():
                continue
            con.execute("DELETE FROM paintings WHERE id=?", (pid,))


def _install_pcolor(source: Path, dest: Path, database, registrations: list, header=None) -> None:
    """Place one level; existing levels are updated with progress-preserving mask migration."""
    from .bundle_update import install_updated_sample

    meta, palette = header or _read_header(source)
    painting = SimpleNamespace(
        **{key: meta.get(key, "") for key in ("id", "title", "author", "category", "width", "height")},
        palette=palette,
    )
    with database.connect() as con:
        saved = con.execute("SELECT 1 FROM progress WHERE painting_id=?", (painting.id,)).fetchone() is not None
        registered = con.execute("SELECT 1 FROM paintings WHERE id=?", (painting.id,)).fetchone() is not None

    if dest.exists() and dest.read_bytes() == source.read_bytes():
        registrations.append((painting, dest))
        return
    if dest.exists() or saved or registered:
        # Changed level (any revision): migrate the saved mask instead of overwriting blindly.
        install_updated_sample(source, dest, database)
        return
    tmp = dest.with_suffix(".pcolor.partial")
    shutil.copy2(source, tmp)
    os.replace(tmp, dest)
    registrations.append((painting, dest))
