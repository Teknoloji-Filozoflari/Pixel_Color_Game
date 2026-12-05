"""Shared helpers for writing ``painting_titles.json`` from content import scripts."""

from __future__ import annotations

LANGUAGES = ("en", "az", "es", "ru")


def merge_titles(title_data: dict, titles: dict) -> list[str]:
    """Merge per-language title dicts; skip bare strings (the Turkish title lives in the catalog).

    A bare string here once made every non-Turkish UI crash, so only ``{lang: text}`` dicts are kept.
    Returns the IDs that were skipped so callers can report missing translations.
    """
    skipped = []
    for painting_id, entry in titles.items():
        if not isinstance(entry, dict):
            skipped.append(painting_id)
            continue
        clean = {lang: text for lang, text in entry.items() if lang in LANGUAGES and isinstance(text, str) and text}
        if clean:
            title_data[painting_id] = clean
        else:
            skipped.append(painting_id)
    if skipped:
        print(f"warning: {len(skipped)} titles have no translations (e.g. {skipped[0]})")
    return skipped
