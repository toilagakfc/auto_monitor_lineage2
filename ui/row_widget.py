import sys
from PyQt5 import uic
from PyQt5.QtWidgets import  QWidget, QHBoxLayout,  QLineEdit, QPushButton, QCheckBox, QLabel

# 1. Định nghĩa cụm Component hàng ngang cho mỗi dòng cấu hình
class GameRowWidget(QWidget):
    def __init__(self, row_index):
        super().__init__()
        self.row_index = row_index
        self.init_ui()

    def init_ui(self):
        bottom_layout = QHBoxLayout()
        
        # 1. Thanh inputtext (Độ dài hiển thị khoảng 20 ký tự)
        self.name = QLineEdit(self)
        self.name.setMaxLength(20)
        self.name.setFixedWidth(100)
        self.name.setPlaceholderText("Nhập name")

        # 2. Linetextbox hiển thị PID (Độ dài hiển thị khoảng 20 ký tự)
        self.txt_pid = QLineEdit(self)
        self.txt_pid.setReadOnly(True)
        self.txt_pid.setFixedWidth(50)
        
        # 3. Linetextbox hiển thị PID (Độ dài hiển thị khoảng 20 ký tự)
        self.txt_hwnd = QLineEdit(self)
        self.txt_hwnd.setReadOnly(True)
        self.txt_hwnd.setFixedWidth(50)
        
        # 4. Linetextbox hiển thị số máu (HP)
        self.txt_hp = QLineEdit(self)
        self.txt_hp.setReadOnly(True)
        self.txt_hp.setFixedWidth(80)
        self.txt_hp.setPlaceholderText("HP")

        # 4. Pushbutton Get PID
        self.btn_get_pid = QPushButton("Get PID", self)
                
        # 5. Button Start / Stop đọc HP
        self.btn_read_hp = QPushButton("Start Đọc HP", self)
        self.btn_read_hp.setCheckable(True) # Đổi trạng thái Bật/Tắt khi bấm

        # 6. Button Resurrection
        self.btn_resurrection = QPushButton("Resurrection", self)

        # Gom tất cả vào Layout hàng ngang kèm Label gợi nhớ
        bottom_layout.addWidget(QLabel("Name: "))
        bottom_layout.addWidget(self.name)
        bottom_layout.addWidget(QLabel("PID:"))
        bottom_layout.addWidget(self.txt_pid)
        bottom_layout.addWidget(self.txt_hwnd)
        bottom_layout.addWidget(QLabel("HP:"))
        bottom_layout.addWidget(self.txt_hp)
        bottom_layout.addWidget(self.btn_get_pid)
        bottom_layout.addWidget(self.btn_read_hp)
        bottom_layout.addWidget(self.btn_resurrection)

        self.setLayout(bottom_layout)

    def get_data(self):
        """Đóng gói dữ liệu của hàng này để gửi đi"""
        return {
            "index": self.row_index,
            "is_active": self.btn_read_hp.isChecked(),
            "name": self.name.text(),
            "pid": self.txt_pid.text(),
            "hp": self.txt_hp.text(),
            'hwnd': self.txt_hwnd.text()
        }