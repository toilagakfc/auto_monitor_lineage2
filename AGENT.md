# Agent.md — QUY TẮC PHÁT TRIỂN AUTO L2 LISTENER TOOL

# 1. TỔNG QUAN DỰ ÁN

Auto L2 Listener Tool là ứng dụng desktop chạy trên Windows, được phát triển bằng Python và PyQt5.

Ứng dụng có nhiệm vụ theo dõi HP của nhiều tiến trình game Lineage 2 theo thời gian thực, gửi thông báo khi nhân vật chết qua Telegram và cho phép người dùng thực hiện thao tác hồi sinh từ xa thông qua Telegram Bot.

## Công nghệ sử dụng

- Python 3.x
- PyQt5
- PyMem
- Windows API (HWND, PID, Win32 API)
- Telegram Bot API
- ConfigParser
- File cấu hình config.ini

## Các chức năng hiện tại

1. Theo dõi HP của nhiều tiến trình game Lineage 2.
2. Chọn cửa sổ game bằng chuột để lấy HWND và PID.
3. Đọc HP từ bộ nhớ tiến trình bằng module và pointer offsets.
4. Cập nhật HP theo từng nhân vật trên giao diện.
5. Gửi thông báo Telegram khi HP bằng 0.
6. Kết nối và ngắt kết nối Telegram Bot.
7. Xử lý lệnh `/start` và `/check`.
8. Hiển thị danh sách nhân vật bằng Inline Keyboard.
9. Xem tên và HP hiện tại của nhân vật.
10. Thực hiện thao tác hồi sinh từ Telegram.
11. Lưu các thiết lập trong config.ini.

---

# 2. NGUYÊN TẮC PHÁT TRIỂN BẮT BUỘC

Mọi thay đổi trong dự án đều phải tuân thủ các nguyên tắc sau.

## 2.1. Bảo toàn kiến trúc hiện tại

- Luôn kiểm tra cấu trúc dự án trước khi chỉnh sửa.
- Không tự ý thiết kế lại toàn bộ kiến trúc.
- Không tự ý di chuyển, đổi tên hoặc xóa file hiện có.
- Không viết lại những module đang hoạt động ổn định nếu không có lý do kỹ thuật rõ ràng.
- Không thay đổi cách các module giao tiếp với nhau khi chưa đánh giá ảnh hưởng.
- Ưu tiên sử dụng lại các module, class, function và service hiện có.
- Không tạo thêm module mới nếu chức năng có thể mở rộng hợp lý từ module hiện tại.

Kiến trúc hiện tại là nền tảng cần được bảo vệ, không phải thứ để Agent tùy ý thay đổi.

## 2.2. Hạn chế tối đa phạm vi chỉnh sửa

Đây là nguyên tắc quan trọng nhất.

Khi nhận yêu cầu mới:

1. Xác định chính xác chức năng cần thêm hoặc sửa.
2. Tìm module đang chịu trách nhiệm cho chức năng đó.
3. Đọc code liên quan để hiểu cách hoạt động hiện tại.
4. Xác định các module phụ thuộc.
5. Chỉ chỉnh sửa những file thực sự cần thiết.
6. Kiểm tra ảnh hưởng đến các chức năng đang hoạt động.

Không chỉnh sửa những module không liên quan.

Không tiện thể refactor những đoạn code khác khi đang triển khai một tính năng mới.

Không thay đổi hàng loạt file chỉ để làm code đẹp hơn.

## 2.3. Không phá vỡ tính tương thích ngược

Trừ khi người dùng yêu cầu rõ ràng:

- Không đổi tên các key trong config.ini.
- Không thay đổi ý nghĩa của các thiết lập hiện tại.
- Không thay đổi cách hoạt động của các lệnh Telegram.
- Không thay đổi logic đọc HP.
- Không thay đổi giao diện và thao tác đang sử dụng.
- Không thay đổi tên hoặc tham số của các function đang được module khác sử dụng.
- Không xóa chức năng hiện có.

Nếu bắt buộc phải thay đổi giao diện giữa các module, cần có phương án tương thích với code cũ.

