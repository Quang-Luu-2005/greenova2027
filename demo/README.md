# Demo biên bản họp

Ứng dụng xử lý bản ghi ngay trên máy qua máy chủ cục bộ tại `127.0.0.1`. Whisper base dùng được khi chưa có mô hình của nhóm. Thư viện `imageio-ffmpeg` cung cấp FFmpeg trong bản cài Windows.

## Cài đặt thủ công trên Windows

Mở PowerShell tại thư mục gốc của repo, cùng cấp với `chay-demo.cmd`. Dùng Python 3.12 bản 64 bit. Nếu máy dùng Python Launcher, có thể thay `python` ở dòng đầu bằng `py -3.12`.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r demo\requirements.txt
.\.venv\Scripts\python.exe -X utf8 demo\server.py --open
```

Mở [trang biên bản](http://127.0.0.1:8791) trên máy đang chạy lệnh. Lần sau chỉ cần chạy dòng cuối. Muốn đổi cổng, thêm `--port 8792` sau `--open`. Nhấn **Ctrl+C** để dừng.

Nếu đã dùng `chay-demo.cmd`, môi trường của trình khởi chạy mặc định nằm tại `%LOCALAPPDATA%\Greenova\demo-py312`. Để dùng lại môi trường riêng đã cài thủ công, đặt `$env:GREENOVA_DEMO_VENV = (Resolve-Path .venv).Path` trước khi chạy `.\chay-demo.cmd` trong cùng phiên PowerShell. Chỉ cần dùng một trong hai cách cài đặt.

## Dùng V6 hoặc V4

Chỉ dùng mô hình nghiên cứu khi đã có quyền sử dụng và có sẵn các tệp riêng trên máy. Chương trình kiểm tra SHA-256 của từng tệp trước khi nạp. Các đường dẫn dưới đây là ví dụ, có thể thay bằng nơi lưu thực tế.

1. Cài môi trường thủ công ở trên. Nếu dùng V6, cài thêm các thư viện suy luận trong môi trường đó. Lệnh thứ hai chỉ cài ChunkFormer để tránh kéo thêm công cụ huấn luyện.

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r demo\requirements-v6.txt
   .\.venv\Scripts\python.exe -m pip install --no-deps chunkformer==1.2.2
   ```

2. Trỏ tới các thư mục đã có. V6 dùng `pytorch_model.pt` của epoch 4,5 cùng `config.yaml`, `global_cmvn` và `vocab.txt`. V4 dùng `large-v3-turbo.pt` cùng `V4.pt`. Bỏ dòng của mô hình chưa có.

   ```powershell
   $env:GREENOVA_V6_DIR = 'D:\models\chunkformer-v6'
   $env:GREENOVA_V4_DIR = 'D:\models\v4'
   $env:BSR_WEB_DATA = 'D:\Greenova-local\meetings'
   .\.venv\Scripts\python.exe -X utf8 demo\server.py --open
   ```

3. Trong **Cuộc họp mới**, chọn **V6 · ChunkFormer** rồi chọn tệp hoặc ghi âm. Để so sánh, tạo cuộc họp mới, chọn **V4 · Whisper Turbo** và nạp lại cùng tệp. Ứng dụng ghi tên mô hình vào từng bản chép và giữ riêng các chỉnh sửa. Các cuộc họp cũ của bản công khai vẫn mang nhãn Whisper base.

Máy đã có môi trường nghiên cứu có thể đặt `BSR05_HOME` hoặc lưu duy nhất đường dẫn thư mục nghiên cứu trong `demo/.env.home` trên máy. Khi có `.cache/chunkformer/venv` bên trong và chưa đặt `GREENOVA_DEMO_VENV`, `chay-demo.cmd` dùng Python ở đó. Cần có các thư viện của demo và FFmpeg. Thư mục mô hình mặc định lần lượt là `runs/kaggle/bsr05-chunkformer-v6-vimd/output/chunkformer-v6` và `runs/v5a/weights` dưới thư mục nghiên cứu.

V6 ước lượng mốc nghe lại theo khung âm thanh khi phát ra từng từ. Vị trí có thể lệch, nhất là lúc nói nhanh hoặc chen lời. Chỉ số trên tập validation trong README không đo khả năng tách giọng. Hãy nghe lại số liệu và các từ như “không”, “chưa” trước khi xác nhận.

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
