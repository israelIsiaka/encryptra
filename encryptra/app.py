"""Main window, menus, auto-lock, and files opened from Finder / File Explorer."""

from __future__ import annotations

import getpass
import hashlib
import os
import sys
import traceback
from pathlib import Path

from PySide6.QtCore import QEvent, QObject, QRectF, QSettings, QSize, QStandardPaths, Qt, QTimer
from PySide6.QtGui import QAction, QIcon, QKeySequence, QPainter, QPen, QPixmap
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QListWidget,
    QMainWindow,
    QMenu,
    QMessageBox,
    QStackedWidget,
    QSystemTrayIcon,
    QTabWidget,
    QWidget,
)

from . import __version__, hotkeys
from .core import documents
from .core.vault import Vault
from .i18n import t
from .ui.common import APP_NAME, STORAGE_NAME, STYLE, TAGLINE
from .ui.hide_page import HidePage
from .ui.keys_page import KeysPage
from .ui.language_dialog import ask_language_if_needed
from .ui.lock_screen import LockScreen
from .ui.photos_page import PhotosPage
from .ui.protect_page import ProtectPage
from .ui.quick_popup import HIDE, RESTORE, QuickPopup
from .ui.restore_page import RestorePage
from .ui.settings_dialog import SettingsDialog, ShortcutsDialog
from .ui.tour import Tour, count_shown, due

RESOURCES = Path(__file__).parent / "resources"   # PyInstaller keeps this layout

GUIDE = """
<h3>Using Encryptra</h3>
<p><b>Hide details.</b> Paste a case note or open a Word, Excel, CSV or text file. Names, phone numbers,
places and ID numbers are highlighted and listed on the right. Untick anything that is safe, select missed
words and choose <i>Hide Selected Text</i>. Then choose <i>Copy Safe Version</i> and paste it into your AI tool.</p>
<p><b>Restore details.</b> Paste the AI's reply. Codes such as [PERSON_1] are replaced with the real details,
on this computer only.</p>
<p><b>Protect files.</b> Drop any file to encrypt it. PDFs can instead be locked with a password that opens in
any PDF reader. Drop a protected file to open it again. Each file gets its own key.</p>
<p><b>Safe photos.</b> Open a photo to remove the hidden details phones record, such as where it was taken. Drag
across faces, name tags or signs to blur them, then save a safe copy.</p>
<p><b>Shortcuts in other apps.</b> Copy text anywhere and press your Hide shortcut. A small window shows the
text. Choose <i>Hide Details</i>, check what was found, then choose <i>Copy Safe Version</i>.
Copy the AI's reply and press your Restore shortcut to fill the real
details back in. Choose the keys in Settings.</p>
<p><b>Keys.</b> Find any key by file name. To let a colleague open a file, send the file and, separately,
its key or password. Set a delete date so that a key is destroyed when it is no longer needed.</p>
<p><b>Keep your keys safe.</b> Back them up from Settings. Without your master password or a backup,
protected files cannot be opened.</p>
"""


