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
from services.auto_resurrection import AutoResurrectionController
# import win32gui
# import win32process
# import mouse
# import keyboard
# import configparser
from utils.function import Functions
from config.config_manager import ConfigManager
from ui.controllers import PIDListener, RowController

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        # SERVICES / MODELS
        self.config_manager = ConfigManager()
        Functions.CreateFileIni()
        self._load_config()
        self.auto_resurrection = AutoResurrectionController(
            width=StaticValues.RES_WIDTH,
            height=StaticValues.RES_HEIGHT
        )
        self.telegram_manager = TelegramManager(
            row_callback=self.get_active_rows,
            res_width=StaticValues.RES_WIDTH,
            res_height=StaticValues.RES_HEIGHT,
            auto_res_callback=self.auto_resurrection.start,
            stop_res_callback=self.auto_resurrection.stop
        )
        self.botModel = botModel(StaticValues.MODULE, StaticValues.BASE_OFFSET, StaticValues.HP_OFFSETS)
        # LOAD UI
        self.key_dialog = uic.loadUi(StaticValues.KEY_DIALOG)
        self.main_window = uic.loadUi(StaticValues.MAIN_WINDOW)
        # CONTROLLERS
        self.row_controller = RowController( bot_model=self.botModel, log_callback=self._log )
        self.pid_listener = PIDListener( log_callback=self._log )
        # TIMER
        self.listen_timer = QTimer()
        self._listening_row_index = None
        self.rows = {}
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
        
        # -------------Key Dialog-------------------
        self.key_dialog.bottoken_input.setText(self.token)
        self.key_dialog.chatid_input.setText(self.chat_id)
        
    def _load_config(self):
        settings = self.config_manager.load()
        StaticValues.token = settings["token"]
        StaticValues.chat_id = settings["chat_id"]
        StaticValues.W = settings["W"]
        StaticValues.H = settings["H"]
        StaticValues.MAXROWS = settings["MAXROWS"]
        StaticValues.RES_WIDTH = settings["RES_WIDTH"]
        StaticValues.RES_HEIGHT = settings["RES_HEIGHT"]
        self.token = settings["token"]
        self.chat_id = settings["chat_id"]

        
    def setup_rows(self):
        container_layout = self.main_window.layout.layout()
        for i in range(StaticValues.MAXROWS):
            row_item = GameRowWidget(row_index=i)
            row_item.name.setText(str(i))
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
        self.auto_resurrection.log_message.connect(self._on_log)
        self.auto_resurrection.active_changed.connect(
            self._on_auto_resurrection_changed
        )
        self.main_window.btn_autores.clicked.connect(
            self.start_auto_resurrection
        )
        self.main_window.btn_stopres.clicked.connect(
            self.stop_auto_resurrection
        )
        self._on_auto_resurrection_changed(False)
        
    def save_profile(self):
        self.config_manager.save_telegram( self.token, self.chat_id )
        self._log("Profile saved")

    def start_listening(self,row_index):
        try:
            self.listen_timer.timeout.disconnect()
        except TypeError:
            pass
        self._listening_row_index = row_index
        self._log("Start Listen Get Window PID")
        self.listen_timer.timeout.connect(self._on_pid_timer)
        self.listen_timer.start(50)
        self._log("Listen Timer Started")
        
    def stop_listening(self):
        self.listen_timer.stop()
        try:
            self.listen_timer.timeout.disconnect(
                self._on_pid_timer
            )
        except TypeError:
            pass
        self._listening_row_index = None
        self._log("Listen Timer Stopped")
    
    def _on_pid_timer(self):

        if self._listening_row_index is None:
            return

        row_index = self._listening_row_index

        pid = self.pid_listener.find_window_pid()

        if pid is None:
            return

        self.rows[row_index].txt_pid.setText(str(pid[1]))
        self.rows[row_index].txt_hwnd.setText(str(pid[0]))  
        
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
        try:
            self.auto_resurrection.register_target(
                row_index,
                row.name.text(),
                int(row.txt_pid.text()),
                int(row.txt_hwnd.text())
            )
        except ValueError as exc:
            self._log(
                f"Cannot enable auto resurrection for row {row_index}: {exc}"
            )

        row.name.setEnabled(False)
        row.btn_read_hp.setChecked(True)
        row.btn_read_hp.setText("Stop")
        row.btn_read_hp.setEnabled(True)
        
    @pyqtSlot(int)
    def on_row_monitor_stopped(self, row_index):

        row = self.rows[row_index]
        self.auto_resurrection.unregister_target(row_index)

        row.name.setEnabled(True)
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
        self.auto_resurrection.update_hp(row_index, hp_value)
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

    def start_auto_resurrection(self):
        if not self.auto_resurrection.start():
            self._log("No monitored processes available for auto resurrection.")

    def stop_auto_resurrection(self):
        if not self.auto_resurrection.stop():
            self._log("Auto resurrection is not running.")

    @pyqtSlot(bool)
    def _on_auto_resurrection_changed(self, active):
        self.main_window.btn_autores.setEnabled(not active)
        self.main_window.btn_stopres.setEnabled(active)

    def _set_status(self, status):
        self.status_label.setText(f"Trạng thái: {status}")
        
    def _log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.main_window.log_output.append(f"[{timestamp}] {message}")

    def closeEvent(self, event):
        self.auto_resurrection.close()
        self.telegram_manager.disconnect()
        self.telegram_manager.wait_for_shutdown(timeout=2000)
        event.accept()

    def send_message(self,msg):
        if not self.chat_id:
            self._log("Không tìm thấy ChatID để gửi")
            return
        self.telegram_manager.send_message(msg)

    def start_row_monitoring(self, row_index, pid, name):
        self.row_controller.start_monitoring(row_index,pid,name)

    def stop_row_monitoring(self, row_index):
        self.row_controller.stop_monitoring(row_index)
                 
if __name__ == "__main__":

    app = QApplication(sys.argv)
    
    # Instantiate and display your window
    window = MainWindow()
    window.main_window.show()
    
    # Start the event loop and safely clean up on exit
    sys.exit(app.exec_())