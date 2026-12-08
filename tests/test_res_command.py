import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

from telegram_service.commands.res_command import ResCommand


class ResCommandTests(unittest.IsolatedAsyncioTestCase):
    async def test_resolves_exact_character_name_and_uses_configured_size(self):
        row = SimpleNamespace(
            name=SimpleNamespace(text=lambda: "Alice"),
            txt_hwnd=SimpleNamespace(text=lambda: "321"),
            txt_pid=SimpleNamespace(text=lambda: "654"),
        )
        message = Mock()
        message.reply_text = AsyncMock()
        update = SimpleNamespace(
            effective_message=message,
            effective_chat=SimpleNamespace(id=123),
        )
        context = SimpleNamespace(args=["alice"])
        command = ResCommand(
            row_callback=lambda: [row],
            res_width=1440,
            res_height=900,
            chat_id_callback=lambda: "123",
        )

        with patch("telegram_service.commands.res_command.ResService") as service:
            await command.handle(update, context)

        service.assert_called_once_with(321, 1440, 900, 654)
        service.return_value.rescue_window.assert_called_once_with()
        message.reply_text.assert_awaited_once_with(
            "Đã thực hiện thao tác hồi sinh cho alice."
        )

    async def test_rejects_command_from_unconfigured_chat(self):
        message = Mock()
        message.reply_text = AsyncMock()
        update = SimpleNamespace(
            effective_message=message,
            effective_chat=SimpleNamespace(id=456),
        )
        command = ResCommand(
            row_callback=lambda: [],
            chat_id_callback=lambda: "123",
        )

        with patch("telegram_service.commands.res_command.ResService") as service:
            await command.handle(update, SimpleNamespace(args=["Alice"]))

        service.assert_not_called()
        message.reply_text.assert_awaited_once_with(
            "Bạn không có quyền sử dụng lệnh này."
        )


if __name__ == "__main__":
    unittest.main()
