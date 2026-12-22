# Demo biên bản họp

Ứng dụng chạy một máy chủ cục bộ tại `127.0.0.1`. Trình duyệt gửi bản ghi đến máy chủ này. Whisper base xử lý tiếng Việt trên máy, không yêu cầu khóa API hay bộ dữ liệu của nhóm. Thư viện `imageio-ffmpeg` cung cấp FFmpeg trong bản cài Windows.

## Cài đặt thủ công trên Windows

Mở PowerShell tại thư mục gốc của repo, cùng cấp với `chay-demo.cmd`. Dùng Python 3.12 bản 64 bit. Nếu máy dùng Python Launcher, có thể thay `python` ở dòng đầu bằng `py -3.12`.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r demo\requirements.txt
.\.venv\Scripts\python.exe -X utf8 demo\server.py --open
```

Mở [trang biên bản](http://127.0.0.1:8791) trên máy đang chạy lệnh. Lần sau chỉ cần chạy dòng cuối. Muốn đổi cổng, thêm `--port 8792` sau `--open`. Nhấn **Ctrl+C** để dừng.

Nếu đã dùng `chay-demo.cmd`, môi trường của trình khởi chạy mặc định nằm tại `%LOCALAPPDATA%\Greenova\demo-py312`. Để dùng lại môi trường riêng đã cài thủ công, đặt `$env:GREENOVA_DEMO_VENV = (Resolve-Path .venv).Path` trước khi chạy `.\chay-demo.cmd` trong cùng phiên PowerShell. Chỉ cần dùng một trong hai cách cài đặt.

## Thử trước khi trình bày

1. Chọn một bản ghi thử ngắn có sự đồng ý của người nói. Để chuẩn bị dùng ngoại tuyến, hoàn tất lần chép đầu tiên khi còn mạng. Mô hình mặc định nằm trong `%USERPROFILE%\.cache\whisper` nếu chưa cấu hình thư mục bộ nhớ đệm khác.
2. Nghe lại bằng cách bấm vào một từ hoặc mốc thời gian. Bật **Hiện nguyên văn để đối chiếu** để xem lời mô hình nhận dạng trước bước định dạng. Phần này cũng có thể có lỗi.
3. Gán người nói cho từng đoạn. Nếu cần, dùng **Thêm người**. Kiểm tra cả hai giá trị trong câu tự đính chính. Với chỗ bị che, ghi rõ phần chưa nghe được.
4. Sửa nội dung, bấm **Lưu** và chọn các đoạn cần đưa vào phần kết luận hoặc việc cần làm. Mở tệp Word vừa tải để kiểm tra trước khi chia sẻ.

## Khi gặp sự cố

- **Chưa thấy trang** — đợi cài thư viện xong, kiểm tra cửa sổ lệnh và mở đúng cổng. Mở trực tiếp `demo/static/index.html` sẽ thiếu máy chủ xử lý.
- **Không có micro** — có thể dùng **Chọn tệp**. Khi ghi trực tiếp, trình duyệt cần quyền micro và có thể lưu các phần âm thanh ngay trong lúc ghi.
- **Tải mô hình bị ngắt** — kiểm tra dung lượng đĩa, kết nối mạng rồi bấm **Thử lại**. Chạy trên CPU có thể mất nhiều thời gian với bản ghi dài.
- **Quản lý dữ liệu** — dùng **Xóa** trong ứng dụng nếu cần bỏ một cuộc họp. Bản Word đã tải và bản gốc do người dùng chọn vẫn nằm ở nơi lưu riêng. Không mở cổng ứng dụng cho máy khác.