class MainWindow(QMainWindow):
    def __init__(self, vault: Vault):
        super().__init__()
        self.vault = vault
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(880, 600)
        self.resize(1120, 740)

        self.lock_screen = LockScreen(vault)
        self.hide_page = HidePage(vault)
        self.restore_page = RestorePage(vault)
        self.protect_page = ProtectPage(vault)
        self.photos_page = PhotosPage()
        self.keys_page = KeysPage(vault)
        self.pages = [("Hide Details", self.hide_page), ("Restore Details", self.restore_page),
                      ("Protect Files", self.protect_page), ("Safe Photos", self.photos_page),
                      ("Keys", self.keys_page)]

        self.sidebar = QListWidget()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setAccessibleName(t("Sections"))
        self.stack = QStackedWidget()
        for title, page in self.pages:
            self.sidebar.addItem(t(title))
            # Not every style makes rows tall enough for the item padding in STYLE; without this the
            # highlight spills onto the next row (seen with Fusion, which Windows and Linux can use).
            self.sidebar.item(self.sidebar.count() - 1).setSizeHint(QSize(0, self.sidebar.fontMetrics().height() + 20))
            self.stack.addWidget(page)
        # Wide enough for the longest title in any language, plus the padding in STYLE.
        longest = max(self.sidebar.fontMetrics().horizontalAdvance(t(title)) for title, _ in self.pages)
        self.sidebar.setFixedWidth(max(190, longest + 52))
        self.sidebar.currentRowChanged.connect(self.stack.setCurrentIndex)

        work = QWidget()
        row = QHBoxLayout(work)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)
        row.addWidget(self.sidebar)
        row.addWidget(self.stack, 1)

        self.root = QStackedWidget()
        self.root.addWidget(self.lock_screen)
        self.root.addWidget(work)
        self.setCentralWidget(self.root)

        self.lock_screen.unlocked.connect(self.on_unlocked)
        self.hide_page.session_saved.connect(self.restore_page.reload_sessions)
        self.hide_page.session_saved.connect(self.keys_page.reload)
        for page in (self.protect_page, self.keys_page):
            page.keys_changed.connect(self.keys_page.reload)
            page.keys_changed.connect(self.restore_page.reload_sessions)

        # Shortcuts work from any app, even while the window is closed or the app is locked.
        self.popup = QuickPopup(vault)
        self.popup.unlocked.connect(self.on_unlocked)
        self.popup.saved.connect(self.restore_page.reload_sessions)
        self.popup.saved.connect(self.keys_page.reload)
        self.hotkeys = hotkeys.Hotkeys()
        self.tray: QSystemTrayIcon | None = None
        self.quitting = False
        self.toured = False   # the tour shows at most once per opening

        self.idle = QTimer(self, singleShot=True)
        self.idle.timeout.connect(lambda: self.lock(auto=True))
        self.pending: list[Path] = []
        self._build_menus()
        self._set_locked(True)
        self.warn_shortcuts(self.apply_shortcuts())

    # ---- menus (Apple HIG: every command is in the menu bar) ------------------
    def _action(self, text, slot, shortcut=None, role=None) -> QAction:
        a = QAction(text, self)
        a.triggered.connect(slot)
        if shortcut is not None:
            a.setShortcut(QKeySequence(shortcut))
        if role is not None:
            a.setMenuRole(role)
        return a

    def _build_menus(self) -> None:
        bar = self.menuBar()
        self.unlocked_actions: list[QAction] = []

        file_menu = bar.addMenu(t("&File"))
        open_a = self._action(t("&Open File to Hide Details…"), self.open_to_hide, QKeySequence.StandardKey.Open)
        protect_a = self._action(t("&Protect Files…"), self.choose_to_protect, QKeySequence("Ctrl+Shift+O"))
        save_a = self._action(t("&Save Safe File…"), self.hide_page.save_safe, QKeySequence.StandardKey.Save)
        settings_a = self._action(t("Se&ttings…"), self.open_settings, QKeySequence.StandardKey.Preferences,
                                  QAction.MenuRole.PreferencesRole)
        quit_a = self._action(t("&Quit") if sys.platform == "darwin" else t("E&xit"), QApplication.quit,
                              QKeySequence.StandardKey.Quit, QAction.MenuRole.QuitRole)
        for a in (open_a, protect_a, save_a):
            file_menu.addAction(a)
        file_menu.addSeparator()
        file_menu.addAction(settings_a)   # moved to the app menu on macOS automatically
        file_menu.addSeparator()
        file_menu.addAction(quit_a)
        self.unlocked_actions += [open_a, protect_a, save_a, settings_a]

        edit_menu = bar.addMenu(t("&Edit"))
        for item in (("&Undo", QKeySequence.StandardKey.Undo, "undo"),
                     ("&Redo", QKeySequence.StandardKey.Redo, "redo"), None,
                     ("Cu&t", QKeySequence.StandardKey.Cut, "cut"),
                     ("&Copy", QKeySequence.StandardKey.Copy, "copy"),
                     ("&Paste", QKeySequence.StandardKey.Paste, "paste"),
                     ("Select &All", QKeySequence.StandardKey.SelectAll, "selectAll")):
            if item is None:
                edit_menu.addSeparator()
                continue
            text, key, slot = item
            edit_menu.addAction(self._action(t(text), lambda _=False, s=slot: self._edit(s), key))

        view_menu = bar.addMenu(t("&View"))
        for i, (title, _) in enumerate(self.pages):
            a = self._action(t(title), lambda _=False, i=i: self.sidebar.setCurrentRow(i),
                             QKeySequence(f"Ctrl+{i + 1}"))
            view_menu.addAction(a)
            self.unlocked_actions.append(a)

        keys_menu = bar.addMenu(t("&Keys"))
        lock_a = self._action(t("&Lock Now"), lambda: self.lock(auto=False), QKeySequence("Ctrl+L"))
        import_a = self._action(t("&Import Key…"), self.keys_page.import_key)
        keys_menu.addAction(lock_a)
        keys_menu.addSeparator()
        keys_menu.addAction(import_a)
        keys_menu.addAction(self._action(t("&Back Up Keys…"), lambda: self.open_settings(tab=2)))
        self.unlocked_actions += [lock_a, import_a] + keys_menu.actions()[-1:]

        help_menu = bar.addMenu(t("&Help"))
        help_menu.addAction(self._action(t("{app} &Guide", app=APP_NAME), self.show_guide,
                                         QKeySequence.StandardKey.HelpContents))
        help_menu.addAction(self._action(t("Take the &Tour"), lambda: self.show_tour(offer_stop=False)))
        help_menu.addAction(self._action(t("&About {app}", app=APP_NAME), self.show_about,
                                         role=QAction.MenuRole.AboutRole))

    def _edit(self, slot: str) -> None:
        w = QApplication.focusWidget()
        if w is not None and hasattr(w, slot):
            getattr(w, slot)()

    # ---- lock --------------------------------------------------------------
    def _set_locked(self, locked: bool) -> None:
        self.root.setCurrentIndex(0 if locked else 1)
        for a in self.unlocked_actions:
            a.setEnabled(not locked)

    def on_unlocked(self) -> None:
        self._set_locked(False)
        # ponytail: expiry is checked at unlock only; auto-lock means the app is rarely open a whole day.
        gone = self.vault.purge_expired()
        if gone:
            names = ", ".join(gone[:5]) + (t(" and {n} more", n=len(gone) - 5) if len(gone) > 5 else "")
            self.keys_page.status.setText(t('Keys past their delete date were destroyed: {names}.', names=names))
        self.keys_page.reload()
        self.restore_page.reload_sessions()
        self.sidebar.setCurrentRow(0)
        self.touch()
        pending, self.pending = self.pending, []
        for path in pending:
            self.open_path(path)
        QTimer.singleShot(0, self.after_unlock)

    def after_unlock(self) -> None:
        if not self.toured and due():
            self.toured = True
            count_shown()
            self.show_tour()
        if self.hotkeys.supported and not hotkeys.offered():
            self.offer_shortcuts()

    def show_tour(self, offer_stop: bool = True) -> None:
        tour = Tour(self, offer_stop)
        tour.section.connect(lambda name: self.sidebar.setCurrentRow([title for title, _ in self.pages].index(name)))
        tour.exec()
        self.sidebar.setCurrentRow(0)

    def lock(self, auto: bool) -> None:
        if not self.vault.unlocked:
            return
        # Never lock under a running file job or an open dialog: both still need the keys.
        if self.protect_page.busy or QApplication.activeModalWidget() is not None:
            self.idle.start(60_000)
            if not auto:
                self.protect_page.status.setText(t("The app will lock when the current files are finished."))
            return
        for page in (self.hide_page, self.restore_page, self.protect_page, self.photos_page, self.keys_page):
            page.clear()
        self.popup.close()
        self.vault.lock()
        self.lock_screen.reset(t("Locked after a period of no activity. Open text was cleared for privacy.")
                               if auto else "")
        self._set_locked(True)

    def touch(self) -> None:
        if self.vault.unlocked:
            self.idle.start(self.vault.settings.lock_minutes * 60_000)

    # ---- actions ----------------------------------------------------------
    def open_to_hide(self) -> None:
        self.sidebar.setCurrentRow(0)
        self.hide_page.choose_file()

    def choose_to_protect(self) -> None:
        self.sidebar.setCurrentRow(2)
        self.protect_page.choose()

    def open_settings(self, tab: int = 0) -> None:
        dialog = SettingsDialog(self.vault, self)
        dialog.findChild(QTabWidget).setCurrentIndex(tab)
        self.hotkeys.clear()   # otherwise the shortcut boxes cannot record the keys in use
        dialog.exec()
        self.warn_shortcuts(self.apply_shortcuts())
        self.keys_page.reload()
        self.restore_page.reload_sessions()
        self.hide_page.refresh()
        self.touch()

    def open_path(self, path: Path) -> None:
        """A file opened from Finder / File Explorer, or passed on the command line."""
        if not self.vault.unlocked:
            self.pending.append(path)
            return
        # A PDF opened from outside most likely needs locking before it is sent, so it goes to Protect Files.
        if path.suffix.lower() in documents.SUPPORTED - documents.PDF_TYPES:
            self.sidebar.setCurrentRow(0)
            self.hide_page.open_path(path)
        else:
            self.sidebar.setCurrentRow(2)
            self.protect_page.add_files([path])
        self.raise_()
        self.activateWindow()

    # ---- shortcuts in other apps ----------------------------------------------------
    def offer_shortcuts(self) -> None:
        if ShortcutsDialog(self).exec():
            self.warn_shortcuts(self.apply_shortcuts())

    def apply_shortcuts(self) -> list[str]:
        """Register the saved shortcuts. Returns what could not be registered."""
        self.hotkeys.clear()
        problems, on = [], {}
        if not self.hotkeys.supported:
            return problems
        for action, seq in hotkeys.saved().items():
            if seq.isEmpty():
                continue
            try:
                self.hotkeys.register(seq, lambda a=action: self.popup.start(a))
                on[action] = hotkeys.label(seq)
            except hotkeys.ShortcutError as exc:
                problems.append(str(exc))
        self._show_tray(on)
        return problems

    def warn_shortcuts(self, problems: list[str]) -> None:
        if problems:
            QMessageBox.warning(self, t("Shortcut Not Available"),
                                "\n\n".join(problems) + "\n\n" + t("Choose another one in Settings › Shortcuts."))

    def _show_tray(self, on: dict[str, str]) -> None:
        """While shortcuts are on, the app keeps running in the menu bar or notification area."""
        QApplication.setQuitOnLastWindowClosed(not on)
        if not on or not QSystemTrayIcon.isSystemTrayAvailable():
            if self.tray:
                self.tray.hide()
            return
        if self.tray is None:
            self.tray = QSystemTrayIcon(tray_icon(), self)
            self.tray.setToolTip(APP_NAME)
            self.tray.activated.connect(
                lambda reason: self.show_window() if reason == QSystemTrayIcon.ActivationReason.Trigger
                and sys.platform != "darwin" else None)
            self.tray.setContextMenu(QMenu(self))
        menu = self.tray.contextMenu()
        menu.clear()
        for action, title in ((HIDE, t("Hide Copied Text")), (RESTORE, t("Restore Copied Text"))):
            a = menu.addAction(f"{title}    {on[action]}" if action in on else title)
            a.triggered.connect(lambda _=False, m=action: self.popup.start(m))
        menu.addSeparator()
        menu.addAction(t("Open {app}", app=APP_NAME)).triggered.connect(self.show_window)
        menu.addAction(t("Lock Now")).triggered.connect(lambda: self.lock(auto=False))
        menu.addSeparator()
        menu.addAction(t("Quit") if sys.platform == "darwin" else t("Exit")).triggered.connect(QApplication.quit)
        self.tray.show()

    def show_window(self) -> None:
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def show_guide(self) -> None:
        box = QMessageBox(self)
        box.setWindowTitle(t("{app} Guide", app=APP_NAME))
        box.setTextFormat(Qt.TextFormat.RichText)
        box.setText(t(GUIDE))
        box.exec()

    def show_about(self) -> None:
        QMessageBox.about(self, t("About {app}", app=APP_NAME),
                          t("<h3>{app}</h3><p>{tagline}</p><p>Version {version}</p>"
                              "<p>Hide personal details before using AI tools, and protect files with "
                              "their own keys. Everything happens on this computer.</p>"
                              "<p>Free for everyone, including non-profit organisations. Open source under the "
                              "GNU General Public License v3.<br>© 2026 Israel Isiaka</p>",
                            app=APP_NAME, tagline=t(TAGLINE), version=__version__))

    def closeEvent(self, event) -> None:
        if self.tray is not None and self.tray.isVisible() and not self.quitting:
            # Closing the window keeps the shortcuts working; Quit in the menu ends the app.
            event.ignore()
            self.hide()
            prefs = QSettings()
            if not prefs.value("shortcuts/told", False, type=bool):
                prefs.setValue("shortcuts/told", True)
                where = t("menu bar") if sys.platform == "darwin" else t("notification area")
                self.tray.showMessage(APP_NAME, t("Still running in the {where} so your shortcuts keep working. "
                                                  "Choose Quit there to close it fully.", where=where))
            return
        if self.vault.unlocked and self.hide_page.has_work():
            answer = QMessageBox.question(self, t("Quit {app}?", app=APP_NAME),
                                          t("The text in Hide Details will be cleared. Copied or saved safe "
                                          "versions can still be restored later."))
            if answer != QMessageBox.StandardButton.Yes:
                self.quitting = False
                event.ignore()
                return
        event.accept()


