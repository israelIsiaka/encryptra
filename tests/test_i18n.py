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
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and _name(node) in SINKS | {"t"}:
                args = [*node.args, *(k.value for k in node.keywords)]
                for arg in args[1:] if _name(node) == "t" else args:   # t()'s fill-in values are shown too
                    if _english(arg):
                        misses.append(f"{path.name}:{arg.lineno} {ast.unparse(arg)[:70]}")
    assert not misses, f"{len(misses)} strings not passed through t():\n" + "\n".join(misses)


def test_every_translated_string_has_french():
    keys = set()
    for path in [*UI_FILES, *SOURCE.glob("core/*.py")]:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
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
           *(label for _, label in hide_page.ColumnsDialog.ROLES), common.TAGLINE,
           *common.FILE_MANAGERS.values(),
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


def test_saved_files_get_french_names(tmp_path):
    from pypdf import PdfWriter
    from PySide6.QtGui import QImage

    from encryptra.core import pdflock, photos

    src = tmp_path / "lettre.pdf"
    writer = PdfWriter()
    writer.add_blank_page(100, 100)
    writer.write(src)
    QImage(20, 20, QImage.Format.Format_RGB32).save(str(tmp_path / "photo.jpg"))
    in_english = pdflock.lock_pdf(src, tmp_path, "mot de passe")
    i18n.set_language("fr", save=False)
    try:
        locked = pdflock.lock_pdf(src, tmp_path, "mot de passe")
        names = [locked.name, pdflock.unlock_pdf(locked, tmp_path, ["mot de passe"]).name,
                 photos.save_safe_copy(tmp_path / "photo.jpg", tmp_path, []).name]
        assert names == ["lettre (verrouillé).pdf", "lettre (déverrouillé).pdf", "photo (sécurisé).jpg"]
        # A file locked while the app was in English loses its suffix too.
        assert pdflock.unlock_pdf(in_english, tmp_path, ["mot de passe"]).stem.startswith("lettre (déverrouillé)")
    finally:
        i18n.set_language("en", save=False)


def test_note_for_the_ai_is_french_and_removed_on_restore():
    from encryptra.core.masking import AI_NOTE, restore, with_note

    i18n.set_language("fr", save=False)
    try:
        safe = with_note("[PERSON_1] est arrivée.")
        assert safe.startswith("Note pour l'IA")
        assert restore(safe, {"PERSON_1": "Awa"}) == ("Awa est arrivée.", 1)
        assert restore(f"{AI_NOTE}\n\n[PERSON_1]", {"PERSON_1": "Awa"}) == ("Awa", 1)
    finally:
        i18n.set_language("en", save=False)


def test_sidebar_fits_its_longest_title(tmp_path):
    from encryptra.app import MainWindow
    from encryptra.core.vault import Vault

    for code in i18n.LANGUAGES:
        i18n.set_language(code, save=False)
        try:
            bar = MainWindow(Vault(tmp_path / "keys.vault")).sidebar
            widest = max(bar.fontMetrics().horizontalAdvance(bar.item(i).text()) for i in range(bar.count()))
            assert bar.width() >= widest + 40, code
        finally:
            i18n.set_language("en", save=False)


def test_photo_message_is_all_french(tmp_path):
    from PySide6.QtCore import QRect
    from PySide6.QtGui import QImage

    from encryptra.ui.photos_page import PhotosPage

    QImage(50, 50, QImage.Format.Format_RGB32).save(str(tmp_path / "p.jpg"))
    i18n.set_language("fr", save=False)
    try:
        page = PhotosPage()
        page.open_path(tmp_path / "p.jpg")
        page.canvas.areas = [QRect(0, 0, 9, 9), QRect(20, 20, 9, 9)]
        page.save()
        assert page.status.text() == "p (sécurisé).jpg enregistré : informations cachées retirées, 2 zones floutées."
    finally:
        i18n.set_language("en", save=False)


def test_french_note_is_removed_after_an_ai_retypes_its_punctuation():
    from encryptra.core.masking import AI_NOTE, restore

    note = FR[AI_NOTE]
    for changed in (note.replace("'", "’"), note.replace(" :", "\u00a0:"), note.replace(" :", ":"),
                    note.replace(". ", ".\n")):
        assert restore(f"{changed}\n\n[PERSON_1]", {"PERSON_1": "Awa"}) == ("Awa", 1)