## 2.4. Không tạo ra sự phức tạp không cần thiết

- Không áp dụng Design Pattern chỉ vì muốn code trông chuyên nghiệp hơn.
- Không tạo quá nhiều class hoặc interface.
- Không tạo nhiều tầng trung gian không có giá trị thực tế.
- Không thêm thư viện bên thứ ba nếu Python hoặc thư viện hiện tại đã đáp ứng được.
- Không tạo service mới trùng chức năng với service hiện có.

Ưu tiên giải pháp đơn giản, dễ hiểu, dễ bảo trì và dễ mở rộng.

---

# 3. QUY TẮC PHÂN CHIA TRÁCH NHIỆM

Mỗi module phải có nhiệm vụ rõ ràng.

Không để một module đảm nhiệm quá nhiều chức năng không liên quan.

## 3.1. Application Layer — Điều phối ứng dụng

Chịu trách nhiệm:

- Khởi chạy ứng dụng.
- Khởi tạo các thành phần.
- Kết nối các service.
- Quản lý vòng đời ứng dụng.
- Đóng ứng dụng và giải phóng tài nguyên.

Quy tắc:

- Không đọc bộ nhớ game trực tiếp tại đây.
- Không xử lý Telegram API trực tiếp tại đây.
- Không chứa logic nghiệp vụ của các chức năng.
- Chỉ thực hiện nhiệm vụ điều phối.

## 3.2. GUI Layer — Giao diện

Chịu trách nhiệm:

- Cửa sổ chính PyQt5.
- Các widget.
- Bảng theo dõi nhân vật.
- Thanh trạng thái.
- Các nút điều khiển.
- Hiển thị thông tin HP.
- Nhận thao tác từ người dùng.

Quy tắc:

- Không đọc bộ nhớ game trực tiếp từ widget.
- Không gọi Telegram API trực tiếp từ widget.
- Không chứa logic nghiệp vụ phức tạp.
- Gọi service tương ứng để thực hiện chức năng.
- Sử dụng Qt Signals và Slots để nhận dữ liệu từ background worker.
- Không cập nhật widget trực tiếp từ thread khác.

## 3.3. Game Process Manager — Quản lý tiến trình game

Chịu trách nhiệm:

- Tìm tiến trình game.
- Lấy PID.
- Lấy HWND.
- Chọn cửa sổ game.
- Kiểm tra tiến trình còn hoạt động.
- Kích hoạt cửa sổ game.
- Quản lý process handle.

Quy tắc:

- Tập trung các thao tác Windows API tại đây.
- Không trộn logic quản lý tiến trình với logic đọc HP.
- Luôn kiểm tra tính hợp lệ của HWND và PID.
- Không giả định PID đã lưu vẫn còn tồn tại.
- Giải phóng tài nguyên khi không còn sử dụng.

## 3.4. Memory Reader — Đọc bộ nhớ

Chịu trách nhiệm:

- Mở tiến trình game.
- Xác định module base address.
- Đọc dữ liệu từ bộ nhớ.
- Giải quyết pointer chain.
- Áp dụng pointer offsets.
- Trả về giá trị HP.

Quy tắc:

- Không phụ thuộc vào GUI.
- Không phụ thuộc vào Telegram.
- Không viết trùng logic đọc pointer ở nhiều nơi.
- Module name và offsets phải có khả năng cấu hình.
- Kiểm tra địa chỉ trước khi đọc.
- Xử lý lỗi khi không thể truy cập bộ nhớ.
- Phân biệt rõ HP bằng 0 và lỗi đọc bộ nhớ.

Kết quả đọc HP phải phân biệt được:

- Đọc thành công, HP lớn hơn 0.
- Đọc thành công, HP bằng 0.
- Đọc bộ nhớ thất bại.
- Tiến trình không còn tồn tại.

Tuyệt đối không tự động chuyển lỗi đọc bộ nhớ thành HP = 0.

## 3.5. Monitoring Service — Dịch vụ theo dõi

Chịu trách nhiệm:

