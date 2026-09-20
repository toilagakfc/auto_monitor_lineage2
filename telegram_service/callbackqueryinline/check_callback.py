from telegram import Update
from telegram.ext import ContextTypes

from telegram_service.commands.base_command import (
    BaseTelegramCommand
)

class CheckCallBack(BaseTelegramCommand):

    name = "checkcallback"

    def __init__(self, log_callback=None,row_callback=None):
        self._log_callback = log_callback
        self.row_callback = row_callback

    async def handle(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
                
        query = update.callback_query
        
        # Bắt buộc phải gọi hàm này ngay lập tức để Telegram tắt hiệu ứng "đang tải" trên nút
        await query.answer()
        
        # Lấy giá trị callback_data của nút vừa bấm
        lua_chon = query.data
        self._log("Received callback: %s" %lua_chon)
        
            
        # Logic xử lý tương ứng với từng nút
        if lua_chon == "cancel":
            await query.edit_message_text(text="❌ Đã hủy yêu cầu.")
        else:
            for index,row in enumerate(self.row_callback()):
                if int(lua_chon) == index:
                    name = row.name.text()
                    hp = row.txt_hp.text()
                    pid = row.txt_pid.text()
            text = (f"Thông tin:\n"
                   f"Nhân vật: {name} \n"
                   f"HP: {hp}")
            await query.edit_message_text(text=text)

    def _log(self, message):
        if self._log_callback:
            self._log_callback(message)