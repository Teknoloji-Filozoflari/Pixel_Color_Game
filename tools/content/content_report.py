"""Human-readable outputs of a pipeline run: report.md and a contact sheet."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from pixel_coloring.importer.level_writer import read_level
from pixel_coloring.importer.quality import GATES

CELL = (320, 240)


# What to change in the prompt when a level is rejected, by problem keyword.
HINTS = {
    "tek hücrelik": "Daha az ince ayrıntı iste: 'fewer small details, larger flat shapes'.",
    "≤3 hücrelik": "Arka planı sadeleştir: 'plain background, no texture, no scattered small objects'.",
    "renk yalnızca": "Paleti daralt: 'use fewer colors, each color covering a clear area'.",
    "ayırt edilemeyecek": "Benzer tonları ayır: 'strongly contrasting colors, no near-identical shades'.",
    "renk": "Renk sayısı kademe dışında: zorluğu değiştir ya da 'grid'/'colors' alanıyla elle ayarla.",
    "hücre": "Izgara kademe dışında: 'grid' alanını kaldır ya da kademeye uygun değer ver.",
}


def hint(problems: list[str]) -> str:
    for key, text in HINTS.items():
        if any(key in problem for problem in problems):
            return text
    return ""


def _pct(value):
    return f"%{value * 100:.2f}"


def markdown_report(report: dict) -> str:
    lines = [
        f"# Kalite raporu — {report['category']}",
        "",
        f"Tarih: {report['date']} · Kural: `{report['policy']}` · Kaynak: `{report['source']}`",
        "",
        f"**{report['passed']}/{report['total']} seviye geçti.**"
        + (f" Elenen: {', '.join(report['rejected'])}." if report["rejected"] else ""),
        "",
        "| Kimlik | Zorluk | Izgara | Renk | Tek hücre | ≤3 hücre | En az renk | En yakın renk | Sonuç |",
        "|---|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for item in report["items"]:
        q = item["quality"]
        verdict = "geçti" if item["passed"] else (
            "**elendi**: " + "; ".join(item["problems"]) + ". Öneri: " + hint(item["problems"]))
        if item.get("warning"):
            verdict += f" (uyarı: {item['warning']})"
        lines.append(
            f"| {item['id']} | {item['difficulty']} | {q['width']}×{q['height']} | {q['colors']} | "
            f"{_pct(q['single_ratio'])} | {_pct(q['tiny_ratio'])} | {q['min_color_cells']} hücre | "
            f"{q['min_distance']:.3f} | {verdict} |"
        )
    lines += ["", "Eşikler (zorluk basamağına göre):", "",
              "| Basamak | Tek hücre ≤ | ≤3 hücre ≤ | Renk payı ≥ | Oklab uzaklığı ≥ |", "|---|---:|---:|---:|---:|"]
    for tier, gate in GATES.items():
        lines.append(f"| {tier} | {_pct(gate['max_single'])} | {_pct(gate['max_tiny'])} | "
                     f"{_pct(gate['min_color_share'])} | {gate['min_distance']:.3f} |")
    return "\n".join(lines) + "\n"


def contact_sheet(levels: Path, ids: list[str], output: Path, columns: int = 4) -> Path | None:
    """Nearest-neighbour previews of the finished levels, with size and color count."""
    if not ids:
        output.unlink(missing_ok=True)
        return None
    rows = (len(ids) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * CELL[0], rows * (CELL[1] + 28)), "#20252B")
    draw = ImageDraw.Draw(sheet)
    for index, painting_id in enumerate(ids):
        painting = read_level(levels / f"{painting_id}.pcolor")
        image = Image.fromarray(painting.palette[painting.target_map])
        image = ImageOps.contain(image, CELL, Image.Resampling.NEAREST)
        x, y = (index % columns) * CELL[0], (index // columns) * (CELL[1] + 28)
        sheet.paste(image, (x + (CELL[0] - image.width) // 2, y + (CELL[1] - image.height) // 2))
        draw.text((x + 6, y + CELL[1] + 6),
                  f"{painting_id}  {painting.width}x{painting.height}, {len(painting.palette)} renk", fill="#E8E8E8")
    sheet.save(output)
    return output


PREVIEW_SIZE = (236, 184)  # twice the store card thumbnail (118×92)


def store_previews(levels: Path, entries: list[dict], folder: Path, count: int = 4) -> list[Path]:
    """Store card thumbnails: the first level of evenly spread tiers (easy → expert)."""
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("*.webp"):
        old.unlink()
    firsts = {}
    for entry in sorted(entries, key=lambda e: e["order"]):
        firsts.setdefault(entry["tier"], entry)
    tiers = sorted(firsts)
    if len(tiers) > count:
        tiers = [tiers[round(i * (len(tiers) - 1) / (count - 1))] for i in range(count)]
    written = []
    for number, tier in enumerate(tiers[:count], start=1):
        painting = read_level(levels / f"{firsts[tier]['id']}.pcolor")
        image = Image.fromarray(painting.palette[painting.target_map])
        image = ImageOps.fit(image, PREVIEW_SIZE, Image.Resampling.NEAREST if image.width < PREVIEW_SIZE[0]
                             else Image.Resampling.BOX)
        path = folder / f"{number:02d}.webp"
        image.save(path, format="WEBP", lossless=True)
        written.append(path)
    return written
