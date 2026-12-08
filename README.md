# Auto L2 Listener Tool

Ứng dụng desktop Windows dùng PyQt5 để theo dõi HP của nhiều tiến trình game Lineage 2 theo thời gian thực, gửi cảnh báo chết nhân vật qua Telegram và hỗ trợ tương tác hồi sinh trực tiếp qua Telegram Bot.

## Tính năng

- Theo dõi tối đa số hàng được cấu hình trong `config.ini`.
- Chọn cửa sổ game bằng chuột để lấy `HWND` và Process ID (PID).
- Đọc HP từ bộ nhớ tiến trình bằng PyMem theo module và pointer offsets.
- Cập nhật HP theo từng hàng trên giao diện PyQt5.
- Gửi Telegram khi nhân vật có HP bằng `0`/chết.
- Kết nối và ngắt Telegram bằng một nút trên status bar.
- Telegram `/start` hiển thị Chat ID của cuộc trò chuyện.
- Telegram `/check` liệt kê nhân vật đang hoạt động qua inline keyboard.
- Telegram `/res <tên nhân vật>` kích hoạt cửa sổ tương ứng và click vị trí hồi sinh.
- Telegram `/autores` bật hồi sinh tự động cho các process đang theo dõi; `/stopres` tắt tính năng này.
- Chọn nhân vật trong Telegram để xem tên và HP hiện tại.
- Nút `Hồi sinh` kích hoạt cửa sổ game tương ứng và click vị trí quy định.
- Lưu Telegram Bot Token và Chat ID vào `config.ini`.

## Yêu cầu

