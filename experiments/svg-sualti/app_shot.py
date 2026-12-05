"""Open the trial levels in the real game window (offscreen) and save screenshots.

    QT_QPA_PLATFORM=offscreen python experiments/svg-sualti/app_shot.py <levels-folder> <target-folder>

Levels are registered in a throw-away save database as if imported, so the game's own
resources are not touched. The left 60 % of each picture is painted before the shot.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import numpy as np  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from pixel_coloring.importer.level_writer import read_level  # noqa: E402
from pixel_coloring.persistence.database import Database  # noqa: E402
from pixel_coloring.ui.main_window import MainWindow  # noqa: E402
from pixel_coloring.ui.theme import apply_theme  # noqa: E402


def main(levels: Path, target: Path) -> int:
    target.mkdir(parents=True, exist_ok=True)
    app = QApplication.instance() or QApplication([])
    apply_theme(app)
    with tempfile.TemporaryDirectory() as home:
        home = Path(home)
        database = Database(home / "save.sqlite3")
        files = sorted(levels.glob("*.pcolor"))
        for path in files:
            database.register(read_level(path), path)
        window = MainWindow(home, database)
        window.resize(1280, 860)
        window.show()
        app.processEvents()
        for path in files:
            painting = read_level(path)
            window.open_painting(painting.id)
            window.job.result(timeout=20)
            window.poll()
            app.processEvents()
            session, canvas = window.game.session, window.game.canvas
            # paint the left 60 % cell by cell, through the canvas like a player would
            target_map = session.painting.target_map
            limit = int(target_map.shape[1] * 0.6)
            for color in np.unique(target_map[:, :limit]):
                session.selected = int(color)
                for y, x in zip(*np.nonzero(target_map[:, :limit] == color)):
                    session.engine.paint_cell(int(x), int(y), int(color))
                    canvas.cache.invalidate(int(x), int(y))
            canvas.region_changed.emit(0, 0, limit, target_map.shape[0])
            session.changed()
            canvas.changed.emit()
            canvas.update()
            app.processEvents()
            shot = target / f"{path.stem}-oyunda.png"
            window.grab().save(str(shot), "PNG")
            print(shot.name, f"{session.painting.painted_count}/{session.painting.target_map.size} hücre boyandı")
            window.show_collection()
            app.processEvents()
        window.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1]), Path(sys.argv[2])))
