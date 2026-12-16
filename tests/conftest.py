"""Restore pinned optional packs only for the duration of the integration suite."""

import hashlib
import json
import os
import re
import shutil
import tempfile
import time
import urllib.request
import zipfile
from contextlib import contextmanager
from pathlib import Path

import pytest

RES = Path(__file__).resolve().parents[1] / "src/pixel_coloring/resources"
BASE = "https://github.com/Teknoloji-Filozoflari/Pixel_Color_Game_Store/releases/download/content-v1/"


def download(pack, target):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(BASE + pack["file"], timeout=60) as src, target.open("wb") as dest:
                shutil.copyfileobj(src, dest)
            if target.stat().st_size != pack["bytes"]:
                raise OSError("Incomplete download")
            return
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)


@contextmanager
def store_levels():
    gallery = RES / "paintings"
    manifest = json.loads((RES / "packs/manifest.json").read_text(encoding="utf-8"))
    local = os.getenv("PIXEL_STORE_FIXTURES")
    created = []
    try:
        with tempfile.TemporaryDirectory() as temp:
            for pack in manifest["packs"]:
                if pack["bundled"]:
                    continue
                members = {pid + ".pcolor" for pid in pack["painting_ids"]}
                if not all(re.fullmatch(r"[a-z0-9-]+\.pcolor", name) for name in members):
                    raise ValueError(pack["id"])
                if all((gallery / name).is_file() for name in members):
                    continue
                if not re.fullmatch(r"pack-[a-z0-9-]+-v[0-9]+\.zip", pack["file"]):
                    raise ValueError(pack["id"])
                archive = Path(local or temp) / pack["file"]
                if not local:
                    if os.getenv("PIXEL_STORE_DOWNLOAD") != "1":
                        raise RuntimeError("Set PIXEL_STORE_DOWNLOAD=1 or PIXEL_STORE_FIXTURES for store tests")
                    download(pack, archive)
                if archive.stat().st_size != pack["bytes"] or hashlib.sha256(archive.read_bytes()).hexdigest() != pack["sha256"]:
                    raise ValueError(f"Invalid store fixture: {archive.name}")
                with zipfile.ZipFile(archive) as z:
                    if sorted(z.namelist()) != sorted(members):
                        raise ValueError(archive.name)
                    for name in members:
                        path = gallery / name
                        if path.exists():
                            continue
                        with z.open(name) as src, path.open("xb") as dest:
                            created.append(path)
                            shutil.copyfileobj(src, dest)
        yield
    finally:
        for path in created:
            path.unlink(missing_ok=True)


def pytest_configure(config):
    if os.getenv("PIXEL_STORE_FIXTURES") or os.getenv("PIXEL_STORE_DOWNLOAD") == "1":
        levels = store_levels()
        levels.__enter__()
        config.add_cleanup(lambda: levels.__exit__(None, None, None))


@pytest.fixture(scope='session')
def app():
    """Keep one QApplication alive through every UI test and its worker cleanup."""
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    from PySide6.QtCore import QEvent
    from PySide6.QtWidgets import QApplication

    from pixel_coloring.ui.theme import apply_theme

    application = QApplication.instance() or QApplication([])
    apply_theme(application)
    yield application
    for widget in application.topLevelWidgets():
        if widget.isVisible():
            widget.close()
        widget.deleteLater()
    application.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    application.processEvents()