class Application(QApplication):
    """Receives files opened from Finder (macOS sends them as events, not arguments)."""

    def __init__(self, argv):
        super().__init__(argv)
        self.window: MainWindow | None = None
        self.pending: list[Path] = []   # files opened while the language question is still open

    def event(self, e) -> bool:
        if e.type() == QEvent.Type.FileOpen:
            if self.window is None:
                self.pending.append(Path(e.file()))
            else:
                self.window.open_path(Path(e.file()))
            return True
        if e.type() == QEvent.Type.Quit and self.window is not None:
            self.window.quitting = True   # Quit from a menu or the Dock really quits, even with the tray icon
        return super().event(e)


def tray_icon() -> QIcon:
    if sys.platform != "darwin":
        return QIcon(str(RESOURCES / "icon.png"))
    # macOS menu bar icons are one-colour templates that the system tints for light and dark menu bars.
    pm = QPixmap(36, 36)
    pm.setDevicePixelRatio(2)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(QPen(Qt.GlobalColor.black, 1.8))
    p.drawArc(QRectF(5.5, 2.5, 7, 9), 0, 180 * 16)
    p.drawLine(5.5, 7, 5.5, 8.5)
    p.drawLine(12.5, 7, 12.5, 8.5)
    p.setBrush(Qt.GlobalColor.black)
    p.drawRoundedRect(QRectF(3.5, 8, 11, 8), 1.5, 1.5)
    p.end()
    icon = QIcon(pm)
    icon.setIsMask(True)
    return icon


