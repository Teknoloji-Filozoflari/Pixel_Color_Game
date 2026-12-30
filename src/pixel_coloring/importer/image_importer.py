"""Turn a player's own picture into a level: load, resize, tidy, reduce colors."""

import uuid

import numpy as np
from PIL import Image, ImageFilter, ImageOps

from ..core.painting import Painting
from .cleanup import compact_palette, merge_small_regions, simplify_isolated_pixels
from .quantization import quantize_image, rgb_to_oklab

# Photos hold many lightness steps of a few hues. Without this weighting they use up
# the palette and small but telling colors (a green eye, lips) turn brown or gray.
CHROMA_WEIGHT = 2.
COUNT_TEMPERING = .5
DEFAULT_SIDE = 480  # longest side offered first; players can still go up to full HD
PIXEL_ART_SIDE = 128  # pictures this small are usually drawn cell by cell already
MIN_REGION = 3
NOISE_LIMIT = .06  # Oklab: weaker differences are noise, stronger ones are drawing
DARK_BACKDROP = (58, 64, 78)


def validate_dimensions(width, height):
    if width < 1 or height < 1:
        raise ValueError('Resim boyutları sıfırdan büyük olmalı.')
    if width > 1920 or height > 1080:
        raise ValueError(f"Resim en fazla 1920 × 1080 piksel olabilir. Seçilen resim: {width} × {height}.")


def automatic_color_count(width, height):
    """Interpolate the collection's pixel/color ranges, capped at 60 colors."""
    cells = width * height
    ranges = (
        (1500, 6000, 10, 15), (6000, 14000, 15, 20),
        (14000, 28000, 20, 25), (28000, 45000, 25, 30),
        (45000, 70000, 30, 35), (70000, 120000, 35, 40),
        (120000, 2073600, 40, 60),
    )
    for low, high, minimum, maximum in ranges:
        if cells <= high:
            fraction = max(0, cells - low) / (high - low)
            return minimum + int(fraction * (maximum - minimum) + 0.5)
    return 60


def default_size(width, height):
    """First size offered for a picture: comfortable to finish, never enlarged."""
    factor = min(1, DEFAULT_SIDE / max(width, height))
    return max(1, round(width * factor)), max(1, round(height * factor))


def is_pixel_art_size(width, height):
    return max(width, height) <= PIXEL_ART_SIDE


def _to_eight_bits(image):
    """Pillow clips deep gray images to 255 (all white) instead of scaling them."""
    if image.mode.startswith('I;16'):
        values = np.asarray(image).astype(np.float32) / 257
    elif image.mode in ('I', 'F'):
        values = np.asarray(image).astype(np.float32)
        if image.mode == 'I' and values.min() >= 0 and 255 < values.max() <= 65535:
            values /= 257
        elif values.min() < 0 or values.max() > 255:
            values = (values - values.min()) / (values.max() - values.min()) * 255
    else:
        return image
    return Image.fromarray(np.rint(values).astype(np.uint8))


def _backdrop(rgba):
    """White, unless the drawing's own outline is white and would disappear on it."""
    alpha = np.asarray(rgba.getchannel('A'))
    visible = np.pad(alpha >= 128, 1, mode='edge')
    surrounded = visible[:-2, 1:-1] & visible[2:, 1:-1] & visible[1:-1, :-2] & visible[1:-1, 2:]
    outline = (alpha >= 128) & ~surrounded
    if not outline.any():
        return (255, 255, 255)
    light = np.asarray(rgba)[outline][:, :3].min(axis=1) >= 235
    return DARK_BACKDROP if light.mean() > .5 else (255, 255, 255)


def load_image(path):
    """Orient the source and composite transparency before any resizing."""
    with Image.open(path) as source:
        source = _to_eight_bits(ImageOps.exif_transpose(source))
        if not source.has_transparency_data:
            return source.convert('RGB')
        rgba = source.convert('RGBA')
        rgb = Image.new('RGB', rgba.size, _backdrop(rgba))
        rgb.paste(rgba, mask=rgba.getchannel('A'))
        return rgb


def _drawn(lab):
    """Cells that continue a line: at least two of the eight neighbors look alike.

    Thin diagonal lines are not connected edge to edge, so region size alone cannot
    tell an outline from grain.
    """
    height, width = lab.shape[:2]
    padded = np.pad(lab, ((1, 1), (1, 1), (0, 0)), constant_values=np.inf)
    alike = np.zeros((height, width), dtype=np.uint8)
    for dy in range(3):
        for dx in range(3):
            if (dy, dx) != (1, 1):
                gap = ((padded[dy:dy + height, dx:dx + width] - lab) ** 2).sum(axis=-1)
                alike += gap < NOISE_LIMIT ** 2
    return alike >= 2


def _keep_drawing(before, after):
    """True where a cleanup step would erase a line or other clear mark, not noise."""
    before, after = rgb_to_oklab(before), rgb_to_oklab(after)
    return (((before - after) ** 2).sum(axis=-1) >= NOISE_LIMIT ** 2) & _drawn(before)


def _smooth_noise(image):
    """Median-filter grain and fur, but leave lines, eyes and lettering untouched."""
    pixels, median = np.asarray(image), np.asarray(image.filter(ImageFilter.MedianFilter(3)))
    return Image.fromarray(np.where(_keep_drawing(pixels, median)[..., None], pixels, median))


def _merge_specks(palette, target):
    merged = merge_small_regions(simplify_isolated_pixels(target, 1), MIN_REGION)
    return compact_palette(palette, np.where(_keep_drawing(palette[target], palette[merged]), target, merged))


def convert_image(image, title, colors=None, size=None, tidy=False):
    """``tidy`` merges specks of one or two cells; pictures that already fit the
    color budget are flat drawings and always keep every cell."""
    if colors is not None and not 2 <= colors <= 256:
        raise ValueError("Renk sayısı geçersiz")
    width, height = size or image.size
    validate_dimensions(width, height)
    if (width, height) != image.size:
        image = image.resize((width, height), Image.Resampling.LANCZOS)
    if colors is None:
        colors = automatic_color_count(width, height)
    tidy = tidy and image.getcolors(maxcolors=colors) is None
    if tidy:
        image = _smooth_noise(image)
    palette, target = quantize_image(image, colors, CHROMA_WEIGHT, COUNT_TEMPERING)
    if tidy:
        palette, target = _merge_specks(palette, target)
    return Painting(str(uuid.uuid4()), title, palette, target, 'İçe aktarılan')


def import_image(path, colors=None, size=None, tidy=False):
    return convert_image(load_image(path), path.stem, colors, size, tidy)
