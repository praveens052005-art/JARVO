import ctypes
import sys
from ctypes import wintypes

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTextEdit, QLineEdit, QPushButton, QFrame
)
from core.ai_client import JarvoAI

from desktop import SettingsDialog, setup_tray, MOD_CTRL_ALT, HOTKEY_ID, WM_HOTKEY

class ReplyWorker(QThread):
    finished_reply = Signal(str)
    failed = Signal(str)

    def __init__(self, ai, history, message):
        super().__init__()
        self.ai = ai
        self.history = history
        self.message = message

    def run(self):
        try:
            reply = self.ai.reply(self.history, self.message)
            self.finished_reply.emit(reply)
        except Exception as exc:
            self.failed.emit(str(exc))

class VoiceWorker(QThread):
    progress = Signal(str)
    transcript = Signal(str)
    reply_ready = Signal(str)
    playback_failed = Signal()
    failed = Signal(str)

    def __init__(self, ai, history):
        super().__init__()
        self.ai = ai
        self.history = history

    def run(self):
        try:
            from core.voice_service import listen, speak
            transcript = listen(self.progress.emit)
            self.transcript.emit(transcript)
            self.progress.emit("JARVO IS THINKING...")
            reply = self.ai.reply(self.history, transcript)
            self.reply_ready.emit(reply)
            self.progress.emit("SPEAKING...")
            try:
                speak(reply)
            except Exception:
                self.playback_failed.emit()
        except Exception as exc:
            self.failed.emit(str(exc))

class JarvoWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("JARVO | Personal AI Assistant")
        self.resize(1000, 720)
        self.ai = JarvoAI()
        self.history = []
        self.worker = None
        self.voice_worker = None
        self._build_ui()
        self.tray = setup_tray(self)
        self._register_hotkey()
        self._append_message("JARVO", "Vanakkam! I'm JARVO. Type a message or use the voice button.")
        self._restore_controls()

    def _build_ui(self):
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #090d16; color: #e8eefc; }
            QLabel#brand { color: #76c7ff; font-size: 28px; font-weight: 700; letter-spacing: 4px; }
            QLabel#sub { color: #8291aa; font-size: 11px; }
            QLabel#status { color: #8aa2bd; font-size: 11px; }
            QTextEdit#chat { background: #101827; border: 1px solid #22334c; border-radius: 14px;
                             padding: 16px; color: #e8eefc; font-size: 14px; }
            QLineEdit { background: #111c2c; border: 1px solid #2b4564; border-radius: 12px;
                        padding: 13px; color: white; font-size: 14px; }
            QPushButton { background: #1677b9; border: 0; border-radius: 11px; padding: 12px 18px;
                          color: white; font-weight: 600; }
            QPushButton:hover { background: #218fd5; }
            QPushButton:disabled { background: #34485d; color: #9baabd; }
            QPushButton#voice { background: #246b52; }
            QPushButton#voice:hover { background: #2d8968; }
            QFrame#top { background: #0c1422; border: 1px solid #1c2c42; border-radius: 14px; }
        """)
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(24, 20, 24, 22)
        layout.setSpacing(14)

        top = QFrame()
        top.setObjectName("top")
        top_layout = QHBoxLayout(top)
        brand_col = QVBoxLayout()
        brand = QLabel("J A R V O")
        brand.setObjectName("brand")
        sub = QLabel("YOUR PERSONAL AI DESKTOP ASSISTANT")
        sub.setObjectName("sub")
        brand_col.addWidget(brand)
        brand_col.addWidget(sub)
        top_layout.addLayout(brand_col)
        top_layout.addStretch()
        self.status_label = QLabel("PHASE 2 · TEXT + VOICE")
        self.status_label.setObjectName("status")
        top_layout.addWidget(self.status_label, alignment=Qt.AlignRight | Qt.AlignVCenter)
        settings_button = QPushButton("Settings")
        settings_button.clicked.connect(self.open_settings)
        top_layout.addWidget(settings_button)
        layout.addWidget(top)

        self.chat = QTextEdit()
        self.chat.setObjectName("chat")
        self.chat.setReadOnly(True)
        layout.addWidget(self.chat, 1)

        bottom = QHBoxLayout()
        self.input = QLineEdit()
        self.input.setPlaceholderText("Message JARVO...  (Enter to send)")
        self.input.returnPressed.connect(self.send_message)
        self.send_button = QPushButton("Send")
        self.send_button.clicked.connect(self.send_message)
        self.voice_button = QPushButton("🎙 Record 6 seconds")
        self.voice_button.setObjectName("voice")
        self.voice_button.setToolTip("Click once, then speak for up to six seconds.")
        self.voice_button.clicked.connect(self.start_voice)
        bottom.addWidget(self.input, 1)
        bottom.addWidget(self.send_button)
        bottom.addWidget(self.voice_button)
        layout.addLayout(bottom)

        foot = QLabel("Record captures six seconds. Speech is transcribed on this PC. Chat text goes to OpenAI when configured. Voice replies use Microsoft Edge speech, with Windows speech as a fallback.")
        foot.setObjectName("sub")
        foot.setWordWrap(True)
        layout.addWidget(foot)

    def _append_message(self, speaker, message):
        safe = (message.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                .replace("\n", "<br>"))
        color = "#76c7ff" if speaker == "JARVO" else "#b6e3a8"
        self.chat.append(
            f'<p style="margin:12px 0 4px 0;color:{color};font-weight:700;">{speaker}</p>'
            f'<p style="margin:0 0 12px 0;line-height:1.5;">{safe}</p>'
        )

    def show_window(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()
        self.input.setFocus()

    def open_settings(self):
        if self._busy():
            return
        if SettingsDialog(self).exec():
            self.ai = JarvoAI()
            self._restore_controls()

    def _register_hotkey(self):
        if sys.platform != "win32":
            return
        ok = ctypes.windll.user32.RegisterHotKey(
            wintypes.HWND(int(self.winId())), HOTKEY_ID, MOD_CTRL_ALT, ord("J"))
        if not ok:
            self._append_message("JARVO", "Ctrl+Alt+J is used by another app. Use the tray icon instead.")

    def nativeEvent(self, event_type, message):
        if sys.platform == "win32" and event_type == b"windows_generic_MSG":
            msg = wintypes.MSG.from_address(int(message))
            if msg.message == WM_HOTKEY and msg.wParam == HOTKEY_ID:
                self.show_window()
                return True, 0
        return super().nativeEvent(event_type, message)

    def closeEvent(self, event):
        if self.tray:
            event.ignore()
            self.hide()
        else:
            event.accept()

    def send_message(self):
        message = self.input.text().strip()
        if not message or self._busy():
            return
        self.input.clear()
        self._append_message("YOU", message)
        self.history.append({"role": "user", "content": message})
        self._set_busy(True, "JARVO IS THINKING...")
        self.worker = ReplyWorker(self.ai, self.history[:-1], message)
        self.worker.finished_reply.connect(self.on_reply)
        self.worker.failed.connect(self.on_error)
        self.worker.finished.connect(self._restore_controls)
        self.worker.start()

    def start_voice(self):
        if self._busy():
            return
        self._set_busy(True, "PREPARING VOICE...")
        self.voice_button.setText("Please wait...")
        self.voice_worker = VoiceWorker(self.ai, list(self.history))
        self.voice_worker.progress.connect(self.on_progress)
        self.voice_worker.transcript.connect(self.on_transcript)
        self.voice_worker.reply_ready.connect(self.on_reply)
        self.voice_worker.playback_failed.connect(self.on_playback_failed)
        self.voice_worker.failed.connect(self.on_error)
        self.voice_worker.finished.connect(self._restore_controls)
        self.voice_worker.start()

    def on_progress(self, status):
        self.status_label.setText(status)
        self.voice_button.setText("🎙 Recording..." if status.startswith("LISTENING") else "Please wait...")

    def on_playback_failed(self):
        self._append_message("JARVO", "I couldn't play the audio. You can read the reply above.")

    def on_transcript(self, transcript):
        self._append_message("YOU · VOICE", transcript)
        self.history.append({"role": "user", "content": transcript})

    def on_reply(self, reply):
        self._append_message("JARVO", reply)
        self.history.append({"role": "assistant", "content": reply})

    def on_error(self, error):
        self._append_message("JARVO", "I couldn't complete that request. " + error)

    def _busy(self):
        return ((self.worker and self.worker.isRunning()) or
                (self.voice_worker and self.voice_worker.isRunning()))

    def _set_busy(self, busy, status):
        self.send_button.setEnabled(not busy)
        self.voice_button.setEnabled(not busy)
        self.input.setEnabled(not busy)
        self.status_label.setText(status)

    def _restore_controls(self):
        self.send_button.setEnabled(True)
        self.voice_button.setEnabled(True)
        self.voice_button.setText("🎙 Record 6 seconds")
        self.input.setEnabled(True)
        self.input.setFocus()
        self.status_label.setText("TEXT + VOICE" if self.ai.is_configured
                                  else "DEMO MODE · Add your API key in Settings")

