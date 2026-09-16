from datetime import datetime
import sys
import threading
from PyQt5.QtCore import pyqtSlot
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTextEdit, QMessageBox,QApplication,QStatusBar
)

from telegram_service.telegram_manager import TelegramManager
from models.bot_model import botModel
from .row_widget import GameRowWidget
from config.static_value import *
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.telegram_manager = TelegramManager()
        self.botModel = botModel(MODULE,BASE_OFFSET,HP_OFFSETS)
        self._build_ui()
        self.rows = {}
        self.setup_rows()
        self._connect_signals()
        self._set_status("Disconnected")
        self._log("Application started")
        self.row_threads = {}
        self.stop_events ={}

    def _build_ui(self):
        self.setWindowTitle("Telegram Listener Tool")
        self.resize(720, 500)
        
        # -------------Status Bar-------------------
        self.statusBar = QStatusBar()
        self.statusBar.setObjectName("statusbar")
        self.setStatusBar(self.statusBar)
        self.status_label = QLabel("Trạng thái: ")
        self.statusBar.addWidget(self.status_label)
        
        self.toggle_btn = QPushButton("Connect")
        self.toggle_btn.setCheckable(True)
        self.statusBar.addPermanentWidget(self.toggle_btn)
        # ------------------------------------------
        self.central = QWidget()
        self.setCentralWidget(self.central)
        self.layout = QVBoxLayout(self.central)

        token_row = QHBoxLayout()
        token_row.addWidget(QLabel("Bot Token:"))

        self.token_input = QLineEdit()
        self.token_input.setPlaceholderText("Enter Telegram Bot Token")
        self.token_input.setEchoMode(QLineEdit.Password)
        self.token_input.setText("5053605160:AAFZLyZpquvuXtvR-iHQ4zAOcTSPxGENFvw")
        token_row.addWidget(self.token_input)
        
        chatid_row = QHBoxLayout()
        chatid_row.addWidget(QLabel("Chat ID:"))

        self.chatid_input = QLineEdit()
        self.chatid_input.setPlaceholderText("Enter Telegram Chat ID")
        chatid_row.addWidget(self.chatid_input)

        self.layout.addLayout(token_row)
        self.layout.addLayout(chatid_row)

        self.layout.addWidget(QLabel("Logs:"))

        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        self.layout.addWidget(self.log_output)
        
    def setup_rows(self):
        container_layout = self.layout.layout()
        for i in range(6):
            row_item = GameRowWidget(row_index=i)
            self.rows[i] = row_item
            
            # Thêm hàng này vào layout dọc của container
            container_layout.addWidget(row_item)
            
            row_item.btn_read_hp.clicked.connect(lambda checked, r=i: self.on_row_button_clicked(r))
            
    def on_row_button_clicked(self, row_index):
        """Khi nút của 1 hàng được click, lấy PID của hàng đó và báo cho ViewModel xử lý"""
        target_row = self.rows[row_index]
        pid_value = target_row.txt_pid.text()
        name = target_row.name.text()
        # Vô hiệu hóa nút tạm thời để tránh người dùng bấm liên tục khi thread đang chạy
        target_row.btn_read_hp.setEnabled(False)
        target_row.btn_read_hp.setText("⏳...")
        
        # Gọi ViewModel xử lý
        self.start_row_monitoring(row_index, pid_value,name)
        
    def _connect_signals(self):

        self.toggle_btn.clicked.connect(self.on_toggle_connect)
        
        self.botModel.hp_value.connect(self._on_value_changed_on_row)
        self.botModel.message.connect(self._on_receive_msg)
        self.telegram_manager.status_changed.connect(self._on_status_changed)
        self.telegram_manager.log_message.connect(self._on_log)

    def on_toggle_connect(self, checked):
        if checked:
            self._on_connect()
        else:
            self._on_disconnect()
            
    def _on_connect(self):
        token = self.token_input.text().strip()
        if not token:
            QMessageBox.warning(self, "Missing Token", "Please enter the Telegram Bot Token.")
            return

        self.token_input.setEnabled(False)

        self._set_status("Connecting")
        self._log("Connecting to Telegram...")
        self.telegram_manager.connect(token)
        self.toggle_btn.setEnabled(False)


    def _on_disconnect(self):

        self._log("Disconnecting from Telegram...")
        self._set_status("Disconnecting")
        self.telegram_manager.disconnect()
        self.toggle_btn.setEnabled(False)

    @pyqtSlot(str)
    def _on_receive_msg(self,msg):
        self.telegram_manager.send_message(msg)
        
    @pyqtSlot(int,int)
    def _on_value_changed_on_row(self,row_index,hp_value):
        if row_index in self.rows:
            target_row = self.rows[row_index]
            
            # Cập nhật giá trị vào ô txt_hp của đúng hàng đó
            target_row.txt_hp.setText(str(hp_value))
            
            # Khôi phục trạng thái nút bấm ban đầu
            # target_row.btn.setEnabled(True)
            # target_row.btn_action.setText("Chạy đơn")
        
        
    @pyqtSlot(str)
    def _on_status_changed(self, status):
        self._set_status(status)

        if status == "Connected":

            self.token_input.setEnabled(False)
            self.toggle_btn.setEnabled(True)
            self.toggle_btn.setText("Disconnect")

        elif status in ("Disconnected", "Connection Error"):

            self.token_input.setEnabled(True)
            self.toggle_btn.setEnabled(True)
            self.toggle_btn.setText("Connect")

        elif status == "Connecting":

            self.token_input.setEnabled(False)
            self.toggle_btn.setEnabled(False)
            self.toggle_btn.setText("Connecting")
        
        elif status == "Disconnecting":

            self.token_input.setEnabled(False)
            self.toggle_btn.setEnabled(False)
            self.toggle_btn.setText("Disconnecting")
        
            
    @pyqtSlot(str)
    def _on_log(self, message):
        self._log(message)

    def _set_status(self, status):
    
        # self.statusBar.showMessage(status)
        self.status_label.setText(f"Trạng thái: {status}")
        

    def _log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_output.append(f"[{timestamp}] {message}")

    def closeEvent(self, event):
        self.telegram_manager.disconnect()
        self.telegram_manager.wait_for_shutdown(timeout=2000)
        event.accept()

        # ==========================================
    # CÁC HÀM XỬ LÝ CHO TỪNG HÀNG (ROW LOGIC)
    # ==========================================
    
    def start_row_monitoring(self, row_index, pid, name):
        """Kích hoạt vòng lặp quét HP của một hàng cụ thể"""
        # Nếu hàng này đang chạy rồi thì bỏ qua
        if row_index in self.row_threads and self.row_threads[row_index].is_alive():
            return
            
        # Tạo mới một Event để kiểm soát việc dừng luồng
        stop_event = threading.Event()
        self.stop_events[row_index] = stop_event
        
        # Khởi tạo luồng ngầm chạy hàm monitor_process từ botModel
        # Truyền (row_index, pid, name, stop_event) vào làm tham số
        t = threading.Thread(
            target=self.botModel.monitor_process,
            args=(row_index, pid, name, stop_event),
            daemon=True # Đảm bảo thread tự tắt khi tắt app chính
        )
        
        self.row_threads[row_index] = t
        t.start()
        print(f"[ViewModel] Đã kích hoạt luồng quét HP cho Hàng {row_index}")

    def stop_row_monitoring(self, row_index):
        """Ra lệnh dừng vòng lặp quét HP của một hàng cụ thể"""
        if row_index in self.stop_events:
            # Kích hoạt cờ stop_event -> Vòng lặp while trong botModel sẽ kết thúc
            self.stop_events[row_index].set()
            
            # Đợi luồng kết thúc an toàn và dọn dẹp bộ nhớ
            if row_index in self.row_threads:
                self.row_threads[row_index].join(timeout=1)
                del self.row_threads[row_index]
            del self.stop_events[row_index]
            print(f"[ViewModel] Đã dừng luồng quét HP của Hàng {row_index}")
            
if __name__ == "__main__":

    app = QApplication(sys.argv)
    
    # Instantiate and display your window
    window = MainWindow()
    window.show()
    
    # Start the event loop and safely clean up on exit
    sys.exit(app.exec_())