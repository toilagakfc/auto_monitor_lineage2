from telegram import Update
from telegram.ext import ContextTypes

from telegram_service.access_control import is_authorized_chat
from telegram_service.commands.base_command import BaseTelegramCommand


class StopResCommand(BaseTelegramCommand):
    name = "stopres"

    def __init__(
        self,
        stop_callback=None,
        chat_id_callback=None,
        log_callback=None
    ):
        self._stop_callback = stop_callback
        self._chat_id_callback = chat_id_callback
        self._log_callback = log_callback

    async def handle(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        message = update.effective_message
        if not message:
            return

        allowed_chat_id = (
            self._chat_id_callback() if self._chat_id_callback else None
        )
        if not is_authorized_chat(update, allowed_chat_id):
            await message.reply_text("Bạn không có quyền sử dụng lệnh này.")
            return

        stopped = self._stop_callback() if self._stop_callback else False
        if not stopped:
            await message.reply_text("Auto resurrection hiện không chạy.")
            return

        self._log("Received command: /stopres")
        await message.reply_text("Đã dừng auto resurrection.")

    def _log(self, message):
        if self._log_callback:
            self._log_callback(message)
