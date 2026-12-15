"""Pack update, removal, download robustness and crash clean-up (Faz 1: B-01, B-03, B-04, B-10, B-13, B-20)."""

import hashlib
import http.server
import threading
import zipfile
from pathlib import Path

import numpy as np
import pytest

from pixel_coloring import __version__
from pixel_coloring.importer.level_writer import read_level, write_level
from pixel_coloring.persistence.database import Database
from pixel_coloring.services import pack_manager as pm
from pixel_coloring.services.packs import embedded_manifest, set_overlay
from pixel_coloring.services.samples import ensure_samples

ROOT = Path(__file__).parents[1]
GALLERY = ROOT / "src/pixel_coloring/resources/paintings"
BASE = next(p for p in embedded_manifest()["packs"] if p["id"] == "cat-teknoloji")
IDS = BASE["painting_ids"][:3]


def build_zip(path: Path, sources: dict) -> dict:
    # Keep source archives out of the data folder root, where dl-*/pack-* mean staging.
    path = path.parent / "zips" / path.name
    path.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(path, "w") as archive:
        for name, source in sources.items():
            archive.write(source, arcname=name)
    data = path.read_bytes()
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "file": path.name}


def use_pack(base_url: str, **fields) -> dict:
    pack = {**BASE, "painting_ids": list(IDS), "painting_count": len(IDS), "version": 1, **fields}
    set_overlay({"packs": [pack], "base_url": base_url})
    return pack


@pytest.fixture(autouse=True)
def reset_overlay(monkeypatch):
    # Local test servers must never go through a configured HTTP proxy.
    monkeypatch.setenv("no_proxy", "127.0.0.1,localhost")
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    yield
    set_overlay(None)


