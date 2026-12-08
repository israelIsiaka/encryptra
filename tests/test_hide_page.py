import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from pathlib import Path  # noqa: E402

from PySide6.QtWidgets import QApplication, QDialog, QFileDialog  # noqa: E402

from encryptra.core import documents  # noqa: E402
from encryptra.core.vault import Vault  # noqa: E402
from encryptra.ui import hide_page  # noqa: E402

app = QApplication.instance() or QApplication([])


def _page(tmp_path: Path) -> hide_page.HidePage:
    vault = Vault(tmp_path / "keys.vault")
    vault.create("long enough password")
    return hide_page.HidePage(vault)


def test_safe_file_is_saved_as_the_same_type(tmp_path: Path, monkeypatch):
    """Staff upload the safe file to their AI tool, so an Excel file must come back as Excel, Word as Word."""
    from docx import Document
    from openpyxl import Workbook, load_workbook
    xlsx = tmp_path / "register.xlsx"
    wb = Workbook()
    wb.active.append(["Full Name", "Phone", "Age"])
    wb.active.append(["Hadiza Ibrahim", "0803 555 1234", "36"])
    wb.save(xlsx)
    docx = tmp_path / "report.docx"
    doc = Document()
    doc.add_paragraph("Mrs Hadiza Ibrahim (0803 555 1234) needs water.")
    doc.save(str(docx))

    monkeypatch.setattr(hide_page.ColumnsDialog, "exec", lambda self: QDialog.DialogCode.Accepted)
    asked = []
    monkeypatch.setattr(QFileDialog, "getSaveFileName",
                        staticmethod(lambda parent, title, start, filt: (asked.append(start) or start, "")))
    page = _page(tmp_path)

    page.open_path(xlsx)
    assert page.save_btn.text() == "Save as Excel File…"
    page.save_safe()
    assert asked[-1].endswith("register (safe).xlsx")
    rows = list(load_workbook(tmp_path / "register (safe).xlsx").active.values)
    assert rows[0] == ("Full Name", "Phone", "Age") and "Hadiza" not in str(rows) and "0803" not in str(rows)

    page.open_path(docx)
    assert page.save_btn.text() == "Save as Word File…"
    page.save_safe()
    text = documents.read_docx_text(tmp_path / "report (safe).docx")
    assert "[PERSON_1]" in text and "Hadiza" not in text and "0803" not in text


def test_column_titles_are_not_listed_as_names(tmp_path: Path, monkeypatch):
    csv_file = tmp_path / "people.csv"
    csv_file.write_text("Full Name,Health Condition,Notes\nHadiza Ibrahim,Diabetes,visited by Amina Yusuf\n",
                        encoding="utf-8")
    monkeypatch.setattr(hide_page.ColumnsDialog, "exec", lambda self: QDialog.DialogCode.Accepted)
    page = _page(tmp_path)
    page.open_path(csv_file)
    found = {d.text for d in page.detections}
    assert "Full Name" not in found and "Health Condition" not in found
    assert {"Hadiza Ibrahim", "Amina Yusuf"} <= found


def test_ai_reply_files_are_restored_and_saved_as_the_same_type(tmp_path: Path, monkeypatch):
    """The AI hands back a Word or Excel file; restoring gives the same type with the real details in it."""
    from docx import Document
    from openpyxl import Workbook, load_workbook

    from encryptra.core.vault import KIND_MASK
    from encryptra.ui import restore_page
    vault = Vault(tmp_path / "keys.vault")
    vault.create("long enough password")
    vault.add(KIND_MASK, "register", mapping={"PERSON_1": "Hadiza Ibrahim", "PLACE_1": "Block C, Gusau"})
    xlsx = tmp_path / "reply.xlsx"
    wb = Workbook()
    wb.active.append(["Name", "Address", "Next step"])
    wb.active.append(["[PERSON_1]", "[PLACE_1]", "Visit [PERSON_1]"])
    wb.save(xlsx)
    docx = tmp_path / "letter.docx"
    doc = Document()
    doc.add_paragraph("Dear [PERSON_1], we will visit you at [PLACE_1].")
    doc.save(str(docx))
    monkeypatch.setattr(QFileDialog, "getSaveFileName", staticmethod(lambda parent, title, start, filt: (start, "")))
    page = restore_page.RestorePage(vault)
    page.reload_sessions()

    page.load_file([xlsx])
    page.do_restore()
    assert page.save_btn.text() == "Save as Excel File…"
    page.save()
    rows = list(load_workbook(tmp_path / "reply (restored).xlsx").active.values)
    assert rows[1] == ("Hadiza Ibrahim", "Block C, Gusau", "Visit Hadiza Ibrahim")   # the comma stays in its cell

    page.load_file([docx])
    page.do_restore()
    assert page.save_btn.text() == "Save as Word File…"
    page.save()
    assert documents.read_docx_text(tmp_path / "letter (restored).docx") == \
        "Dear Hadiza Ibrahim, we will visit you at Block C, Gusau."


