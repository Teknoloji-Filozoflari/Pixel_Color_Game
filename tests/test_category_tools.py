"""Category tooling: validator over the shipped collection, scaffold, and a new category end to end."""

import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from pixel_coloring.importer.level_writer import read_level, write_level
from pixel_coloring.persistence.database import Database
from pixel_coloring.services import catalog_index, ed25519
from pixel_coloring.services.pack_manager import PackManager
from pixel_coloring.services.packs import category_order, load_catalog, set_overlay
from pixel_coloring.services.samples import ensure_samples

ROOT = Path(__file__).parents[1]
GALLERY = ROOT / "src/pixel_coloring/resources/paintings"
KNOWN_UNTRANSLATED: set[str] = set()  # B-07 closed in Faz 4


def load_tool(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


validator = load_tool(ROOT / "tools/validate_category.py")


@pytest.mark.parametrize("category", sorted({item["category"] for item in json.loads(
    (GALLERY / "catalog.json").read_text(encoding="utf-8"))}))
def test_every_shipped_category_validates(category):
    errors, _ = validator.validate(category, allow_missing_translations=category in KNOWN_UNTRANSLATED)
    assert errors == []


def test_validator_reports_missing_titles_and_bad_ladder(tmp_path, monkeypatch):
    catalog = json.loads((GALLERY / "catalog.json").read_text(encoding="utf-8"))
    titles = json.loads((GALLERY.parent / "painting_titles.json").read_text(encoding="utf-8"))
    del titles[next(item["id"] for item in catalog if item["category"] == "Mitoloji")]
    first = next(item for item in catalog if item["category"] == "Uzay")
    first["colors"] = 99
    original = validator.load
    patched = {"paintings/catalog.json": catalog, "painting_titles.json": titles}
    monkeypatch.setattr(validator, "load", lambda name: patched.get(name) or original(name))
    errors, _ = validator.validate("Mitoloji")
    assert any("title missing" in line for line in errors)
    errors, _ = validator.validate("Uzay")
    assert any("colors outside" in line for line in errors)


def test_new_category_scaffold_refuses_existing_and_core(tmp_path):
    script = ROOT / "tools/new_category.py"
    common = ["--description", "x", "--name-en", "a", "--name-az", "b", "--name-es", "c", "--name-ru", "d"]
    for name, slug in (("Doğa", "doga2"), ("Uzay", "uzay2"), ("X", "Bad Slug")):
        result = subprocess.run([sys.executable, str(script), name, slug, *common], capture_output=True, text=True)
        assert result.returncode != 0


def test_new_category_builds_publishes_and_installs_end_to_end(tmp_path, monkeypatch):
    """A brand-new category: levels -> deterministic pack -> signed index -> store install."""
    builder = load_tool(ROOT / "packaging/build_content_packs.py")
    gallery = tmp_path / "gallery"
    gallery.mkdir()
    items = []
    for number, source_id in enumerate(("sample-uzay-001", "sample-uzay-002"), start=1):
        painting = read_level(GALLERY / f"{source_id}.pcolor")
        painting.id = f"sample-testkat-{number:03d}"
        painting.category = "Test Kategorisi"
        write_level(painting, gallery / f"{painting.id}.pcolor")
        items.append({"id": painting.id, "title": f"Test {number}", "category": "Test Kategorisi",
                      "width": painting.width, "height": painting.height, "colors": len(painting.palette),
                      "cells": painting.width * painting.height, "difficulty": "Çok Kolay", "tier": 1,
                      "order": number, "revision": 1})
    pack = {"id": "cat-testkat", "category": "Test Kategorisi", "bundled": False, "version": 1,
            "file": "pack-testkat-v1.zip", "painting_ids": [i["id"] for i in items], "description": "Deneme."}
    archive = builder.build_pack(pack, tmp_path / "out", gallery=gallery)

    secret = bytes(range(32))
    index = {"schema": 1, "serial": 3, "base_url": "https://example.invalid/", "packs": [pack],
             "catalog": items, "category_order": ["Test Kategorisi"],
             "titles": {i["id"]: {"en": i["title"]} for i in items}, "translations": {}}
    raw = json.dumps(index).encode()
    import base64

    catalog_index.apply(catalog_index.load_verified(
        raw, base64.b64encode(ed25519.sign(secret, raw)), [ed25519.public_key(secret).hex()]))
    try:
        assert "Test Kategorisi" in category_order()
        data = tmp_path / "data"
        (data / "paintings").mkdir(parents=True)
        database = Database(data / "progress.sqlite3")
        manager = PackManager(data, database)
        assert manager.status("cat-testkat") == "available"
        manager.install_from_zip("cat-testkat", archive)
        assert manager.status("cat-testkat") == "installed"
        ensure_samples(data / "paintings", database)
        with database.connect() as con:
            assert con.execute("SELECT COUNT(*) FROM paintings WHERE category='Test Kategorisi'").fetchone()[0] == 2
        assert {i["id"] for i in items} <= {i["id"] for i in load_catalog()}
        manager.uninstall("cat-testkat")
        assert manager.status("cat-testkat") == "available"
    finally:
        set_overlay(None)
        shutil.rmtree(tmp_path / "out", ignore_errors=True)
