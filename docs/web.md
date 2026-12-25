# Web biên bản họp

Ứng dụng chép lời ngoại tuyến bằng một lõi duy nhất, hiện là **ChunkFormer V6**. Hai mô hình phụ chỉ phục vụ chia lượt người nói. Người dùng không cần chọn mô hình hay giọng vùng miền.

## Cài đặt và sử dụng

1. Cài FFmpeg trong PATH. Dùng môi trường Python của nhóm tại `.cache/chunkformer/venv/` hoặc kích hoạt môi trường Python tương thích. Máy chủ dùng FastAPI, Uvicorn, NumPy, SoundFile và python-docx. V6 cần PyTorch, torchaudio, ChunkFormer và PyYAML.
2. Đặt bộ trọng số được cấp riêng gồm `config.yaml`, `global_cmvn`, `vocab.txt` và `pytorch_model.pt` tại `runs/kaggle/bsr05-chunkformer-v6-vimd/output/chunkformer-v6/` hoặc đặt biến `GREENOVA_V6_DIR` trỏ tới thư mục chứa bốn tệp này.
3. Để tự chia người nói, cài `sherpa-onnx` và đặt `seg.onnx`, `emb.onnx` tại `.cache/diar-models/`. Nếu bước này lỗi, web giữ bản chép lời và hiện thông báo để thư ký gán người nói.
4. Bấm đúp `chay-web.bat` để mở [ứng dụng trên máy](http://localhost:8790). Chọn tệp hoặc chỉ ghi micro khi mọi người đã đồng ý. Micro lưu xuống đĩa mỗi hai giây. Việc chép lời bắt đầu sau khi dừng ghi.
5. Bấm vào từ để nghe lại. Dùng **N** để đến chỗ tô vàng tiếp theo, **Y** để xác nhận và **E** để sửa. Kiểm tra cả số liệu, mã thiết bị, từ phủ định và người nói trước khi xuất Word. Chỗ chưa xác nhận vẫn được tô vàng trong tệp.

Máy chủ chỉ nghe trên `127.0.0.1`. Dữ liệu nằm trong `runs/web/`, ngoài Git. Đóng cửa sổ máy chủ để tắt ứng dụng.

## Nâng cấp từng phần

| Thành phần | Vai trò và cách cập nhật |
|---|---|
| [Lõi chép lời](../web/recognizers.py) | Cập nhật `VERSION`, đường dẫn, danh sách tệp, mã kiểm tra và cách nạp trọng số khi đổi lõi. `load()` trả về một đối tượng có hàm `words(x)`. Mỗi dòng đầu ra gồm thời điểm đầu và cuối tính bằng giây trong đoạn, từ và độ tin cậy từ 0 đến 1. |
| [Âm thanh và chia người nói](../web/engine.py) | Chuyển âm thanh về một kênh 16 kHz, cắt đoạn tối đa 28 giây. Phần chia người nói chạy riêng trên CPU. `seg.onnx` phân đoạn tiếng nói, `emb.onnx` tạo đặc trưng giọng dùng để gom nhóm. Có thể giữ nguyên cả hai khi đổi lõi chép lời. |
| [Xử lý văn bản](../web/rewrite.py) | Đặt dấu chấm theo khoảng nghỉ, hiển thị số, chia đoạn theo lượt nói và đánh dấu từ có độ tin cậy thấp hoặc nằm trong vùng chồng giọng phát hiện được. Khi đổi lõi, đo lại độ chính xác của cảnh báo trên bản ghi có lời đối chiếu. |
| [Giao diện](../web/static/app.js) và [xuất Word](../web/minutes.py) | Có thể thêm tính năng nghe lại, hiệu đính và xuất bản mà không thay trọng số. |

Khởi động lại máy chủ sau khi cập nhật lõi. Cuộc họp đã xử lý giữ bản chép và chỉnh sửa đã lưu. Cuộc họp đang chờ, đang xử lý dở hoặc được yêu cầu thử lại sẽ dùng lõi hiện hành. Trường `model` trong dữ liệu đã xử lý ghi nguồn gốc bản chép. Khi tạo cuộc họp, bỏ trường này khỏi yêu cầu `POST /api/meetings`. Dùng `GET /api/status` để kiểm tra tệp và thư viện trước khi tạo cuộc họp.

## Số đo ngày 23/12/2026

Các số đo dưới đây thuộc đợt thử nghiệm trước đây. Cột V6 là kết quả chép một lượt. V4 và V6 + V4 chỉ dùng để đối chiếu lịch sử. Nhóm chưa đo lại tốc độ xử lý của phiên bản hiện hành.

Độ chính xác, trên 438 đoạn valid của ViMD. Tập này đã dùng để chọn epoch của V6, nên con số có thể hơi đẹp hơn thực tế.

| Việc đo | V4 | V6 | V6 + V4 |
|---|---|---|---|
| WER tất cả / Quảng Ngãi (22 đoạn) | 12,4% / 19,3% | 10,1% / 12,8% | như V6 |
| Số từ bị tô vàng | chưa đo | 18,0% (cách cũ), 5,9% (chỉ V6) | 9,4% |
| Số từ sai được tô vàng | chưa đo | 52% (cách cũ), 43% (chỉ V6) | 61% |

Tốc độ, trên máy i5-12450H và GPU 4 GB. Các bản thử là hội thoại ghép từ ViMD, chưa phải cuộc họp thật.

| Việc đo | Bản 22/12 (V4) | Bản thử 23/12 |
|---|---|---|
| Bản ghi 2,5 phút | 43 giây | 20 giây |
| Bản ghi 12 phút, 6 người | 3 phút 20 giây | 72 giây |
| Mở V6 | 40 giây | 6 giây, mở sẵn khi bật web |

- **Độ chắc của V6:** bỏ xác suất "chưa nói gì" ra khỏi phép tính. Phần đó đo thời điểm, không đo từ, nên trước đây làm nhiều từ đúng bị tô vàng.
- **Chia người nói:** bước trượt 0,2 thay cho 0,1 nên nhanh gấp đôi, lỗi trung bình trên 5 hội thoại thử không đổi (14,5% so với 14,6%). Ngưỡng gộp giọng 0,65 thay cho 0,5 để bớt tách một người thành nhiều người khi không nhập số người.
- **Windows** làm chậm chương trình không có cửa sổ, có lúc tới 4 lần. Web tự tắt chế độ này cho riêng nó.

## Kho mã đã tham khảo

Không sao chép mã, chỉ học cách làm.

| Kho mã | Giấy phép | Điều học được |
|---|---|---|
| [Speakr](https://github.com/murtaza-nasir/speakr) | AGPL-3.0 | Lưu micro liên tục khi đang ghi, bấm câu để nghe lại |
| [Scriberr](https://github.com/rishikanthc/Scriberr) | MIT | Tô từ đang phát |
| [oTranscribe](https://github.com/oTranscribe/oTranscribe) | MIT | Sửa chữ bằng phím tắt ngay cạnh trình phát |

## Giới hạn

- V6 học từ ViMD (CC BY-NC-ND), nên bản này chỉ để nghiên cứu và trình diễn.
- Trong phép thử chỉ dùng V6, màu vàng bắt được khoảng 43% từ sai. Luôn nghe lại số liệu, mã thiết bị và ý phủ định.
- Hai giọng giống nhau có thể bị gộp làm một. Trên các hội thoại thử khó, khoảng 20–28% thời gian bị gán nhầm người, kể cả khi đã nhập đúng số người.

Kiểm thử trong môi trường có pytest và httpx bằng `python -X utf8 -B -m pytest tests/test_web.py`. Các bài này dùng dữ liệu mô phỏng và không cần trọng số.
