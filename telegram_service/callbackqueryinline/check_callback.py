from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
import asyncio

from telegram_service.commands.base_command import (
    BaseTelegramCommand
)

from telegram_service.access_control import is_authorized_chat
from services.res_services import ResService
class CheckCallBack(BaseTelegramCommand):

    name = "checkcallback"

    def __init__(
        self,
        log_callback=None,
        row_callback=None,
        res_width=1280,
        res_height=720,
        chat_id_callback=None
    ):
        self._log_callback = log_callback
        self.row_callback = row_callback
        self.res_width = res_width
        self.res_height = res_height
        self._chat_id_callback = chat_id_callback
        self.hwnd = None
        self.pid = None
    async def handle(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
                
        query = update.callback_query
        
        # Bắt buộc phải gọi hàm này ngay lập tức để Telegram tắt hiệu ứng "đang tải" trên nút
        await query.answer()

        if not is_authorized_chat(
            update,
            self._chat_id_callback() if self._chat_id_callback else None
        ):
            await query.edit_message_text(text="Bạn không có quyền sử dụng thao tác này.")
            return
        
        # Lấy giá trị callback_data của nút vừa bấm
        lua_chon = query.data
        self._log("Received callback: %s" %lua_chon)
        
            
        # Logic xử lý tương ứng với từng nút
        if lua_chon == "cancel":
            await query.edit_message_text(text="❌ Đã hủy yêu cầu.")
        elif lua_chon == 'resurrection':
            try:
                await asyncio.to_thread(self.resurrection)
            except Exception as exc:
                self._log(f"Failed to execute resurrection: {exc}")
                await query.edit_message_text(text=f"Không thể hồi sinh: {exc}")
            else:
                await query.edit_message_text(text="Đã hồi sinh")
        else:
            for index,row in enumerate(self.row_callback()):
                if int(lua_chon) == index:
                    name = row.name.text()
                    hp = row.txt_hp.text()
                    self.hwnd = row.txt_hwnd.text()
                    self.pid = row.txt_pid.text()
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
        resurrection = ResService(
            int(self.hwnd),
            self.res_width,
            self.res_height,
            int(self.pid)
        )
        resurrection.rescue_window()
        return
    
    def _log(self, message):
        if self._log_callback:
            self._log_callback(message)