- Quản lý danh sách nhân vật.
- Theo dõi nhiều tiến trình game.
- Lên lịch đọc HP.
- Cập nhật trạng thái nhân vật.
- Phát hiện nhân vật chết.
- Phát hiện nhân vật hồi sinh.
- Phát sự kiện khi HP thay đổi.

Quy tắc:

- Mỗi nhân vật phải có ID riêng biệt và ổn định.
- Không sử dụng số thứ tự dòng trên GUI làm ID nhân vật.
- Không phụ thuộc vào vị trí của nhân vật trên bảng.
- Không tạo nhiều tác vụ theo dõi cho cùng một nhân vật.
- Việc xóa một nhân vật không được ảnh hưởng đến nhân vật khác.
- Phải xử lý khi tiến trình game bị đóng.
- Không cho phép nhiều tác vụ đọc HP chồng chéo trên cùng một nhân vật nếu không có chủ đích.

Thông tin nhân vật nên bao gồm:

- character_id
- character_name
- hwnd
- pid
- hp
- status
- last_updated

## 3.6. Telegram Service — Dịch vụ Telegram

Chịu trách nhiệm:

- Khởi tạo Telegram Bot.
- Kết nối và ngắt kết nối Bot.
- Nhận và xử lý lệnh.
- Tạo Inline Keyboard.
- Gửi tin nhắn.
- Xử lý Callback Query.
- Chuyển yêu cầu đến Application Service.

Quy tắc:

- Không thao tác trực tiếp với widget.
- Không đọc bộ nhớ game trực tiếp.
- Không thực hiện logic hồi sinh trực tiếp trong Telegram Handler.
- Gọi service tương ứng để thực hiện nghiệp vụ.
- Không tạo nhiều vòng lặp polling.
- Xử lý mất kết nối và lỗi Telegram API.
- Kiểm tra callback data trước khi thực thi.
- Kiểm tra quyền truy cập trước các thao tác quan trọng.

Các lệnh hiện có:

### /start

- Lấy Chat ID của cuộc trò chuyện.
- Hiển thị Chat ID cho người dùng.
- Không tự động cấp quyền thực hiện thao tác quan trọng cho mọi người dùng.

### /check

- Lấy danh sách nhân vật đang được theo dõi.
- Hiển thị danh sách bằng Inline Keyboard.
- Sử dụng character_id trong callback data.
- Không sử dụng số thứ tự dòng trên GUI làm callback ID.

### Chọn nhân vật

- Lấy thông tin nhân vật được chọn.
- Hiển thị tên nhân vật.
- Hiển thị HP hiện tại.
- Xử lý trường hợp nhân vật đã bị xóa hoặc không còn được theo dõi.

### Hồi sinh

- Kiểm tra nhân vật được chọn.
- Kiểm tra tiến trình game còn hoạt động.
- Gọi Resurrection Service.
- Trả về kết quả thành công hoặc thất bại.

## 3.7. Resurrection Service — Dịch vụ hồi sinh

Chịu trách nhiệm:

- Xác định nhân vật cần hồi sinh.
- Kiểm tra HWND và PID.
- Kích hoạt đúng cửa sổ game.
- Thực hiện click tại vị trí đã cấu hình.
- Trả về kết quả thực hiện.

Quy tắc:

- Không viết thao tác click trực tiếp trong Telegram Handler.
- Không viết thao tác click trực tiếp trong GUI.
- Tọa độ click phải được quản lý bằng cấu hình.
- Kiểm tra cửa sổ trước khi thực hiện.
- Xử lý cửa sổ bị đóng hoặc không thể kích hoạt.
- Không thực hiện nhiều thao tác hồi sinh đồng thời trên cùng một nhân vật.
- Phải trả về kết quả rõ ràng.

## 3.8. Config Manager — Quản lý cấu hình

Chịu trách nhiệm:

- Đọc config.ini.
- Ghi config.ini.
- Quản lý giá trị mặc định.
- Kiểm tra tính hợp lệ của cấu hình.
- Quản lý việc nâng cấp cấu trúc cấu hình.

Quy tắc:

