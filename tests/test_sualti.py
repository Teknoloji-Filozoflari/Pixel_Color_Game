"""Faz 3 pilot: the Su Altı plan, and the whole store flow for a brand-new category.

The real artworks are produced later, so the flow test converts synthetic
pictures through the same pipeline: content.json -> levels -> pack ZIP -> signed
remote index -> store download -> collection -> paint and save -> update -> remove.
"""

import base64
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

from pixel_coloring.importer.level_writer import read_level
from pixel_coloring.persistence.database import Database
from pixel_coloring.services import catalog_index, ed25519
from pixel_coloring.services import pack_manager as pm
from pixel_coloring.services.packs import (
    CATEGORY_ORDER,
    REMOTE_CATEGORIES,
    category_order,
    load_catalog,
    overlay,
    set_overlay,
)
from pixel_coloring.services.samples import ensure_samples

ROOT = Path(__file__).parents[1]
SOURCE = ROOT / "packaging/sources/sualti"
RES = ROOT / "src/pixel_coloring/resources"
sys.path.insert(0, str(ROOT / "tools/content"))
sys.path.insert(0, str(Path(__file__).parent))

import content_meta  # noqa: E402
import content_prompts  # noqa: E402
import pipeline as cli  # noqa: E402
from test_content_pipeline import artwork  # noqa: E402
from test_pack_lifecycle import fast_retries, store  # noqa: E402,F401

CATEGORY = "Su Altı"
PACK = "cat-sualti"


@pytest.fixture(autouse=True)
def clean(monkeypatch):
    monkeypatch.setenv("no_proxy", "127.0.0.1,localhost")
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    yield
    set_overlay(None)


# ------------------------------------------------------------------ the plan
def test_plan_has_91_items_on_the_ladder():
    package = content_meta.load_package(SOURCE)
    assert package.category == CATEGORY and package.pack_id == PACK
    assert len(package.items) == 91
    assert Counter(item.tier for item in package.items) == {tier: 13 for tier in range(1, 8)}
    assert [item.id for item in package.items] == [f"sample-sualti-{n:03d}" for n in range(1, 92)]
    errors, _ = content_meta.check_package(package, require_files=False)
    assert errors == []


def test_titles_are_unique_and_do_not_repeat_other_categories():
    package = content_meta.load_package(SOURCE)
    for lang in content_meta.LANGUAGES:
        names = [item.titles[lang] for item in package.items]
        assert len(set(names)) == 91, lang
    elsewhere = {entry["title"] for entry in json.loads((RES / "paintings/catalog.json").read_text("utf-8"))}
    assert not {item.titles["tr"] for item in package.items} & elsewhere


def test_sub_themes_are_all_covered():
    tags = Counter(tag for item in content_meta.load_package(SOURCE).items for tag in item.tags)
    for theme in ("mercan", "balık", "kaplumbağa", "denizatı", "ahtapot", "deniz yıldızı", "denizanası",
                  "balina", "yunus", "derin deniz", "batık", "fener", "dalgıç", "denizaltı", "yosun",
                  "Akdeniz", "Ege", "Karadeniz"):
        assert tags[theme] >= 1, theme


def test_prompts_are_committed_and_safe():
    package = content_meta.load_package(SOURCE)
    for item in package.items:
        text = (SOURCE / "prompts" / f"{item.id}.txt").read_text(encoding="utf-8")
        assert text == content_prompts.render(package, item)
        assert content_prompts.subject_problems(item.subject) == []
        if "diver" in item.subject:  # the prompt block also says so; keep faces out of the subject too
            assert "not visible" in item.subject or "from behind" in item.subject, item.id


def test_category_is_registered_and_translated():
    assert CATEGORY in REMOTE_CATEGORIES and CATEGORY in CATEGORY_ORDER
    translations = json.loads((RES / "translations.json").read_text("utf-8"))
    entry = json.loads((SOURCE / "pack-entry.json").read_text("utf-8"))
    assert entry["id"] == PACK and entry["category"] == CATEGORY
    for key in (CATEGORY, entry["description"]):
        assert all(translations[key][lang] for lang in ("en", "az", "es", "ru"))
    # Not in the store until the real levels exist.
    shipped = json.loads((RES / "packs/manifest.json").read_text("utf-8"))
    assert PACK not in {pack["id"] for pack in shipped["packs"]}


