import pymem
import pymem.process
from PyQt5.QtCore import QObject, pyqtSignal
import time
from datetime import datetime

# 1. BẮT BUỘC KẾ THỪA QOBJECT để sử dụng được pyqtSignal
class botModel(QObject):
    # Định nghĩa các tín hiệu để truyền dữ liệu ra ViewModel/View
    message = pyqtSignal(str,str)
    hp_value = pyqtSignal(int, int) # (index_của_hàng, giá_trị_hp)
    row_monitor_started = pyqtSignal(int)
    row_monitor_stopped = pyqtSignal(int)
    row_monitor_error = pyqtSignal(int, str)
    def __init__(self, module_name, base_offset, offsets):
        super().__init__() # Khởi tạo QObject cha
        self.module_name = module_name
        self.base_offset = base_offset
        self.offsets = offsets
        
    def resolve_pointer(self, pm):
        """Hàm giải mã Pointer để lấy địa chỉ Memory chứa HP thực tế"""
        try:
            module = pymem.process.module_from_name(
                pm.process_handle,
                self.module_name
            )
            # Khởi tạo địa chỉ Base Address ban đầu
            address = module.lpBaseOfDll + self.base_offset
            
            # Khấu trừ qua các tầng Offset
            for offset in self.offsets:
                # SỬA LỖI: Thay self.pm thành pm (biến truyền vào hàm)
                address = pm.read_uint(address)
                address += offset
            return address
        except Exception as e:
            # Trả về None nếu quá trình phân tích Pointer lỗi (Game chưa load xong màn hình chẳng hạn)
            return None

    def monitor_process(self, index, pid, name, stop_event):
        """Vòng lặp lắng nghe bộ nhớ (Chạy trên một Thread riêng của Python)"""
        notified = False
        pm = None
        
        try:
            # Khởi tạo Pymem và liên kết tới PID của game
            pm = pymem.Pymem()
            pm.open_process_from_id(int(pid)) # Đảm bảo PID luôn là kiểu Integer
            
            # Vòng lặp liên tục quét cho đến khi stop_event được kích hoạt từ bên ngoài
            while not stop_event.is_set():
                try:
                    address = self.resolve_pointer(pm)
                    if address is None:
                        break
                        
                    value = pm.read_uint(address)
                    if value is None:
                        break
                    # Bắn tín hiệu cập nhật HP về giao diện View
                    self.hp_value.emit(index, value)
                    
                    # Kiểm tra logic nhân vật chết (HP = 0)
                    if value == 0:
                        if not notified:
                            now = datetime.now().strftime("%H:%M:%S %d/%m/%Y")
                            message_text = (
                                f"⚠️ L2Name: {name} đã chết\n"
                                f"Time:{now}\n"
                            )
                            # Bắn tín hiệu thông báo sang Telegram thông qua ViewModel
                            self.message.emit("status",message_text)
                            notified = True
                    else:
                        if notified:
                            self.message.emit("status",f"[{name}] Nhân vật đã hồi sinh. HP hiện tại: {value}.")
                        notified = False

                except Exception as e:
                    self.message.emit("Log",f"[{name}] Lỗi khi đọc bộ nhớ: {e}")
                    # Có thể cửa sổ game vừa bị đóng đột ngột
                    time.sleep(1)

                # Khoảng thời gian quét lại bộ nhớ (mặc định 0.2 giây / lần)
                time.sleep(0.2)

        except Exception as e:
            self.message.emit("Log",f"[{name}] Không thể liên kết (Attach) tới PID {pid}: {e}")

        finally:
            # Đảm bảo giải phóng tiến trình khi luồng bị dừng lại
            if pm:
                try:
                    pm.close_process()
                    self.message.emit("Log",f"[{name}] Đã ngừng theo dõi HP.")
                except:
                    pass
                
                
    
    