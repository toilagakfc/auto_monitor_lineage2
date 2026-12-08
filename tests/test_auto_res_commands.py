import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from telegram_service.commands.auto_res_command import AutoResCommand
from telegram_service.commands.stop_res_command import StopResCommand


class AutoResCommandTests(unittest.IsolatedAsyncioTestCase):
    async def test_autores_starts_controller_for_authorized_chat(self):
        message = Mock()
        message.reply_text = AsyncMock()
        update = SimpleNamespace(
            effective_message=message,
            effective_chat=SimpleNamespace(id=123),
        )
        start = Mock(return_value=3)
        command = AutoResCommand(
            start_callback=start,
            chat_id_callback=lambda: "123",
        )

        await command.handle(update, SimpleNamespace())

        start.assert_called_once_with()
        message.reply_text.assert_awaited_once_with(
            "Đã bật auto resurrection cho 3 process đang theo dõi."
        )

    async def test_stopres_stops_controller_for_authorized_chat(self):
        message = Mock()
        message.reply_text = AsyncMock()
        update = SimpleNamespace(
            effective_message=message,
            effective_chat=SimpleNamespace(id=123),
        )
        stop = Mock(return_value=True)
        command = StopResCommand(
            stop_callback=stop,
            chat_id_callback=lambda: "123",
        )

        await command.handle(update, SimpleNamespace())

        stop.assert_called_once_with()
        message.reply_text.assert_awaited_once_with(
            "Đã dừng auto resurrection."
        )


if __name__ == "__main__":
    unittest.main()