class ActivityWatcher(QObject):
    def __init__(self, window: MainWindow):
        super().__init__(window)
        self.window = window

    def eventFilter(self, obj, event) -> bool:
        if event.type() in (QEvent.Type.KeyPress, QEvent.Type.MouseButtonPress, QEvent.Type.Wheel):
            self.window.touch()
        return False


# ---- one running copy per user ------------------------------------------------------
# Two copies would each keep their own list of keys and overwrite each other's saves.
SERVER_NAME = "encryptra-" + hashlib.sha256(getpass.getuser().encode()).hexdigest()[:16]


def server_name() -> str:
    """Where copies of the app find each other.

    On Linux a bare name becomes a socket in /tmp, which every user shares: another user could create it
    first, so this app would hand its files to them and quit. The runtime folder belongs to this user only.
    macOS and Windows already keep local sockets per user.
    """
    if sys.platform.startswith("linux"):
        run = QStandardPaths.writableLocation(QStandardPaths.StandardLocation.RuntimeLocation)
        if not run:   # Qt refuses a runtime folder someone else created; use one in our own home instead
            own = Path.home() / ".cache" / "encryptra"
            own.mkdir(parents=True, exist_ok=True)
            own.chmod(0o700)
            run = str(own)
        return str(Path(run) / "encryptra.sock")
    return SERVER_NAME


