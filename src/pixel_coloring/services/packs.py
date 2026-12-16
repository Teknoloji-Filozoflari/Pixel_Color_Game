"""Category pack manifest: bundled core vs optional remote downloads."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

RESOURCES = Path(__file__).resolve().parents[1] / "resources"
PACKS_DIR = RESOURCES / "packs"
MANIFEST_PATH = PACKS_DIR / "manifest.json"
GALLERY_DIR = RESOURCES / "paintings"

# Locked product set — also recorded in the shipped manifest.
BUNDLED_CATEGORIES = frozenset({"Doğa", "Hayvanlar", "Fantastik", "Manzaralar", "Şehirler"})
REMOTE_CATEGORIES = frozenset(
    {
        "TÜRKİYE",
        "TÜRK MOTİFLERİ",
        "Harikalar",
        "Araçlar",
        "Teknoloji",
        "Uzay",
        "Spor",
        "Tarih ve Uygarlıklar",
        "Masallar ve Efsaneler",
        "Mitoloji",
        "Keşifler",
        "Su Altı",
        "Oyuncaklar ve Oyunlar",
        "Bilim Dünyası",
        "Meslekler",
        "Antik Dünya",
        "Dinozorlar ve Tarih Öncesi",
        "Dünya Mutfağı",
        "Mandala ve Desenler",
        "Müzik ve Enstrümanlar",
        "Mevsimler ve Özel Günler",
        "Mimari ve Köprüler",
        "Sevimli Dostlar",
        "Bayraklar ve Haritalar",
        "Kuşlar ve Böcekler",
        "Gökyüzü ve Hava Olayları",
        "Dünya Masalları",
        "Orta Çağ Dünyası",
        "Astronomi",
    }
)

CATEGORY_ORDER = [
    "Doğa",
    "Hayvanlar",
    "Fantastik",
    "Manzaralar",
    "Şehirler",
    "TÜRKİYE",
    "TÜRK MOTİFLERİ",
    "Harikalar",
    "Teknoloji",
    "Araçlar",
    "Uzay",
    "Spor",
    "Tarih ve Uygarlıklar",
    "Masallar ve Efsaneler",
    "Mitoloji",
    "Keşifler",
    "Su Altı",
    "Oyuncaklar ve Oyunlar",
    "Bilim Dünyası",
    "Meslekler",
    "Antik Dünya",
    "Dinozorlar ve Tarih Öncesi",
    "Dünya Mutfağı",
    "Mandala ve Desenler",
    "Müzik ve Enstrümanlar",
    "Mevsimler ve Özel Günler",
    "Mimari ve Köprüler",
    "Sevimli Dostlar",
    "Bayraklar ve Haritalar",
    "Kuşlar ve Böcekler",
    "Gökyüzü ve Hava Olayları",
    "Dünya Masalları",
    "Orta Çağ Dünyası",
    "Astronomi",
]


# A verified remote catalog index (see catalog_index.py) layered over the shipped files.
_overlay: dict = {}


@lru_cache(maxsize=1)
def embedded_manifest() -> dict:
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def embedded_catalog() -> tuple:
    return tuple(json.loads((GALLERY_DIR / "catalog.json").read_text(encoding="utf-8")))


def set_overlay(overlay: dict | None) -> None:
    """Install (or clear) remote packs/catalog entries; shipped bundled packs always win."""
    global _overlay
    _overlay = dict(overlay or {})


def overlay() -> dict:
    return _overlay


def load_manifest() -> dict:
    manifest = embedded_manifest()
    remote = _overlay.get("packs")
    if not remote:
        return manifest
    merged = {pack["id"]: pack for pack in manifest["packs"]}
    for pack in remote:
        current = merged.get(pack["id"])
        if current is not None and current.get("bundled"):
            continue  # the offline core can never be replaced remotely
        if pack.get("bundled"):
            continue
        # A cached index may predate the expansion shipped with the app.
        if current and pack.get("version", 1) < current.get("version", 1):
            continue
        merged[pack["id"]] = pack
    result = dict(manifest)
    result["packs"] = list(merged.values())
    if _overlay.get("base_url"):
        result["base_url"] = _overlay["base_url"]
    return result


def load_catalog() -> list[dict]:
    items = {item["id"]: dict(item) for item in embedded_catalog()}
    bundled = bundled_painting_ids_from(embedded_manifest())
    for item in _overlay.get("catalog") or ():
        if item["id"] in bundled:
            continue
        items[item["id"]] = dict(item)
    return list(items.values())


def category_order() -> list[str]:
    order = list(CATEGORY_ORDER)
    for name in _overlay.get("category_order") or ():
        if name not in order:
            order.append(name)
    return order


def bundled_painting_ids_from(manifest: dict) -> set[str]:
    ids: set[str] = set()
    for pack in manifest["packs"]:
        if pack.get("bundled"):
            ids.update(pack.get("painting_ids") or [])
    return ids


def packs() -> list[dict]:
    return list(load_manifest()["packs"])


def pack_by_id(pack_id: str) -> dict | None:
    for pack in packs():
        if pack["id"] == pack_id:
            return pack
    return None


def pack_for_category(category: str) -> dict | None:
    for pack in packs():
        if pack["category"] == category:
            return pack
    return None


def bundled_packs() -> list[dict]:
    return [pack for pack in packs() if pack.get("bundled")]


def downloadable_packs() -> list[dict]:
    return [pack for pack in packs() if not pack.get("bundled")]


def bundled_painting_ids() -> set[str]:
    ids: set[str] = set()
    for pack in bundled_packs():
        ids.update(pack.get("painting_ids") or [])
    if not ids:
        # Fallback if manifest is incomplete: use category labels from the catalog.
        ids = {item["id"] for item in load_catalog() if item.get("category") in BUNDLED_CATEGORIES}
    return ids


def is_bundled_category(category: str) -> bool:
    return category in BUNDLED_CATEGORIES


def pack_download_url(pack: dict, manifest: dict | None = None) -> str:
    meta = manifest or load_manifest()
    base = meta.get("base_url") or ""
    if not base.endswith("/"):
        base += "/"
    return base + pack["file"]


def preview_paths(pack_id: str) -> list[Path]:
    folder = PACKS_DIR / "previews" / pack_id
    if not folder.is_dir():
        return []
    return sorted(folder.glob("*.webp"))


def format_bytes(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.0f} KB"
    return f"{size / (1024 * 1024):.1f} MB"
