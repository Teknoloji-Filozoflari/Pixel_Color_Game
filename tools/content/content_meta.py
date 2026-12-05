"""Source package for one category: reading, legacy support and metadata checks.

A source package is a folder with the raw PNGs and ``content.json``::

    {
      "schema": 1,
      "category": "Su Altı",                    # Turkish name, as shown in the app
      "id_prefix": "sample-sualti-",
      "pack_id": "cat-sualti",                  # optional; default cat-<prefix without sample->
      "interpretation": "Su altı dünyasının sanatsal piksel yorumu.",
      "prompt_block": "Kategoriye özel istem eki (İngilizce)",
      "items": [
        {
          "id": "sample-sualti-001", "file": "001-palyaco-baligi.png", "tier": 1,
          "titles": {"tr": "Palyaço Balığı", "en": "Clownfish", "az": "…", "es": "…", "ru": "…"},
          "subject": "one orange clownfish beside a sea anemone",   # used by the prompt
          "tags": ["balık", "mercan"],
          "note": {"tool": "…", "date": "2027-01-10", "prompt_sha256": "…", "edited": false},
          "fact": {"place": "…", "text": "…", "language": "tr",
                   "source": "https://…", "source_name": "…", "checked": "2027-01-10"},
          "grid": [80, 60], "colors": 14                          # optional overrides
        }
      ]
    }

Older categories keep ``91-gorsel-envanteri.json`` + ``titles.json``; :func:`load_package`
reads those too, so one pipeline serves every category.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

LANGUAGES = ("tr", "en", "az", "es", "ru")
SCHEMA = 1
ID_PATTERN = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
FILE_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\.(png|PNG)")
DATE_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}")
FACT_KEYS = ("place", "text", "language", "source", "source_name", "checked")


@dataclass
class Item:
    id: str
    file: str
    tier: int
    titles: dict
    subject: str = ""
    tags: list = field(default_factory=list)
    note: dict = field(default_factory=dict)
    fact: dict | None = None
    grid: tuple | None = None
    colors: int | None = None


@dataclass
class Package:
    root: Path
    category: str
    id_prefix: str
    interpretation: str
    prompt_block: str
    items: list
    legacy: bool = False
    pack_id: str = ""


def _legacy(root: Path) -> Package:
    inventory = json.loads((root / "91-gorsel-envanteri.json").read_text(encoding="utf-8"))
    titles_path = root / "titles.json"
    titles = json.loads(titles_path.read_text(encoding="utf-8")) if titles_path.exists() else {}
    items = []
    for entry in inventory:
        translated = titles.get(entry["id"])
        names = {"tr": entry["title"]}
        if isinstance(translated, dict):
            names.update(translated)
        items.append(Item(id=entry["id"], file=entry["file"], tier=int(entry["tier"]), titles=names,
                          subject=entry.get("slug", ""), tags=[]))
    category = inventory[0]["category"] if inventory else root.name
    prefix = re.sub(r"\d+$", "", inventory[0]["id"]) if inventory else ""
    return Package(root, category, prefix, "", "", items, legacy=True)


def load_package(root: Path) -> Package:
    root = Path(root)
    manifest = root / "content.json"
    if not manifest.exists():
        if (root / "91-gorsel-envanteri.json").exists():
            return _legacy(root)
        raise FileNotFoundError(f"{root}: content.json bulunamadı")
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if data.get("schema") != SCHEMA:
        raise ValueError(f"content.json schema {data.get('schema')!r} desteklenmiyor (beklenen {SCHEMA})")
    items = []
    for raw in data.get("items", []):
        grid = raw.get("grid")
        items.append(Item(
            id=str(raw.get("id", "")), file=str(raw.get("file", "")), tier=int(raw.get("tier", 0)),
            titles=dict(raw.get("titles") or {}), subject=str(raw.get("subject", "")),
            tags=list(raw.get("tags") or []), note=dict(raw.get("note") or {}), fact=raw.get("fact"),
            grid=tuple(grid) if grid else None, colors=raw.get("colors"),
        ))
    prefix = str(data.get("id_prefix", ""))
    pack_id = str(data.get("pack_id") or "cat-" + prefix.removeprefix("sample-").strip("-"))
    return Package(root, str(data.get("category", "")), prefix, str(data.get("interpretation", "")),
                   str(data.get("prompt_block", "")), items, pack_id=pack_id)


def check_titles(item: Item) -> list[str]:
    """B-07: every level needs a non-empty title in all five languages."""
    missing = [lang for lang in LANGUAGES if not str(item.titles.get(lang, "")).strip()]
    return [f"{item.id}: başlık eksik: {', '.join(missing)}"] if missing else []


def check_fact(item: Item) -> list[str]:
    """An info card is optional, but never without a checkable source."""
    fact = item.fact
    if fact is None:
        return []
    if not isinstance(fact, dict):
        return [f"{item.id}: fact bir nesne olmalı"]
    errors = [f"{item.id}: fact.{key} eksik" for key in FACT_KEYS if not str(fact.get(key, "")).strip()]
    source = str(fact.get("source", ""))
    if source and not source.startswith("https://"):
        errors.append(f"{item.id}: fact.source https:// ile başlamalı")
    if fact.get("checked") and not DATE_PATTERN.fullmatch(str(fact["checked"])):
        errors.append(f"{item.id}: fact.checked YYYY-AA-GG olmalı")
    if fact.get("language") and fact["language"] not in LANGUAGES:
        errors.append(f"{item.id}: fact.language bilinmiyor")
    return errors


def check_package(package: Package, existing_ids: dict | None = None,
                  require_files: bool = True) -> tuple[list[str], list[str]]:
    """Return ``(errors, warnings)``; any error stops the whole package."""
    errors: list[str] = []
    warnings: list[str] = []
    existing_ids = existing_ids or {}
    if not package.category:
        errors.append("category boş")
    if not package.legacy:
        if not ID_PATTERN.fullmatch(package.id_prefix.rstrip("-")) or not package.id_prefix.endswith("-"):
            errors.append("id_prefix küçük harf, rakam ve '-' ile bitmeli (örn. sample-sualti-)")
        if not re.fullmatch(r"cat-[a-z0-9]+(-[a-z0-9]+)*", package.pack_id):
            errors.append(f"pack_id {package.pack_id!r} cat-<küçük harf> biçiminde olmalı")
        if not package.interpretation:
            warnings.append("interpretation boş: katalogdaki yorum notu boş kalacak")
    if not package.items:
        errors.append("hiç öğe yok")
    seen: set[str] = set()
    for item in package.items:
        if not ID_PATTERN.fullmatch(item.id):
            errors.append(f"{item.id!r}: kimlik küçük harf, rakam ve '-' içermeli")
        if package.id_prefix and not item.id.startswith(package.id_prefix):
            errors.append(f"{item.id}: kimlik {package.id_prefix!r} ile başlamalı")
        if item.id in seen:
            errors.append(f"{item.id}: kimlik iki kez kullanılmış")
        seen.add(item.id)
        if item.id in existing_ids and existing_ids[item.id] != package.category:
            errors.append(f"{item.id}: kimlik başka bir kategoride ({existing_ids[item.id]}) zaten var")
        if not 1 <= item.tier <= 7:
            errors.append(f"{item.id}: tier 1–7 olmalı")
        if not FILE_PATTERN.fullmatch(item.file):
            errors.append(f"{item.id}: dosya adı güvenli bir .png adı olmalı ({item.file!r})")
        elif require_files and not (package.root / item.file).is_file():
            errors.append(f"{item.id}: ham görsel yok ({item.file})")
        errors += check_titles(item)
        errors += check_fact(item)
        if not package.legacy:
            if not item.subject:
                warnings.append(f"{item.id}: subject boş (istem üretilemez)")
            if require_files and not item.note.get("tool"):
                warnings.append(f"{item.id}: üretim notu (note.tool) yok")
        if item.grid is not None and (len(item.grid) != 2 or min(item.grid) < 1):
            errors.append(f"{item.id}: grid [genişlik, yükseklik] olmalı")
    return errors, warnings


def today() -> str:
    return date.today().isoformat()