# --------------------------------------------------------- end-to-end store
def make_package(tmp_path, numbers, seed=0):
    """A copy of the real plan, limited to a few items, with synthetic PNGs."""
    data = json.loads((SOURCE / "content.json").read_text("utf-8"))
    data["items"] = [item for item in data["items"] if int(item["id"][-3:]) in numbers]
    folder = tmp_path / f"sualti-{seed}"
    folder.mkdir()
    for index, item in enumerate(data["items"]):
        artwork(seed * 10 + index).save(folder / item["file"])
        item["note"]["tool"] = "test"
    (folder / "content.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return folder


def fake_root(tmp_path):
    root = tmp_path / "root"
    res = root / "src/pixel_coloring/resources"
    (res / "paintings").mkdir(parents=True)
    (res / "paintings/catalog.json").write_text("[]", encoding="utf-8")
    for name in ("painting_titles.json", "artwork_facts.json"):
        (res / name).write_text("{}" if name.startswith("painting") else "[]", encoding="utf-8")
    return root


def publish(tmp_path, store, root, version, serial):  # noqa: F811
    """Pack the installed levels and serve a signed index, as publish-catalog.yml would."""
    sys.path.insert(0, str(ROOT / "packaging"))
    import build_content_packs

    res = root / "src/pixel_coloring/resources"
    catalog = json.loads((res / "paintings/catalog.json").read_text("utf-8"))
    pack = dict(json.loads((SOURCE / "pack-entry.json").read_text("utf-8")),
                version=version, file=f"pack-sualti-v{version}.zip", painting_ids=[e["id"] for e in catalog])
    archive = build_content_packs.build_pack(pack, tmp_path / f"dist-v{version}", gallery=res / "paintings")
    store["files"][archive.name] = archive.read_bytes()
    translations = json.loads((RES / "translations.json").read_text("utf-8"))
    index = {
        "schema": 1, "serial": serial, "base_url": "https://example.invalid/content/", "packs": [pack], "catalog": catalog,
        "category_order": [CATEGORY],
        "titles": json.loads((res / "painting_titles.json").read_text("utf-8")),
        "translations": {key: translations[key] for key in (CATEGORY, pack["description"])},
    }
    raw = json.dumps(index, ensure_ascii=False).encode()
    secret = bytes(range(32))
    catalog_index.apply(catalog_index.load_verified(
        raw, base64.b64encode(ed25519.sign(secret, raw)), [ed25519.public_key(secret).hex()]))
    # The signed index only allows https; point downloads at the local test server afterwards.
    set_overlay({**overlay(), "base_url": store["url"]})
    return pack


def test_new_category_store_flow_end_to_end(tmp_path, store, fast_retries, app):  # noqa: F811
    root = fake_root(tmp_path)
    numbers = (1, 14, 27)  # one level from each of the first three tiers
    v1 = make_package(tmp_path, numbers, seed=0)
    assert cli.main(["build", str(v1), "--out", str(tmp_path / "out1"), "--root", str(root), "--install"]) == 0
    assert len(list((root / "src/pixel_coloring/resources/packs/previews" / PACK).glob("*.webp"))) == 3
    publish(tmp_path, store, root, version=1, serial=1)

    # Store: the category appears with its translated name and is downloadable.
    assert CATEGORY in category_order()
    data = tmp_path / "data"
    (data / "paintings").mkdir(parents=True)
    database = Database(data / "progress.sqlite3")
    manager = pm.PackManager(data, database)
    assert manager.status(PACK) == "available"
    manager.download_and_install(PACK)
    assert manager.status(PACK) == "installed"

    # Collection: levels are registered and the category tab is visible.
    ensure_samples(data / "paintings", database)
    ids = [f"sample-sualti-{n:03d}" for n in numbers]
    with database.connect() as con:
        assert {row[0] for row in con.execute("SELECT id FROM paintings WHERE category=?", (CATEGORY,))} == set(ids)
    assert set(ids) <= {entry["id"] for entry in load_catalog()}
    assert manager.installed_meta(PACK) is not None  # what the collection bar checks to show the tab

    # Paint and save.
    painting = read_level(data / "paintings" / f"{ids[0]}.pcolor")
    mask = np.zeros(painting.target_map.shape, dtype=bool)
    mask.ravel()[:12] = True
    database.save((ids[0], 1.0, 12, 0, 1.0, 1, np.packbits(mask).tobytes(), 0))

    # Update: a new picture for the first level, same ID; progress must survive.
    v2 = make_package(tmp_path, numbers, seed=5)
    assert cli.main(["build", str(v2), "--out", str(tmp_path / "out2"), "--root", str(root),
                     "--install", "--replace"]) == 0
    catalog = json.loads((root / "src/pixel_coloring/resources/paintings/catalog.json").read_text("utf-8"))
    assert all(entry["revision"] == 2 for entry in catalog)
    publish(tmp_path, store, root, version=2, serial=2)
    assert manager.status(PACK) == "update"
    manager.download_and_install(PACK)
    assert manager.status(PACK) == "installed"
    with database.connect() as con:
        assert con.execute("SELECT painting_id FROM progress").fetchall() == [(ids[0],)]

    # Remove, keeping progress; reinstall brings it back.
    manager.uninstall(PACK, keep_progress=True)
    assert manager.status(PACK) == "available"
    with database.connect() as con:
        assert con.execute("SELECT COUNT(*) FROM archived_progress").fetchone()[0] == 1
    manager.download_and_install(PACK)
    with database.connect() as con:
        assert con.execute("SELECT painting_id FROM progress").fetchall() == [(ids[0],)]
    with zipfile.ZipFile(tmp_path / "dist-v2" / "pack-sualti-v2.zip") as archive:
        assert sorted(archive.namelist()) == sorted(f"{i}.pcolor" for i in ids)
