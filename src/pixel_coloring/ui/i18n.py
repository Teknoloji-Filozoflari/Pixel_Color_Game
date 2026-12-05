"""UI translations; persisted content IDs and titles remain untouched."""
import json
import logging
import re
import unicodedata
from pathlib import Path

from PySide6.QtCore import QLocale, QTranslator
from PySide6.QtWidgets import QApplication

LANGUAGES = {'tr': 'Türkçe', 'az': 'Azərbaycanca', 'es': 'Español', 'ru': 'Русский', 'en': 'English'}
TRANSLATIONS = json.loads((Path(__file__).resolve().parents[1] / 'resources/translations.json').read_text(encoding='utf-8'))
TITLE_TRANSLATIONS = json.loads((Path(__file__).resolve().parents[1] / 'resources/painting_titles.json').read_text(encoding='utf-8'))
MEANING_TRANSLATIONS = json.loads((Path(__file__).resolve().parents[1] / 'resources/painting_meanings.json').read_text(encoding='utf-8'))
_language = 'tr'
_qt_translator = None
_missing = set()
log = logging.getLogger(__name__)


def _overlay_table(name):
    from ..services.packs import overlay

    table = overlay().get(name)
    return table if isinstance(table, dict) else {}


def tr(source, **values):
    entry = TRANSLATIONS.get(source)
    if entry is None:
        entry = _overlay_table('translations').get(source)
    text = entry.get(_language) if isinstance(entry, dict) else None
    if not isinstance(text, str) or not text:
        text = source
        if _language != 'tr' and (_language, source) not in _missing:
            # Shown in Turkish instead; logged once per key so --debug runs reveal untranslated text.
            _missing.add((_language, source))
            log.debug("Missing %s translation: %r", _language, source)
    return text.format(**values) if values else text


def _localized(table, key, original, turkish=False):
    """Look up a per-language entry; malformed or missing data falls back to the original text.

    Turkish normally shows the original (it lives in the level file); ``turkish`` lets a table
    carry a display-only Turkish override, used to tell apart titles that repeat across categories.
    """
    if _language == 'tr' and not turkish:
        return original
    entry = table.get(key)
    if not isinstance(entry, dict):
        return original
    text = entry.get(_language)
    return text if isinstance(text, str) and text else original


def painting_title(painting_id, original):
    """Translate bundled titles for display; never rename a user's artwork or save."""
    table = TITLE_TRANSLATIONS if painting_id in TITLE_TRANSLATIONS else _overlay_table('titles')
    text = _localized(table, painting_id, original, turkish=True)
    if text is original and _language != 'tr' and (_language, painting_id) not in _missing:
        _missing.add((_language, painting_id))
        log.debug("Missing %s title for %s", _language, painting_id)
    return text


def search_key(text):
    """Fold text for searching: case, accents and the Turkish dotted/dotless i do not matter."""
    decomposed = unicodedata.normalize('NFKD', str(text).casefold())
    return ''.join(c for c in decomposed if not unicodedata.combining(c)).replace('ı', 'i')


def number(value, decimals=0):
    return QLocale(_language).toString(float(value), 'f', decimals)


def painting_meaning(painting_id, original):
    """Display translated bundled meanings while preserving their original metadata."""
    return _localized(MEANING_TRANSLATIONS, painting_id, original)


def percentage(value):
    text = number(value, 1)
    return '%' + text if _language == 'tr' else text + '%'


def translate_error(error):
    source = str(error)
    match = re.fullmatch(r'Resim en fazla 1920 × 1080 piksel olabilir. Seçilen resim: (\d+) × (\d+)\.', source)
    if match:
        return tr('Resim en fazla 1920 × 1080 piksel olabilir. Seçilen resim: {width} × {height}.',
                  width=match[1], height=match[2])
    if source not in TRANSLATIONS and ': ' in source:
        # "Known message: detail" (pack errors) — translate the known part, keep the detail.
        head, detail = source.split(': ', 1)
        if head in TRANSLATIONS:
            return tr(head) + ': ' + detail
    return tr(source)


class DialogTranslator(QTranslator):
    """Translate standard confirmation buttons without external .qm files."""
    captions = {
        'Yes': ('Evet', 'Bəli', 'Sí', 'Да', 'Yes'),
        'No': ('Hayır', 'Xeyr', 'No', 'Нет', 'No'),
        'OK': ('Tamam', 'Oldu', 'Aceptar', 'ОК', 'OK'),
        'Cancel': ('İptal', 'Ləğv et', 'Cancelar', 'Отмена', 'Cancel'),
        'Close': ('Kapat', 'Bağla', 'Cerrar', 'Закрыть', 'Close'),
        'Save': ('Kaydet', 'Yadda saxla', 'Guardar', 'Сохранить', 'Save'),
        'Open': ('Aç', 'Aç', 'Abrir', 'Открыть', 'Open'),
    }

    def isEmpty(self):
        return False

    def translate(self, context, sourceText, disambiguation=None, n=-1):
        if context in ('QPlatformTheme', 'QMessageBox', 'QDialogButtonBox'):
            text = sourceText.replace('&', '')
            if text in self.captions:
                return self.captions[text][['tr', 'az', 'es', 'ru', 'en'].index(_language)]
        return ''


def set_language(language):
    global _language, _qt_translator
    _language = language if language in LANGUAGES else 'tr'
    app = QApplication.instance()
    if app is not None and _qt_translator is None:
        _qt_translator = DialogTranslator(app)
        app.installTranslator(_qt_translator)
    return _language