- Mọi thao tác đọc và ghi cấu hình phải thông qua một nơi quản lý tập trung.
- Không để nhiều module tự đọc và ghi config.ini theo cách riêng.
- Không ghi đè những section không liên quan.
- Không tự ý xóa key cũ.
- Hỗ trợ giá trị mặc định cho cấu hình mới.
- Kiểm tra dữ liệu trước khi sử dụng.
- Xử lý trường hợp config.ini bị thiếu hoặc sai định dạng.

Các thông số có thể cấu hình:

- Số lượng nhân vật tối đa.
- Thời gian polling HP.
- Tên module game.
- Pointer offsets.
- Telegram Bot Token.
- Telegram Chat ID.
- Tọa độ hồi sinh.
- Các tùy chọn ứng dụng.

Không ghi Telegram Bot Token vào log.

---

# 4. QUY TẮC GIAO TIẾP GIỮA CÁC MODULE

Các module phải giao tiếp thông qua những phương thức rõ ràng.

Ưu tiên:

- Python Methods cho các thao tác thông thường.
- Qt Signals và Slots cho giao tiếp với GUI.
- Service Interfaces cho logic nghiệp vụ.
- Events hoặc callbacks cho các sự kiện theo dõi.

Không được:

- Tạo Circular Import.
- Truy cập trực tiếp biến nội bộ của module khác.
- Sử dụng Global Mutable State tùy tiện.
- Import GUI vào các service nghiệp vụ.
- Gọi Telegram Handler trực tiếp từ Memory Reader.
- Để module này phụ thuộc vào chi tiết triển khai nội bộ của module khác.

Hướng phụ thuộc mong muốn:

GUI → Application Services → Core Services → Infrastructure

Các thành phần đọc bộ nhớ, Telegram Client, Windows API và Config Manager phải có khả năng thay thế hoặc kiểm thử độc lập mà không cần viết lại logic nghiệp vụ.

---

# 5. QUY TẮC THREAD VÀ XỬ LÝ ĐỒNG THỜI

Ứng dụng có nhiều tác vụ chạy liên tục:

- Đọc HP.
- Theo dõi tiến trình game.
- Telegram polling.
- Thao tác Windows API.

Do đó, việc quản lý thread là bắt buộc.

Quy tắc:

1. Không đọc HP liên tục trên GUI thread.
2. Không thực hiện Telegram request có khả năng blocking trên GUI thread.
3. Sử dụng QThread, QObject Worker hoặc cơ chế background execution phù hợp.
4. Gửi dữ liệu về GUI thông qua Signals và Slots.
5. Bảo vệ dữ liệu dùng chung khi nhiều thread cùng truy cập.
6. Không tạo worker trùng lặp.
7. Mỗi worker phải có cơ chế start và stop rõ ràng.
8. Khi đóng ứng dụng phải dừng các worker đúng cách.
9. Không tùy tiện terminate thread.
10. Không để rò rỉ tài nguyên hoặc polling loop chạy ngầm.

Vòng đời của mỗi background service nên có:

- initialize()
- start()
- stop()
- cleanup()

Không tạo thread mới mỗi lần nhấn nút nếu worker cũ vẫn đang hoạt động.

---

# 6. QUẢN LÝ DỮ LIỆU VÀ TRẠNG THÁI

Phải phân biệt rõ:

- Danh tính nhân vật.
- Thông tin tiến trình.
- Kết quả đọc bộ nhớ.
- Trạng thái theo dõi.
- Dữ liệu hiển thị trên GUI.

Các trạng thái theo dõi nên bao gồm:

- STOPPED
- CONNECTING
- MONITORING
- DEAD
- PROCESS_UNAVAILABLE
- MEMORY_READ_ERROR

Không được nhầm lẫn lỗi đọc bộ nhớ tạm thời với trạng thái nhân vật chết.

Khi xóa một nhân vật:

- Dừng tác vụ theo dõi.
- Giải phóng tài nguyên tiến trình.
- Xóa trạng thái đang hoạt động.
- Ngăn callback Telegram cũ thực thi thao tác trên nhân vật đã bị xóa.

---

# 7. XỬ LÝ LỖI VÀ GHI LOG

Mọi thao tác quan trọng phải có cơ chế xử lý lỗi.

Quy tắc:

