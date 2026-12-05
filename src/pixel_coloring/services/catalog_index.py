"""Signed remote catalog index: new categories and pack updates without an app release.

``catalog-index.json`` (+ ``catalog-index.json.sig``, base64 Ed25519 over the exact bytes) is
published next to the packs. The app:

- uses it only after the signature verifies against a key shipped in the app (``catalog_keys.py``);
- ignores an index whose ``schema`` is newer than it understands (old apps keep working);
- refuses an index whose ``serial`` is lower than one it already accepted (rollback protection);
- caches the last good index in ``<data>/catalog/`` and falls back to the shipped manifest
  whenever anything is missing or invalid, so the offline core is never affected;
- fetches only when the player opens the store (the only network use besides pack downloads).
"""

from __future__ import annotations

import base64
import json
import logging
import os
import re
import urllib.request
from pathlib import Path

from . import ed25519
from .catalog_keys import PUBLIC_KEYS
from .packs import BUNDLED_CATEGORIES, embedded_manifest, set_overlay

log = logging.getLogger(__name__)

MAX_SCHEMA = 1
MAX_INDEX_BYTES = 8 * 1024 * 1024
CACHE_DIR = "catalog"
INDEX_NAME = "catalog-index.json"
SIG_SUFFIX = ".sig"
LANGUAGES = {"en", "az", "es", "ru"}
_ID = re.compile(r"^[a-z0-9][a-z0-9-]{1,80}$")
_SHA = re.compile(r"^[0-9a-f]{64}$")
_FILE = re.compile(r"^[A-Za-z0-9._-]{1,120}\.zip$")


class CatalogIndexError(ValueError):
    """The index is malformed, unsigned, outdated or from an unknown schema."""


def embedded_serial() -> int:
    return int(embedded_manifest().get("serial", 0) or 0)


def index_url() -> str | None:
    return embedded_manifest().get("index_url") or None


def verify(raw: bytes, signature_text: bytes, keys=None) -> None:
    keys = PUBLIC_KEYS if keys is None else keys
    if not keys:
        raise CatalogIndexError("Bu sürümde katalog imza anahtarı yok")
    try:
        signature = base64.b64decode(signature_text.strip(), validate=True)
    except ValueError as exc:
        raise CatalogIndexError("İmza okunamadı") from exc
    for key in keys:
        try:
            ed25519.verify(bytes.fromhex(key), raw, signature)
            return
        except ed25519.BadSignatureError:
            continue
    raise CatalogIndexError("Katalog imzası doğrulanamadı")


def parse(raw: bytes) -> dict:
    """Validate structure; raise CatalogIndexError for anything unexpected."""
    try:
        index = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CatalogIndexError("Katalog okunamadı") from exc
    if not isinstance(index, dict):
        raise CatalogIndexError("Katalog biçimi geçersiz")
    schema = index.get("schema")
    if not isinstance(schema, int) or schema < 1:
        raise CatalogIndexError("Katalog şema sürümü geçersiz")
    if schema > MAX_SCHEMA:
        raise CatalogIndexError(f"Katalog şeması {schema} bu sürümde desteklenmiyor")
    serial = index.get("serial")
    if not isinstance(serial, int) or serial < 0:
        raise CatalogIndexError("Katalog seri numarası geçersiz")
    base_url = index.get("base_url")
    if not isinstance(base_url, str) or not base_url.startswith("https://"):
        raise CatalogIndexError("Katalog adresi geçersiz")

    catalog = index.get("catalog")
    if not isinstance(catalog, list):
        raise CatalogIndexError("Katalog listesi eksik")
    catalog_ids = set()
    for item in catalog:
        _require(isinstance(item, dict), "Katalog girdisi geçersiz")
        _require(isinstance(item.get("id"), str) and _ID.match(item["id"]), "Resim kimliği geçersiz")
        _require(isinstance(item.get("title"), str) and item["title"], "Resim başlığı eksik")
        _require(isinstance(item.get("category"), str) and item["category"], "Kategori eksik")
        _require(item["category"] not in BUNDLED_CATEGORIES, "Çekirdek kategori uzaktan değiştirilemez")
        for key in ("width", "height", "colors"):
            _require(isinstance(item.get(key), int) and item[key] > 0, f"{key} geçersiz")
        _require(item["id"] not in catalog_ids, "Yinelenen resim kimliği")
        catalog_ids.add(item["id"])

    packs = index.get("packs")
    if not isinstance(packs, list) or not packs:
        raise CatalogIndexError("Paket listesi eksik")
    pack_ids = set()
    for pack in packs:
        _require(isinstance(pack, dict), "Paket girdisi geçersiz")
        _require(isinstance(pack.get("id"), str) and _ID.match(pack["id"]), "Paket kimliği geçersiz")
        _require(pack["id"] not in pack_ids, "Yinelenen paket")
        pack_ids.add(pack["id"])
        _require(not pack.get("bundled"), "Uzak katalog çekirdek paket içeremez")
        _require(isinstance(pack.get("category"), str) and pack["category"], "Paket kategorisi eksik")
        _require(pack["category"] not in BUNDLED_CATEGORIES, "Çekirdek kategori uzaktan değiştirilemez")
        _require(isinstance(pack.get("version"), int) and pack["version"] >= 1, "Paket sürümü geçersiz")
        _require(isinstance(pack.get("bytes"), int) and pack["bytes"] > 0, "Paket boyutu geçersiz")
        _require(isinstance(pack.get("sha256"), str) and _SHA.match(pack["sha256"]), "Paket özeti geçersiz")
        _require(isinstance(pack.get("file"), str) and _FILE.match(pack["file"]), "Paket dosya adı geçersiz")
        ids = pack.get("painting_ids")
        _require(isinstance(ids, list) and ids and all(isinstance(i, str) for i in ids), "Resim listesi eksik")
        _require(set(ids) <= catalog_ids, "Pakette katalogda olmayan resim var")
        _require(pack.get("painting_count") == len(ids), "Resim sayısı tutarsız")

    order = index.get("category_order", [])
    _require(isinstance(order, list) and all(isinstance(n, str) for n in order), "Kategori sırası geçersiz")
    for name in ("titles", "translations"):
        table = index.get(name, {})
        _require(isinstance(table, dict), f"{name} geçersiz")
        for entry in table.values():
            _require(isinstance(entry, dict) and all(
                lang in LANGUAGES and isinstance(text, str) for lang, text in entry.items()
            ), f"{name} girdisi geçersiz")
    return index


