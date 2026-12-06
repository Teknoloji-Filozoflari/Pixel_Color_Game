"""Convert one raw artwork into a level that meets its difficulty tier.

Steps (docs/STIL-REHBERI.md §5): orient and flatten transparency, fit the whole
image into a 4:3 grid with mirrored edges, Oklab quantization, fold colors that
cannot be told apart, remove isolated specks and tiny regions, then measure.
If cleanup drops the palette below the tier's minimum, quantize again with a
larger budget. Every step is deterministic: the same PNG gives the same level.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from PIL import Image

from .cleanup import compact_palette, merge_close_colors, merge_small_regions, simplify_isolated_pixels
from .quality import DIFFICULTY_BY_TIER, GATES, LADDER, Quality, measure, problems
from .quantization import quantize_image, rgb_to_oklab

ASPECT = 4 / 3
UZMAN_MAX_CELLS = 800 * 600  # the largest grid new levels use; bigger is legal but tiring
SPECK_PASSES = {1: 2, 2: 1, 3: 1}
MIN_REGION = {1: 4, 2: 3, 3: 3, 4: 2, 5: 2, 6: 2, 7: 2}
RETRIES = 4


@dataclass
class Conversion:
    palette: np.ndarray
    target: np.ndarray
    quality: Quality
    problems: list
    budget: int
    aspect_error: float


def tier_bounds(tier):
    _, (low, high), (cmin, cmax) = LADDER[DIFFICULTY_BY_TIER[tier]]
    if tier == 7:
        high, cmin = UZMAN_MAX_CELLS, 44  # KOLEKSIYON.md: Uzman palettes start at 44
    return (low, high), (cmin, cmax)


def plan_grid(tier, fraction):
    """Grid and color budget for a position 0..1 inside the tier (0 = simplest)."""
    fraction = min(1.0, max(0.0, fraction))
    (low, high), (cmin, cmax) = tier_bounds(tier)
    cells = low + fraction * (high - low)
    width = round(math.sqrt(cells * ASPECT))
    height = round(width / ASPECT)
    while width * height < low:
        width, height = width + 4, round((width + 4) / ASPECT)
    while width * height > high:
        width, height = width - 4, round((width - 4) / ASPECT)
    return width, height, round(cmin + fraction * (cmax - cmin))


def fit_to_grid(image, width, height):
    """Shrink the whole image into the grid (BOX averaging) and mirror the outer edges."""
    image = image.convert("RGB")
    scale = min(width / image.width, height / image.height)
    fitted = image.resize((max(1, round(image.width * scale)), max(1, round(image.height * scale))),
                          Image.Resampling.BOX)
    left, top = (width - fitted.width) // 2, (height - fitted.height) // 2
    pixels = np.asarray(fitted)
    mode = "reflect" if min(fitted.size) > 1 else "edge"
    pixels = np.pad(pixels, ((top, height - fitted.height - top), (left, width - fitted.width - left), (0, 0)),
                    mode=mode)
    return Image.fromarray(pixels)


def convert(image, tier, width, height, colors):
    """Run the cleanup chain; returns a :class:`Conversion` with its quality verdict."""
    gate = GATES[tier]
    _, (cmin, cmax) = tier_bounds(tier)
    aspect_error = abs(image.width / image.height - width / height) / (width / height)
    grid = fit_to_grid(image, width, height)
    budget = colors
    for _ in range(RETRIES):
        palette, target = quantize_image(grid, min(256, budget))
        palette, target = merge_close_colors(palette, target, gate["min_distance"])
        if tier in SPECK_PASSES:
            target = simplify_isolated_pixels(target, SPECK_PASSES[tier])
        target = merge_small_regions(target, MIN_REGION[tier])
        palette, target = compact_palette(palette, target)
        palette, target = fold_rare_colors(palette, target, gate["min_color_share"], cmin)
        if len(palette) >= cmin or budget >= cmax + 12:
            break
        budget += max(2, cmin - len(palette))
    quality = measure(palette, target)
    return Conversion(palette, target, quality, problems(quality, tier), budget, aspect_error)


def fold_rare_colors(palette, target, min_share, keep_at_least):
    """Repaint colors that cover almost nothing with their nearest Oklab neighbor.

    A color with two cells forces the player to hunt for it; folding it costs no detail
    a player would notice. Never goes below ``keep_at_least`` colors.
    """
    target = np.asarray(target).copy()
    palette = np.asarray(palette, dtype=np.uint8)
    lab = rgb_to_oklab(palette)
    while len(palette) > keep_at_least:
        totals = np.bincount(target.ravel(), minlength=len(palette))
        rare = int(totals.argmin())
        if totals[rare] >= min_share * target.size:
            break
        gaps = ((lab - lab[rare]) ** 2).sum(axis=1)
        gaps[rare] = np.inf
        target[target == rare] = int(gaps.argmin())
        palette, target = compact_palette(palette, target)
        lab = rgb_to_oklab(palette)
    return palette, target


def complexity(image):
    """How busy the artwork is, from a small probe conversion (used to order a tier)."""
    probe = fit_to_grid(image, 80, 60)
    _, target = quantize_image(probe, 12)
    boundaries = float((target[:, 1:] != target[:, :-1]).mean() + (target[1:] != target[:-1]).mean()) / 2
    specks = float((target != simplify_isolated_pixels(target, 1)).mean())
    return round(boundaries + 2 * specks, 6)
