"""Apply a reviewed set of subject, title and Uzman grid edits to planned category sources.

    python tools/content/apply_subject_edits.py docs/superpowers/specs/2026-12-06-istem-sadelestirme.json

The edits file holds ``subjects`` ({"<folder>-<nnn>": subject}), ``titles`` ({key: {lang: title}}) and
``t7_ladder`` ([[width, height, colors], ...], one row per tier-7 item in id order). Running it twice
changes nothing the second time.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

SOURCES = Path(__file__).resolve().parents[2] / "packaging/sources"


def _key(item_id: str) -> str:
    return item_id.removeprefix("sample-")


def apply(edits_path: Path, sources: Path = SOURCES) -> int:
    edits = json.loads(Path(edits_path).read_text(encoding="utf-8"))
    subjects, titles, ladder = edits.get("subjects", {}), edits.get("titles", {}), edits.get("t7_ladder")
    folders = {key.rsplit("-", 1)[0] for key in (*subjects, *titles)}  # the ladder goes to these too
    seen, changed = set(), 0
    for folder in sorted(folders):
        path = sources / folder / "content.json"
        if not path.exists():
            raise SystemExit(f"{path} yok")
        data = json.loads(path.read_text(encoding="utf-8"))
        before = json.dumps(data, ensure_ascii=False, sort_keys=True)
        rich = [item for item in data["items"] if item["tier"] == 7]
        for item in data["items"]:
            key = _key(item["id"])
            if key in subjects:
                changed += item["subject"] != subjects[key]
                item["subject"] = subjects[key]
                seen.add(key)
            if key in titles:
                item["titles"] = titles[key]
                seen.add(key)
        if ladder:
            if len(rich) != len(ladder):
                raise SystemExit(f"{folder}: {len(rich)} Uzman öğesi var, merdiven {len(ladder)} satır")
            for item, (width, height, colors) in zip(rich, ladder):
                item["grid"], item["colors"] = [width, height], colors
        if json.dumps(data, ensure_ascii=False, sort_keys=True) != before:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    missing = set(subjects) | set(titles)
    missing -= seen
    if missing:
        raise SystemExit(f"bulunamayan kimlikler: {', '.join(sorted(missing))}")
    return changed


if __name__ == "__main__":
    print(f"{apply(Path(sys.argv[1]))} konu değişti")