QUICK_FLAGS = {"--hide": HIDE, "--restore": RESTORE}   # Linux: system shortcuts run `encryptra --hide`


def parse_args(args: list[str]) -> tuple[list[str], str | None]:
    """The files to open, and the pop-up to show (HIDE, RESTORE or None)."""
    mode = next((QUICK_FLAGS[a] for a in args if a in QUICK_FLAGS), None)
    return [a for a in args if a not in QUICK_FLAGS and Path(a).is_file()], mode


def hand_over_to_running_copy(paths: list[str], mode: str | None = None) -> bool:
    """If the app is already open, send it the files to open (or the pop-up to show) and return True."""
    sock = QLocalSocket()
    sock.connectToServer(server_name())
    if not sock.waitForConnected(500):
        return False
    sock.write(("\n".join(paths + ([f"@{mode}"] if mode else [])) + "\n").encode("utf-8"))
    while sock.bytesToWrite() and sock.waitForBytesWritten(1000):
        pass
    sock.disconnectFromServer()
    if sock.state() != QLocalSocket.LocalSocketState.UnconnectedState:
        sock.waitForDisconnected(1000)   # leaving earlier can drop what was sent
    return True


def listen_for_other_copies(app: Application) -> QLocalServer:
    server = QLocalServer(app)
    server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)   # same user only
    name = server_name()
    QLocalServer.removeServer(name)    # clears a stale socket left by a crash
    server.listen(name)

    def accept() -> None:
        sock = server.nextPendingConnection()
        buffer = bytearray()

        def finish() -> None:
            buffer.extend(bytes(sock.readAll()))   # Windows can report the end before the last of the data
            sock.deleteLater()
            lines = bytes(buffer).decode("utf-8", "replace").splitlines()
            files = [Path(line) for line in lines if line.strip() and Path(line).is_file()]
            window = app.window
            if window is None:   # still asking for the language: keep the files, and show the question again
                app.pending += files
                if dialog := QApplication.activeModalWidget():
                    dialog.raise_()
                    dialog.activateWindow()
                return
            mode = next((m for m in (HIDE, RESTORE) if f"@{m}" in lines), None)
            if mode:
                window.popup.start(mode)
                return
            for path in files:
                window.open_path(path)
            window.showNormal()
            window.raise_()
            window.activateWindow()
        sock.readyRead.connect(lambda: buffer.extend(bytes(sock.readAll())))
        sock.disconnected.connect(finish)
        if sock.state() == QLocalSocket.LocalSocketState.UnconnectedState:   # the sender has already gone
            finish()
    server.newConnection.connect(accept)
    return server


