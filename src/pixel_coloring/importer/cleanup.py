"""Index-map cleanup shared by the content pipeline and the category importers.

All functions work on a 2-D array of palette indices and never add colors.
"""

from __future__ import annotations

import numpy as np

_NEIGHBORS_4 = ((0, 1), (0, -1), (1, 0), (-1, 0))


def simplify_isolated_pixels(raw, passes):
    """Remove isolated specks only when five neighboring cells agree on a replacement."""
    result = raw.copy()
    for _ in range(passes):
        padded = np.pad(result, 1, mode='edge')
        neighbors = np.stack([padded[y:y + result.shape[0], x:x + result.shape[1]]
                              for y in range(3) for x in range(3) if (y, x) != (1, 1)])
        same = (neighbors == result).sum(axis=0)
        winner, votes = result.copy(), np.zeros(result.shape, dtype=np.uint8)
        for color in np.unique(result):
            count = (neighbors == color).sum(axis=0)
            better = count > votes
            winner[better], votes[better] = color, count[better]
        replace = (same <= 1) & (votes >= 5)
        result[replace] = winner[replace]
    return result


def _shifted(array, dy, dx, fill):
    """``array`` moved by (dy, dx); cells that fall outside are ``fill``."""
    out = np.full_like(array, fill)
    h, w = array.shape
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = array[ys, xs]
    return out


def label_regions(target):
    """4-connected same-color regions: returns ``(labels, sizes)`` with labels 0..n-1.

    Min-label propagation with pointer jumping, so it stays fast in NumPy even for
    a 1920×1080 level with one huge sky region.
    """
    target = np.asarray(target)
    h, w = target.shape
    flat = np.arange(h * w, dtype=np.int64)
    labels = flat.reshape(h, w).copy()
    big = np.int64(h * w)
    signed = target.astype(np.int32)  # fill value -1 must not wrap around in a uint8 map
    same = [(dy, dx, _shifted(signed, dy, dx, -1) == signed) for dy, dx in _NEIGHBORS_4]
    while True:
        previous = labels
        for dy, dx, mask in same:
            moved = _shifted(labels, dy, dx, big)
            labels = np.where(mask, np.minimum(labels, moved), labels)
        flat_labels = labels.ravel()
        for _ in range(4):
            flat_labels = flat_labels[flat_labels]
        labels = flat_labels.reshape(h, w)
        if np.array_equal(labels, previous):
            break
    roots, dense = np.unique(labels, return_inverse=True)
    dense = dense.reshape(h, w)
    return dense, np.bincount(dense.ravel(), minlength=len(roots))


def merge_small_regions(target, min_cells, rounds=4):
    """Repaint regions smaller than ``min_cells`` with their most common bordering color.

    A color that would vanish entirely is kept on its largest region, so the
    palette never loses a color the artist chose. Returns a new index map.
    """
    result = np.asarray(target).copy()
    if min_cells <= 1:
        return result
    for _ in range(rounds):
        labels, sizes = label_regions(result)
        small = sizes[labels] < min_cells
        if not small.any():
            break
        # Keep each color's largest region even when it is small.
        colors = np.zeros(len(sizes), dtype=np.int64)
        colors[labels.ravel()] = result.ravel()
        order = np.lexsort((sizes, colors))
        last = np.r_[colors[order][1:] != colors[order][:-1], True]
        keep = order[last]
        small &= ~np.isin(labels, keep[sizes[keep] < min_cells])
        ys, xs = np.nonzero(small)
        if not len(ys):
            break
        signed = result.astype(np.int32)
        candidates = []
        for dy, dx in _NEIGHBORS_4:
            ny, nx = ys + dy, xs + dx
            inside = (ny >= 0) & (ny < result.shape[0]) & (nx >= 0) & (nx < result.shape[1])
            ny, nx = np.clip(ny, 0, result.shape[0] - 1), np.clip(nx, 0, result.shape[1] - 1)
            usable = inside & ~small[ny, nx]
            candidates.append(np.where(usable, signed[ny, nx], -1))
        candidates = np.stack(candidates)
        votes = np.stack([((candidates == row) & (row >= 0)).sum(axis=0) for row in candidates])
        pick = votes.argmax(axis=0)
        chosen = candidates[pick, np.arange(len(ys))]
        change = chosen >= 0
        result[ys[change], xs[change]] = chosen[change]
    return result


def compact_palette(palette, target):
    """Drop unused palette entries and renumber the index map."""
    used, inverse = np.unique(np.asarray(target), return_inverse=True)
    return np.asarray(palette)[used], inverse.reshape(np.shape(target)).astype(np.uint8)


def merge_close_colors(palette, target, min_distance):
    """Fold palette colors closer than ``min_distance`` (Oklab) into their more common twin.

    Two shades a player cannot tell apart make a level frustrating, so the rarer one
    is repainted with the more common one. Returns ``(palette, target)`` compacted.
    """
    from .quantization import rgb_to_oklab

    palette = np.asarray(palette, dtype=np.uint8)
    target = np.asarray(target).copy()
    while True:
        palette, target = compact_palette(palette, target)
        if len(palette) < 2:
            return palette, target
        lab = rgb_to_oklab(palette)
        gaps = np.sqrt(((lab[:, None, :] - lab[None, :, :]) ** 2).sum(axis=2))
        gaps[np.diag_indices(len(lab))] = np.inf
        first, second = np.unravel_index(gaps.argmin(), gaps.shape)
        if gaps[first, second] >= min_distance:
            return palette, target
        totals = np.bincount(target.ravel(), minlength=len(palette))
        rare, common = (first, second) if totals[first] < totals[second] else (second, first)
        target[target == rare] = common
