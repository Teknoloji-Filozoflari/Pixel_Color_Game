import math
import time

from PySide6.QtCore import QEvent, QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QWidget

from ..core.paint_engine import PaintResult, line_cells
from .camera import Camera
from .pointer import painting_pointer
from .tile_cache import TILE_SIZE, TileCache, rgb_image


class Canvas(QWidget):
    changed = Signal()
    stroke_finished = Signal()
    camera_changed = Signal()
    color_picked = Signal(int)
    region_changed = Signal(int, int, int, int)

    def __init__(self, session, settings, debug=False):
        super().__init__()
        self.session = session
        self.settings = settings
        self.debug = debug
        self.camera = Camera()
        self.cache = TileCache(session.painting)
        self.cache.selected = session.selected
        self.cache.highlight = settings.get("highlight", 0.75)
        self.cache.highlight_color = settings.get("highlight_color", (0, 255, 0))
        self.setMinimumSize(320, 280)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMouseTracking(True)
        self.setAttribute(Qt.WidgetAttribute.WA_AcceptTouchEvents, True)
        self.dragging = False
        self.fill_mode = False
        self.panning = False
        self.show_target = False
        self.last_cell = None
        self.last_pos = QPointF()
        self.hover = None
        self.keyboard_cell = None  # set by arrow keys / Space: a visible cursor at the view's center
        self.first_resize = True
        self.touch_pan = None
        self.pinch = None
        self.camera_changed.connect(self.remember_view)
        self.painting_cursor = painting_pointer()
        self.setCursor(self.painting_cursor)

    def set_show_target(self, enabled):
        self.finish_stroke()
        self.panning = False
        self.show_target = enabled
        self.setCursor(Qt.CursorShape.OpenHandCursor if enabled else self.painting_cursor)
        self.update()

    def select(self, selected):
        self.finish_stroke()
        self.session.selected = selected
        self.cache.selected = selected
        self.cache.clear()
        self.update()

    def fit(self):
        self.finish_stroke()
        p = self.session.painting
        self.camera.fit(p.width, p.height)
        self.constrain_camera()
        self.update()
        self.camera_changed.emit()

    def constrain_camera(self):
        p = self.session.painting
        self.camera.constrain(p.width, p.height)

    def pan_view(self, dx, dy):
        """Move the viewing position in screen pixels, independent of zoom."""
        self.finish_stroke()
        self.camera.pan_x -= dx
        self.camera.pan_y -= dy
        self.constrain_camera()
        self.hover = None
        self.update()
        self.camera_changed.emit()

    def pan_cells(self, dx, dy):
        self.pan_view(dx * self.camera.zoom, dy * self.camera.zoom)
        self.keyboard_cell = self.center_cell()
        self.update()

    def center_cell(self):
        c, p = self.camera, self.session.painting
        x = math.floor((c.viewport_width / 2 - c.pan_x) / c.zoom)
        y = math.floor((c.viewport_height / 2 - c.pan_y) / c.zoom)
        return (x, y) if 0 <= x < p.width and 0 <= y < p.height else None

    def paint_center(self):
        """Keyboard painting: Space paints the cell under the center cursor with the selected color."""
        cell = self.center_cell()
        self.keyboard_cell = cell
        if cell is None or self.show_target:
            self.update()
            return
        self.finish_stroke()
        self.last_cell = None
        result = self.session.engine.paint_cell(cell[0], cell[1], self.session.selected)
        if result == PaintResult.CORRECT:
            self.cache.invalidate(*cell)
            self.region_changed.emit(cell[0], cell[1], cell[0] + 1, cell[1] + 1)
            self.session.changed()
            self.changed.emit()
        self.finish_stroke()
        self.update()

    def remember_view(self):
        c, p = self.camera, self.session.painting
        self.session.view_state = dict(
            zoom=c.zoom, center_x=(c.viewport_width / 2 - c.pan_x) / c.zoom,
            center_y=(c.viewport_height / 2 - c.pan_y) / c.zoom, width=p.width, height=p.height,
        )

    def fill_at(self, pos):
        if self.show_target:
            return
        x, y = self.camera.screen_to_cell(pos.x(), pos.y())
        self.fill_cell(x, y)

    def fill_cell(self, x, y):
        if self.show_target:
            return
        result, indices = self.session.engine.fill_region(x, y, self.session.selected)
        if result == PaintResult.CORRECT:
            self.cache.invalidate_indices(indices)
            p = self.session.painting
            xs = indices % p.width
            self.region_changed.emit(
                int(xs.min()),
                int(indices.min() // p.width),
                int(xs.max()) + 1,
                int(indices.max() // p.width) + 1,
            )
            self.session.changed()
            self.changed.emit()
            self.stroke_finished.emit()
        self.update()

    def resizeEvent(self, event):
        state = self.session.view_state
        c = self.camera
        center_x = (c.viewport_width / 2 - c.pan_x) / c.zoom
        center_y = (c.viewport_height / 2 - c.pan_y) / c.zoom
        self.camera.viewport_width, self.camera.viewport_height = self.width(), self.height()
        if self.first_resize:
            if state is not None:
                c.max_zoom = max(c.max_zoom, self.width() / self.session.painting.width,
                                 self.height() / self.session.painting.height)
                c.zoom = max(c.min_zoom, min(c.max_zoom, state['zoom']))
                c.pan_x = self.width() / 2 - state['center_x'] * c.zoom
                c.pan_y = self.height() / 2 - state['center_y'] * c.zoom
            else:
                self.fit()
            self.first_resize = False
        else:
            c.pan_x = self.width() / 2 - center_x * c.zoom
            c.pan_y = self.height() / 2 - center_y * c.zoom
        self.constrain_camera()
        self.camera_changed.emit()
        super().resizeEvent(event)

    def paintEvent(self, event):
        started = time.perf_counter()
        q = QPainter(self)
        q.fillRect(self.rect(), QColor("#1B2027"))
        c, p = self.camera, self.session.painting
        q.setClipRect(QRectF(*c.view_bounds()))
        q.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, c.zoom < 1)
        x0, y0, x1, y1 = c.visible_cell_rect(p.width, p.height)
        if x0 < x1 and y0 < y1:
            if self.show_target:
                completed = rgb_image(p.palette[p.target_map[y0:y1, x0:x1]])
                sx, sy = c.cell_to_screen(x0, y0)
                q.drawImage(QRectF(sx, sy, (x1 - x0) * c.zoom, (y1 - y0) * c.zoom), completed)
            else:
                for ty in range(y0 // TILE_SIZE, (y1 - 1) // TILE_SIZE + 1):
                    for tx in range(x0 // TILE_SIZE, (x1 - 1) // TILE_SIZE + 1):
                        tile = self.cache.get(tx, ty)
                        sx, sy = c.cell_to_screen(tx * TILE_SIZE, ty * TILE_SIZE)
                        q.drawImage(QRectF(sx, sy, tile.width() * c.zoom, tile.height() * c.zoom), tile)
            if not self.show_target and self.settings.get("grid", True) and c.zoom >= 9:
                opacity = max(0, min(1, self.settings.get('grid_opacity', .22)))
                width = max(1, min(4, self.settings.get('grid_width', 1)))
                q.setPen(QPen(QColor(35, 39, 46, int(255 * opacity)), width))
                left, top = c.cell_to_screen(x0, y0)
                right, bottom = c.cell_to_screen(x1, y1)
                for x in range(x0, x1 + 1):
                    sx, _ = c.cell_to_screen(x, 0)
                    q.drawLine(QPointF(sx, top), QPointF(sx, bottom))
                for y in range(y0, y1 + 1):
                    _, sy = c.cell_to_screen(0, y)
                    q.drawLine(QPointF(left, sy), QPointF(right, sy))
            if not self.show_target and self.settings.get("numbers", True) and c.zoom >= 18:
                font = QFont("Noto Sans")
                scale = max(50, min(200, self.settings.get('number_scale', 100))) / 100
                digits = len(str(len(self.session.color_numbers)))
                font.setPixelSize(max(4, int(min(c.zoom / (.65 * digits + .4),
                                                min(15, c.zoom * .43) * scale))))
                q.setFont(font)
                q.setPen(QColor("#51555C"))
                for y in range(y0, y1):
                    for x in range(x0, x1):
                        if not p.painted_mask[y, x]:
                            sx, sy = c.cell_to_screen(x, y)
                            q.drawText(
                                QRectF(sx, sy, c.zoom, c.zoom),
                                Qt.AlignmentFlag.AlignCenter,
                                str(self.session.color_numbers[int(p.target_map[y, x])]),
                            )
        if self.keyboard_cell is not None and self.hasFocus():
            sx, sy = c.cell_to_screen(*self.keyboard_cell)
            size = max(c.zoom, 6)
            q.setPen(QPen(QColor("#FFFFFF"), 3))
            q.drawRect(QRectF(sx - 2, sy - 2, size + 4, size + 4))
            q.setPen(QPen(QColor("#F06C3B"), 2))
            q.drawRect(QRectF(sx - 2, sy - 2, size + 4, size + 4))
        if self.debug:
            q.setPen(QColor("#FFFFFF"))
            q.drawText(
                12,
                22,
                f"{(time.perf_counter() - started) * 1000:.1f} ms  | "
                f"tiles {len(self.cache.tiles)}  | {self.cache.bytes / 1048576:.1f} MB  | "
                f"zoom {c.zoom:.2f} | cell {self.hover}",
            )
        q.end()

    def wheelEvent(self, event):
        self.finish_stroke()
        pos = event.position()
        p = self.session.painting
        cover = max(self.width() / p.width, self.height() / p.height)
        contain = min(self.width() / p.width, self.height() / p.height)
        delta = event.angleDelta().y()
        current = self.camera.zoom
        self.camera.max_zoom = max(self.camera.max_zoom, cover)
        if delta < 0 and current <= cover * (1 + 1e-9):
            # One step below the edge-clamped view reveals the whole image.
            target = min(current, contain)
        elif delta:
            target = max(cover, current * 1.2 ** (delta / 120))
        else:
            target = current
        self.camera.zoom_at(pos.x(), pos.y(), target / current)
        self.constrain_camera()
        self.update()
        self.camera_changed.emit()
        event.accept()

    def mousePressEvent(self, event):
        self.setFocus()
        self.last_pos = event.position()
        if event.button() == Qt.MouseButton.RightButton:
            if self.show_target:
                return
            self.finish_stroke()
            x, y = self.camera.screen_to_cell(event.position().x(), event.position().y())
            p = self.session.painting
            if 0 <= x < p.width and 0 <= y < p.height:
                self.color_picked.emit(int(p.target_map[y, x]))
        elif event.button() == Qt.MouseButton.MiddleButton or (
                event.button() == Qt.MouseButton.LeftButton and self.show_target):
            self.panning = True
            self.pan_anchor = (event.position(), self.camera.pan_x, self.camera.pan_y)
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
        elif event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.last_cell = None
            if self.fill_mode:
                self.fill_drag_at(event.position())
            else:
                self.paint_at(event.position())

    def mouseMoveEvent(self, event):
        pos = event.position()
        self.hover = self.camera.screen_to_cell(pos.x(), pos.y())
        self.keyboard_cell = None
        if self.panning:
            start, pan_x, pan_y = self.pan_anchor
            delta = pos - start
            self.camera.pan_x = pan_x + delta.x()
            self.camera.pan_y = pan_y + delta.y()
            self.constrain_camera()
            self.camera_changed.emit()
        elif self.dragging and not self.show_target:
            if self.fill_mode:
                self.fill_drag_at(pos)
            else:
                self.paint_at(pos)
        self.last_pos = pos
        self.update()

    def fill_drag_at(self, pos):
        if self.show_target:
            return
        cell = self.camera.screen_to_cell(pos.x(), pos.y())
        if cell == (-1, -1):
            self.last_cell = None
            return
        if cell == self.last_cell:
            return
        for x, y in line_cells(self.last_cell or cell, cell):
            if not self.dragging:
                break
            self.fill_cell(x, y)
        if self.dragging:
            self.last_cell = cell

    def paint_at(self, pos):
        if self.show_target:
            return
        cell = self.camera.screen_to_cell(pos.x(), pos.y())
        if cell == (-1, -1):
            self.last_cell = None
            return
        if cell == self.last_cell:
            return
        any_changed = False
        dirty_x0 = dirty_y0 = float("inf")
        dirty_x1 = dirty_y1 = -1
        for x, y in line_cells(self.last_cell or cell, cell):
            result = self.session.engine.paint_cell(x, y, self.session.selected)
            if result == PaintResult.CORRECT:
                self.cache.invalidate(x, y)
                any_changed = True
                dirty_x0, dirty_y0 = min(dirty_x0, x), min(dirty_y0, y)
                dirty_x1, dirty_y1 = max(dirty_x1, x + 1), max(dirty_y1, y + 1)
        self.last_cell = cell
        if any_changed:
            self.region_changed.emit(dirty_x0, dirty_y0, dirty_x1, dirty_y1)
            self.session.changed()
            self.changed.emit()
            selected = self.session.selected
            if self.session.painting.counts[selected] >= self.session.painting.totals[selected]:
                # End this gesture before selecting another color, so holding the
                # mouse cannot accidentally paint the next color along the line.
                self.finish_stroke()
        self.update()

    def finish_stroke(self):
        self.dragging = False
        self.last_cell = None
        if self.session.engine.end_stroke():
            self.stroke_finished.emit()

    def mouseReleaseEvent(self, event):
        self.finish_stroke()
        self.panning = False
        self.setCursor(Qt.CursorShape.OpenHandCursor if self.show_target else self.painting_cursor)

    def event(self, event):
        if event.type() in (QEvent.Type.TouchBegin, QEvent.Type.TouchUpdate, QEvent.Type.TouchEnd,
                            QEvent.Type.TouchCancel):
            return self.handle_touch(event)
        return super().event(event)

    def handle_touch(self, event):
        """Tablet/touch: one finger paints or pans target view; two fingers pan/pinch."""
        points = event.points()
        if event.type() in (QEvent.Type.TouchEnd, QEvent.Type.TouchCancel) or not points:
            self.finish_stroke()
            self.panning = False
            self.touch_pan = None
            self.pinch = None
            self.setCursor(Qt.CursorShape.OpenHandCursor if self.show_target else self.painting_cursor)
            event.accept()
            return True
        self.setFocus()
        if len(points) >= 2:
            self.finish_stroke()
            first, second = points[0].position(), points[1].position()
            center = QPointF((first.x() + second.x()) / 2, (first.y() + second.y()) / 2)
            distance = math.hypot(first.x() - second.x(), first.y() - second.y())
            if self.pinch is None:
                self.pinch = (center, distance, self.camera.zoom, self.camera.pan_x, self.camera.pan_y)
            else:
                origin, start_distance, start_zoom, pan_x, pan_y = self.pinch
                if start_distance > 1:
                    target = start_zoom * (distance / start_distance)
                    self.camera.zoom_at(origin.x(), origin.y(), target / self.camera.zoom)
                self.camera.pan_x = pan_x + (center.x() - origin.x())
                self.camera.pan_y = pan_y + (center.y() - origin.y())
                self.constrain_camera()
                self.camera_changed.emit()
                self.update()
            self.touch_pan = None
            event.accept()
            return True
        point = points[0].position()
        self.pinch = None
        if self.show_target:
            if self.touch_pan is None:
                self.touch_pan = (point, self.camera.pan_x, self.camera.pan_y)
            else:
                start, pan_x, pan_y = self.touch_pan
                self.camera.pan_x = pan_x + (point.x() - start.x())
                self.camera.pan_y = pan_y + (point.y() - start.y())
                self.constrain_camera()
                self.camera_changed.emit()
                self.update()
            event.accept()
            return True
        if event.type() == QEvent.Type.TouchBegin:
            self.dragging = True
            self.last_cell = None
            if self.fill_mode:
                self.fill_drag_at(point)
            else:
                self.paint_at(point)
        elif self.dragging:
            if self.fill_mode:
                self.fill_drag_at(point)
            else:
                self.paint_at(point)
        self.last_pos = point
        self.update()
        event.accept()
        return True

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.finish_stroke()
            self.panning = False
            self.setCursor(Qt.CursorShape.OpenHandCursor if self.show_target else self.painting_cursor)
        else:
            super().keyPressEvent(event)

    def focusOutEvent(self, event):
        self.finish_stroke()
        self.panning = False
        self.setCursor(Qt.CursorShape.OpenHandCursor if self.show_target else self.painting_cursor)
        super().focusOutEvent(event)

    def leaveEvent(self, event):
        self.hover = None
        self.update()
