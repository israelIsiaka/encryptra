"""The first thing a new user sees: English or Français. Both are written in their own language."""
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout

from .. import i18n

# Shown before a language is chosen, so always in both.
TITLE = "Language / Langue"
HEADING = "<h3>Choose your language<br>Choisissez votre langue</h3>"
LATER = "You can change this later in Settings.<br>Vous pourrez la changer plus tard dans les Paramètres."


class LanguageDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(TITLE)
        title = QLabel(HEADING)
        self.english = QPushButton(i18n.LANGUAGES["en"])
        self.french = QPushButton(i18n.LANGUAGES["fr"])
        for button, code in ((self.english, "en"), (self.french, "fr")):
            button.setMinimumHeight(44)
            button.clicked.connect(lambda _=False, c=code: self.choose(c))
        buttons = QHBoxLayout()
        buttons.addWidget(self.english)
        buttons.addWidget(self.french)
        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(QLabel(LATER))
        layout.addLayout(buttons)
        self.choice = "en"

    def choose(self, code: str) -> None:
        self.choice = code
        self.accept()


def ask_language_if_needed() -> None:
    """Ask once, on first launch; afterwards use the saved choice. Closing the window means English."""
    if i18n.saved_language():
        i18n.load_saved_language()
        return
    dialog = LanguageDialog()
    dialog.exec()
    i18n.set_language(dialog.choice)
