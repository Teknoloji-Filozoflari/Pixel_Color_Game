"""Create the working skeleton for a new downloadable category.

    python tools/new_category.py "Su Altı" sualti --description "Su altı dünyası sahneleri." \\
        --name-en Underwater --name-az "Sualtı" --name-es "Bajo el agua" --name-ru "Под водой"

Creates ``packaging/sources/<slug>/`` (README and an empty ``content.json`` for tools/content/pipeline.py),
adds the category name to ``translations.json`` and drafts the manifest entry in
``packaging/sources/<slug>/pack-entry.json``. The shipped manifest is not touched until the
levels exist and validate, so a half-made category can never reach the store.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESOURCES = ROOT / "src/pixel_coloring/resources"
BUNDLED = {"Doğa", "Hayvanlar", "Fantastik", "Manzaralar", "Şehirler"}

README = """# {name} — kaynaklar

Bu klasör `{name}` kategorisinin ham görsellerini ve `content.json` dosyasını tutar.
Kurallar ve ayrıntılar: docs/STIL-REHBERI.md ve docs/TELIF-KONTROL-LISTESI.md.

1. `content.json` içine her görsel için bir öğe ekle: `id` (sample-{slug}-NNN), `file`, `tier` (1–7),
   beş dilde `titles` (tr/en/az/es/ru), `subject` (İngilizce konu), `note.tool`.
2. `python tools/content/pipeline.py prompts packaging/sources/{slug}` → istemler `work/content/{slug}/prompts/`.
3. Görselleri üret, PNG'leri bu klasöre koy, telif kontrol listesini doldur.
4. `python tools/content/pipeline.py build packaging/sources/{slug} --install` → seviyeler, katalog, başlıklar
   ve kalite raporu (`work/content/{slug}/report.md`).
5. `pack-entry.json` girdisini seviye kimlikleriyle `manifest.json`'a ekle;
   `python tools/validate_category.py "{name}"` hatasız geçmeli.
6. `python packaging/build_content_packs.py --pack cat-{slug}` → ZIP ve manifest bytes/sha256.
7. ZIP'i içerik sürümüne yükle; `publish-catalog` iş akışıyla yeni seri numarasıyla katalogu imzala.
"""


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("name", help="category name as shown in Turkish")
    parser.add_argument("slug", help="lowercase ASCII id, e.g. sualti")
    parser.add_argument("--description", required=True, help="Turkish store description")
    for lang in ("en", "az", "es", "ru"):
        parser.add_argument(f"--name-{lang}", required=True)
    for lang in ("en", "az", "es", "ru"):
        parser.add_argument(f"--description-{lang}", default="")
    args = parser.parse_args()

    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", args.slug):
        raise SystemExit("slug must be lowercase ASCII letters/digits separated by dashes")
    if args.name in BUNDLED:
        raise SystemExit("core categories are bundled with the app")
    manifest_path = RESOURCES / "packs/manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    pack_id = f"cat-{args.slug}"
    if any(pack["id"] == pack_id or pack["category"] == args.name for pack in manifest["packs"]):
        raise SystemExit(f"{pack_id} / {args.name!r} already exists in the manifest")
    folder = ROOT / "packaging/sources" / args.slug
    if folder.exists():
        raise SystemExit(f"{folder} already exists")

    folder.mkdir(parents=True)
    (folder / "README.md").write_text(README.format(name=args.name, slug=args.slug), encoding="utf-8")
    write_json(folder / "content.json", {
        "schema": 1, "category": args.name, "id_prefix": f"sample-{args.slug}-",
        "interpretation": "", "prompt_block": "", "items": [],
    })

    translations_path = RESOURCES / "translations.json"
    translations = json.loads(translations_path.read_text(encoding="utf-8"))
    translations.setdefault(args.name, {lang: getattr(args, f"name_{lang}") for lang in ("en", "az", "es", "ru")})
    described = {lang: getattr(args, f"description_{lang}") for lang in ("en", "az", "es", "ru")}
    if all(described.values()):
        translations.setdefault(args.description, described)
    write_json(translations_path, translations)

    write_json(folder / "pack-entry.json", {
        "id": pack_id, "category": args.name, "bundled": False, "version": 1, "bytes": 0, "sha256": "",
        "file": f"pack-{args.slug}-v1.zip", "painting_count": 0, "painting_ids": [],
        "description": args.description, "preview_count": 0,
    })

    print(f"Created {folder.relative_to(ROOT)} (draft manifest entry: pack-entry.json).")
    print("Next:")
    print(f"  1. fill packaging/sources/{args.slug}/content.json and add the PNGs (see README.md)")
    print(f"  2. python tools/content/pipeline.py build packaging/sources/{args.slug} --install;")
    print("     then copy pack-entry.json into manifest.json with the level IDs")
    if not all(described.values()):
        print("  3. translate the store description in translations.json")
    print(f"  4. python tools/validate_category.py \"{args.name}\"")
    print(f"  5. python packaging/build_content_packs.py --pack {pack_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
