"""Category completion badges: earned once every picture of a category is finished.

Every category has a badge ring that fills as its pictures are finished (Rozetlerim shows
all of them; a category tab shows its ring once one picture is done). When the ring is
full the category earns a gold badge. An earned badge is kept in the settings table, so
restarting a picture never takes it away.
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


def category_progress(metadata, progress):
    """{category: (finished pictures, all pictures)}. Imported pictures never count."""
    counts = {}
    for painting_id, meta in metadata.items():
        category = meta[1]
        if not category or category == IMPORTED:
            continue
        done, total = counts.get(category, (0, 0))
        row = progress.get(painting_id)
        finished = row is not None and (row[0] or 0) >= 100
        counts[category] = (done + finished, total + 1)
    return counts


def completed_categories(metadata, progress):
    """Categories whose every picture in the library is at 100%."""
    return {name for name, (done, total) in category_progress(metadata, progress).items()
            if total and done == total}


def progress_of(window):
    try:
        return category_progress(window.metadata, window.database.progress_map())
    except Exception:  # a ring must never stop the collection from opening
        return {}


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


def paint_ring(painter, center, radius, fraction, width):
    """A grey track with a gold arc that fills clockwise from twelve o'clock."""
    track = QPen(QColor('#4A525E'), width)
    painter.setPen(track)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawEllipse(center, radius, radius)
    if fraction <= 0:
        return
    arc = QPen(QColor('#F2C14E'), width)
    arc.setCapStyle(Qt.PenCapStyle.RoundCap)
    painter.setPen(arc)
    rect = QRectF(center.x() - radius, center.y() - radius, 2 * radius, 2 * radius)
    painter.drawArc(rect, 90 * 16, -round(min(1.0, fraction) * 360 * 16))


def paint_progress_medal(painter, center, radius, image, fraction):
    """An unfinished badge: the cover, dimmed, inside a ring that fills as pictures are finished."""
    width = max(3.0, radius * .12)
    inner = radius - width * 1.6
    clip = QPainterPath()
    clip.addEllipse(center, inner, inner)
    painter.save()
    painter.setClipPath(clip)
    painter.fillRect(QRectF(center.x() - inner, center.y() - inner, 2 * inner, 2 * inner), QColor('#1C2229'))
    if not image.isNull():
        scale = 2 * inner / max(1, min(image.width(), image.height()))
        w, h = image.width() * scale, image.height() * scale
        painter.setOpacity(.35 + .45 * min(1.0, fraction))  # the cover brightens as the ring fills
        painter.drawPixmap(QRectF(center.x() - w / 2, center.y() - h / 2, w, h), image, QRectF(image.rect()))
    painter.restore()
    paint_ring(painter, center, radius - width / 2, fraction, width)


def ring_icon(fraction, size=18):
    """The small ring shown beside a category's name while it is being painted."""
    ratio = 2
    pixmap = QPixmap(size * ratio, size * ratio)
    pixmap.setDevicePixelRatio(ratio)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    paint_ring(painter, QPointF(size / 2, size / 2), size / 2 - 2.5, fraction, 3.0)
    painter.end()
    return pixmap


def count_text(done, total):
    return tr('{done} / {total} resim', done=done, total=total)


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
    """A gold badge, or with a fraction below 1 the ring of a category still being painted."""

    def __init__(self, image, diameter=140, parent=None, fraction=None):
        super().__init__(parent)
        self.image = image
        self.fraction = fraction
        self.setFixedSize(diameter, diameter)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        radius = self.width() / 2 - 2
        center = QPointF(self.width() / 2, self.height() / 2)
        if self.fraction is None:
            paint_medal(painter, center, radius, self.image)
        else:
            paint_progress_medal(painter, center, radius, self.image, self.fraction)
        painter.end()


def _caption(text, style):
    widget = QLabel(text)
    widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
    widget.setWordWrap(True)
    widget.setStyleSheet(style)
    return widget


def badge_card(window, category, counts=None):
    """A gold badge when earned; otherwise the category's ring and how many pictures are finished."""
    done, total = counts if counts else (0, 0)
    earned_badge = counts is None
    card = QWidget()
    card.setObjectName('badgeCard')
    card.setProperty('earned', earned_badge)
    status = tr('Tamamlandı') if earned_badge else count_text(done, total)
    card.setAccessibleName(tr('{category} rozeti', category=tr(category)) + ', ' + status)
    layout = QVBoxLayout(card)
    layout.setContentsMargins(4, 4, 4, 4)
    layout.setSpacing(6)
    fraction = None if earned_badge else (done / total if total else 0.0)
    medal = Medal(cover_image(window, category), 110, fraction=fraction)
    layout.addWidget(medal, alignment=Qt.AlignmentFlag.AlignHCenter)
    layout.addWidget(_caption(tr(category), 'color:#F0F5F3; font-size:14px; font-weight:600;'))
    color = '#F2C14E' if earned_badge else '#9CA5B1'
    layout.addWidget(_caption(status, f'color:{color}; font-size:12px;'))
    return card


class BadgeShelf(QDialog):
    """Rozetlerim: earned gold badges first, then every other category's ring."""

    COLUMNS = 4

    def __init__(self, window):
        super().__init__(window)
        self.setWindowTitle(tr('Rozetlerim'))
        self.setAccessibleName(tr('Rozetlerim'))
        self.setMinimumSize(720, 560)
        have = earned(window)
        counts = progress_of(window)
        names = self.ordered(have)
        rings = self.ordered({name for name in counts if name not in have})
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 18)
        root.setSpacing(10)
        heading = QLabel(tr('Rozetlerim'))
        heading.setObjectName('heading')
        root.addWidget(heading)
        intro = QLabel(tr('Bir kategoride resim bitirdikçe halkası dolar. Halka dolunca altın rozet kazanırsın.'))
        intro.setObjectName('muted')
        intro.setWordWrap(True)
        root.addWidget(intro)
        body = QWidget()
        grid = QGridLayout(body)
        grid.setSpacing(18)
        grid.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        for index, name in enumerate(names):
            grid.addWidget(badge_card(window, name), index // self.COLUMNS, index % self.COLUMNS)
        for offset, name in enumerate(rings, len(names)):
            card = badge_card(window, name, counts[name])
            grid.addWidget(card, offset // self.COLUMNS, offset % self.COLUMNS)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(body)
        root.addWidget(scroll, 1)
        self.cards = len(names)
        self.rings = len(rings)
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
