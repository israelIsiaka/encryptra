import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from pathlib import Path  # noqa: E402

from PySide6.QtWidgets import QApplication, QInputDialog  # noqa: E402

from encryptra.core.vault import Vault  # noqa: E402
from encryptra.ui.lock_screen import LockScreen  # noqa: E402

app = QApplication.instance() or QApplication([])


def test_start_again_needs_the_exact_words(tmp_path: Path, monkeypatch):
    vault = Vault(tmp_path / "keys.vault")
    vault.create("correct horse battery")
    screen = LockScreen(Vault(vault.path))
    assert not screen.forgot.isHidden()

    monkeypatch.setattr(QInputDialog, "getText", staticmethod(lambda *a, **k: ("start", True)))
    screen.start_again()
    assert vault.path.exists()

    monkeypatch.setattr(QInputDialog, "getText", staticmethod(lambda *a, **k: ("START AGAIN", True)))
    screen.start_again()
    assert not vault.path.exists() and not vault.path.with_suffix(".previous").exists()
    assert screen.title.text().startswith("Welcome") and screen.forgot.isHidden()
