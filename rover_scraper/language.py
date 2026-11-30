"""The app's language: English (the text in the code) or a translation from i18n/<code>.json.

Every text the app shows goes through T("..."): the English is the key, and the translation comes from the table
of the language in use. Texts with values in them keep named slots, filled in afterwards:
T("{count} photos saved").format(count=...). A "note" tells apart the same English used in two senses.

The language is asked at the first start (in every language at once), kept in settings.json, and changed in
File > Settings > Language; the app restarts to show the new one. Qt's own texts (Yes, No, Cancel, the file
dialogs, a text box's right-click menu) come from Qt's translation files where PySide6 has them.
"""
from __future__ import annotations

import json
import os
import sys

# Qt is imported only where it's needed: the command line uses T() too (always in English there) and doesn't load
# the window's libraries.

# Each language's name in its own language, so it can be found whatever language the app shows now
LANGUAGES = (("en", "English"), ("es", "Español"))
APP_NAME = "Red Dawn"

_table: dict[str, str] = {}
_current = "en"
_missing: set[str] = set()
_qt_translators: list = []           # Qt's own translations installed (QTranslator)

MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _key(text: str, note: str | None) -> str:
    return f"{note}\x04{text}" if note else text


def T(text: str, note: str | None = None) -> str:
    """The text in the language in use (English when there is no translation)."""
    if _current == "en":
        return text
    found = _table.get(_key(text, note))
    if found is None:
        _missing.add(_key(text, note))
        return text
    return found


def current() -> str:
    return _current


def is_known(code: str) -> bool:
    return any(c == code for c, _ in LANGUAGES)


def name_of(code: str) -> str:
    return next((name for c, name in LANGUAGES if c == code), code)


def system_default() -> str:
    """The system's language if the app has it, otherwise English."""
    from PySide6.QtCore import QLocale
    lang = QLocale.system().language()
    return "es" if lang == QLocale.Language.Spanish else "en"


def _data_dir() -> str:
    here = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(here, "i18n")


def table_path(code: str) -> str:
    return os.path.join(_data_dir(), f"{code}.json")


def load_table(code: str) -> dict[str, str]:
    """{key: translation} from i18n/<code>.json; entries without a translation are left out."""
    try:
        with open(table_path(code), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    out = {}
    for e in data.get("strings", []):
        to = e.get(code)
        if to:
            out[_key(e["en"], e.get("note"))] = to
    return out


def _qt_translation_dirs() -> list[str]:
    from PySide6.QtCore import QLibraryInfo
    dirs = [QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)]
    base = getattr(sys, "_MEIPASS", None)
    if base:                                         # the packaged app: PySide6's files are in the bundle
        dirs.append(os.path.join(base, "PySide6", "translations"))
    return [d for d in dirs if d]


def install(code: str) -> None:
    """Show the app in this language from now on (text made earlier stays as it was). Unknown codes: English."""
    global _table, _current
    from PySide6.QtCore import QCoreApplication, QTranslator
    code = code if is_known(code) else "en"
    for tr in _qt_translators:
        QCoreApplication.removeTranslator(tr)
    _qt_translators.clear()
    _current = code
    _table = {} if code == "en" else load_table(code)
    if code == "en":
        return
    for name in ("qtbase", "qt"):                    # Qt's own buttons and dialogs
        tr = QTranslator()
        for folder in _qt_translation_dirs():
            if tr.load(f"{name}_{code}", folder):
                QCoreApplication.installTranslator(tr)
                _qt_translators.append(tr)
                break


def take_missing() -> list[str]:
    """Tests: every text asked for since the last call that had no translation in the language in use."""
    out = sorted(_missing)
    _missing.clear()
    return out


def count_text(n: int, word: str, plural: str | None = None) -> str:
    """A number with its unit, singular or plural, as a whole phrase: "1 sol", "2,514 photos" ("1 foto",
    "2,514 fotos"). The phrases "{n} <word>" and "{n} <plural>" are the table's keys (plural: word + "s")."""
    phrase = f"{{n}} {word}" if n == 1 else f"{{n}} {plural or word + 's'}"
    return T(phrase).format(n=f"{n:,}")


# ---- dates ------------------------------------------------------------------------------------------------

def month_abbr(month: int) -> str:
    """The short name of a month (1-12) in the language in use: "Nov", "nov"."""
    return T(MONTHS[month - 1], "month")


def short_date(day: int, month: int, year: int) -> str:
    """"28 Nov 2026" / "28 nov 2026"."""
    return f"{day} {month_abbr(month)} {year}"


# ---- the first-start question -------------------------------------------------------------------------------

def language_dialog(parent=None, suggested: str = "en"):
    """The first-start question, asked before any language is chosen, so every line is in every language. Its
    chosen() gives the language picked."""
    from PySide6.QtWidgets import QDialog, QDialogButtonBox, QLabel, QRadioButton, QVBoxLayout

    class LanguageDialog(QDialog):
        def __init__(self):
            super().__init__(parent)
            self.setObjectName("languageDialog")
            self.setWindowTitle(f"{APP_NAME} · Language · Idioma")
            self.setMinimumWidth(420)
            lay = QVBoxLayout(self)
            lay.setSpacing(10)
            lay.setContentsMargins(20, 18, 20, 16)
            title = QLabel("Choose a language<br>Elige un idioma")
            title.setObjectName("big")
            lay.addWidget(title)
            note = QLabel("You can change it later in File > Settings > Language.<br>"
                          "Puedes cambiarlo después en Archivo > Configuración > Idioma.")
            note.setObjectName("muted")
            note.setWordWrap(True)
            lay.addWidget(note)
            self.buttons: dict[str, QRadioButton] = {}
            for code, name in LANGUAGES:
                b = QRadioButton(name)
                b.setChecked(code == suggested)
                self.buttons[code] = b
                lay.addWidget(b)
            if not any(b.isChecked() for b in self.buttons.values()):
                self.buttons["en"].setChecked(True)
            bb = QDialogButtonBox()
            ok = bb.addButton("OK · Aceptar", QDialogButtonBox.ButtonRole.AcceptRole)
            ok.setDefault(True)
            bb.accepted.connect(self.accept)
            lay.addWidget(bb)

        def chosen(self) -> str:
            return next((c for c, b in self.buttons.items() if b.isChecked()), "en")

    return LanguageDialog()


def ask(parent, suggested: str) -> str:
    """The first-start question. Closing the window keeps the suggested language."""
    from PySide6.QtWidgets import QDialog
    d = language_dialog(parent, suggested)
    return d.chosen() if d.exec() == QDialog.DialogCode.Accepted else (suggested if is_known(suggested) else "en")
