"""Player pictures must stay recognizable: hues, outlines, deep gray and white art."""

from queue import SimpleQueue
from threading import Event

import numpy as np
import pytest
from PIL import Image, ImageDraw

from pixel_coloring.importer.batch import import_batch
from pixel_coloring.importer.image_importer import (
    DARK_BACKDROP,
    convert_image,
    default_size,
    import_image,
    load_image,
)
from pixel_coloring.importer.quality import measure
from pixel_coloring.importer.quantization import rgb_to_oklab
from pixel_coloring.persistence.database import Database


def rendered(painting):
    return painting.palette[painting.target_map]


def grainy_photo(size=(240, 180)):
    """Brown fur of many lightness steps around a small green eye."""
    rng = np.random.default_rng(5)
    width, height = size
    light = rng.normal(0, 26, (height, width, 1)) + np.linspace(-50, 50, width)[None, :, None]
    pixels = np.array([150, 105, 70]) + light * [1, .8, .6]
    y, x = np.mgrid[:height, :width]
    eye = (x - 120) ** 2 + (y - 90) ** 2 < 100
    pixels[eye] = np.array([120, 118, 45]) + light[eye] * .3
    return Image.fromarray(pixels.clip(0, 255).astype(np.uint8)), eye


def test_small_area_keeps_its_hue_next_to_many_lightness_steps():
    image, eye = grainy_photo()
    difference = rgb_to_oklab(rendered(convert_image(image, 'Kedi', 24))[eye]) - rgb_to_oklab(np.asarray(image)[eye])
    assert np.abs(difference[:, 1:].mean(axis=0)).max() < .012


def test_tidy_removes_grain_but_default_conversion_keeps_every_cell():
    image, _ = grainy_photo()
    raw, tidy = convert_image(image, 'a', 24), convert_image(image, 'a', 24, tidy=True)
    before, after = (measure(p.palette, p.target_map) for p in (raw, tidy))
    assert after.regions < before.regions / 3
    assert after.tiny_ratio < before.tiny_ratio / 3


def test_tidy_keeps_a_thin_diagonal_outline_unbroken():
    rng = np.random.default_rng(2)
    pixels = np.array([240, 205, 80]) + rng.integers(-6, 7, (120, 120, 1))
    line = np.arange(10, 110)
    pixels[line, line] = 10
    result = rendered(convert_image(Image.fromarray(pixels.astype(np.uint8)), 'a', 8, tidy=True))
    inner = line[2:-2]  # only the very tips may round off
    assert result[inner, inner].max() < 60


def test_tidy_leaves_flat_pixel_art_untouched():
    pixels = np.zeros((200, 200, 3), np.uint8)
    pixels[::7, ::5] = [250, 0, 0]
    assert np.array_equal(rendered(convert_image(Image.fromarray(pixels), 'a', 4, tidy=True)), pixels)


def test_sixteen_bit_gray_keeps_its_shades(tmp_path):
    ramp = np.tile(np.arange(256, dtype=np.uint16) * 257, (8, 1))
    path = tmp_path / 'deep.png'
    Image.fromarray(ramp).save(path)
    assert np.array_equal(np.asarray(load_image(path))[0, :, 0], np.arange(256))


@pytest.mark.parametrize('fill, outline, dark', [
    ('white', None, True), ('white', 'black', False), ('red', None, False),
])
def test_only_white_shapes_get_a_dark_backdrop(tmp_path, fill, outline, dark):
    image = Image.new('RGBA', (80, 60), (0, 0, 0, 0))
    ImageDraw.Draw(image).ellipse((10, 10, 70, 50), fill=fill, outline=outline, width=2)
    path = tmp_path / 'shape.png'
    image.save(path)
    painting = import_image(path)
    assert len(painting.palette) >= 2
    assert tuple(rendered(painting)[0, 0]) == (DARK_BACKDROP if dark else (255, 255, 255))


def test_first_size_is_comfortable_and_never_enlarged():
    assert default_size(4096, 3072) == (480, 360)
    assert default_size(3072, 4096) == (360, 480)
    assert default_size(32, 20) == (32, 20)
    assert default_size(10000, 3) == (480, 1)


def test_dialog_offers_tidy_for_photos_only_and_updates_the_result(app, tmp_path):
    import time

    from pixel_coloring.ui.import_preview import ImportPreviewDialog

    def settled(dialog):
        deadline = time.monotonic() + 8
        while dialog.painting is None and time.monotonic() < deadline:
            app.processEvents()
            time.sleep(.01)
        return measure(dialog.painting.palette, dialog.painting.target_map).regions

    photo, sprite = tmp_path / 'photo.png', tmp_path / 'sprite.png'
    grainy_photo()[0].save(photo)
    Image.new('RGB', (32, 32), 'red').save(sprite)
    small = ImportPreviewDialog(sprite)
    dialog = ImportPreviewDialog(photo)
    try:
        assert not small.tidy_box.isChecked()
        assert dialog.tidy_box.isChecked()
        tidy = settled(dialog)
        dialog.tidy_box.setChecked(False)
        assert dialog.painting is None
        assert settled(dialog) > tidy * 3
    finally:
        small.reject()
        dialog.reject()


def test_batch_tidies_photos(tmp_path):
    source = tmp_path / 'photo.png'
    grainy_photo()[0].save(source)
    database = Database(tmp_path / 'batch.sqlite3')
    from pixel_coloring.importer.level_writer import read_level

    regions = []
    for tidy in (False, True):
        result = import_batch([source], (480, 480), None, tmp_path, database, Event(), SimpleQueue(), tidy=tidy)
        assert not result.errors
        level = read_level(tmp_path / f'{result.imported[0]}.pcolor')
        regions.append(measure(level.palette, level.target_map).regions)
    assert regions[1] < regions[0] / 3