- Không sử dụng except rỗng.
- Không âm thầm bỏ qua exception.
- Không để lỗi của một tiến trình làm crash toàn bộ ứng dụng.
- Không để lỗi một nhân vật ảnh hưởng đến các nhân vật khác.
- Không ghi thông tin nhạy cảm vào log.
- Sử dụng Python logging thay vì print rải rác trong code.
- Thông báo lỗi phải thể hiện rõ nguyên nhân và vị trí xảy ra.

Các mức log:

- DEBUG: Thông tin phục vụ debug.
- INFO: Hoạt động bình thường.
- WARNING: Lỗi có thể phục hồi.
- ERROR: Thao tác thất bại.
- CRITICAL: Lỗi nghiêm trọng của ứng dụng.

Không bao giờ ghi Telegram Bot Token vào log.

---

# 8. QUY TRÌNH THÊM TÍNH NĂNG MỚI

Đây là quy trình bắt buộc mỗi khi nhận yêu cầu phát triển mới.

## Bước 1: Khảo sát code hiện tại

Trước khi viết code:

- Kiểm tra cấu trúc thư mục.
- Đọc các file liên quan.
- Xác định chức năng hiện đang được triển khai ở đâu.
- Xác định các module phụ thuộc.
- Kiểm tra config.ini hiện tại.
- Kiểm tra những chức năng có thể bị ảnh hưởng.

Không được phỏng đoán cấu trúc code khi chưa đọc source code.

## Bước 2: Xác định phương án triển khai

Phải xác định:

- Module nào chịu trách nhiệm cho chức năng mới?
- Có thể sử dụng lại service hiện tại không?
- Có thực sự cần tạo file mới không?
- Có cần thay đổi giao tiếp giữa các module không?
- Có cần thêm cấu hình không?
- Có cần chạy background thread không?
- Có ảnh hưởng đến các chức năng hiện tại không?

Ưu tiên mở rộng service hiện có thay vì tạo service trùng lặp.

## Bước 3: Thực hiện thay đổi

- Chỉ sửa code cần thiết.
- Giữ nguyên những phần không liên quan.
- Tận dụng code hiện có.
- Không tạo logic nghiệp vụ trùng lặp.
- Không thêm dependency không cần thiết.
- Không tự ý thay đổi kiến trúc.
- Đảm bảo chức năng mới được tách biệt hợp lý.

## Bước 4: Tích hợp

Kết nối chức năng mới thông qua các interface hiện tại.

Không bỏ qua service hiện có chỉ vì gọi trực tiếp sẽ nhanh hơn.

Ví dụ:

Khi thêm một lệnh Telegram mới, Telegram Handler phải gọi Application Service tương ứng, không được tự đọc bộ nhớ game hoặc thao tác GUI.

## Bước 5: Kiểm thử

Kiểm tra:

- Chức năng mới hoạt động đúng.
- Các chức năng cũ vẫn hoạt động.
- Cấu hình cũ vẫn sử dụng được.
- Không có thread chạy trùng.
- Không có tài nguyên bị rò rỉ.
- Lỗi được xử lý đúng.
- Không có tác động ngoài phạm vi yêu cầu.

## Bước 6: Báo cáo

Sau khi hoàn thành, phải báo cáo:

- Chức năng đã thêm hoặc sửa.
- Những file đã thay đổi.
- Lý do cần thay đổi từng file.
- File config.ini có thay đổi không.
- Các chức năng cũ có bị ảnh hưởng không.
- Các bài kiểm thử đã thực hiện.
- Những vấn đề còn tồn tại.

---

# 9. QUY TẮC KHI CHỈNH SỬA CODE CŨ

Trước khi chỉnh sửa một module, phải xác định:

1. Module này có thực sự chịu trách nhiệm cho chức năng cần sửa không?
2. Có thể mở rộng thông qua interface hiện tại không?
3. Thay đổi có ảnh hưởng đến module khác không?
4. Có thể cô lập thay đổi không?
5. Có thể giữ nguyên hành vi cũ không?

Không được:

