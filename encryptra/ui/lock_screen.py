"""First run: create a master password. Every run: unlock with it."""

from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QAction, QFont, QIcon, QPainter, QPainterPath, QPalette, QPen, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QInputDialog,
    QLabel,
    QLineEdit,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from ..core.vault import MIN_PASSWORD, Vault, VaultError, WrongPassword
from ..i18n import t
from .common import APP_NAME, TAGLINE, error_label, hint, primary


def _eye_icon(color, crossed: bool) -> QIcon:
    """An eye, or a crossed-out eye. Drawn here because Qt has no eye icon on Windows or macOS."""
    pm = QPixmap(64, 64)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(QPen(color, 4.5))
    eye = QPainterPath(QPointF(6, 32))
    eye.quadTo(32, 6, 58, 32)
    eye.quadTo(32, 58, 6, 32)
    p.drawPath(eye)
    p.drawEllipse(QRectF(23, 23, 18, 18))
    if crossed:
        p.drawLine(QPointF(12, 54), QPointF(52, 10))
    p.end()
    return QIcon(pm)


class LockScreen(QWidget):
    unlocked = Signal()

    def __init__(self, vault: Vault, parent=None):
        super().__init__(parent)
        self.vault = vault
        # Scrolls on a short window, so the password warning is never cut off.
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        QVBoxLayout(self).addWidget(scroll)
        page = QWidget()
        scroll.setWidget(page)
        outer = QVBoxLayout(page)
        outer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card = QWidget()
        card.setFixedWidth(440)
        lay = QVBoxLayout(card)
        lay.setSpacing(10)

        self.title = QLabel()
        f = self.title.font()
        f.setPointSizeF(f.pointSizeF() * 1.6)
        f.setWeight(QFont.Weight.DemiBold)
        self.title.setFont(f)
        self.body = hint("")
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setAccessibleName(t("Master password"))
        self.confirm = QLineEdit()
        self.confirm.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm.setAccessibleName(t("Repeat master password"))
        color = self.palette().color(QPalette.ColorRole.PlaceholderText)
        self._eyes = (_eye_icon(color, False), _eye_icon(color, True))
        self.show_action = QAction(self._eyes[0], t("Show password"), self)
        self.show_action.setCheckable(True)
        self.show_action.toggled.connect(self._show_password)
        self.password.addAction(self.show_action, QLineEdit.ActionPosition.TrailingPosition)
        form = QVBoxLayout()
        form.setSpacing(4)
        form.addWidget(QLabel(t("Master password")))
        form.addWidget(self.password)
        form.addSpacing(6)
        self.confirm_label = QLabel(t("Repeat password"))
        form.addWidget(self.confirm_label)
        form.addWidget(self.confirm)
        self.error = error_label()
        self.button = primary(QPushButton())
        self.note = hint("")
        self.forgot = QLabel(t('<a href="#">Forgot your password? Start again</a>'))
        self.forgot.linkActivated.connect(self.start_again)
        self.warning = QLabel(
            t("<b>Save this password somewhere safe before you continue.</b> Use a password manager, or write it "
            "down and keep it locked away. It cannot be reset or recovered: the app works fully offline, so there "
            "is no account, email or helpdesk that can get it back. If it is lost, every file and text it protects "
            "can never be opened again. You can change it later in Settings, but only by entering this one."))
        self.warning.setTextFormat(Qt.TextFormat.RichText)
        self.warning.setWordWrap(True)
        red = "#ff8a80" if self.palette().color(QPalette.ColorRole.Window).lightness() < 128 else "#b3261e"  # error red
        self.warning.setStyleSheet(f"color: {red}; border: 2px solid {red}; border-radius: 6px; padding: 8px;")

        lay.addWidget(self.title)
        lay.addWidget(self.body)
        lay.addSpacing(6)
        lay.addLayout(form)
        lay.addWidget(self.warning)
        lay.addWidget(self.error)
        lay.addWidget(self.button, 0, Qt.AlignmentFlag.AlignRight)
        lay.addSpacing(10)
        lay.addWidget(self.note)
        lay.addWidget(self.forgot)
        outer.addWidget(card)
        # Layouts ignore wrapped text's height, so the warning would be squeezed instead of the page scrolling.
        m = lay.contentsMargins()
        self.warning.setMinimumHeight(self.warning.heightForWidth(card.width() - m.left() - m.right()))

        self.button.clicked.connect(self.submit)
        self.password.returnPressed.connect(self.submit)
        self.confirm.returnPressed.connect(self.submit)
        self.reset()

    def reset(self, message: str = "") -> None:
        first = not self.vault.exists()
        self.title.setText(t("Welcome to {app}", app=APP_NAME) if first else t("Unlock"))
        self.body.setText(
            t(TAGLINE) + "\n\n" + t("Create a master password. "
                                     "It locks the keys for every file you protect and every text you hide.")
            if first else t("Enter your master password to open your keys."))
        self.confirm.setVisible(first)
        self.confirm_label.setVisible(first)
        self.warning.setVisible(first)
        self.forgot.setVisible(not first)
        self.button.setText(t("Create Password") if first else t("Unlock"))
        self.note.setText(
            t("Use at least {count} characters. A short sentence is easy to remember and hard to guess.",
              count=MIN_PASSWORD)
            if first else message)
        self.show_action.setChecked(False)
        self.password.clear()
        self.confirm.clear()
        self.error.clear()
        self.password.setFocus()

    def _show_password(self, shown: bool) -> None:
        mode = QLineEdit.EchoMode.Normal if shown else QLineEdit.EchoMode.Password
        self.password.setEchoMode(mode)
        self.confirm.setEchoMode(mode)
        self.show_action.setIcon(self._eyes[shown])
        self.show_action.setText(t("Hide password") if shown else t("Show password"))

    def start_again(self) -> None:
        """A forgotten password cannot be recovered, so the only way on is a new, empty key store."""
        typed, ok = QInputDialog.getText(
            self, t("Start Again"),
            t("This deletes your keys for good. Every file you protected and every text you hid can never be "
            "opened or restored again, even if you remember the password later.\n\n"
            "Type {phrase} to delete everything and create a new password.", phrase=t("START AGAIN")))
        if not ok or typed.strip().upper() != t("START AGAIN"):
            return
        for path in (self.vault.path, self.vault.path.with_suffix(".previous")):
            path.unlink(missing_ok=True)
        self.reset()

    def submit(self) -> None:
        password = self.password.text()
        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            if not self.vault.exists():
                if password != self.confirm.text():
                    self.error.setText(t("The two passwords are different."))
                    return
                self.vault.create(password)
            else:
                self.vault.unlock(password)
        except (WrongPassword, VaultError) as exc:
            self.error.setText(str(exc))
            self.password.selectAll()
            self.password.setFocus()
            return
        finally:
            QApplication.restoreOverrideCursor()
        self.show_action.setChecked(False)
        self.password.clear()
        self.confirm.clear()
        self.unlocked.emit()
