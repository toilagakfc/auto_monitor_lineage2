# Telegram PyQt5 Listener Tool

Desktop tool sử dụng Python + PyQt5 để listen Telegram Bot events.

## Requirements

- Python 3.9+
- Telegram Bot Token

## Installation

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Cài dependency:

```bash
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

## Usage

1. Tạo bot bằng BotFather và lấy Bot Token.
2. Nhập token vào `Bot Token`.
3. Click `Connect`.
4. Khi thành công UI sẽ hiện `Connected`.
5. Bot bắt đầu polling Telegram.
6. Gửi command cho bot:

```text
/res John
```

7. Console sẽ in:

```text
Processing /res for: John
```

## Threading Architecture

```text
PyQt5 Main Thread
       |
       +---- TelegramManager
                  |
                  v
          Telegram Listener Thread
                  |
                  v
          /res Command Handler
                  |
                  v
          ThreadPoolExecutor
                  |
                  v
          ResService.process_res()
```

UI không bị block bởi Telegram polling hoặc `/res` processing.

## Important Telegram Limitation

Telegram Bot API không cho phép bot tự chủ động gửi tin nhắn tới một user/chat mà bot chưa được user bắt đầu tương tác trước.

Vì vậy requirement "khi Telegram khởi tạo xong gửi `bot started`" cần có một `chat_id` đích đã biết.

Trong MVP hiện tại, startup được log là:

```text
Bot started
```

Nếu muốn gửi message thật, có thể thêm cấu hình `Startup Chat ID`, sau đó:

```python
await self._application.bot.send_message(
    chat_id=STARTUP_CHAT_ID,
    text="bot started"
)
```

## Future Extensions

Có thể mở rộng command dispatcher:

```text
/res <name>
/status
/start
/stop
```

và thay `ResService.process_res()` bằng business logic thực tế.
