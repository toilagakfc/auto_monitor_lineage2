from telegram import Update
from telegram.ext import ContextTypes

from telegram_service.access_control import is_authorized_chat
from telegram_service.commands.base_command import BaseTelegramCommand


class AutoResCommand(BaseTelegramCommand):
    name = "autores"

    def __init__(
        self,
        start_callback=None,
        chat_id_callback=None,
        log_callback=None
    ):
        self._start_callback = start_callback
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

        target_count = self._start_callback() if self._start_callback else 0
        if not target_count:
            await message.reply_text(
                "Không có process nào đang được theo dõi để bật auto resurrection."
            )
            return

        self._log(f"Received command: /autores ({target_count} process(es))")
        await message.reply_text(
            f"Đã bật auto resurrection cho {target_count} process đang theo dõi."
        )

    def _log(self, message):
        if self._log_callback:
            self._log_callback(message)
