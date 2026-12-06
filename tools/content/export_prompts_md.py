"""Write one category's committed prompts as a single markdown file for the artist.

    python tools/content/export_prompts_md.py packaging/sources/sualti > su-alti-istemleri.md

Each block is the committed ``prompts/<id>.txt`` byte for byte, so what the artist copies is what
the repository holds.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from content_meta import load_package  # noqa: E402


def export(source: Path) -> str:
    source = Path(source)
    package = load_package(source)
    lines = [f"# {package.category}: {len(package.items)} görsel istemi",
             f"Her istem `packaging/sources/{source.name}/prompts/<id>.txt` dosyasının aynısıdır. "
             "PNG adı `file` alanındadır.", ""]
    blocks = []
    for item in package.items:
        prompt = (source / "prompts" / f"{item.id}.txt").read_text(encoding="utf-8")
        blocks.append(f"## {item.id} · {item.titles['tr']} · kademe {item.tier} · `{item.file}`\n\n"
                      f"```\n{prompt}```\n")
    return "\n".join(lines) + "\n" + "\n".join(blocks)


if __name__ == "__main__":
    sys.stdout.write(export(Path(sys.argv[1])))
