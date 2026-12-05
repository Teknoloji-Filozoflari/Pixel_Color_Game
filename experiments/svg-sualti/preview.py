"""Side-by-side previews (source PNG | finished pixel level) for the SVG trial.

    python experiments/svg-sualti/preview.py <build-out-folder> <target-folder>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from pixel_coloring.importer.level_writer import read_level  # noqa: E402

PANEL_W, PANEL_H = 800, 600


def level_image(path: Path) -> Image.Image:
    painting = read_level(path)
    palette = np.asarray(painting.palette, dtype=np.uint8)[:, :3]
    return Image.fromarray(palette[painting.target_map])


def main(out: Path, target: Path) -> int:
    target.mkdir(parents=True, exist_ok=True)
    report = json.loads((out / "report.json").read_text(encoding="utf-8"))
    for item in report["items"]:
        source = Image.open(HERE / "kaynak" / item["file"]).convert("RGB").resize((PANEL_W, PANEL_H), Image.Resampling.LANCZOS)
        sheet = Image.new("RGB", (PANEL_W * 2 + 16, PANEL_H), "#20232b")
        sheet.paste(source, (0, 0))
        level = out / "levels" / f"{item['id']}.pcolor"
        if level.exists():
            pixels = level_image(level)
        else:  # rejected: show what the pipeline was given, shrunk to the grid
            width, height = item["grid"]
            pixels = Image.open(HERE / item["file"]).convert("RGB").resize((width, height), Image.Resampling.BOX)
        if True:
            sheet.paste(pixels.resize((PANEL_W, PANEL_H), Image.Resampling.NEAREST), (PANEL_W + 16, 0))
        name = Path(item["file"]).stem
        sheet.save(target / f"{name}-karsilastirma.png")
        print(name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]), Path(sys.argv[2])))