- Viết lại toàn bộ file khi chỉ cần sửa một function.
- Đổi tên public method tùy tiện.
- Đổi tham số function mà không kiểm tra nơi sử dụng.
- Sao chép logic nghiệp vụ sang module khác.
- Tạo Circular Import.
- Đưa workaround tạm thời vào Core Service.
- Refactor code không liên quan.
- Xóa code cũ khi chưa xác định đầy đủ nơi phụ thuộc.

Nếu có thể thêm chức năng mà không cần sửa một module đang hoạt động ổn định, hãy ưu tiên phương án đó.

---

# 10. QUY TẮC BẢO TOÀN CONFIG.INI

config.ini là dữ liệu cấu hình lâu dài của người dùng.

Các quy tắc bắt buộc:

- Không tự động xóa cấu hình cũ.
- Không ghi đè toàn bộ config.ini bằng template mới khi ứng dụng khởi động.
- Không đổi tên section hoặc key hiện có nếu không có yêu cầu.
- Khi thêm cấu hình mới phải có giá trị mặc định phù hợp.
- Không làm mất dữ liệu của các section khác.
- Kiểm tra cấu hình trước khi sử dụng.
- Có cơ chế nâng cấp cấu hình khi cần thay đổi cấu trúc.

Không hardcode những thiết lập có thể thay đổi theo người dùng vào source code.

---

# 11. BẢO MẬT VÀ ĐỘ ỔN ĐỊNH

- Không để lộ Telegram Bot Token.
- Không tin tưởng dữ liệu callback từ Telegram.
- Chỉ cho phép Chat ID được cấp quyền thực hiện thao tác quan trọng.
- Kiểm tra HWND và PID trước khi thao tác.
- Xử lý trường hợp game bị đóng bất ngờ.
- Xử lý Telegram mất kết nối.
- Không retry liên tục không giới hạn.
- Không đọc bộ nhớ quá thường xuyên không cần thiết.
- Giải phóng process handle và tài nguyên hệ thống.
- Không giả định bộ nhớ game luôn có thể truy cập.

Các thao tác kiểm tra quyền phải được thực hiện ở service nghiệp vụ, không chỉ kiểm tra trên giao diện.

---

# 12. QUY TẮC KIỂM THỬ

Mọi chức năng mới nên có kiểm thử phù hợp.

## Unit Test

Ưu tiên kiểm thử:

- Đọc và ghi cấu hình.
- Giải quyết pointer.
- Kiểm tra kết quả đọc HP.
- Chuyển đổi trạng thái nhân vật.
- Phát hiện nhân vật chết.
- Xử lý Telegram command.
- Kiểm tra điều kiện hồi sinh.

## Integration Test

Kiểm tra:

- Monitoring Service kết hợp Memory Reader.
- Telegram Handler kết hợp Application Service.
- GUI nhận tín hiệu từ Monitoring Service.
- Nâng cấp cấu trúc config.ini.

## Regression Test

Sau mỗi thay đổi phải kiểm tra những chức năng liên quan:

- Thêm nhân vật.
- Xóa nhân vật.
- Cập nhật HP.
- Thông báo khi chết.
- Kết nối Telegram.
- Ngắt kết nối Telegram.
- Lệnh /start.
- Lệnh /check.
- Chọn nhân vật.
- Thao tác hồi sinh.

Ưu tiên sử dụng Mock để kiểm thử mà không cần mở game thật hoặc sử dụng Telegram Bot Token thật.

---

# 13. QUY TẮC HIỆU NĂNG

- Không đọc bộ nhớ quá nhiều lần không cần thiết.
- Không cập nhật GUI liên tục khi dữ liệu không thay đổi.
- Không thực hiện tác vụ blocking trên GUI thread.
- Không tạo object không cần thiết trong mỗi chu kỳ polling.
- Tái sử dụng process handle khi còn hợp lệ và an toàn.
- Dừng theo dõi tiến trình không còn hoạt động.
- Không gửi Telegram message trùng lặp.
- Không gửi nhiều thông báo chết cho cùng một sự kiện nhân vật chết.
- Thời gian polling phải có khả năng cấu hình.

---

# 14. TIÊU CHUẨN CODE

