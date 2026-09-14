from datetime import datetime
import sys
from PyQt5.QtCore import pyqtSlot
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTextEdit, QMessageBox,QApplication
)

from telegramManage.telegram_manager import TelegramManager


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.telegram_manager = TelegramManager()
        self._build_ui()
        self._connect_signals()
        self._set_status("Disconnected")
        self._log("Application started")

    def _build_ui(self):
        self.setWindowTitle("Telegram Listener Tool")
        self.resize(720, 500)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        token_row = QHBoxLayout()
        token_row.addWidget(QLabel("Bot Token:"))

        self.token_input = QLineEdit()
        self.token_input.setPlaceholderText("Enter Telegram Bot Token")
        self.token_input.setEchoMode(QLineEdit.Password)
        token_row.addWidget(self.token_input)
        
        chatid_row = QHBoxLayout()
        chatid_row.addWidget(QLabel("Chat ID:"))

        self.chatid_input = QLineEdit()
        self.chatid_input.setPlaceholderText("Enter Telegram Chat ID")
        chatid_row.addWidget(self.chatid_input)

        self.connect_button = QPushButton("Connect")
        self.disconnect_button = QPushButton("Disconnect")
        self.disconnect_button.setEnabled(False)

        token_row.addWidget(self.connect_button)
        token_row.addWidget(self.disconnect_button)
        layout.addLayout(token_row)
        layout.addLayout(chatid_row)

        status_row = QHBoxLayout()
        self.status_label = QLabel("Status: Disconnected")
        self.status_label.setStyleSheet("font-weight: bold;")
        status_row.addWidget(self.status_label)
        status_row.addStretch()
        layout.addLayout(status_row)

        layout.addWidget(QLabel("Logs:"))

        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        layout.addWidget(self.log_output)

    def _connect_signals(self):
        self.connect_button.clicked.connect(self._on_connect)
        self.disconnect_button.clicked.connect(self._on_disconnect)

        self.telegram_manager.status_changed.connect(self._on_status_changed)
        self.telegram_manager.log_message.connect(self._on_log)

    def _on_connect(self):
        token = self.token_input.text().strip()
        chat_id = self.chatid_input.text().strip()
        if not token:
            QMessageBox.warning(self, "Missing Token", "Please enter the Telegram Bot Token.")
            return
        if not chat_id:
            QMessageBox.warning(self, "Missing Token", "Please enter the Chat ID.")
            return
            
        self.connect_button.setEnabled(False)
        self.disconnect_button.setEnabled(False)
        self.token_input.setEnabled(False)
        self.chatid_input.setEnabled(False)

        self._set_status("Connecting")
        self._log("Connecting to Telegram...")
        self.telegram_manager.connect(token, chat_id)

    def _on_disconnect(self):
        self.connect_button.setEnabled(False)
        self.disconnect_button.setEnabled(False)
        self._log("Disconnecting from Telegram...")
        self.telegram_manager.disconnect()

    @pyqtSlot(str)
    def _on_status_changed(self, status):
        self._set_status(status)

        if status == "Connected":
            self.connect_button.setEnabled(False)
            self.disconnect_button.setEnabled(True)
            self.token_input.setEnabled(False)
            self.chatid_input.setEnabled(False)
        elif status in ("Disconnected", "Connection Error"):
            self.connect_button.setEnabled(True)
            self.disconnect_button.setEnabled(False)
            self.token_input.setEnabled(True)
            self.chatid_input.setEnabled(True)
        elif status == "Connecting":
            self.connect_button.setEnabled(False)
            self.disconnect_button.setEnabled(False)
            self.token_input.setEnabled(False)
            self.chatid_input.setEnabled(False)

    @pyqtSlot(str)
    def _on_log(self, message):
        self._log(message)

    def _set_status(self, status):
        self.status_label.setText(f"Status: {status}")

    def _log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_output.append(f"[{timestamp}] {message}")

    def closeEvent(self, event):
        self.telegram_manager.disconnect()
        self.telegram_manager.wait_for_shutdown(timeout=2000)
        event.accept()

if __name__ == "__main__":

    app = QApplication(sys.argv)
    
    # Instantiate and display your window
    window = MainWindow()
    window.show()
    
    # Start the event loop and safely clean up on exit
    sys.exit(app.exec_())