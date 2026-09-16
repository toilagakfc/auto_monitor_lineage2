from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from telegram_service.commands.base_command import (
    BaseTelegramCommand
)

from services.check_service import CheckService


class CheckCommand(BaseTelegramCommand):

    name = "check"

    def __init__(self, log_callback=None):
        self._log_callback = log_callback

    async def handle(self, update: Update, context: ContextTypes.DEFAULT_TYPE ):
        if not update.effective_message:
            return

        self._log(
            "Received command: /check"
        )
        
        keyboard = [
            [
                # text: Chữ hiện trên nút, callback_data: Giá trị ngầm gửi về cho Bot khi được bấm
                InlineKeyboardButton("Option A", callback_data="opt_a"),
                InlineKeyboardButton("Option B", callback_data="opt_b"),
                InlineKeyboardButton("Option C", callback_data="opt_c"),
                InlineKeyboardButton("Option D", callback_data="opt_d")
            ],
            [
                InlineKeyboardButton("Hủy bỏ ❌", callback_data="cancel")
            ]
        ]
        
         # Bọc các nút vào trong bộ giao diện Markup
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.effective_message.reply_text(
            "Danh sách bên dưới",
            reply_markup=reply_markup
        )

    def _log(self, message):
        if self._log_callback:
            self._log_callback(message)