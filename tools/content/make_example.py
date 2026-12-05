"""Build a 10-image example source package to try the pipeline without an image generator.

    python tools/content/make_example.py            # -> work/content-example/
    python tools/content/pipeline.py build work/content-example

One input is a real raw AI artwork kept in the repository
(``packaging/sources/harikalar/018-statue-of-liberty.png``). The other nine are
*simulated* raw images: shipped levels enlarged to 1448×1086, blurred and given
light noise, so they carry the soft edges, gradients and stray shades a raw
generator image has. They exercise the pipeline; they are not new content.
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402
from PIL import Image, ImageFilter  # noqa: E402

from pixel_coloring.importer.level_writer import read_level  # noqa: E402

RES = ROOT / "src/pixel_coloring/resources"
SIZE = (1448, 1086)
# (shipped level used as the simulated source, tier for the example)
PICKS = [
    ("sample-uzay-007", 1), ("sample-gallery-82-v1", 1), ("sample-spor-022", 2),
    ("sample-harikalar-018", 2), ("sample-arabalar-032", 3), ("sample-uzay-042", 4),
    ("sample-gallery-49-v1", 5), ("sample-teknoloji-20260927-054", 5),
    ("sample-harikalar-078", 6), ("sample-spor-086", 7),
]
REAL_RAW = {"sample-harikalar-018": ROOT / "packaging/sources/harikalar/018-statue-of-liberty.png"}


def simulated_raw(painting_id: str, seed: int) -> Image.Image:
    painting = read_level(RES / "paintings" / f"{painting_id}.pcolor")
    image = Image.fromarray(painting.palette[painting.target_map])
    scale = min(SIZE[0] / image.width, SIZE[1] / image.height)
    image = image.resize((round(image.width * scale), round(image.height * scale)), Image.Resampling.BICUBIC)
    canvas = Image.new("RGB", SIZE, tuple(int(v) for v in painting.palette[painting.target_map[0, 0]]))
    canvas.paste(image, ((SIZE[0] - image.width) // 2, (SIZE[1] - image.height) // 2))
    canvas = canvas.filter(ImageFilter.GaussianBlur(2))
    noise = np.random.default_rng(seed).integers(-6, 7, (SIZE[1], SIZE[0], 3))
    return Image.fromarray(np.clip(np.asarray(canvas).astype(np.int16) + noise, 0, 255).astype(np.uint8))


def main(out: Path = ROOT / "work/content-example") -> Path:
    catalog = {entry["id"]: entry for entry in json.loads((RES / "paintings/catalog.json").read_text("utf-8"))}
    titles = json.loads((RES / "painting_titles.json").read_text("utf-8"))
    out.mkdir(parents=True, exist_ok=True)
    items = []
    for number, (source_id, tier) in enumerate(PICKS, start=1):
        name = f"{number:03d}-{source_id.removeprefix('sample-')}.png"
        if source_id in REAL_RAW:
            shutil.copyfile(REAL_RAW[source_id], out / name)
            note = {"tool": "builtin-imagegen (gerçek ham YZ görseli)", "edited": False}
        else:
            simulated_raw(source_id, number).save(out / name)
            note = {"tool": "simülasyon: mevcut seviyeden büyütme + bulanıklık + gürültü", "edited": True}
        names = {"tr": catalog[source_id]["title"], **titles[source_id]}
        items.append({
            "id": f"sample-ornek-{number:03d}", "file": name, "tier": tier, "titles": names,
            "subject": names["en"].lower(), "tags": [catalog[source_id]["category"]], "note": note,
        })
    (out / "content.json").write_text(json.dumps({
        "schema": 1, "category": "Örnek", "id_prefix": "sample-ornek-",
        "interpretation": "Hattı denemek için örnek paket; oyuna dağıtılmaz.",
        "prompt_block": "Example package: reuse the subject line as is.", "items": items,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(items)} ham görsel ve content.json: {out}")
    return out


if __name__ == "__main__":
    main()
