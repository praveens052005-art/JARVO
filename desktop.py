"""Desktop-app features: settings window, tray icon, start with Windows."""
import os
import sys
from pathlib import Path

from dotenv import set_key
from core.ai_client import DEFAULT_MODEL
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import (
    QApplication, QDialog, QDialogButtonBox, QFormLayout, QLineEdit,
    QMenu, QSystemTrayIcon
)

ROOT = Path(__file__).resolve().parent
ENV_FILE = ROOT / ".env"
ICON_FILE = ROOT / "assets" / "jarvo.ico"
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
MOD_CTRL_ALT = 0x0002 | 0x0001
HOTKEY_ID = 1
WM_HOTKEY = 0x0312


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("JARVO Settings")
        self.setMinimumWidth(420)
        form = QFormLayout(self)
        self.key = QLineEdit(os.getenv("OPENAI_API_KEY", ""))
        self.key.setEchoMode(QLineEdit.Password)
        self.model = QLineEdit(os.getenv("OPENAI_MODEL", "").strip() or DEFAULT_MODEL)
        form.addRow("OpenAI API key", self.key)
        form.addRow("Model", self.model)
        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.save)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def save(self):
        if not self.model.text().strip():
            self.model.setText(DEFAULT_MODEL)
        ENV_FILE.touch(exist_ok=True)
        for name, field in (("OPENAI_API_KEY", self.key), ("OPENAI_MODEL", self.model)):
            value = field.text().strip()
            set_key(str(ENV_FILE), name, value)
            os.environ[name] = value
        self.accept()


def _startup_command():
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    return f'"{pythonw}" "{ROOT / "main.py"}" --tray'


def startup_enabled():
    if sys.platform != "win32":
        return False
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            winreg.QueryValueEx(key, "JARVO")
        return True
    except OSError:
        return False


def set_startup(enabled):
    if sys.platform != "win32":
        return
    import winreg
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            winreg.SetValueEx(key, "JARVO", 0, winreg.REG_SZ, _startup_command())
        elif startup_enabled():
            winreg.DeleteValue(key, "JARVO")


def setup_tray(window):
    window.setWindowIcon(QIcon(str(ICON_FILE)))
    if not QSystemTrayIcon.isSystemTrayAvailable():
        return None
    tray = QSystemTrayIcon(QIcon(str(ICON_FILE)), window)
    tray.setToolTip("JARVO (Ctrl+Alt+J)")
    menu = QMenu(window)
    menu.addAction("Open JARVO").triggered.connect(window.show_window)
    menu.addAction("Settings").triggered.connect(window.open_settings)
    startup = QAction("Start with Windows", menu, checkable=True)
    startup.setChecked(startup_enabled())
    startup.toggled.connect(set_startup)
    menu.addAction(startup)
    menu.addSeparator()
    menu.addAction("Quit").triggered.connect(QApplication.quit)
    tray.setContextMenu(menu)

    def clicked(reason):
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            window.show_window()

    tray.activated.connect(clicked)
    tray.show()
    return tray
