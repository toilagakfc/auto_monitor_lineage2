from telegram import Update
from telegram.ext import ContextTypes

from telegram_service.commands.base_command import (
    BaseTelegramCommand
)

class StartCommand(BaseTelegramCommand):

    name = "start"

    def __init__(self, log_callback=None):
        self._log_callback = log_callback

    async def handle(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ):
        if not update.effective_message:
            return

        self._log(
            "Received command: /start"
        )
        
        await update.effective_message.reply_text(
            "Your Chat Id: %s" %context._chat_id
        )

    def _log(self, message):
        if self._log_callback:
            self._log_callback(message)