@pytest.fixture
def store(tmp_path):
    """Serve files from a dict; behaviours can truncate replies to exercise retries and Range."""
    files: dict[str, bytes] = {}
    behaviour = {"truncate_first": 0, "always_truncate": False, "requests": []}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            name = self.path.rsplit("/", 1)[-1]
            behaviour["requests"].append((name, self.headers.get("Range"), self.headers.get("User-Agent")))
            data = files.get(name)
            if data is None:
                self.send_response(404)
                self.end_headers()
                return
            start = 0
            if self.headers.get("Range"):
                start = int(self.headers["Range"].split("=")[1].split("-")[0])
                self.send_response(206)
            else:
                self.send_response(200)
            body = data[start:]
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if behaviour["always_truncate"] or behaviour["truncate_first"] > 0:
                behaviour["truncate_first"] -= 1
                self.wfile.write(body[: len(body) // 2])
                self.wfile.flush()
                self.close_connection = True
                return
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield {"url": f"http://127.0.0.1:{server.server_port}/", "files": files, "behaviour": behaviour}
    server.shutdown()


@pytest.fixture
def fast_retries(monkeypatch):
    original = pm._download

    def quick(*args, **kwargs):
        kwargs.setdefault("backoff", 0)
        kwargs.setdefault("timeout", 5)
        return original(*args, **kwargs)

    monkeypatch.setattr(pm, "_download", quick)


def manager_for(tmp_path):
    database = Database(tmp_path / "progress.sqlite3")
    return pm.PackManager(tmp_path, database), database


def v1_zip(tmp_path):
    return build_zip(tmp_path / "pack-teknoloji-v1.zip", {f"{i}.pcolor": GALLERY / f"{i}.pcolor" for i in IDS})


def changed_level(tmp_path, painting_id) -> Path:
    """Same ID, new palette shade: a content revision of an existing level."""
    painting = read_level(GALLERY / f"{painting_id}.pcolor")
    palette = painting.palette.astype(np.int16)
    palette[0] = np.clip(palette[0] + 7, 0, 255)
    painting.palette = palette.astype(np.uint8)
    out = tmp_path / "v2" / f"{painting_id}.pcolor"
    out.parent.mkdir(exist_ok=True)
    write_level(painting, out)
    return out


def save_progress(database, painting_id, cells=5):
    painting = read_level(GALLERY / f"{painting_id}.pcolor")
    mask = np.zeros(painting.target_map.shape, dtype=bool)
    mask.ravel()[:cells] = True
    database.save((painting_id, 1.0, cells, 0, 1.0, 1, np.packbits(mask).tobytes(), 0))


# ----------------------------------------------------------------- B-01 update
def test_newer_manifest_version_offers_and_applies_update(tmp_path, store, fast_retries):
    manager, database = manager_for(tmp_path)
    info = v1_zip(tmp_path)
    store["files"][info["file"]] = (tmp_path / "zips" / info["file"]).read_bytes()
    use_pack(store["url"], **info)
    manager.download_and_install("cat-teknoloji")
    assert manager.status("cat-teknoloji") == "installed"
    save_progress(database, IDS[0])
    save_progress(database, IDS[1])

    v2 = {f"{i}.pcolor": GALLERY / f"{i}.pcolor" for i in IDS}
    v2[f"{IDS[1]}.pcolor"] = changed_level(tmp_path, IDS[1])
    info2 = build_zip(tmp_path / "pack-teknoloji-v2.zip", v2)
    store["files"][info2["file"]] = (tmp_path / "zips" / info2["file"]).read_bytes()
    use_pack(store["url"], version=2, **info2)
    assert manager.status("cat-teknoloji") == "update"

    meta = manager.download_and_install("cat-teknoloji")
    assert meta["version"] == 2
    assert manager.status("cat-teknoloji") == "installed"
    installed = (tmp_path / "paintings" / f"{IDS[1]}.pcolor").read_bytes()
    assert installed == v2[f"{IDS[1]}.pcolor"].read_bytes()
    with database.connect() as con:
        rows = dict(con.execute("SELECT painting_id, painted_count FROM progress").fetchall())
    assert rows == {IDS[0]: 5, IDS[1]: 5}  # progress kept on both unchanged and revised levels


def test_installed_pack_is_not_downloaded_again(tmp_path, store):
    manager, _ = manager_for(tmp_path)
    info = v1_zip(tmp_path)
    use_pack(store["url"], **info)
    manager.install_from_zip("cat-teknoloji", tmp_path / "zips" / info["file"])
    manager.download_and_install("cat-teknoloji")
    assert store["behaviour"]["requests"] == []


# ----------------------------------------------------------------- B-03 remove
def test_uninstall_keeps_progress_and_reinstall_restores_it(tmp_path):
    manager, database = manager_for(tmp_path)
    info = v1_zip(tmp_path)
    use_pack("https://example.invalid/", **info)
    manager.install_from_zip("cat-teknoloji", tmp_path / "zips" / info["file"])
    save_progress(database, IDS[0], cells=9)

    assert manager.saved_progress_count("cat-teknoloji") == 1
    assert manager.uninstall("cat-teknoloji", keep_progress=True) == 3
    assert manager.status("cat-teknoloji") == "available"
    assert not any((tmp_path / "paintings" / f"{i}.pcolor").exists() for i in IDS)
    assert not (tmp_path / "packs" / "cat-teknoloji").exists()
    with database.connect() as con:
        assert con.execute("SELECT COUNT(*) FROM paintings WHERE id IN (?,?,?)", IDS).fetchone()[0] == 0
        assert con.execute("SELECT painted_count FROM archived_progress").fetchall() == [(9,)]

    manager.install_from_zip("cat-teknoloji", tmp_path / "zips" / info["file"])
    with database.connect() as con:
        assert con.execute("SELECT painted_count FROM progress WHERE painting_id=?", (IDS[0],)).fetchone() == (9,)
        assert con.execute("SELECT COUNT(*) FROM archived_progress").fetchone()[0] == 0


def test_uninstall_can_delete_progress(tmp_path):
    manager, database = manager_for(tmp_path)
    info = v1_zip(tmp_path)
    use_pack("https://example.invalid/", **info)
    manager.install_from_zip("cat-teknoloji", tmp_path / "zips" / info["file"])
    save_progress(database, IDS[0])
    manager.uninstall("cat-teknoloji", keep_progress=False)
    with database.connect() as con:
        assert con.execute("SELECT COUNT(*) FROM progress").fetchone()[0] == 0
        assert con.execute("SELECT COUNT(*) FROM archived_progress").fetchone()[0] == 0


def test_core_collection_cannot_be_uninstalled(tmp_path):
    manager, _ = manager_for(tmp_path)
    with pytest.raises(pm.PackError, match="Çekirdek"):
        manager.uninstall("cat-doga")


# ----------------------------------------------------- B-04 install robustness
def test_missing_level_file_means_not_installed(tmp_path):
    manager, _ = manager_for(tmp_path)
    info = v1_zip(tmp_path)
    use_pack("https://example.invalid/", **info)
    manager.install_from_zip("cat-teknoloji", tmp_path / "zips" / info["file"])
    (tmp_path / "paintings" / f"{IDS[2]}.pcolor").unlink()
    assert not manager.is_installed("cat-teknoloji")
    assert manager.status("cat-teknoloji") == "available"


def test_failed_install_rolls_back_every_new_file(tmp_path, monkeypatch):
    manager, database = manager_for(tmp_path)
    info = v1_zip(tmp_path)
    use_pack("https://example.invalid/", **info)
    original = pm._install_pcolor
    calls = []

    def flaky(*args, **kwargs):
        calls.append(1)
        if len(calls) == 3:
            raise OSError("disk full (test)")
        return original(*args, **kwargs)

    monkeypatch.setattr(pm, "_install_pcolor", flaky)
    with pytest.raises(OSError):
        manager.install_from_zip("cat-teknoloji", tmp_path / "zips" / info["file"])
    assert list((tmp_path / "paintings").iterdir()) == []
    assert not any(p.name.startswith("pack-") for p in tmp_path.iterdir())
    with database.connect() as con:
        assert con.execute("SELECT COUNT(*) FROM paintings").fetchone()[0] == 0


@pytest.mark.parametrize("name, message", [("../evil.pcolor", "güvenli değil"), ("notes.txt", "beklenmeyen")])
def test_unsafe_or_unexpected_archive_members_are_rejected(tmp_path, name, message):
    manager, _ = manager_for(tmp_path)
    info = build_zip(tmp_path / "bad.zip", {name: GALLERY / f"{IDS[0]}.pcolor"})
    use_pack("https://example.invalid/", **info)
    with pytest.raises(pm.PackError, match=message):
        manager.install_from_zip("cat-teknoloji", tmp_path / "zips" / "bad.zip")
    assert list((tmp_path / "paintings").iterdir()) == []


def test_oversized_member_is_rejected(tmp_path, monkeypatch):
    manager, _ = manager_for(tmp_path)
    info = v1_zip(tmp_path)
    use_pack("https://example.invalid/", **info)
    monkeypatch.setattr(pm, "MAX_LEVEL_BYTES", 1024)
    with pytest.raises(pm.PackError, match="büyük"):
        manager.install_from_zip("cat-teknoloji", tmp_path / "zips" / info["file"])


def test_level_with_wrong_inner_id_is_rejected(tmp_path):
    manager, _ = manager_for(tmp_path)
    info = build_zip(tmp_path / "swap.zip", {
        f"{IDS[0]}.pcolor": GALLERY / f"{IDS[1]}.pcolor",
        f"{IDS[1]}.pcolor": GALLERY / f"{IDS[0]}.pcolor",
        f"{IDS[2]}.pcolor": GALLERY / f"{IDS[2]}.pcolor",
    })
    use_pack("https://example.invalid/", **info)
    with pytest.raises(pm.PackError, match="kimliği"):
        manager.install_from_zip("cat-teknoloji", tmp_path / "zips" / "swap.zip")


def test_not_enough_disk_space(tmp_path, monkeypatch, store):
    manager, _ = manager_for(tmp_path)
    use_pack(store["url"], **v1_zip(tmp_path))
    monkeypatch.setattr(pm.shutil, "disk_usage", lambda path: type("U", (), {"free": 1024})())
    with pytest.raises(pm.PackError, match="disk"):
        manager.download_and_install("cat-teknoloji")
    assert store["behaviour"]["requests"] == []


# ------------------------------------------------------- download behaviour
def test_dropped_connection_resumes_with_range(tmp_path, store, fast_retries):
    manager, _ = manager_for(tmp_path)
    info = v1_zip(tmp_path)
    store["files"][info["file"]] = (tmp_path / "zips" / info["file"]).read_bytes()
    store["behaviour"]["truncate_first"] = 1
    use_pack(store["url"], **info)
    manager.download_and_install("cat-teknoloji")
    assert manager.is_installed("cat-teknoloji")
    requests = store["behaviour"]["requests"]
    assert len(requests) == 2 and requests[0][1] is None and requests[1][1].startswith("bytes=")
    assert requests[0][2] == f"PikselAtolyesi/{__version__}"


def test_repeatedly_dropped_connection_reports_network_not_hash(tmp_path, store, fast_retries):
    manager, _ = manager_for(tmp_path)
    info = v1_zip(tmp_path)
    store["files"][info["file"]] = (tmp_path / "zips" / info["file"]).read_bytes()
    store["behaviour"]["always_truncate"] = True
    use_pack(store["url"], **info)
    with pytest.raises(pm.PackError, match="bağlantı kesildi"):
        manager.download_and_install("cat-teknoloji")
    assert len(store["behaviour"]["requests"]) == pm.DOWNLOAD_ATTEMPTS
    assert not any(p.name.startswith(("dl-", "pack-")) for p in tmp_path.iterdir())


def test_server_unreachable(tmp_path, fast_retries):
    manager, _ = manager_for(tmp_path)
    use_pack("http://127.0.0.1:9/", **v1_zip(tmp_path))
    with pytest.raises(pm.PackError):
        manager.download_and_install("cat-teknoloji")
    assert not manager.is_installed("cat-teknoloji")


def test_http_404_is_not_retried(tmp_path, store, fast_retries):
    manager, _ = manager_for(tmp_path)
    use_pack(store["url"], **v1_zip(tmp_path))
    with pytest.raises(pm.PackError, match="HTTP 404"):
        manager.download_and_install("cat-teknoloji")
    assert len(store["behaviour"]["requests"]) == 1


def test_cancel_stops_download(tmp_path, store, fast_retries):
    manager, _ = manager_for(tmp_path)
    info = v1_zip(tmp_path)
    store["files"][info["file"]] = (tmp_path / "zips" / info["file"]).read_bytes()
    use_pack(store["url"], **info)
    cancel = threading.Event()

    def progress(done, total, phase):
        if phase == "download":
            cancel.set()

    with pytest.raises(pm.PackCancelled):
        manager.download_and_install("cat-teknoloji", progress=progress, cancel=cancel)
    assert not manager.is_installed("cat-teknoloji")
    assert list((tmp_path / "paintings").iterdir()) == []


# ------------------------------------------------------------ crash clean-up
def test_sweep_staging_and_orphans_after_crash(tmp_path):
    manager, database = manager_for(tmp_path)
    use_pack("https://example.invalid/", **v1_zip(tmp_path))
    (tmp_path / "dl-cat-teknoloji-x").mkdir()
    (tmp_path / "pack-cat-teknoloji-y" / "extract").mkdir(parents=True)
    (tmp_path / "paintings" / "a.pcolor.partial").write_bytes(b"x")
    # Two levels landed before a crash; no marker, no DB rows.
    for pid in IDS[:2]:
        (tmp_path / "paintings" / f"{pid}.pcolor").write_bytes((GALLERY / f"{pid}.pcolor").read_bytes())

    ensure_samples(tmp_path / "paintings", database)
    with database.connect() as con:
        assert con.execute("SELECT COUNT(*) FROM paintings WHERE category='Teknoloji'").fetchone()[0] == 0

    assert pm.sweep_staging(tmp_path) == 3
    assert manager.remove_orphans() == 2
    assert not any(p.name.startswith(("dl-", "pack-")) for p in tmp_path.iterdir())
    assert not (tmp_path / "paintings" / f"{IDS[0]}.pcolor").exists()


def test_user_agent_tracks_project_version():
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert f'version = "{__version__}"' in pyproject
    assert pm.USER_AGENT == f"PikselAtolyesi/{__version__}"


def test_store_card_shows_update_remove_and_cancel(app):
    from pixel_coloring.ui.pack_store import PackCard

    card = PackCard({**BASE, "status": "update"})
    assert not card.remove_button.isHidden() and not card.open_button.isHidden()
    assert card.cancel_button.isHidden()
    card.apply_status("downloading")
    assert not card.cancel_button.isHidden() and not card.action.isEnabled() and card.remove_button.isHidden()
    card.apply_status("available")
    assert card.remove_button.isHidden() and card.cancel_button.isHidden()
    card.apply_status("installed")
    assert not card.remove_button.isHidden() and card.open_button.isHidden()
    card.deleteLater()


def test_local_expansion_adds_levels_and_keeps_progress(tmp_path, monkeypatch):
    manager, database = manager_for(tmp_path)
    monkeypatch.setattr(pm, "LOCAL_PACKS", tmp_path / "zips")
    first = build_zip(tmp_path / "first.zip", {f"{IDS[0]}.pcolor": GALLERY / f"{IDS[0]}.pcolor"})
    use_pack("https://example.invalid/", painting_ids=IDS[:1], painting_count=1, **first)
    manager.download_and_install(BASE["id"])
    save_progress(database, IDS[0])
    use_pack("https://example.invalid/", version=2, **v1_zip(tmp_path))
    assert manager.status(BASE["id"]) == "update"
    manager.download_and_install(BASE["id"])
    assert manager.status(BASE["id"]) == "installed"
    with database.connect() as con:
        assert con.execute("SELECT painted_count FROM progress WHERE painting_id=?", (IDS[0],)).fetchone()[0] == 5
