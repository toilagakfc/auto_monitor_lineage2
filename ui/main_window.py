from datetime import datetime
import sys
import threading
from PyQt5 import uic
from PyQt5.QtCore import pyqtSlot,QTimer
from PyQt5.QtWidgets import (QMainWindow, QLabel, QPushButton,QApplication,QDialog)
from telegram_service.telegram_manager import TelegramManager
from models.bot_model import botModel
from .row_widget import GameRowWidget
from config.static_value import StaticValues
import win32gui
import win32process
import mouse
import keyboard
import configparser
from utils.function import Functions

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.telegram_manager = TelegramManager(
            row_callback=self.get_active_rows
        )
        self.botModel = botModel(StaticValues.MODULE, StaticValues.BASE_OFFSET, StaticValues.HP_OFFSETS)
        self.key_dialog = uic.loadUi(StaticValues.KEY_DIALOG)
        self.main_window = uic.loadUi(StaticValues.MAIN_WINDOW)
        self.row_threads = {}
        self.stop_events ={}
        self.rows = {}
        self.token = None
        self.chat_id = None
        self.listen_timer = QTimer()
        Functions.CreateFileIni()
        self.InitFromKeyIni()
        self._build_ui()
        self.setup_rows()
        self._connect_signals()
        self._set_status("Disconnected")
        self._log("Application started")

    def get_active_rows(self):
        rows = [row for row in self.rows.values() if row.btn_read_hp.isChecked() == True ]
        return rows

    def _build_ui(self):
        self.main_window.setWindowTitle(StaticValues.Game_Title)
        self.main_window.resize(StaticValues.W, StaticValues.H)
        
        # -------------Status Bar-------------------
        self.status_label = QLabel("Trạng thái Bot: ")
        self.main_window.statusbar.addWidget(self.status_label)
        
        self.btn_telegram_connect = QPushButton("Connect")
        self.btn_telegram_connect.setCheckable(True)
        self.main_window.statusbar.addPermanentWidget(self.btn_telegram_connect)
        
        self.key_dialog.bottoken_input.setText(self.token)
        self.key_dialog.chatid_input.setText(self.chat_id)
        
    def InitFromKeyIni(self):
        config = configparser.ConfigParser()
        config.read(StaticValues.FileIni)
        StaticValues.token = Functions.ReadNWriteIni("TELEGRAM", "token",StaticValues.token)
        StaticValues.chat_id = Functions.ReadNWriteIni("TELEGRAM", "chatid",StaticValues.chat_id)
        StaticValues.W = int(Functions.ReadNWriteIni("Main", "W",StaticValues.W))
        StaticValues.H = int(Functions.ReadNWriteIni("Main", "H",StaticValues.H))
        StaticValues.MAXROWS = int(Functions.ReadNWriteIni("Main", "MAXROWS",StaticValues.MAXROWS))
        self.token = Functions.ReadNWriteIni("TELEGRAM", "token",StaticValues.token)
        self.chat_id = Functions.ReadNWriteIni("TELEGRAM", "chatid",StaticValues.chat_id)

        
    def setup_rows(self):
        container_layout = self.main_window.layout.layout()
        for i in range(StaticValues.MAXROWS):
            row_item = GameRowWidget(row_index=i)
            self.rows[i] = row_item
            container_layout.addWidget(row_item)   
            row_item.btn_read_hp.clicked.connect(lambda checked, r=i: self.on_row_button_clicked(r,checked))
            row_item.btn_get_pid.clicked.connect(lambda checked,r=i: self.start_listening(r))

    def _connect_signals(self):

        self.main_window.actionToken.triggered.connect(self.open_dialog)
        self.main_window.actionSave_All_Profile.triggered.connect(self.save_profile)
        self.btn_telegram_connect.clicked.connect(self.on_btn_telegram_click)
        self.botModel.hp_value.connect(self._on_value_changed_on_row)
        self.botModel.message.connect(self._on_receive_msg)
        self.botModel.row_monitor_started.connect(self.on_row_monitor_started)
        self.botModel.row_monitor_stopped.connect(self.on_row_monitor_stopped)
        self.telegram_manager.status_changed.connect(self._on_status_changed)
        self.telegram_manager.log_message.connect(self._on_log)
        
    def save_profile(self):
        config = configparser.ConfigParser()
        config.read(StaticValues.FileIni)

        if not config.has_section("TELEGRAM"):
            config.add_section("TELEGRAM")

        config.set("TELEGRAM", "token", self.token)
        config.set("TELEGRAM", "chatid", self.chat_id)
        
        with open(StaticValues.FileIni, "w") as f:
            config.write(f)
            
    def start_listening(self,row_index):
        try:
            self.listen_timer.timeout.disconnect()
        except TypeError:
            pass
        self._log("Start Listen Get Window PID")
        self.listen_timer.timeout.connect(lambda: self.get_pid(row_index))
        self.listen_timer.start(50)
        self._log("Listen Timer Started")
        
    def stop_listening(self):
        self.listen_timer.stop()
        self._log("Listen Timer Stopped")
        
    def get_pid(self,row_index):
        if keyboard.is_pressed('ESC'):
            self.stop_listening()
            return
        if mouse.is_pressed(button='right'):
            x, y = win32gui.GetCursorPos()
            hwnd = win32gui.WindowFromPoint((x,y))
            hwnd = win32gui.GetAncestor(hwnd,2)
            if hwnd:
                thread_id,pid = win32process.GetWindowThreadProcessId(hwnd)
                window_title = win32gui.GetWindowText(hwnd)
                self._log(f"Window Name {window_title}, ProcessID: {pid} Row: {row_index}")
                self.rows[row_index].txt_pid.setText(str(pid))
                self.stop_listening()
    
    def on_row_button_clicked(self, row_index,checked):
        """Khi nút của 1 hàng được click, lấy PID của hàng đó và báo cho ViewModel xử lý"""
        row = self.rows[row_index]
        pid_value = row.txt_pid.text()
        name = row.name.text()
        if checked:
            if not pid_value:
                self._log("Không tìm thấy PID")
                row.btn_read_hp.setChecked(False)
                return

            row.btn_read_hp.setEnabled(False)
            row.btn_read_hp.setText("Starting...")
            self.start_row_monitoring(row_index, pid_value,name)
        else:
            row.btn_read_hp.setEnabled(False)
            row.btn_read_hp.setText("Stopping...")
            self.stop_row_monitoring(row_index)

    def open_dialog(self):
        result = self.key_dialog.exec()
        if result == QDialog.DialogCode.Accepted:
            token = self.key_dialog.bottoken_input.text().strip()
            chatid = self.key_dialog.chatid_input.text().strip()
            self.save_dialog(token,chatid)
        
    def save_dialog(self,token,chatid):
        self.token = token
        self.chat_id = chatid
        
    def on_btn_telegram_click(self, checked):
        if checked:
            self._on_telegram_connect()
        else:
            self._on_telegram_disconnect()
            
    def _on_telegram_connect(self):
        self._set_status("Connecting")
        self._log("Connecting to Telegram...")
        self.telegram_manager.connect(self.token,self.chat_id)
        self.btn_telegram_connect.setEnabled(False)


    def _on_telegram_disconnect(self):
        self._log("Disconnecting from Telegram...")
        self._set_status("Disconnecting")
        self.telegram_manager.disconnect()
        self.btn_telegram_connect.setEnabled(False)

    @pyqtSlot(int)
    def on_row_monitor_started(self, row_index):

        row = self.rows[row_index]

        row.btn_read_hp.setChecked(True)
        row.btn_read_hp.setText("Stop")
        row.btn_read_hp.setEnabled(True)
        
    @pyqtSlot(int)
    def on_row_monitor_stopped(self, row_index):

        row = self.rows[row_index]


        row.btn_read_hp.setChecked(False)
        row.btn_read_hp.setText("Start Đọc HP")
        row.btn_read_hp.setEnabled(True)
        
    @pyqtSlot(str,str)
    def _on_receive_msg(self,msg_type,msg):
        self._log(f"Message Received: {msg}")
        if msg_type == 'status':
            self.send_message(msg)
        
    @pyqtSlot(int,int)
    def _on_value_changed_on_row(self,row_index,hp_value):
        if row_index in self.rows:
            target_row = self.rows[row_index]
            target_row.txt_hp.setText(str(hp_value))
        
    @pyqtSlot(str)
    def _on_status_changed(self, status):
        self._set_status(status)

        if status == "Connected":
            self.btn_telegram_connect.setEnabled(True)
            self.btn_telegram_connect.setText("Disconnect")

        elif status in ("Disconnected", "Connection Error"):
            self.btn_telegram_connect.setEnabled(True)
            self.btn_telegram_connect.setText("Connect")

        elif status == "Connecting":
            self.btn_telegram_connect.setEnabled(False)
            self.btn_telegram_connect.setText("Connecting")
        
        elif status == "Disconnecting":
            self.btn_telegram_connect.setEnabled(False)
            self.btn_telegram_connect.setText("Disconnecting")
        
    @pyqtSlot(str)
    def _on_log(self, message):
        self._log(message)

    def _set_status(self, status):
        self.status_label.setText(f"Trạng thái: {status}")
        
    def _log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.main_window.log_output.append(f"[{timestamp}] {message}")

    def closeEvent(self, event):
        self.telegram_manager.disconnect()
        self.telegram_manager.wait_for_shutdown(timeout=2000)
        event.accept()

    def send_message(self,msg):
        if self.chat_id is None:
            self._log("Không tìm thấy ChatID để gửi")
        self.telegram_manager.send_message(msg)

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
            target=self._run_monitor,
            args=(row_index, pid, name, stop_event),
            daemon=True, # Đảm bảo thread tự tắt khi tắt app chính
            name=f"hp-monitor-{row_index}"
        )
        
        self.row_threads[row_index] = t
        t.start()
        self._log(f"Đã kích hoạt luồng quét HP cho Hàng {row_index}")
        self.botModel.row_monitor_started.emit(row_index)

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
            self._log(f"Đã dừng luồng quét HP của Hàng {row_index}")
            
    def _run_monitor(self, row_index, pid, name, stop_event):
        try:
            self.botModel.monitor_process(row_index, pid, name, stop_event)

        except Exception as exc:
            self._log(f"Lỗi monitor Hàng {row_index}: {exc}")
            self.botModel.row_monitor_error.emit(row_index,str(exc))
            
        finally:
            # Monitor kết thúc vì bất kỳ lý do gì
            self.botModel.row_monitor_stopped.emit(row_index)
            
if __name__ == "__main__":

    app = QApplication(sys.argv)
    
    # Instantiate and display your window
    window = MainWindow()
    window.main_window.show()
    
    # Start the event loop and safely clean up on exit
    sys.exit(app.exec_())