from telegram import Update
from telegram.ext import ContextTypes

from telegram_service.commands.base_command import (
    BaseTelegramCommand
)

class CheckCallBack(BaseTelegramCommand):

    name = "checkcallback"

    def __init__(self, log_callback=None):
        self._log_callback = log_callback

    async def handle(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
                
        query = update.callback_query
        
        # Bắt buộc phải gọi hàm này ngay lập tức để Telegram tắt hiệu ứng "đang tải" trên nút
        await query.answer()
        
        # Lấy giá trị callback_data của nút vừa bấm
        lua_chon = query.data
        self._log("Received callback: %s" %lua_chon)
        
        # Logic xử lý tương ứng với từng nút
        if lua_chon == "opt_a":
            await query.edit_message_text(text="✅ Bạn đã chọn Option A!")
        elif lua_chon == "opt_b":
            await query.edit_message_text(text="✅ Bạn đã chọn Option B!")
        elif lua_chon == "cancel":
            await query.edit_message_text(text="❌ Đã hủy yêu cầu.")

    def _log(self, message):
        if self._log_callback:
            self._log_callback(message)