- Windows
- Python 3.9 hoặc mới hơn
- Telegram Bot Token từ [BotFather](https://t.me/BotFather)
- Quyền truy cập bộ nhớ của tiến trình game
- Các process/window API của Windows (`pywin32`)

## Cài đặt

Tạo và kích hoạt virtual environment:

```powershell
py -3.12 -m venv env
.\env\Scripts\Activate.ps1
```

Cài dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Cấu hình

Chạy ứng dụng một lần để tạo `config.ini` nếu file chưa tồn tại:

```ini
[Main]
maxrows = 5
w = 720
h = 500
res_width = 1280
res_height = 720

[TELEGRAM]
token =
chatid =
```

Trong giao diện:

1. Mở menu **Tools > TelegramBot Config**.
2. Nhập Bot Token.
3. Nhập Telegram Chat ID đích.
4. Xác nhận và dùng menu **File > Save All Profile** để lưu cấu hình.
5. Bấm **Connect** trên status bar để bắt đầu Telegram polling.

Gửi `/start` cho bot để lấy Chat ID. Bot chỉ có thể chủ động gửi tin nhắn tới chat đã biết và đã cho phép bot tương tác.

## Chạy ứng dụng

```powershell
python main.py
```

## Sử dụng

1. Kết nối Telegram.
2. Với mỗi hàng, nhập tên nhân vật.
3. Nhấn **Get PID**.
4. Nhấn chuột phải lên cửa sổ Lineage 2 trong thời gian lấy PID.
5. Ứng dụng lưu PID và HWND vào hàng tương ứng.
6. Nhấn **Start Đọc HP** để bắt đầu theo dõi.
7. Khi HP về `0`, ứng dụng gửi cảnh báo tới Chat ID đã cấu hình.
8. Dùng `/check` trong Telegram để xem danh sách nhân vật đang hoạt động và thao tác hồi sinh, hoặc gửi `/res <tên nhân vật>` để kích hoạt cửa sổ và click hồi sinh trực tiếp.
9. Bấm **AutoRes** trên giao diện hoặc gửi `/autores` để lần lượt xử lý các process đang được theo dõi có HP bằng `0`. Tool click lại mỗi 5 giây cho đến khi HP lớn hơn `0`, rồi chuyển sang process chết tiếp theo.
10. Bấm **StopRes** hoặc gửi `/stopres` để dừng auto resurrection. Việc này không dừng các luồng đọc HP.

Nhấn **Stop** để kết thúc luồng theo dõi của một hàng.

`/res` tìm chính xác tên (không phân biệt chữ hoa/thường) trong các hàng đang theo dõi. Lệnh và nút hồi sinh trong `/check` chỉ dùng được từ Chat ID đã cấu hình. Cửa sổ game được đổi kích thước về `res_width` × `res_height` nếu kích thước hiện tại khác; sau đó tool kích hoạt cửa sổ và giữ chuột trái 50 ms tại vị trí tâm cửa sổ, lệch trái 50 px và xuống 60 px. Các giá trị mặc định là 1280 × 720; chỉnh chúng trong `[Main]` của `config.ini` nếu cần.

## Luồng hoạt động

```text
PyQt5 Main Thread
  ├── PIDListener
  │     └── PyWin32 window/PID detection
  ├── RowController
  │     └── Worker thread per row
  │           └── botModel.monitor_process()
  │                 ├── Pymem attach process
  │                 ├── Resolve pointer chain
  │                 └── Read/update HP every 0.2 seconds
  ├── TelegramManager
  │     ├── python-telegram-bot listener thread
  │     ├── /start, /check, /res, /autores, and /stopres commands
  │     ├── Inline callback handling
  │     └── ResService window automation
  └── AutoResurrectionController
        ├── Receives HP updates from botModel
        └── Retries each dead monitored process every 5 seconds, sequentially
```

Giao diện chính không bị block bởi vòng lặp đọc HP hay Telegram polling.

## Telegram commands

| Command | Chức năng |
| --- | --- |
| `/start` | Trả về Chat ID của cuộc trò chuyện |
| `/check` | Hiển thị danh sách nhân vật đang theo dõi |
| `/res <tên nhân vật>` | Kích hoạt cửa sổ nhân vật và click hồi sinh |
| `/autores` | Bật auto resurrection cho các process đang theo dõi |
| `/stopres` | Dừng auto resurrection |

Sau khi chọn nhân vật bằng `/check`, Telegram hiển thị HP hiện tại và hai hành động: **Hồi sinh** hoặc **Hủy bỏ**.

## Cấu trúc dự án

```text
telegram_pyqt5_tool/
├── main.py                         # Khởi chạy ứng dụng PyQt5
├── models/
│   └── bot_model.py                # Đọc pointer và HP bằng PyMem
├── ui/
│   ├── main_window.py              # Điều phối UI, cấu hình và tín hiệu
│   ├── row_widget.py               # Widget một hàng nhân vật
│   └── controllers/
│       ├── pid_listener.py         # Lấy HWND/PID bằng chuột
│       └── row_controller.py       # Quản lý luồng theo dõi từng hàng
├── telegram_service/
│   ├── telegram_manager.py         # Lifecycle Telegram polling
│   ├── command_manager.py          # Đăng ký command/callback
│   ├── registry_manager.py         # Registry command Telegram
│   ├── access_control.py           # Giới hạn thao tác theo Chat ID cấu hình
│   ├── commands/                   # /start, /check, /res, /autores, /stopres
│   └── callbackqueryinline/        # Xử lý inline keyboard
├── services/
│   ├── check_service.py            # Placeholder business logic
│   ├── res_services.py             # Kích hoạt cửa sổ, resize và click
│   └── auto_resurrection.py        # Điều phối hồi sinh tự động tuần tự
├── config/
│   ├── config_manager.py           # Đọc/lưu config.ini
│   └── static_value.py             # Cấu hình mặc định và offset
├── utils/
│   ├── autosender.py
│   ├── command_parser.py
│   ├── function.py                 # Tạo và đọc config.ini
│   └── logger.py
└── ui/widgets/
    ├── FrmMain.ui
    └── FrmKey.ui
```

## Cấu trúc memory

`botModel.resolve_pointer()` đọc:

```text
module base + StaticValues.BASE_OFFSET
-> pointer chain theo HP_OFFSETS
-> địa chỉ chứa HP
```

Giá trị offset trong `config/static_value.py` phụ thuộc phiên bản game/module cụ thể. Nếu cập nhật hoặc chạy bản game khác, pointer chain có thể không còn hợp lệ.

## Build executable

Dự án có cấu hình PyInstaller tại `main.spec`. Cài công cụ build riêng:

```powershell
python -m pip install pyinstaller
pyinstaller main.spec
```

PyInstaller tạo Windows executable tại `dist/main.exe`. Lưu ý: cấu hình hiện tại chưa đóng gói các file `ui/widgets/*.ui` hay `config.ini` vào bundle, nên khi phân phối executable cần giữ các thư mục/file runtime tương ứng cạnh `dist/main.exe` hoặc cập nhật `main.spec`.

## Bảo mật

- Không commit Bot Token, Chat ID hoặc `config.ini`.
- `config.ini` đã được `.gitignore` loại khỏi Git.
- Nếu Bot Token từng được commit hoặc chia sẻ, revoke/regenerate token bằng BotFather.
- Không chạy tool trên tiến trình hoặc tài khoản mà bạn không có quyền giám sát.
