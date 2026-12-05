from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QPushButton


class HomeAction(QPushButton):
    def __init__(self, kind, caption, callback):
        super().__init__()
        self.kind = kind
        # Filter sits beside the language combo; keep it a step smaller than the other actions.
        self.setFixedSize(36, 34) if kind == 'filter' else self.setFixedSize(48, 44)
        self.setToolTip(caption)
        self.setAccessibleName(caption)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        if callback is not None:
            self.clicked.connect(callback)

    def paintEvent(self, event):
        super().paintEvent(event)
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        color = '#F3946F' if self.kind == 'exit' and self.underMouse() else '#D4E8E2'
        width = 1.8 if self.kind == 'filter' else 2
        painter.setPen(QPen(QColor(color), width, Qt.PenStyle.SolidLine,
                            Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        if self.kind == 'add':
            painter.drawRoundedRect(QRectF(10, 10, 25, 23), 2, 2)
            painter.drawEllipse(QRectF(15, 14, 4, 4))
            painter.drawPolyline(QPolygonF([QPointF(11, 28), QPointF(20, 20),
                                           QPointF(25, 25), QPointF(29, 21)]))
            painter.fillRect(QRectF(29, 24, 13, 13), self.palette().button())
            painter.drawLine(35, 25, 35, 35)
            painter.drawLine(30, 30, 40, 30)
        elif self.kind == 'collection':
            for x in (11, 26):
                for y in (9, 24):
                    painter.drawRoundedRect(QRectF(x, y, 11, 11), 2, 2)
        elif self.kind == 'store':
            # Storefront: awning + shop body + doorway.
            painter.drawPolyline(QPolygonF([
                QPointF(12, 16), QPointF(14, 11), QPointF(34, 11), QPointF(36, 16),
            ]))
            painter.drawLine(12, 16, 36, 16)
            for x in (15, 20, 25, 30):
                painter.drawLine(x, 12, x, 16)
            painter.drawRoundedRect(QRectF(13, 16, 22, 18), 2, 2)
            painter.drawRect(QRectF(21, 22, 6, 12))
        elif self.kind == 'settings':
            painter.translate(24, 22)
            painter.drawEllipse(QRectF(-9, -9, 18, 18))
            painter.drawEllipse(QRectF(-3, -3, 6, 6))
            for _ in range(8):
                painter.drawLine(0, -9, 0, -13)
                painter.rotate(45)
        elif self.kind == 'badges':
            # Medal: ribbon tails above a round badge with a star-like dot.
            painter.drawPolyline(QPolygonF([QPointF(17, 8), QPointF(21, 18)]))
            painter.drawPolyline(QPolygonF([QPointF(31, 8), QPointF(27, 18)]))
            painter.drawEllipse(QRectF(15, 17, 18, 18))
            painter.drawEllipse(QRectF(21, 23, 6, 6))
        elif self.kind == 'filter':
            painter.drawPolyline(QPolygonF([
                QPointF(8, 8), QPointF(28, 8), QPointF(20, 17),
                QPointF(20, 25), QPointF(16, 27), QPointF(16, 17), QPointF(8, 8),
            ]))
            if self.property('filtersActive'):
                painter.setPen(QPen(QColor('#F0784F'), 1.8))
                painter.drawEllipse(QRectF(23, 21, 5, 5))
        else:
            painter.drawLine(16, 14, 32, 30)
            painter.drawLine(32, 14, 16, 30)
        painter.end()
