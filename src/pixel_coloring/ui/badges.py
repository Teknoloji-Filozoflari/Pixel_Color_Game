"""Category completion badges: earned once every picture of a category is finished.

Only earned badges are shown anywhere. Unfinished categories show no count, ring or lock.
An earned badge is kept in the settings table, so restarting a picture never takes it away.
"""

import datetime
import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen, QPixmap, QRadialGradient
from PySide6.QtWidgets import (
    QDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from .i18n import tr

IMPORTED = 'İçe aktarılan'
GOLD_LIGHT, GOLD_DARK, CHECK = '#FFE08A', '#B8860B', '#2FA36B'


def completed_categories(metadata, progress):
    """Categories whose every picture in the library is at 100%. Imported pictures never count."""
    totals, finished = {}, {}
    for painting_id, meta in metadata.items():
        category = meta[1]
        if not category or category == IMPORTED:
            continue
        totals[category] = totals.get(category, 0) + 1
        row = progress.get(painting_id)
        if row is not None and (row[0] or 0) >= 100:
            finished[category] = finished.get(category, 0) + 1
    return {name for name, total in totals.items() if total and finished.get(name, 0) == total}


def earned(window):
    value = window.settings.get('badges')
    return dict(value) if isinstance(value, dict) else {}


def award(window):
    """Store badges for newly completed categories and return their names, in category order."""
    have = earned(window)
    new = sorted(completed_categories(window.metadata, window.database.progress_map()) - set(have))
    if new:
        today = datetime.date.today().isoformat()
        have.update({name: today for name in new})
        window.settings['badges'] = have
        window.database.set_settings({'badges': have})
    return new


def cover_image(window, category):
    """The first picture of the category, as the badge's face."""
    for painting_id, meta in window.metadata.items():
        if meta[1] == category:
            try:
                return window.thumbnail(painting_id, 160, 160)
            except Exception:
                return QPixmap()
    return QPixmap()


def paint_medal(painter, center, radius, image):
    cx, cy = center.x(), center.y()
    gradient = QRadialGradient(QPointF(cx - radius * .3, cy - radius * .3), radius * 1.4)
    gradient.setColorAt(0, QColor(GOLD_LIGHT))
    gradient.setColorAt(1, QColor(GOLD_DARK))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(gradient)
    painter.drawEllipse(center, radius, radius)
    inner = radius * .78
    clip = QPainterPath()
    clip.addEllipse(center, inner, inner)
    painter.save()
    painter.setClipPath(clip)
    painter.fillRect(QRectF(cx - inner, cy - inner, 2 * inner, 2 * inner), QColor('#1C2229'))
    if not image.isNull():
        scale = 2 * inner / max(1, min(image.width(), image.height()))  # cover the circle
        w, h = image.width() * scale, image.height() * scale
        painter.drawPixmap(QRectF(cx - w / 2, cy - h / 2, w, h), image, QRectF(image.rect()))
    painter.restore()
    painter.setPen(QPen(QColor('#FFF3C4'), max(1.5, radius * .03)))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawEllipse(center, inner, inner)
    paint_check(painter, QPointF(cx + radius * .66, cy + radius * .66), radius * .28)


def paint_check(painter, center, radius, fill=CHECK, mark='white'):
    painter.setPen(QPen(QColor('#DCFFF0'), max(1.0, radius * .12)))
    painter.setBrush(QColor(fill))
    painter.drawEllipse(center, radius, radius)
    pen = QPen(QColor(mark), radius * .28)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    x, y = center.x(), center.y()
    path = QPainterPath(QPointF(x - radius * .45, y))
    path.lineTo(x - radius * .1, y + radius * .38)
    path.lineTo(x + radius * .5, y - radius * .35)
    painter.drawPath(path)


def tab_icon(size=18):
    """The small gold check shown beside a completed category's name."""
    ratio = 2
    pixmap = QPixmap(size * ratio, size * ratio)
    pixmap.setDevicePixelRatio(ratio)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    paint_check(painter, QPointF(size / 2, size / 2), size / 2 - 1.5, fill='#F2C14E', mark='#5A3E00')
    painter.end()
    return pixmap


class Medal(QWidget):
    def __init__(self, image, diameter=140, parent=None):
        super().__init__(parent)
        self.image = image
        self.setFixedSize(diameter, diameter)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        radius = self.width() / 2 - 2
        paint_medal(painter, QPointF(self.width() / 2, self.height() / 2), radius, self.image)
        painter.end()


def _caption(text, style):
    widget = QLabel(text)
    widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
    widget.setWordWrap(True)
    widget.setStyleSheet(style)
    return widget


def badge_card(window, category):
    card = QWidget()
    card.setObjectName('badgeCard')
    card.setAccessibleName(tr('{category} rozeti', category=tr(category)))
    layout = QVBoxLayout(card)
    layout.setContentsMargins(4, 4, 4, 4)
    layout.setSpacing(6)
    layout.addWidget(Medal(cover_image(window, category), 120), alignment=Qt.AlignmentFlag.AlignHCenter)
    layout.addWidget(_caption(tr(category), 'color:#F0F5F3; font-size:14px; font-weight:600;'))
    layout.addWidget(_caption(tr('Tamamlandı'), 'color:#F2C14E; font-size:12px;'))
    return card


class BadgeShelf(QDialog):
    """Rozetlerim: only the badges the player has earned."""

    COLUMNS = 4

    def __init__(self, window):
        super().__init__(window)
        self.setWindowTitle(tr('Rozetlerim'))
        self.setAccessibleName(tr('Rozetlerim'))
        self.setMinimumSize(640, 420)
        names = self.ordered(earned(window))
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 18)
        root.setSpacing(12)
        heading = QLabel(tr('Rozetlerim'))
        heading.setObjectName('heading')
        root.addWidget(heading)
        if names:
            body = QWidget()
            grid = QGridLayout(body)
            grid.setSpacing(18)
            grid.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
            for index, name in enumerate(names):
                grid.addWidget(badge_card(window, name), index // self.COLUMNS, index % self.COLUMNS)
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setWidget(body)
            root.addWidget(scroll, 1)
            self.cards = len(names)
        else:
            empty = QLabel(tr('Bir kategorideki bütün resimleri boyadığında o kategorinin rozeti burada görünür.'))
            empty.setObjectName('muted')
            empty.setWordWrap(True)
            empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
            root.addWidget(empty, 1)
            self.cards = 0
        close = QPushButton(tr('Kapat'))
        close.clicked.connect(self.accept)
        root.addWidget(close, alignment=Qt.AlignmentFlag.AlignRight)

    @staticmethod
    def ordered(have):
        from ..services.packs import category_order

        order = {name: index for index, name in enumerate(category_order())}
        return sorted(have, key=lambda name: (order.get(name, math.inf), name))


class BadgeCelebration(QDialog):
    """Shown once, when the collection opens right after a category's last picture was finished."""

    def __init__(self, window, categories):
        super().__init__(window)
        self.setWindowTitle(tr('Yeni rozet'))
        self.categories = list(categories)
        first = self.categories[0]
        self.setAccessibleName(tr('{category} tamamlandı!', category=tr(first)))
        self.setStyleSheet('QDialog {background:#2D333B; border:2px solid #F2C14E;}')
        root = QHBoxLayout(self)
        root.setContentsMargins(26, 22, 26, 22)
        root.setSpacing(22)
        root.addWidget(Medal(cover_image(window, first), 150), alignment=Qt.AlignmentFlag.AlignVCenter)
        text = QVBoxLayout()
        text.setSpacing(6)
        eyebrow = QLabel(tr('YENİ ROZET'))
        eyebrow.setObjectName('eyebrow')
        text.addWidget(eyebrow)
        names = ', '.join(tr(name) for name in self.categories)
        title = QLabel(tr('{category} tamamlandı!', category=names))
        title.setWordWrap(True)
        title.setStyleSheet('color:#F0F5F3; font-size:22px; font-weight:700;')
        text.addWidget(title)
        note = QLabel(tr('Bu kategorideki bütün resimleri boyadın. Rozet, Rozetlerim rafına eklendi.'))
        note.setWordWrap(True)
        note.setObjectName('muted')
        text.addWidget(note)
        text.addStretch(1)
        buttons = QHBoxLayout()
        ok = QPushButton(tr('Harika'))
        ok.setObjectName('primary')
        ok.setDefault(True)
        ok.clicked.connect(self.accept)
        shelf = QPushButton(tr('Rozetlerime bak'))
        shelf.clicked.connect(lambda: (self.accept(), BadgeShelf(window).exec()))
        buttons.addWidget(ok)
        buttons.addWidget(shelf)
        buttons.addStretch(1)
        text.addLayout(buttons)
        root.addLayout(text, 1)
        self.setMinimumWidth(560)
