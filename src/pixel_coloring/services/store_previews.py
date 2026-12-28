"""Small, optional store thumbnails. Never use a URL supplied by a pack."""
from __future__ import annotations

import logging
import os
import re
import tempfile
import urllib.request
from io import BytesIO
from pathlib import Path

from PIL import Image

BASE = "https://raw.githubusercontent.com/Teknoloji-Filozoflari/Pixel_Color_Game_Store/main/store/previews"
MAX_BYTES = 512 * 1024
log = logging.getLogger(__name__)


def preview_count(pack: dict) -> int:
    count = pack.get("preview_count", 0)
    return min(4, count) if type(count) is int and count > 0 else 0


def _decode(raw: bytes) -> Image.Image:
    if len(raw) > MAX_BYTES:
        raise ValueError("Oversized store thumbnail")
    with Image.open(BytesIO(raw), formats=["WEBP"]) as image:
        if max(image.size) > 2048 or image.width * image.height > 2_097_152 or image.is_animated:
            raise ValueError("Invalid store thumbnail dimensions")
        return image.convert("RGB")


def read_preview(path: Path) -> Image.Image:
    with path.open("rb") as stream:
        return _decode(stream.read(MAX_BYTES + 1))


def fetch_preview(data_dir: Path, pack: dict, number: int) -> Path | None:
    """Called off the UI thread. Replace cache entries only after a complete decode."""
    key, version = pack["id"], pack.get("version", 1)
    if not re.fullmatch(r"cat-[a-z0-9-]{1,77}", key) or type(version) is not int or version < 1:
        return None
    if not 1 <= number <= preview_count(pack):
        return None
    folder = Path(data_dir) / "catalog" / "previews" / key
    target = folder / f"v{version}-{number:02}.webp"
    try:
        read_preview(target)
        return target
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        pass

    temporary = None
    try:
        url = f"{BASE}/{key}/{number:02}.webp"
        with urllib.request.urlopen(url, timeout=5) as response:
            raw = response.read(MAX_BYTES + 1)
        _decode(raw)
        folder.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=folder, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(raw)
        os.replace(temporary, target)
        return target
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
        log.debug("Preview unavailable for %s #%s", key, number, exc_info=True)
        return None
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
