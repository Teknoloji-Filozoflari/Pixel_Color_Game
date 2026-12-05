"""Install the bundled collection while preserving player progress and imports."""

import json
import logging
import shutil
import zipfile
from pathlib import Path
from types import SimpleNamespace

from .bundle_update import install_updated_sample
from .library import remove_retired_samples
from .packs import bundled_painting_ids, downloadable_packs, load_catalog

log = logging.getLogger(__name__)


def ensure_samples(folder, database, progress=None):
    remove_retired_samples(database, folder)
    # Detailed bundled paintings are installed without replacing progress or user files.
    gallery = Path(__file__).resolve().parents[1] / "resources/paintings"
    catalog = load_catalog()
    installable = bundled_painting_ids()
    with database.connect() as con:
        con.execute("CREATE TABLE IF NOT EXISTS bundle_cache (id TEXT PRIMARY KEY, signature TEXT)")
        # Keep older installs aligned with the renamed Vehicles category label.
        con.execute("UPDATE paintings SET category='Araçlar' WHERE category='Arabalar'")
        cache = dict(con.execute("SELECT id,signature FROM bundle_cache"))
        registered = {r[0]: r[1:] for r in con.execute(
            "SELECT id,width,height,palette_size,data_path FROM paintings")}
        saved = {r[0] for r in con.execute("SELECT painting_id FROM progress")}

    def signature(source, path, item):
        original, installed = source.stat(), path.stat()
        return json.dumps([str(source.resolve()), original.st_size, original.st_mtime_ns,
                           installed.st_size, installed.st_mtime_ns, item.get('revision', 1)])

    completed = []
    registrations = []
    # Core categories ship with the app; optional packs arrive via PackManager.
    items = [item for item in catalog if item["id"] in installable]
    owned_packs = {pack["id"] for pack in downloadable_packs()
                   if (Path(folder).parent / "packs" / pack["id"] / "pack.meta.json").is_file()}
    pack_of = {pid: pack["id"] for pack in downloadable_packs() for pid in pack.get("painting_ids") or []}
    # Optional levels count only when their pack finished installing or they were already registered
    # (older releases shipped them all); orphans of an interrupted install stay hidden.
    items.extend(
        item for item in catalog
        if item["id"] not in installable and (folder / f"{item['id']}.pcolor").exists()
        and (item["id"] in registered or pack_of.get(item["id"]) in owned_packs)
    )
    total = len(items)
    skipped = []
    for index, item in enumerate(items):
        try:
            _ensure_one(item, folder, gallery, registered, cache, saved, signature, database,
                        completed, registrations)
        except Exception:
            # One damaged or mismatched level must not stop the whole game from opening.
            log.exception("Skipping painting %s during collection setup", item.get("id"))
            skipped.append(item["id"])
        if progress:
            progress(index + 1, total)
    database.register_many(registrations)
    with database.connect() as con:
        con.executemany('INSERT OR REPLACE INTO bundle_cache VALUES (?,?)', completed)
    return skipped


def _ensure_one(item, folder, gallery, registered, cache, saved, signature, database,
                completed, registrations):
    gallery_source = gallery / (item['id'] + '.pcolor')
    path = folder / (item['id'] + '.pcolor')
    if gallery_source.exists():
        source = gallery_source
    elif path.exists():
        source = path
    else:
        return
    expected = (item['width'], item['height'], item['colors'], str(path))
    unchanged = (path.exists() and registered.get(item['id']) == expected
                 and cache.get(item['id']) == signature(source, path, item))
    if unchanged:
        completed.append((item['id'], cache[item['id']]))
    elif item.get('revision', 1) > 1 and (path.exists() or item['id'] in saved or item['id'] in registered):
        install_updated_sample(source, path, database)
        completed.append((item['id'], signature(source, path, item)))
    else:
        if source.resolve() != path.resolve() and not path.exists():
            shutil.copy2(source, path)
        # Installing bundled art only needs its header, not millions of pixels.
        with zipfile.ZipFile(path if path.exists() else source) as archive:
            meta = json.loads(archive.read('metadata.json'))
            palette = json.loads(archive.read('palette.json'))
        painting = SimpleNamespace(**{key: meta.get(key, '') for key in
                                    ('id', 'title', 'author', 'category', 'width', 'height')},
                                   palette=palette)
        if (painting.id, painting.width, painting.height, len(palette)) != (
                item['id'], item['width'], item['height'], item['colors']):
            raise ValueError('Koleksiyon bilgileri seviye dosyasıyla eşleşmiyor')
        registrations.append((painting, path))
        completed.append((item['id'], signature(source, path, item)))
