# Greenova 2027

**BSR05 · Bảng B · Sản phẩm hiện hữu / Prototype** — [Phạm vi bài toán và kịch bản kiểm thử](docs/bsr05/pham-vi-bai-toan.md) · [Ràng buộc, thang điểm và hồ sơ dự thi](docs/bsr05/rang-buoc-bang-b.md) · [Bản thuyết minh](docs/bsr05/main.pdf)

Nhóm phát triển công cụ chép lời ngoại tuyến cho cuộc họp trực tiếp thu bằng một micrô chung. Thư ký có thể nghe lại từng đoạn theo mốc thời gian để kiểm tra số liệu, mã thiết bị và từ phủ định trước khi lập biên bản.

## Web biên bản họp

[Mã nguồn ứng dụng](web/) · [Cách sử dụng, phím tắt và kết quả thử nghiệm](docs/web.md)

Ở chế độ mặc định, V6 chép lời và V4 đối chiếu để bổ sung dấu câu, viết hoa và đánh dấu những chỗ hai mô hình nghe khác nhau. Thư ký nghe lại, chọn cách ghi và xuất biên bản Word. Việc gán người nói có thể sai, nhất là khi hai người nói chồng nhau.

**Trên máy đã cài mô hình của nhóm**, chạy `chay-web.bat` rồi mở [http://localhost:8790](http://localhost:8790). Bản tải từ GitHub chỉ chứa mã nguồn và kiểm thử. Để chép lời, cần môi trường Python, FFmpeg và trọng số V6 hoặc V4 được cấp riêng. Để chia lượt người nói cần thêm mô hình phân đoạn và nhận diện giọng trong `.cache/diar-models/`. Bản ghi và lời chép mặc định nằm trong `runs/web/` trên máy.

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

## Bảng theo dõi dự án

Mở [index.html](index.html) bằng trình duyệt từ thư mục dự án để xem tiến độ, chọn baseline, nhập số đo và chọn hướng sản phẩm. Trang hoạt động ngoại tuyến. Giữ nguyên thư mục `docs/` để mở được bản PDF tại máy.

Mỗi trình duyệt lưu riêng các lựa chọn và một bộ số đo cho mỗi mô hình. Dùng **Xuất báo cáo** để chia sẻ bản Markdown hoặc lưu trước khi thay đổi lần đo. Các số liệu gốc trong trang phản ánh hồ sơ ngày 20/12/2026. Trang không tự chạy mô hình, truy vấn Kaggle hay đồng bộ lên GitHub.

| Thư mục | Nội dung |
| --- | --- |
| [web](web/) | Chép lời, đối chiếu V6 và V4, nghe lại và xuất biên bản Word |
| [source-code](source-code/) | Mã nguồn, cấu hình, script và kiểm thử |
| [docs](docs/) | Tài liệu kỹ thuật và hướng dẫn sử dụng |
| [slide](slide/) | Bản trình bày và tệp có thể chỉnh sửa |
| [dataset](dataset/) | Danh mục dữ liệu và hướng dẫn thêm bộ mới |
| [result](result/) | Báo cáo, bảng chỉ số và biểu đồ của từng lần chạy |

## Dữ liệu

[ViMD](dataset/vimd/) · [VietSpeech](dataset/vietspeech/) · [BUD500](dataset/bud500/) · [GigaSpeech2](dataset/gigaspeech2/)

Mỗi bộ có thư mục riêng. Để thêm một bộ, sao chép [mẫu](dataset/_template/) và làm theo [hướng dẫn](dataset/README.md#thêm-bộ-dữ-liệu).
