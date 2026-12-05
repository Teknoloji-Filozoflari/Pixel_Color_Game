"""Render the hand-drawn SVG trial sources to PNGs for the content pipeline.

    python experiments/svg-sualti/render.py [name ...]

Each SVG is rasterised *at the level's own grid* (``grid`` in content.json, or the tier's
middle grid) without anti-aliasing, then enlarged with nearest-neighbour by a whole factor.
The pipeline's BOX shrink then maps every block back onto exactly one cell, so no blended
edge colors appear. A smooth, anti-aliased render goes to ``kaynak/`` for previews only.

Needs ``cairosvg`` (pip install cairosvg).
"""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path

import cairosvg
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from pixel_coloring.importer.pipeline import plan_grid  # noqa: E402

MIN_WIDTH = 1400  # pipeline sources are about 1448x1086


def rasterise(svg: str, width: int, height: int) -> Image.Image:
    data = cairosvg.svg2png(bytestring=svg.encode("utf-8"), output_width=width, output_height=height)
    return Image.open(io.BytesIO(data)).convert("RGB")


def main(names: list[str]) -> int:
    package = json.loads((HERE / "content.json").read_text(encoding="utf-8"))
    (HERE / "kaynak").mkdir(exist_ok=True)
    for item in package["items"]:
        stem = Path(item["file"]).stem
        if names and stem not in names:
            continue
        svg = (HERE / "svg" / f"{stem}.svg").read_text(encoding="utf-8")
        width, height = item.get("grid") or plan_grid(item["tier"], 0.5)[:2]
        factor = -(-MIN_WIDTH // width)
        crisp = rasterise(svg, width, height)
        crisp.resize((width * factor, height * factor), Image.Resampling.NEAREST).save(HERE / item["file"])
        smooth = svg.replace(' shape-rendering="crispEdges"', "")
        rasterise(smooth, 1448, 1086).save(HERE / "kaynak" / f"{stem}.png")
        print(f"{item['file']}: {width}x{height} hücre, x{factor}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