def test_several_sheets_ask_which_one(tmp_path: Path, monkeypatch):
    """Staff must choose, not silently get the first sheet. Cancelling opens nothing."""
    from openpyxl import Workbook
    from PySide6.QtWidgets import QInputDialog
    xlsx = tmp_path / "book.xlsx"
    wb = Workbook()
    wb.active.append(["Full Name"])
    wb.active.append(["Hadiza Ibrahim"])
    wb.create_sheet("Staff").append(["Full Name"])
    wb["Staff"].append(["Musa Bello"])
    wb.save(xlsx)
    monkeypatch.setattr(hide_page.ColumnsDialog, "exec", lambda self: QDialog.DialogCode.Accepted)
    page = _page(tmp_path)

    monkeypatch.setattr(QInputDialog, "getItem", staticmethod(lambda *a, **k: ("", False)))
    page.open_path(xlsx)
    assert page.table is None

    monkeypatch.setattr(QInputDialog, "getItem", staticmethod(lambda *a, **k: ("Staff", True)))
    page.open_path(xlsx)
    assert page.table.rows == [["Musa Bello"]]


def test_pdf_round_trip_stays_pdf(tmp_path: Path, monkeypatch):
    """A PDF comes in, a safe PDF goes to the AI, and the AI's PDF comes back with the real details."""
    from encryptra.ui import restore_page
    original = tmp_path / "letter.pdf"
    documents.save_text_pdf(original, "Dear Mrs Hadiza Ibrahim,\nWe called 0803 555 1234 about the shelter.")
    monkeypatch.setattr(QFileDialog, "getSaveFileName", staticmethod(lambda parent, title, start, filt: (start, "")))
    page = _page(tmp_path)
    page.open_path(original)
    assert page.save_btn.text() == "Save as PDF File…"
    page.save_safe()
    page._remember()
    safe = documents.read_pdf_text(tmp_path / "letter (safe).pdf")
    assert "[PERSON_1]" in safe and "Hadiza" not in safe and "0803" not in safe

    back = restore_page.RestorePage(page.vault)
    back.reload_sessions()
    back.load_file([tmp_path / "letter (safe).pdf"])
    back.do_restore()
    assert back.save_btn.text() == "Save as PDF File…"
    back.save()
    restored = documents.read_pdf_text(tmp_path / "letter (safe) (restored).pdf")
    assert "Hadiza Ibrahim" in restored and "0803 555 1234" in restored


def test_new_password_can_be_shown_and_warns_it_cannot_be_reset(tmp_path: Path):
    from PySide6.QtWidgets import QLineEdit

    from encryptra.ui.lock_screen import LockScreen
    screen = LockScreen(Vault(tmp_path / "keys.vault"))
    assert not screen.warning.isHidden() and "cannot be reset" in screen.warning.text()
    screen.show_action.setChecked(True)
    assert screen.password.echoMode() == screen.confirm.echoMode() == QLineEdit.EchoMode.Normal
    screen.password.setText("long enough password")
    screen.confirm.setText("long enough password")
    screen.submit()
    assert screen.password.echoMode() == QLineEdit.EchoMode.Password   # hidden again for next time
    screen.reset()
    assert screen.warning.isHidden()   # the unlock screen does not repeat it



def test_selecting_text_brings_the_hide_button(tmp_path: Path, monkeypatch):
    from PySide6.QtGui import QTextCursor
    from PySide6.QtWidgets import QMenu
    page = _page(tmp_path)
    page.resize(900, 600)
    page.show()
    page.editor.setPlainText("Spoke to kemi about the rent.")
    page.refresh()
    assert page.float_btn.isHidden()

    cur = page.editor.textCursor()
    cur.setPosition(9)
    cur.setPosition(13, QTextCursor.MoveMode.KeepAnchor)   # "kemi"
    page.editor.setTextCursor(cur)
    assert page.float_btn.isVisible()

    class FirstChoice(QMenu):   # picks the first kind, Person, instead of waiting for a click
        def exec(self, *a):
            return self.actions()[0]
    monkeypatch.setattr(hide_page, "QMenu", FirstChoice)
    page.float_btn.click()
    assert "kemi" not in page.safe_text() and page.float_btn.isHidden()


def test_staff_are_told_to_keep_the_codes(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(QFileDialog, "getSaveFileName", staticmethod(lambda parent, title, start, filt: (start, "")))
    page = _page(tmp_path)
    page.editor.setPlainText("Mrs Hadiza Ibrahim called on 0803 555 1234.")
    page.refresh()
    page.copy_safe()
    assert hide_page.KEEP_NOTE in page.count_label.text()

    csv_file = tmp_path / "people.csv"
    csv_file.write_text("Full Name,Notes\nHadiza Ibrahim,needs water\n", encoding="utf-8")
    monkeypatch.setattr(hide_page.ColumnsDialog, "exec", lambda self: QDialog.DialogCode.Accepted)
    page.open_path(csv_file)
    page.save_safe()
    assert hide_page.ASK_AI in page.count_label.text()
