"""Build (and optionally sign) catalog-index.json from the files in this repository.

    python tools/catalog/build_index.py --serial 2026120501 --out dist/catalog
    CATALOG_SIGNING_KEY=<hex> python tools/catalog/build_index.py --serial ... --out dist/catalog --sign

The index lists every downloadable pack, their catalog entries, titles and the
translations of category names and store descriptions. ``serial`` must grow with
every publication (the app rejects lower serials); a date-based number works well.
Upload both ``catalog-index.json`` and ``catalog-index.json.sig`` to the
``content-index`` release (see docs/CONTENT_PACKS.md).
"""

import argparse
import base64
import json
import os
from pathlib import Path

from _common import RESOURCES

from pixel_coloring.services import catalog_index, ed25519
from pixel_coloring.services.packs import CATEGORY_ORDER


def build(serial: int) -> dict:
    manifest = json.loads((RESOURCES / "packs/manifest.json").read_text(encoding="utf-8"))
    catalog = json.loads((RESOURCES / "paintings/catalog.json").read_text(encoding="utf-8"))
    titles = json.loads((RESOURCES / "painting_titles.json").read_text(encoding="utf-8"))
    translations = json.loads((RESOURCES / "translations.json").read_text(encoding="utf-8"))
    packs = [pack for pack in manifest["packs"] if not pack.get("bundled")]
    ids = {pid for pack in packs for pid in pack["painting_ids"]}
    categories = {pack["category"] for pack in packs}
    keys = categories | {pack["description"] for pack in packs if pack.get("description")}
    index = {
        "schema": catalog_index.MAX_SCHEMA,
        "serial": serial,
        "base_url": manifest["base_url"],
        "packs": packs,
        "catalog": [item for item in catalog if item["id"] in ids],
        "category_order": [name for name in CATEGORY_ORDER if name in categories]
        + sorted(categories - set(CATEGORY_ORDER)),
        # Turkish display overrides stay in the app: released clients accept only en/az/es/ru here.
        "titles": {pid: {lang: text for lang, text in entry.items() if lang in catalog_index.LANGUAGES}
                   for pid, entry in titles.items() if pid in ids and isinstance(entry, dict)},
        "translations": {key: translations[key] for key in sorted(keys) if key in translations},
    }
    catalog_index.parse(json.dumps(index).encode())  # same validation the app applies
    return index


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--serial", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--sign", action="store_true", help="sign with $CATALOG_SIGNING_KEY (hex)")
    args = parser.parse_args()
    manifest_serial = json.loads((RESOURCES / "packs/manifest.json").read_text(encoding="utf-8")).get("serial", 0)
    if args.serial <= manifest_serial:
        raise SystemExit(f"--serial must be greater than the shipped manifest serial ({manifest_serial})")
    args.out.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(build(args.serial), ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    (args.out / catalog_index.INDEX_NAME).write_bytes(raw)
    print("wrote", args.out / catalog_index.INDEX_NAME, len(raw), "bytes")
    if args.sign:
        key = os.environ.get("CATALOG_SIGNING_KEY", "").strip()
        if not key:
            raise SystemExit("CATALOG_SIGNING_KEY is not set")
        secret = bytes.fromhex(key)
        signature = base64.b64encode(ed25519.sign(secret, raw)) + b"\n"
        ed25519.verify(ed25519.public_key(secret), raw, base64.b64decode(signature))
        (args.out / (catalog_index.INDEX_NAME + catalog_index.SIG_SUFFIX)).write_bytes(signature)
        print("signed with public key", ed25519.public_key(secret).hex())


if __name__ == "__main__":
    main()