def _require(condition, message: str) -> None:
    if not condition:
        raise CatalogIndexError(message)


def load_verified(raw: bytes, signature: bytes, keys=None) -> dict:
    verify(raw, signature, keys)
    return parse(raw)


def apply(index: dict | None) -> None:
    set_overlay(None if index is None else {
        "serial": index["serial"],
        "base_url": index["base_url"],
        "packs": index["packs"],
        "catalog": index["catalog"],
        "category_order": index.get("category_order", []),
        "titles": index.get("titles", {}),
        "translations": index.get("translations", {}),
    })


def _cache_paths(data_dir: Path) -> tuple[Path, Path]:
    folder = Path(data_dir) / CACHE_DIR
    return folder / INDEX_NAME, folder / (INDEX_NAME + SIG_SUFFIX)


def load_cached(data_dir: Path, keys=None) -> dict | None:
    """Apply the cached index if it still verifies; never touches the network."""
    index_path, sig_path = _cache_paths(data_dir)
    if not index_path.is_file() or not sig_path.is_file():
        return None
    try:
        index = load_verified(index_path.read_bytes(), sig_path.read_bytes(), keys)
        if index["serial"] < embedded_serial():
            raise CatalogIndexError("Önbellekteki katalog uygulamadakinden eski")
    except (OSError, CatalogIndexError) as exc:
        log.info("Ignoring cached catalog index: %s", exc)
        return None
    apply(index)
    return index


def cached_serial(data_dir: Path, keys=None) -> int:
    index_path, sig_path = _cache_paths(data_dir)
    try:
        return load_verified(index_path.read_bytes(), sig_path.read_bytes(), keys)["serial"]
    except (OSError, CatalogIndexError):
        return embedded_serial()


def _fetch(url: str, timeout: float, opener) -> bytes:
    from .pack_manager import USER_AGENT

    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with opener(request, timeout=timeout) as response:
        data = response.read(MAX_INDEX_BYTES + 1)
    if len(data) > MAX_INDEX_BYTES:
        raise CatalogIndexError("Katalog beklenenden büyük")
    return data


def refresh(data_dir: Path, keys=None, url: str | None = None, timeout: float = 15,
            opener=urllib.request.urlopen) -> str:
    """Download, verify and cache a newer index. Returns ``updated``, ``current`` or ``disabled``.

    Raises ``CatalogIndexError`` for a bad/rolled-back index and ``OSError``/``URLError`` for network errors;
    either way the previously applied catalog stays in effect.
    """
    keys = PUBLIC_KEYS if keys is None else keys
    url = url or index_url()
    if not keys or not url:
        return "disabled"
    raw = _fetch(url, timeout, opener)
    signature = _fetch(url + SIG_SUFFIX, timeout, opener)
    index = load_verified(raw, signature, keys)
    current = cached_serial(data_dir, keys)
    if index["serial"] < current:
        raise CatalogIndexError("Sunucudaki katalog daha eski; yok sayıldı")
    if index["serial"] == current and load_cached(data_dir, keys) is not None:
        return "current"
    index_path, sig_path = _cache_paths(data_dir)
    index_path.parent.mkdir(parents=True, exist_ok=True)
    for path, data in ((sig_path, signature), (index_path, raw)):
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, path)
    apply(index)
    return "updated"
