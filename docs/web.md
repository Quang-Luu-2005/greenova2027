# Web biên bản họp

Bấm đúp `chay-web.bat`, trình duyệt sẽ mở `http://localhost:8790`. Đóng cửa sổ đen để tắt. Cần `ffmpeg` trong PATH và GPU có khoảng 2,5 GB VRAM trống.

## Chọn mô hình

| Lựa chọn | Khi nào dùng |
|---|---|
| **V6, đối chiếu bằng V4** (mặc định) | V6 chép lời. V4 nghe lại để đặt dấu câu, viết hoa tên riêng và chỉ ra chỗ hai bản khác nhau |
| Chỉ V6, nhanh hơn | Cần bản chép nhanh. V6 không viết dấu câu nên chấm câu theo khoảng nghỉ, câu thường dài và thiếu dấu |
| Chỉ V4, bản cũ | So sánh |

Chữ trong biên bản luôn là chữ của V6. V4 không tự sửa chữ nào; thư ký nghe lại rồi mới chọn. Nếu V4 lỗi giữa chừng (thường do thiếu VRAM), web vẫn trả bản V6 và ghi rõ phần chưa đối chiếu.

## Luồng xử lý

1. Nhận tệp ghi âm hoặc micro. Micro được lưu xuống đĩa mỗi 2 giây, đóng nhầm trang vẫn giữ được phần đã ghi.
2. `web/engine.py` cắt âm thanh ở chỗ im nhất, dài tối đa 28 giây. V6 chép trước, chữ hiện ngay. V4 nghe lại 4 đoạn một lượt. Phần chia người nói chạy song song trên CPU.
3. `web/rewrite.py` so hai bản (`cross`), rồi làm sạch: bỏ từ đệm và từ lặp, đổi số đọc thành chữ số khi chắc chắn, gộp theo người nói. Không thêm ý, không tóm tắt.
4. Thư ký nghe lại chỗ tô vàng: **Y** là đúng, **U** là dùng bản nghe thứ hai, **E** là tự sửa, **N** là chỗ tiếp theo.
5. `web/minutes.py` xuất tệp Word. Chỗ chưa nghe lại vẫn được tô vàng trong tệp.

Dữ liệu nằm trong `runs/web/`, ngoài Git. Máy chủ chỉ nghe trên `127.0.0.1`. Muốn máy khác dùng micro qua mạng nội bộ thì phải thêm HTTPS và đăng nhập.

## Số đo ngày 23/12/2026

Độ chính xác, trên 438 đoạn valid của ViMD. Tập này đã dùng để chọn epoch của V6, nên con số có thể hơi đẹp hơn thực tế.

| Việc đo | V4 | V6 | V6 + V4 |
|---|---|---|---|
| WER tất cả / Quảng Ngãi (22 đoạn) | 12,4% / 19,3% | 10,1% / 12,8% | như V6 |
| Số từ bị tô vàng | chưa đo | 18,0% (cách cũ), 5,9% (chỉ V6) | 9,4% |
| Số từ sai được tô vàng | chưa đo | 52% (cách cũ), 43% (chỉ V6) | 61% |

Tốc độ, trên máy i5-12450H và GPU 4 GB. Các bản thử là hội thoại ghép từ ViMD, chưa phải cuộc họp thật.

| Việc đo | Bản 22/12 (V4) | Bản này |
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

- V4 và V6 học từ ViMD (CC BY-NC-ND), nên bản này chỉ để nghiên cứu và trình diễn.
- Màu vàng vẫn bỏ sót khoảng 4 trong 10 từ sai. Luôn nghe lại số liệu, mã thiết bị và ý phủ định.
- Hai giọng giống nhau có thể bị gộp làm một. Trên các hội thoại thử khó, khoảng 20–28% thời gian bị gán nhầm người, kể cả khi đã nhập đúng số người.

Kiểm thử: `.cache/chunkformer/venv/Scripts/python.exe -X utf8 -B -m pytest tests/test_web.py`
