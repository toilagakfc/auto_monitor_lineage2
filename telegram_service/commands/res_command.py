import asyncio

from telegram import Update
from telegram.ext import ContextTypes

from services.res_services import ResService
from telegram_service.access_control import is_authorized_chat
from telegram_service.commands.base_command import BaseTelegramCommand


class ResCommand(BaseTelegramCommand):
    name = "res"

    def __init__(
        self,
        log_callback=None,
        row_callback=None,
        res_width=500,
        res_height=500,
        chat_id_callback=None
    ):
        self._log_callback = log_callback
        self._row_callback = row_callback
        self._res_width = res_width
        self._res_height = res_height
        self._chat_id_callback = chat_id_callback

    async def handle(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        message = update.effective_message
        if not message:
            return

        if not is_authorized_chat(
            update,
            self._chat_id_callback() if self._chat_id_callback else None
        ):
            await message.reply_text("Bạn không có quyền sử dụng lệnh này.")
            return

        name = " ".join(context.args or []).strip()
        if not name:
            await message.reply_text("Cách dùng: /res <tên nhân vật>")
            return

        rows = self._row_callback() if self._row_callback else []
        matches = [
            row for row in rows
            if row.name.text().strip().casefold() == name.casefold()
        ]
        if not matches:
            await message.reply_text(
                f"Không tìm thấy nhân vật đang theo dõi: {name}"
            )
            return
        if len(matches) > 1:
            await message.reply_text(
                f"Có nhiều nhân vật trùng tên '{name}'. Hãy đặt tên duy nhất."
            )
            return

        row = matches[0]
        try:
            hwnd = int(row.txt_hwnd.text())
            pid = int(row.txt_pid.text())
        except ValueError:
            await message.reply_text(
                f"Không có HWND/PID hợp lệ cho nhân vật: {name}"
            )
            return

        self._log(f"Received command: /res {name}")
        try:
            await asyncio.to_thread(
                ResService(
                    hwnd,
                    self._res_width,
                    self._res_height,
                    pid
                ).rescue_window
            )
        except Exception as exc:
            self._log(f"Failed to execute /res for {name}: {exc}")
            await message.reply_text(f"Không thể hồi sinh {name}: {exc}")
            return

        await message.reply_text(f"Đã thực hiện thao tác hồi sinh cho {name}.")

    def _log(self, message):
        if self._log_callback:
            self._log_callback(message)
