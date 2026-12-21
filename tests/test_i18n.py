import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QCoreApplication, QSettings  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from encryptra import i18n  # noqa: E402
from encryptra.ui.language_dialog import LanguageDialog, ask_language_if_needed  # noqa: E402

app = QApplication.instance() or QApplication([])
QCoreApplication.setOrganizationName("encryptra-tests")


def test_t_translates_only_in_french_and_fills_values():
    try:
        i18n.set_language("en", save=False)
        assert i18n.t("Settings") == "Settings"
        assert i18n.t("{n} details hidden", n=3) == "3 details hidden"
        i18n.set_language("fr", save=False)
        assert i18n.t("Settings") == "Paramètres"
        assert i18n.t("{n} details hidden", n=3) == "3 détails masqués"
        assert i18n.t("text nobody translated") == "text nobody translated"
    finally:
        i18n.set_language("en", save=False)


def test_first_launch_asks_for_the_language_and_remembers_it(monkeypatch):
    QSettings().clear()
    try:
        assert i18n.saved_language() is None
        picked = []

        def choose_french(dialog):
            picked.append(True)
            dialog.french.click()
            return dialog.result()
        monkeypatch.setattr(LanguageDialog, "exec", choose_french)
        ask_language_if_needed()
        assert picked and i18n.saved_language() == "fr" and i18n.language() == "fr"

        picked.clear()
        ask_language_if_needed()          # already chosen: not asked again
        assert not picked and i18n.language() == "fr"
    finally:
        QSettings().clear()
        i18n.set_language("en", save=False)


def test_the_dialog_offers_both_languages_in_their_own_words():
    d = LanguageDialog()
    assert d.english.text() == "English" and d.french.text() == "Français"


# ---- every user-visible string goes through t(), and every t() string has French ----------------
import ast  # noqa: E402
from pathlib import Path  # noqa: E402

from encryptra.i18n_fr import FR  # noqa: E402

SOURCE = Path(i18n.__file__).parent
UI_FILES = [*sorted((SOURCE / "ui").glob("*.py")), SOURCE / "app.py", SOURCE / "hotkeys.py",
            *sorted((SOURCE / "core").glob("*.py"))]
# Calls whose text arguments are shown to staff.
SINKS = {"QLabel", "QPushButton", "QCheckBox", "QRadioButton", "QAction", "QMenu", "QGroupBox", "QToolButton",
         "setText", "setToolTip", "setPlaceholderText", "setWindowTitle", "setStatusTip", "showMessage",
         "addTab", "addRow", "addMenu", "addItem", "setSuffix", "setSpecialValueText", "setTitle",
         "information", "warning", "critical", "question", "getText", "getSaveFileName", "getOpenFileName",
         "getOpenFileNames", "getExistingDirectory", "hint", "setHeaderLabels", "setHorizontalHeaderLabels",
         "getItem", "about", "addAction", "DropZone", "getInt", "setAccessibleName", "_action", "status", "say",
         "setLabelText", "reset", "page_header", "setInformativeText", "setDetailedText", "addButton",
         "setPlainText", "setHtml",
         # errors whose message is shown to staff
         "ShortcutError", "FileReadError", "DecryptError", "PdfError", "PhotoError", "VaultError", "WrongPassword"}
NOT_TEXT = {"", "…"}


def _name(call: ast.Call) -> str:
    f = call.func
    return f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""


def _english(node) -> bool:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return any(c.isalpha() for c in node.value) and node.value not in NOT_TEXT
    if isinstance(node, ast.JoinedStr):
        return any(_english(v) for v in node.values)
    if isinstance(node, ast.BinOp):
        return _english(node.left) or _english(node.right)
    if isinstance(node, (ast.List, ast.Tuple)):
        return any(_english(e) for e in node.elts)
    if isinstance(node, ast.IfExp):
        return _english(node.body) or _english(node.orelse)
    return False


def test_no_english_text_reaches_the_screen_untranslated():
    misses = []
    for path in UI_FILES:
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Call) and _name(node) in SINKS | {"t"}:
                args = [*node.args, *(k.value for k in node.keywords)]
                for arg in args[1:] if _name(node) == "t" else args:   # t()'s fill-in values are shown too
                    if _english(arg):
                        misses.append(f"{path.name}:{arg.lineno} {ast.unparse(arg)[:70]}")
    assert not misses, f"{len(misses)} strings not passed through t():\n" + "\n".join(misses)


def test_every_translated_string_has_french():
    keys = set()
    for path in [*UI_FILES, *SOURCE.glob("core/*.py")]:
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Call) and _name(node) in ("t", "plural"):
                args = node.args[:1] if _name(node) == "t" else node.args[1:3]
                keys |= {a.value for a in args if isinstance(a, ast.Constant) and isinstance(a.value, str)}
    missing = sorted(k for k in keys if k not in FR)
    assert not missing, f"{len(missing)} strings without French:\n" + "\n".join(missing)
    bad = [k for k, v in FR.items() if set(_fields(k)) != set(_fields(v))]
    assert not bad, f"placeholders differ between English and French: {bad}"


def _fields(s: str) -> list[str]:
    import string
    return [f for _, f, _, _ in string.Formatter().parse(s) if f]


def dynamic_strings() -> set[str]:
    """Text kept in tables and passed to t() as a variable, so the scan above cannot see it."""
    from encryptra import app
    from encryptra.core import masking, pii
    from encryptra.ui import common, hide_page, keys_page, settings_dialog, tour
    out = {*masking.KINDS.values(), *settings_dialog.PLURAL.values(), *keys_page.TYPE_LABEL.values(),
           *(label for _, label in hide_page.ColumnsDialog.ROLES), common.TAGLINE, common.FILE_MANAGER,
           hide_page.KEEP_NOTE, hide_page.ASK_AI, hide_page.OPEN_FILTER, keys_page.KEY_FILTER, app.GUIDE,
           "Hide Details", "Restore Details", "Protect Files", "Safe Photos", "Keys",   # sidebar
           "&Undo", "&Redo", "Cu&t", "&Copy", "&Paste", "Select &All",                   # Edit menu
           "From your records", "Name after a title", "Possible name", "Common first name",
           *(p.label for p in pii.PATTERNS), *pii.SENSITIVE, *(label for label, _, _ in pii._CLUE_RX)}
    for title, text, _ in tour.STEPS:
        out |= {title, text}
    return out


def test_text_kept_in_tables_has_french():
    missing = sorted(s for s in dynamic_strings() if s not in FR)
    assert not missing, f"{len(missing)} strings without French:\n" + "\n".join(missing)
