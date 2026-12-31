import os
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTextEdit, QLineEdit, QPushButton, QFrame, QMessageBox
)
from core.ai_client import JarvoAI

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

class JarvoWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("JARVO | Personal AI Assistant")
        self.resize(980, 700)
        self.ai = JarvoAI()
        self.history = []
        self.worker = None
        self._build_ui()
        self._append_message("JARVO", "Vanakkam! I'm JARVO. Tell me what you'd like to do.")
        if not self.ai.is_configured:
            self.status_label.setText("DEMO MODE · Add your API key to enable online AI")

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
            QPushButton { background: #1677b9; border: 0; border-radius: 11px; padding: 12px 20px;
                          color: white; font-weight: 600; }
            QPushButton:hover { background: #218fd5; }
            QPushButton:disabled { background: #34485d; color: #9baabd; }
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
        self.status_label = QLabel("PHASE 1 · TEXT CHAT")
        self.status_label.setObjectName("status")
        top_layout.addWidget(self.status_label, alignment=Qt.AlignRight | Qt.AlignVCenter)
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
        bottom.addWidget(self.input, 1)
        bottom.addWidget(self.send_button)
        layout.addLayout(bottom)

        foot = QLabel("Phase 1 is text-only. Voice control and computer automation will be added in later phases.")
        foot.setObjectName("sub")
        layout.addWidget(foot)

    def _append_message(self, speaker, message):
        safe = (message.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                .replace("\n", "<br>"))
        color = "#76c7ff" if speaker == "JARVO" else "#b6e3a8"
        self.chat.append(
            f'<p style="margin:12px 0 4px 0;color:{color};font-weight:700;">{speaker}</p>'
            f'<p style="margin:0 0 12px 0;line-height:1.5;">{safe}</p>'
        )

    def send_message(self):
        message = self.input.text().strip()
        if not message or (self.worker and self.worker.isRunning()):
            return
        self.input.clear()
        self._append_message("YOU", message)
        self.history.append({"role": "user", "content": message})
        self.send_button.setEnabled(False)
        self.input.setEnabled(False)
        self.status_label.setText("JARVO IS THINKING...")
        self.worker = ReplyWorker(self.ai, self.history[:-1], message)
        self.worker.finished_reply.connect(self.on_reply)
        self.worker.failed.connect(self.on_error)
        self.worker.start()

    def on_reply(self, reply):
        self._append_message("JARVO", reply)
        self.history.append({"role": "assistant", "content": reply})
        self._restore_controls()

    def on_error(self, error):
        self._append_message("JARVO", "I couldn't complete that request. " + error)
        self._restore_controls()

    def _restore_controls(self):
        self.send_button.setEnabled(True)
        self.input.setEnabled(True)
        self.input.setFocus()
        self.status_label.setText("PHASE 1 · TEXT CHAT")
