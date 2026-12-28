"""Preview fetches are optional and independent of pack downloads."""

from io import BytesIO
from unittest.mock import patch

from PIL import Image

from pixel_coloring.services import store_previews as previews

PACK = {"id": "cat-new", "preview_count": 4, "version": 1}


def sample():
    stream = BytesIO()
    Image.new("RGB", (96, 54), "teal").save(stream, format="WEBP")
    return stream.getvalue()


def test_preview_cache_and_offline_reuse(tmp_path):
    raw = sample()
    with patch("urllib.request.urlopen", return_value=BytesIO(raw)) as get:
        path = previews.fetch_preview(tmp_path, PACK, 1)
        assert path.read_bytes() == raw
        get.assert_called_once_with(f"{previews.BASE}/cat-new/01.webp", timeout=5)
    with patch("urllib.request.urlopen", side_effect=OSError("offline")) as get:
        assert previews.fetch_preview(tmp_path, PACK, 1) == path
        get.assert_not_called()
        assert previews.fetch_preview(tmp_path, PACK, 2) is None
        assert previews.fetch_preview(tmp_path, dict(PACK, version=2), 1) is None
        assert path.read_bytes() == raw


def test_preview_invalid_inputs_and_recovery(tmp_path):
    with patch("urllib.request.urlopen") as get:
        assert previews.fetch_preview(tmp_path, dict(PACK, id="cat-../oops"), 1) is None
        assert previews.fetch_preview(tmp_path, PACK, 5) is None
        get.assert_not_called()
    raw = sample()
    for bad in (b"not an image", raw + bytes(previews.MAX_BYTES)):
        with patch("urllib.request.urlopen", return_value=BytesIO(bad)):
            assert previews.fetch_preview(tmp_path, PACK, 1) is None
    assert not list(tmp_path.rglob("*.webp"))
    with patch("urllib.request.urlopen", side_effect=[BytesIO(raw), BytesIO(raw)]):
        path = previews.fetch_preview(tmp_path, PACK, 1)
        path.write_bytes(b"truncated")
        assert previews.fetch_preview(tmp_path, PACK, 1).read_bytes() == raw


def test_card_requests_only_missing_slots(app, monkeypatch, tmp_path):
    from pixel_coloring.ui import pack_store

    first = tmp_path / "01.webp"
    first.write_bytes(sample())
    monkeypatch.setattr(pack_store, "preview_paths", lambda _: [first])
    card = pack_store.PackCard(dict(PACK, category="Test", painting_ids=[]))
    card.fit_previews(440)
    missing = []
    card.load_previews(lambda _, index: missing.append(index))
    assert missing == [1, 2, 3]
    assert not card.preview_slots[0][0].pixmap().isNull()
    assert card.show_preview(3, first)
    assert card.preview_slots[3][0].isHidden()
    card.fit_previews(600)
    assert not card.preview_slots[3][0].isHidden()
    assert card.preview_slots[1][0].isHidden()
    card.deleteLater()


def test_card_can_render_without_qt_webp_plugin(app, monkeypatch, tmp_path):
    from PySide6.QtGui import QPixmap

    from pixel_coloring.ui import pack_store

    class NoWebP(QPixmap):
        def __init__(self, path):
            super().__init__()

    path = tmp_path / "01.webp"
    path.write_bytes(sample())
    monkeypatch.setattr(pack_store, "QPixmap", NoWebP)
    monkeypatch.setattr(pack_store, "preview_paths", lambda _: [path])
    card = pack_store.PackCard(dict(PACK, category="Test", painting_ids=[]))
    card.load_previews()
    assert not card.preview_slots[0][0].pixmap().isNull()
    card.deleteLater()
