# Greenova 2027

**BSR05 · Bảng B · Sản phẩm hiện hữu / Prototype** — [Phạm vi bài toán và kịch bản kiểm thử](docs/bsr05/pham-vi-bai-toan.md) · [Ràng buộc, thang điểm và hồ sơ dự thi](docs/bsr05/rang-buoc-bang-b.md) · [Bản thuyết minh](docs/bsr05/main.pdf)

Nhóm phát triển công cụ chép lời ngoại tuyến cho cuộc họp trực tiếp thu bằng một micrô chung. Thư ký có thể nghe lại từng đoạn theo mốc thời gian để kiểm tra số liệu, mã thiết bị và từ phủ định trước khi lập biên bản.

## Chạy demo trên Windows

**Demo hỗ trợ V6 · ChunkFormer, V4 · Whisper Turbo và Whisper base.** Khi máy có sẵn mô hình nghiên cứu và thư viện tương ứng, ứng dụng ưu tiên V6 rồi đến V4. Bản tải từ GitHub chạy được với Whisper base trên CPU. Repo không chứa trọng số V6, V4 hay bản ghi của nhóm. Xem [cách kết nối mô hình cục bộ](demo/README.md#dùng-v6-hoặc-v4).

1. Cài Python 3.12 bản 64 bit, chọn **Add Python to PATH** khi cài đặt.
2. [Tải mã nguồn dạng ZIP](https://github.com/Quang-Luu-2005/greenova2027/archive/refs/heads/main.zip) rồi giải nén toàn bộ. Có thể dùng `git clone https://github.com/Quang-Luu-2005/greenova2027.git` nếu đã cài Git.
3. Mở thư mục vừa giải nén, nhấp đúp **`chay-demo.cmd`**. Giữ cửa sổ lệnh mở. Nếu trình duyệt chưa tự bật, mở [http://127.0.0.1:8791](http://127.0.0.1:8791) trên chính máy đó.
4. Kiểm tra **Mô hình nhận dạng** trước khi bấm **Chọn tệp** để thử một bản ghi ngắn (WAV, MP3 hoặc M4A). Nếu dùng micro, xin phép người tham gia trước khi bấm **Bắt đầu ghi âm**, sau đó bấm **Dừng và tạo biên bản**.
5. Bấm mốc thời gian để nghe lại. Chọn **Sửa** rồi **Lưu**. Gán người nói và đánh dấu **Kết luận** hoặc **Việc cần làm** nếu phù hợp. Cuối cùng chọn **Tải biên bản Word**.

Lần đầu cần Internet để cài thư viện. Whisper base tải khoảng 139 MiB khi dùng lần đầu. V6 và V4 đọc trọng số có sẵn trên máy. Nhấn **Ctrl+C** trong cửa sổ lệnh để dừng. Nếu cổng đang bận hoặc máy thiếu trình khởi chạy Python, xem [hướng dẫn chạy thủ công](demo/README.md).

**Dữ liệu thử** mặc định nằm trong `%USERPROFILE%\.greenova-demo\meetings` hoặc thư mục `BSR_WEB_DATA` đã cấu hình. Khi trình khởi chạy dùng môi trường ChunkFormer của nhóm, dữ liệu mặc định nằm trong `%BSR05_HOME%\runs\demo`. Thư mục này chứa cả bản ghi gốc và lời chép. Chỉ dùng tệp được phép sử dụng. Không đưa thư mục này hoặc biên bản xuất ra lên GitHub.

Các vị trí tô vàng chỉ gợi ý chỗ cần nghe lại. Hãy đối chiếu cả số liệu, mã thiết bị và từ phủ định dù không được tô màu. Bản demo chưa tách tự động các giọng nói chồng nhau.

## Kết quả thử nghiệm ngày 22/12/2026

Trên **438 đoạn ViMD của 344 người nói**, V6 giảm 615 lỗi từ so với V4. Bảng dưới ghi tỷ lệ lỗi từ (WER) trên tập dùng để chọn mô hình. WER càng thấp càng tốt.

| Nhóm | Số mẫu | V4 | V6 |
| --- | ---: | ---: | ---: |
| Toàn bộ đơn thoại | 438 | 12,43% | 10,08% |
| Bắc | 169 | 8,74% | 7,85% |
| Trung | 155 | 18,30% | 13,09% |
| Nam | 114 | 9,98% | 9,36% |
| Quảng Ngãi, thuộc nhóm Trung | 22 | 19,35% | 12,77% |
| Đổi lượt mô phỏng | 20 cặp | 16,46% | 14,20% |

Nhóm **giữ V4 làm mốc** vì số lỗi từ khóa phủ định tăng từ 21 lên 23 và lỗi số tăng từ 138 lên 141 khi cộng hai phép thử. Các cặp đổi lượt dùng lại câu trong tập đơn thoại. Nhóm cần đánh giá thêm trên hội thoại thực tế, nhất là lời tự sửa và lời nói chồng nhau.

[Phân tích V6 và giới hạn phép đo](result/bsr05/v6/README.md) · [13 lần đánh giá trong quá trình học](result/bsr05/v6/epochs.csv) · [So sánh ChunkFormer gốc](result/bsr05/chunkformer/README.md) · [Thử ghép V3 và V4](result/bsr05/v5a/README.md)

**Bộ kiểm thử nội bộ** gồm 18 bài đọc, chia thành 56 đoạn đã đối chiếu lời, tổng thời lượng gần 3 phút 24 giây. Nhóm giữ riêng người đọc và buổi thu này để kiểm thử. Các số đo trên chỉ dùng ViMD. Bản ghi, kịch bản đọc, lời chép và trọng số được lưu riêng.

## Bảng theo dõi dự án (tách biệt với demo)

Mở [index.html](index.html) bằng trình duyệt từ thư mục dự án để xem tiến độ, chọn baseline, nhập số đo và chọn hướng sản phẩm. Trang hoạt động ngoại tuyến. Giữ nguyên thư mục `docs/` để mở được bản PDF tại máy.

Mỗi trình duyệt lưu riêng các lựa chọn và một bộ số đo cho mỗi mô hình. Dùng **Xuất báo cáo** để chia sẻ bản Markdown hoặc lưu trước khi thay đổi lần đo. Các số liệu gốc trong trang phản ánh hồ sơ ngày 20/12/2026. Trang không tự chạy mô hình, truy vấn Kaggle hay đồng bộ lên GitHub.

| Thư mục | Nội dung |
| --- | --- |
| [demo](demo/) | Ứng dụng chép lời, hiệu đính và xuất Word trên máy cá nhân |
| [source-code](source-code/) | Mã nguồn, cấu hình, script và kiểm thử |
| [docs](docs/) | Tài liệu kỹ thuật và hướng dẫn sử dụng |
| [slide](slide/) | Bản trình bày và tệp có thể chỉnh sửa |
| [dataset](dataset/) | Danh mục dữ liệu và hướng dẫn thêm bộ mới |
| [result](result/) | Báo cáo, bảng chỉ số và biểu đồ của từng lần chạy |

## Dữ liệu

[ViMD](dataset/vimd/) · [VietSpeech](dataset/vietspeech/) · [BUD500](dataset/bud500/) · [GigaSpeech2](dataset/gigaspeech2/)

Mỗi bộ có thư mục riêng. Để thêm một bộ, sao chép [mẫu](dataset/_template/) và làm theo [hướng dẫn](dataset/README.md#thêm-bộ-dữ-liệu).
