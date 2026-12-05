"""Measurable paintability of a level, used by the content pipeline's quality gate.

The thresholds were set after measuring the shipped collection (see
``docs/STIL-REHBERI.md``): new levels must be clearly cleaner than the current
median of their difficulty tier, because many shipped levels carry heavy
one-cell noise and near-identical palette colors.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np

from .cleanup import label_regions
from .quantization import rgb_to_oklab

# Difficulty ladder of the shipped collection (KOLEKSIYON.md): name -> (tier, cells, colors).
LADDER = {
    "Çok Kolay": (1, (2880, 5120), (10, 15)),
    "Kolay": (2, (8000, 13068), (15, 20)),
    "Kolay-Orta": (3, (15680, 27380), (21, 25)),
    "Orta": (4, (28880, 44180), (26, 30)),
    "Orta-Zor": (5, (46080, 68440), (31, 35)),
    "Zor": (6, (72000, 118560), (36, 40)),
    "Uzman": (7, (200000, 2073600), (11, 60)),
}
DIFFICULTY_BY_TIER = {tier: name for name, (tier, _, _) in LADDER.items()}

# Per tier: highest share of cells that sit in one-cell regions, highest share in
# regions of at most 3 cells, smallest share of the canvas any color may cover, and
# the smallest Oklab distance between two palette colors (so they can be told apart).
GATES = {
    1: dict(max_single=0.020, max_tiny=0.050, min_color_share=0.0010, min_distance=0.030),
    2: dict(max_single=0.030, max_tiny=0.080, min_color_share=0.0006, min_distance=0.026),
    3: dict(max_single=0.040, max_tiny=0.100, min_color_share=0.0004, min_distance=0.022),
    4: dict(max_single=0.060, max_tiny=0.140, min_color_share=0.0003, min_distance=0.018),
    5: dict(max_single=0.080, max_tiny=0.180, min_color_share=0.0002, min_distance=0.015),
    6: dict(max_single=0.100, max_tiny=0.220, min_color_share=0.0001, min_distance=0.012),
    7: dict(max_single=0.120, max_tiny=0.250, min_color_share=0.00002, min_distance=0.010),
}


@dataclass
class Quality:
    width: int
    height: int
    cells: int
    colors: int
    regions: int
    smallest_region: int
    mean_region: float
    single_ratio: float
    tiny_ratio: float
    min_color_cells: int
    min_color_share: float
    min_distance: float

    def as_dict(self):
        return {key: (round(value, 6) if isinstance(value, float) else value) for key, value in asdict(self).items()}


def measure(palette, target) -> Quality:
    palette = np.asarray(palette, dtype=np.uint8)
    target = np.asarray(target)
    labels, sizes = label_regions(target)
    per_cell = sizes[labels]
    cells = int(target.size)
    totals = np.bincount(target.ravel(), minlength=len(palette))
    used = totals[totals > 0]
    lab = rgb_to_oklab(palette[np.flatnonzero(totals)])
    if len(lab) > 1:
        gaps = np.sqrt(((lab[:, None, :] - lab[None, :, :]) ** 2).sum(axis=2))
        gaps[np.diag_indices(len(lab))] = np.inf
        min_distance = float(gaps.min())
    else:
        min_distance = float("inf")
    return Quality(
        width=int(target.shape[1]),
        height=int(target.shape[0]),
        cells=cells,
        colors=int(len(used)),
        regions=int(len(sizes)),
        smallest_region=int(sizes.min()),
        mean_region=float(cells / len(sizes)),
        single_ratio=float((per_cell == 1).mean()),
        tiny_ratio=float((per_cell <= 3).mean()),
        min_color_cells=int(used.min()),
        min_color_share=float(used.min() / cells),
        min_distance=min_distance,
    )


def problems(quality: Quality, tier: int) -> list[str]:
    """Reasons this level fails the gate for ``tier`` (empty list = passes)."""
    name = DIFFICULTY_BY_TIER[tier]
    _, (low, high), (cmin, cmax) = LADDER[name]
    gate = GATES[tier]
    found = []
    if not low <= quality.cells <= high:
        found.append(f"{quality.cells} hücre {name} aralığı {low}–{high} dışında")
    if not cmin <= quality.colors <= cmax:
        found.append(f"{quality.colors} renk {name} aralığı {cmin}–{cmax} dışında")
    if quality.single_ratio > gate["max_single"]:
        found.append(f"tek hücrelik parça oranı %{quality.single_ratio * 100:.2f} > %{gate['max_single'] * 100:.2f}")
    if quality.tiny_ratio > gate["max_tiny"]:
        found.append(f"≤3 hücrelik parça oranı %{quality.tiny_ratio * 100:.2f} > %{gate['max_tiny'] * 100:.2f}")
    if quality.min_color_share < gate["min_color_share"]:
        found.append(f"bir renk yalnızca {quality.min_color_cells} hücre kaplıyor")
    if quality.min_distance < gate["min_distance"]:
        found.append(f"iki renk ayırt edilemeyecek kadar yakın (Oklab {quality.min_distance:.4f})")
    return found
