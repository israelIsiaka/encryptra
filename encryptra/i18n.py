"""The app's language. English text is the key; French comes from i18n_fr.FR.

ponytail: a dict lookup, not gettext/Qt Linguist. Add a language with one more dict and one more LANGUAGES entry.
"""
from __future__ import annotations

from PySide6.QtCore import QCoreApplication, QLibraryInfo, QSettings, QTranslator

from .i18n_fr import FR

LANGUAGES = {"en": "English", "fr": "Français"}
_TABLES = {"fr": FR}
_lang = "en"
_qt_translator: QTranslator | None = None


def language() -> str:
    return _lang


def saved_language() -> str | None:
    code = QSettings().value("language", None)
    return code if code in LANGUAGES else None


def set_language(code: str, save: bool = True) -> None:
    global _lang
    _lang = code if code in LANGUAGES else "en"
    if save:
        QSettings().setValue("language", _lang)
    _install_qt_translator()


def load_saved_language() -> None:
    set_language(saved_language() or "en", save=False)


def t(text: str, **values) -> str:
    """The text in the chosen language, with {name} placeholders filled from values."""
    out = _TABLES.get(_lang, {}).get(text, text)
    return out.format(**values) if values else out


def every_language(text: str) -> list[str]:
    """The text in each language, for reading back what the app wrote while it was in another one."""
    return [text, *(table[text] for table in _TABLES.values() if text in table)]


def found_by(label: str, kind_name: str) -> str:
    """What found a detail. The 5,000 region descriptions have no French, so those fall back to the kind's name."""
    if _lang == "en" or label in _TABLES.get(_lang, {}):
        return t(label)
    return t(kind_name)


def plural(n: int, one: str, many: str, **values) -> str:
    """t(one) when n is 1, otherwise t(many); both get {n}. French and English both use the singular only for 1."""
    return t(one if n == 1 else many, n=n, **values)


_MONTHS = {"en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(),
           "fr": "janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.".split()}


def day(when, time: bool = False) -> str:
    """12 Mar 2026 / 12 mars 2026, optionally with the time (24-hour in both)."""
    text = f"{when.day} {_MONTHS.get(_lang, _MONTHS['en'])[when.month - 1]} {when.year}"
    return f"{text}, {when:%H:%M}" if time else text


def _install_qt_translator() -> None:
    """Qt's own words (Yes, No, Cancel, file dialogs) in the chosen language."""
    global _qt_translator
    app = QCoreApplication.instance()
    if app is None:
        return
    if _qt_translator is not None:
        app.removeTranslator(_qt_translator)
        _qt_translator = None
    if _lang != "en":
        tr = QTranslator()
        if tr.load(f"qtbase_{_lang}", QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)):
            app.installTranslator(tr)
            _qt_translator = tr
