"""Signed remote catalog index: verification, schema gate, rollback protection and overlay."""

import base64
import importlib.util
import io
import json
import sys
from pathlib import Path

import pytest

from pixel_coloring.services import catalog_index as ci
from pixel_coloring.services import ed25519
from pixel_coloring.services.packs import (
    category_order,
    embedded_manifest,
    load_catalog,
    load_manifest,
    pack_by_id,
    set_overlay,
)

ROOT = Path(__file__).parents[1]
SECRET = bytes(range(32))
KEY = ed25519.public_key(SECRET).hex()
OTHER = ed25519.public_key(bytes(range(1, 33))).hex()


@pytest.fixture(autouse=True)
def clear_overlay():
    yield
    set_overlay(None)


def sample_index(serial=5, **changes):
    item = {"id": "sample-sualti-001", "title": "Mercan Bahçesi", "category": "Su Altı",
            "width": 40, "height": 30, "colors": 12, "difficulty": "Çok Kolay", "tier": 1, "order": 1,
            "revision": 1}
    index = {
        "schema": 1,
        "serial": serial,
        "base_url": "https://example.org/packs/",
        "packs": [{
            "id": "cat-sualti", "category": "Su Altı", "bundled": False, "version": 1, "bytes": 1234,
            "sha256": "a" * 64, "file": "pack-sualti-v1.zip", "painting_ids": [item["id"]],
            "painting_count": 1, "description": "Su altı sahneleri.", "preview_count": 0,
        }],
        "catalog": [item],
        "category_order": ["Su Altı"],
        "titles": {item["id"]: {"en": "Coral Garden"}},
        "translations": {"Su Altı": {"en": "Underwater"}, "Su altı sahneleri.": {"en": "Underwater scenes."}},
    }
    index.update(changes)
    return index


def signed(index, secret=SECRET):
    raw = json.dumps(index).encode()
    return raw, base64.b64encode(ed25519.sign(secret, raw))


def test_valid_index_adds_a_new_category_without_touching_core():
    raw, sig = signed(sample_index())
    ci.apply(ci.load_verified(raw, sig, [KEY]))
    assert "Su Altı" in category_order()
    assert pack_by_id("cat-sualti")["file"] == "pack-sualti-v1.zip"
    assert load_manifest()["base_url"] == "https://example.org/packs/"
    assert any(item["id"] == "sample-sualti-001" for item in load_catalog())
    assert pack_by_id("cat-doga") == next(p for p in embedded_manifest()["packs"] if p["id"] == "cat-doga")


def test_overlay_titles_and_translations_are_used(app):
    from pixel_coloring.ui import i18n

    raw, sig = signed(sample_index())
    ci.apply(ci.load_verified(raw, sig, [KEY]))
    i18n.set_language("en")
    try:
        assert i18n.painting_title("sample-sualti-001", "Mercan Bahçesi") == "Coral Garden"
        assert i18n.tr("Su Altı") == "Underwater"
    finally:
        i18n.set_language("tr")


@pytest.mark.parametrize("keys", [[OTHER], []])
def test_wrong_or_missing_key_is_rejected(keys):
    raw, sig = signed(sample_index())
    with pytest.raises(ci.CatalogIndexError):
        ci.load_verified(raw, sig, keys)


def test_tampered_index_is_rejected():
    raw, sig = signed(sample_index())
    with pytest.raises(ci.CatalogIndexError, match="imza"):
        ci.load_verified(raw.replace(b"1234", b"1235"), sig, [KEY])


def test_key_rotation_accepts_any_listed_key():
    raw, sig = signed(sample_index())
    ci.load_verified(raw, sig, [OTHER, KEY])


def test_newer_schema_is_ignored():
    raw, sig = signed(sample_index(schema=ci.MAX_SCHEMA + 1))
    with pytest.raises(ci.CatalogIndexError, match="şema"):
        ci.load_verified(raw, sig, [KEY])


@pytest.mark.parametrize("change", [
    {"packs": [dict(sample_index()["packs"][0], bundled=True)]},
    {"packs": [dict(sample_index()["packs"][0], category="Doğa")]},
    {"packs": [dict(sample_index()["packs"][0], file="../x.zip")]},
    {"packs": [dict(sample_index()["packs"][0], painting_ids=["sample-unknown"])]},
    {"base_url": "http://insecure.example/"},
    {"titles": {"sample-sualti-001": "Mercan"}},
])
def test_unsafe_contents_are_rejected(change):
    raw, sig = signed(sample_index(**change))
    with pytest.raises(ci.CatalogIndexError):
        ci.load_verified(raw, sig, [KEY])


class FakeServer:
    def __init__(self, index):
        self.raw, self.sig = signed(index)
        self.calls = []

    def __call__(self, request, timeout):
        self.calls.append(request.full_url)
        body = self.sig if request.full_url.endswith(".sig") else self.raw
        return io.BytesIO(body)


def test_refresh_caches_and_rejects_rollback(tmp_path):
    server = FakeServer(sample_index(serial=7))
    assert ci.refresh(tmp_path, [KEY], url="https://x/catalog-index.json", opener=server) == "updated"
    assert (tmp_path / "catalog" / ci.INDEX_NAME).is_file()
    assert ci.refresh(tmp_path, [KEY], url="https://x/catalog-index.json", opener=server) == "current"

    set_overlay(None)
    assert ci.load_cached(tmp_path, [KEY])["serial"] == 7
    assert pack_by_id("cat-sualti") is not None

    older = FakeServer(sample_index(serial=6))
    with pytest.raises(ci.CatalogIndexError, match="eski"):
        ci.refresh(tmp_path, [KEY], url="https://x/catalog-index.json", opener=older)
    assert ci.load_cached(tmp_path, [KEY])["serial"] == 7


def test_refresh_without_keys_never_touches_network(tmp_path):
    server = FakeServer(sample_index())
    assert ci.refresh(tmp_path, [], url="https://x/i.json", opener=server) == "disabled"
    assert server.calls == []


def test_tampered_cache_falls_back_to_shipped_catalog(tmp_path):
    server = FakeServer(sample_index())
    ci.refresh(tmp_path, [KEY], url="https://x/catalog-index.json", opener=server)
    set_overlay(None)
    cache = tmp_path / "catalog" / ci.INDEX_NAME
    cache.write_bytes(cache.read_bytes().replace(b"1234", b"9999"))
    assert ci.load_cached(tmp_path, [KEY]) is None
    assert pack_by_id("cat-sualti") is None


def test_build_index_tool_produces_a_valid_signed_index(tmp_path, monkeypatch):
    tools = ROOT / "tools/catalog"
    monkeypatch.syspath_prepend(str(tools))
    spec = importlib.util.spec_from_file_location("build_index", tools / "build_index.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    index = module.build(serial=10)
    assert {pack["id"] for pack in index["packs"]} == {
        pack["id"] for pack in embedded_manifest()["packs"] if not pack.get("bundled")}
    raw, sig = signed(index)
    parsed = ci.load_verified(raw, sig, [KEY])
    assert len(parsed["catalog"]) == 1355 - 455
    sys.modules.pop("_common", None)


def test_older_index_cannot_restore_retired_space_levels():
    current = pack_by_id("cat-uzay")
    set_overlay({"packs": [{**current, "version": current["version"] - 1,
                            "painting_ids": [f"sample-uzay-{n:03}" for n in range(1, 92)], "painting_count": 91}]})
    assert pack_by_id("cat-uzay") == current
