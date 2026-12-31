import os
import sys
from pathlib import Path

# pythonw.exe has no console, so send output to a log file. Without this,
# the first Whisper model download can crash while printing its progress.
if sys.stdout is None or sys.stderr is None:
    log = open(Path(__file__).with_name("jarvo.log"), "w", encoding="utf-8", buffering=1)
    sys.stdout = sys.stderr = log

from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import QApplication
from interface import JarvoWindow

APP_ID = "jarvo-single-instance"


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("JARVO")

    # If JARVO is already running, ask it to show itself and exit.
    probe = QLocalSocket()
    probe.connectToServer(APP_ID)
    if probe.waitForConnected(300):
        probe.disconnectFromServer()
        return

    window = JarvoWindow()
    QLocalServer.removeServer(APP_ID)
    server = QLocalServer()
    server.newConnection.connect(
        lambda: (server.nextPendingConnection().close(), window.show_window()))
    server.listen(APP_ID)

    app.setQuitOnLastWindowClosed(window.tray is None)
    if "--tray" not in sys.argv or window.tray is None:
        window.show()

    code = app.exec()
    if window._busy():
        os._exit(code)  # a reply is still running; don't wait for it
    sys.exit(code)


if __name__ == "__main__":
    main()