def report_unexpected_error(exc_type, exc, tb) -> None:
    traceback.print_exception(exc_type, exc, tb)
    if QApplication.instance() is not None:
        QMessageBox.critical(None, t("Something Went Wrong"),
                             t("The last action did not finish.\n\n{exc}\n\nYour saved keys are not affected. If "
                               "this keeps happening, restart the app.", exc=exc))


def vault_path() -> Path:
    # Qt's folder is <root>/<organisation>/<app>; the keys live in <root>/Encryptra.
    root = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation)).parent.parent
    return root / STORAGE_NAME / "keys.vault"


def main() -> int:
    QApplication.setApplicationName(STORAGE_NAME)
    QApplication.setApplicationDisplayName(APP_NAME)
    QApplication.setOrganizationName(STORAGE_NAME)
    QApplication.setApplicationVersion(__version__)
    if sys.platform.startswith("linux") and "QT_QPA_PLATFORM" not in os.environ and os.environ.get("DISPLAY"):
        # Wayland stops apps raising their own windows and reading the clipboard from the background,
        # which the shortcut pop-up needs. Through XWayland both work.
        os.environ["QT_QPA_PLATFORM"] = "xcb;wayland"   # Wayland if the X libraries are missing
    app = Application(sys.argv)
    # Windows and Linux pass opened files as arguments; macOS turns them into FileOpen events (handled above).
    paths, mode = parse_args(sys.argv[1:])
    if sys.platform == "darwin":
        paths = []
    if hand_over_to_running_copy(paths, mode):
        return 0
    sys.excepthook = report_unexpected_error
    icon = RESOURCES / "icon.png"
    if icon.exists():
        app.setWindowIcon(QIcon(str(icon)))
    app.setStyleSheet(STYLE)

    listen_for_other_copies(app)   # before the question: a second copy started meanwhile must find this one
    ask_language_if_needed()
    window = MainWindow(Vault(vault_path()))
    app.window = window
    app.installEventFilter(ActivityWatcher(window))
    for path in [*map(Path, paths), *app.pending]:
        window.open_path(path)
    if sys.platform == "darwin":
        # Clicking the Dock icon brings back a window closed while shortcuts kept the app running.
        app.applicationStateChanged.connect(
            lambda state: window.show_window() if state == Qt.ApplicationState.ApplicationActive
            and window.isHidden() and not window.popup.isVisible() else None)
    window.show()
    if mode:
        QTimer.singleShot(0, lambda: window.popup.start(mode))
    return app.exec()