- Tuân thủ PEP 8.
- Đặt tên biến, class và function rõ ràng.
- Ưu tiên function ngắn, thực hiện một nhiệm vụ.
- Sử dụng Type Hints khi phù hợp.
- Viết Docstring cho các interface quan trọng.
- Tránh điều kiện lồng nhau quá sâu.
- Hạn chế Global Variables.
- Không sử dụng Magic Numbers.
- Tập trung các hằng số dùng chung.
- Khai báo dependency rõ ràng.
- Ưu tiên Composition thay vì kế thừa không cần thiết.

Không thêm thư viện bên thứ ba nếu không có lý do kỹ thuật rõ ràng.

---

# 15. NHỮNG ĐIỀU AGENT TUYỆT ĐỐI KHÔNG ĐƯỢC LÀM

1. Không tự ý viết lại toàn bộ dự án.
2. Không tự ý thay đổi cấu trúc thư mục.
3. Không sửa các module không liên quan.
4. Không tạo thêm module trùng chức năng.
5. Không phá vỡ interface hiện tại.
6. Không tạo Circular Import.
7. Không đưa logic nghiệp vụ vào GUI.
8. Không đưa GUI dependency vào Core Service.
9. Không chạy tác vụ blocking trên GUI thread.
10. Không làm mất cấu hình hiện tại.
11. Không coi lỗi đọc bộ nhớ là HP = 0.
12. Không cho phép người dùng Telegram chưa được cấp quyền thực hiện thao tác quan trọng.
13. Không tạo thread hoặc polling loop trùng lặp.
14. Không xóa code cũ khi chưa kiểm tra dependency.
15. Không tự ý thêm thư viện mới.
16. Không refactor code ngoài phạm vi yêu cầu.
17. Không thay đổi hành vi hiện tại nếu không được yêu cầu.
18. Không khẳng định đã kiểm thử thành công khi chưa thực sự chạy kiểm thử.

Nếu yêu cầu chưa rõ, hãy khảo sát code trước.

Chỉ hỏi lại khi có quyết định kỹ thuật quan trọng không thể xác định an toàn từ source code.

Nếu yêu cầu bắt buộc phải thay đổi kiến trúc lớn, phải giải thích lý do và xin xác nhận trước khi thực hiện.

---

# 16. ĐIỀU KIỆN HOÀN THÀNH

Một chức năng chỉ được xem là hoàn thành khi:

- Chức năng mới hoạt động đúng yêu cầu.
- Các chức năng cũ không bị phá vỡ.
- Không chỉnh sửa file không cần thiết.
- Không phát sinh Circular Import.
- Thread được quản lý đúng cách.
- Tài nguyên được giải phóng đúng cách.
- config.ini vẫn tương thích.
- Các lỗi có cơ chế xử lý phù hợp.
- Các bài kiểm thử liên quan đã chạy thành công.
- Những thay đổi đã được báo cáo rõ ràng.

---

# 17. TRIẾT LÝ PHÁT TRIỂN DỰ ÁN

Mục tiêu không phải tạo ra một kiến trúc phức tạp nhất.

Mục tiêu là tạo ra một ứng dụng ổn định, dễ bảo trì và dễ mở rộng.

Mọi tính năng mới phải được phát triển như một phần mở rộng của hệ thống hiện tại, không phải lý do để xây dựng lại toàn bộ hệ thống.

Các nguyên tắc quan trọng nhất:

**GIỮ NGUYÊN NHỮNG GÌ ĐANG HOẠT ĐỘNG TỐT.**

**CHỈ THAY ĐỔI NHỮNG GÌ THỰC SỰ CẦN THIẾT.**

**TÁCH BIỆT CHỨC NĂNG ĐỂ DỄ MỞ RỘNG.**

**KHÔNG PHÁ VỠ CẤU TRÚC VÀ HÀNH VI CŨ.**

Khi phải lựa chọn giữa một đợt refactor lớn và một thay đổi nhỏ có thể giải quyết vấn đề, hãy ưu tiên thay đổi nhỏ, trừ khi có lý do kỹ thuật chứng minh điều ngược lại.