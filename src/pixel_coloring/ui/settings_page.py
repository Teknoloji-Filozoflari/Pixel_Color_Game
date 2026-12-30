"""Ayarlar: preferences on the left, store, import guide and shortcuts on the right.

On a wide window the two columns sit side by side so nothing is pushed below the fold;
on a narrow one (or a large interface size) they stack and the page scrolls. The save
button stays below the scroll area, always in view.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QBoxLayout,
    QButtonGroup,
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QScrollArea,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from .i18n import tr
from .widgets import button, label

COLUMN_WIDTH = 600
GUIDE = (
    'Ana sayfadaki resim ekle simgesini kullan. PNG, JPG, JPEG, WEBP ve .pcolor dosyaları desteklenir.',
    'Boyama boyutu en fazla 1920 × 1080 piksel olabilir. Daha büyük resimleri önizlemede küçültebilirsin.',
    'Önizlemede piksel boyutunu ve renk sayısını ayarlayabilirsin. Her piksel bir boyama hücresi olur; '
    'küçük resimler daha kolay tamamlanır.',
    'Renk sayısını otomatik seçebilir veya 2–256 arasında ayarlayabilirsin. Özgün resim ve boyama önizlemesi '
    'yan yana gösterilir. Şeffaf alanlar beyaz, beyaz çizimlerde koyu olur. Kırıntıları temizle, tek tük '
    'kalan hücreleri çevresine katar. .pcolor dosyalarının hazır paleti korunur.',
    'Resmin Yüklenenler sekmesine eklenir. Buradan resmi ve boyama kaydını silebilirsin; bilgisayarındaki '
    'özgün dosya silinmez.',
    'Kendi kategorilerini açmak için resim ekle simgesinden Yeni kategori seç. Resim eklerken kategoriyi '
    'belirleyebilir, eklediğin resmi sonradan Kategoriye taşı düğmesiyle taşıyabilirsin.',
)
SHORTCUTS = (
    "Kısayollar: Ctrl+S kaydet\n"
    "F sığdır · G ızgara · M mini harita · Ok tuşları: bir kare ilerle\n"
    "Sağ tık: hücrenin rengini seç · Toplu boya: bitişik alanı doldur\n"
    "Orta fare: taşı · Tekerlek: yakınlaştır"
)


class Columns(QWidget):
    """Two columns side by side when there is room for both, otherwise one under the other."""

    def __init__(self, left, right, parent=None):
        super().__init__(parent)
        self.box = QBoxLayout(QBoxLayout.Direction.LeftToRight, self)
        self.box.setContentsMargins(0, 0, 0, 0)
        self.box.setSpacing(24)
        for column in (left, right):
            holder = QWidget()
            holder.setMaximumWidth(COLUMN_WIDTH)
            holder.setLayout(column)
            column.setContentsMargins(0, 0, 0, 0)
            column.addStretch(1)
            self.box.addWidget(holder, 1, Qt.AlignmentFlag.AlignTop)
        self.box.addStretch(0)
        self.side_by_side = True

    def arrange(self, width):
        # Decided from the scroll area's width: side by side, this widget never gets narrower
        # than both columns, so its own width could not tell when to stack them.
        wide = width >= 2 * 380 + self.box.spacing()
        if wide != self.side_by_side:
            self.side_by_side = wide
            self.box.setDirection(QBoxLayout.Direction.LeftToRight if wide else QBoxLayout.Direction.TopToBottom)


class SettingsScroll(QScrollArea):
    columns = None

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.columns is not None:
            self.columns.arrange(self.viewport().width())


def card(name='settingsCard'):
    frame = QFrame()
    frame.setObjectName(name)
    box = QVBoxLayout(frame)
    box.setContentsMargins(24, 20, 24, 22)
    box.setSpacing(12)
    return frame, box


def choice_row(group, values, caption, checked, accessible=None):
    row = QHBoxLayout()
    row.setSpacing(8)
    for value in values:
        text = caption(value)
        choice = button(text, lambda: None)
        choice.setObjectName('intervalChoice')
        choice.setCheckable(True)
        if accessible:
            choice.setAccessibleName(accessible(text))
        choice.setMinimumWidth(72)
        choice.setFixedHeight(44)
        group.addButton(choice, value)
        choice.setChecked(checked(value))
        row.addWidget(choice)
    row.addStretch()
    return row


def build(window, root):
    scroll = SettingsScroll()
    scroll.setWidgetResizable(True)
    scroll.verticalScrollBar().setAccessibleName(tr('Ayarlar'))
    body = QWidget()
    page = QVBoxLayout(body)
    page.setContentsMargins(0, 4, 10, 0)
    scroll.setWidget(body)
    root.addWidget(scroll, 1)

    left, right = QVBoxLayout(), QVBoxLayout()
    left.setSpacing(16)
    right.setSpacing(16)

    preferences, form = card()
    controls = {}
    for key, title in [
        ("grid", tr("Hücre ızgarası")),
        ("numbers", tr("Yakından bakarken numaralar")),
        ("sound", tr("Tamamlandığında sistem sesi")),
    ]:
        cb = QCheckBox(title)
        cb.setMinimumHeight(36)
        cb.setChecked(window.settings[key])
        controls[key] = cb
        form.addWidget(cb)
    form.addSpacing(6)
    form.addWidget(label(tr('Otomatik kayıt aralığı')))
    intervals = QButtonGroup(preferences)
    intervals.setExclusive(True)
    form.addLayout(choice_row(
        intervals, [m * 60 for m in (5, 10, 15, 30)], lambda s: str(s // 60) + tr(' dk'),
        lambda s: window.settings['autosave'] == s,
    ))
    sliders = {}
    for key, title in [("highlight", tr("Seçili renk vurgusu")), ("grid_opacity", tr("Izgara yoğunluğu"))]:
        form.addSpacing(8)
        heading = QHBoxLayout()
        heading.addWidget(label(title))
        heading.addStretch()
        value = label(f'{round(window.settings[key] * 100)}%')
        value.setObjectName('settingPercent')
        value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        value.setFixedWidth(56)
        heading.addWidget(value)
        form.addLayout(heading)
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setObjectName('settingSlider')
        slider.setProperty('settingKey', key)
        slider.setAccessibleName(title)
        slider.setMinimumHeight(28)
        slider.setRange(0, 100)
        slider.setValue(round(window.settings[key] * 100))
        slider.valueChanged.connect(lambda amount, output=value: output.setText(f'{amount}%'))
        sliders[key] = slider
        form.addWidget(slider)
    form.addSpacing(10)
    form.addWidget(label(tr('Erişilebilirlik'), 'subheading'))
    contrast = QCheckBox(tr('Yüksek kontrast'))
    contrast.setMinimumHeight(36)
    contrast.setChecked(bool(window.settings.get('high_contrast')))
    controls['high_contrast'] = contrast
    form.addWidget(contrast)
    form.addWidget(label(tr('Arayüz boyutu (yeniden başlatınca uygulanır)')))
    from .theme import UI_SCALES, apply_theme

    scales = QButtonGroup(preferences)
    scales.setExclusive(True)
    current = float(window.settings.get('ui_scale') or 1.0)
    form.addLayout(choice_row(
        scales, [round(s * 100) for s in UI_SCALES], lambda p: f'{p}%',
        lambda p: abs(current - p / 100) < 1e-6, lambda text: tr('Arayüz boyutu') + f' {text}',
    ))

    def apply():
        updated = {key: cb.isChecked() for key, cb in controls.items()}
        updated.update({key: slider.value() / 100 for key, slider in sliders.items()})
        updated["autosave"] = intervals.checkedId()
        updated['ui_scale'] = (scales.checkedId() / 100) if scales.checkedId() > 0 else 1.0
        try:
            window.database.set_settings(updated)
            window.settings.update(updated)
            window.autosave_timer.start(updated["autosave"] * 1000)
            apply_theme(QApplication.instance(), high_contrast=updated['high_contrast'])
            window.statusBar().showMessage(tr("✓ Ayarlar kaydedildi"), 5000)
        except Exception as exc:
            window.error(tr("Ayarlar kaydedilemedi"), exc)

    left.addWidget(preferences)
    # Outside the scroll area, so saving never needs scrolling on a short screen.
    root.addWidget(button(tr("Tercihleri kaydet"), apply, True), alignment=Qt.AlignmentFlag.AlignLeft)

    store, store_box = card()
    store_box.addWidget(label(tr('İçerik mağazası'), 'subheading'))
    blurb = label(tr('İsteğe bağlı kategori paketlerini indir ve hemen boyamaya başla.'), 'muted')
    blurb.setWordWrap(True)
    store_box.addWidget(blurb)
    store_box.addWidget(button(tr('Mağazaya git'), window.show_pack_store), alignment=Qt.AlignmentFlag.AlignLeft)
    right.addWidget(store)

    guide, guide_box = card('importGuide')
    guide.setStyleSheet('QFrame#importGuide {background:#253B3B; border:1px solid #496B62; border-radius:14px;}')
    guide_box.addWidget(label(tr('Kendi resmini ekle'), 'subheading'))
    for text in GUIDE:
        paragraph = label(tr(text), 'muted')
        paragraph.setWordWrap(True)
        guide_box.addWidget(paragraph)
    right.addWidget(guide)

    keys, keys_box = card()
    shortcuts = label(tr(SHORTCUTS), 'muted')
    shortcuts.setWordWrap(True)
    keys_box.addWidget(shortcuts)
    right.addWidget(keys)

    window.settings_columns = scroll.columns = Columns(left, right)
    page.addWidget(window.settings_columns)
    page.addStretch()
