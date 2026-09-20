from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from telegram_service.commands.base_command import (
    BaseTelegramCommand
)

class CheckCommand(BaseTelegramCommand):

    name = "check"

    def __init__(self, log_callback=None, row_callback=None):
        self._log_callback = log_callback
        self._row_callback = row_callback

    async def handle(self, update: Update, context: ContextTypes.DEFAULT_TYPE ):
        if not update.effective_message:
            return

        self._log(
            "Received command: /check"
        )
        

        keyboard = [
            [InlineKeyboardButton(row.name.text(), callback_data=f"{index}")]
            for index, row in enumerate(self._row_callback()) 
        ] if self._row_callback() else []
        
        keyboard.append([
            InlineKeyboardButton("Hủy bỏ ❌", callback_data="cancel")
        ])
        
         # Bọc các nút vào trong bộ giao diện Markup
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.effective_message.reply_text(
            "Danh sách bên dưới",
            reply_markup=reply_markup
        )

    def _log(self, message):
        if self._log_callback:
            self._log_callback(message)