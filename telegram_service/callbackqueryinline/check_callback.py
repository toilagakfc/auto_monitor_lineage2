from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from telegram_service.commands.base_command import (
    BaseTelegramCommand
)

from services.res_services import ResService
class CheckCallBack(BaseTelegramCommand):

    name = "checkcallback"

    def __init__(self, log_callback=None,row_callback=None):
        self._log_callback = log_callback
        self.row_callback = row_callback
        self.hwnd = None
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
        elif lua_chon == 'resurrection':
            self.resurrection()
            await query.edit_message_text(text="Đã hồi sinh")
        else:
            for index,row in enumerate(self.row_callback()):
                if int(lua_chon) == index:
                    name = row.name.text()
                    hp = row.txt_hp.text()
                    self.hwnd = row.txt_hwnd.text()
            text = (
                   f"Nhân vật: {name} \n"
                   f"HP: {hp}")
            
            keyboard = [
                [
                    InlineKeyboardButton("Hồi sinh", callback_data="resurrection")
                ],
                [
                    InlineKeyboardButton("Hủy bỏ ❌", callback_data="cancel")
                ]]
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await query.edit_message_text(text=text,reply_markup=reply_markup)

    def resurrection(self):
        resurrection = ResService(int(self.hwnd))
        resurrection.rescue_window()
        return
    
    def _log(self, message):
        if self._log_callback:
            self._log_callback(message)