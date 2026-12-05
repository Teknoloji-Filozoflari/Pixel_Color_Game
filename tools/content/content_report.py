"""Human-readable outputs of a pipeline run: report.md and a contact sheet."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from pixel_coloring.importer.level_writer import read_level
from pixel_coloring.importer.quality import GATES

CELL = (320, 240)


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
        verdict = "geçti" if item["passed"] else "**elendi**: " + "; ".join(item["problems"])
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
