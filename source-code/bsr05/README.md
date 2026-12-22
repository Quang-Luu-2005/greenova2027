# Công cụ đánh giá BSR05

## Kiểm tra báo cáo trên máy cá nhân

Chạy lệnh sau từ thư mục gốc bằng Python 3.11 trở lên. Chương trình chỉ đọc các chỉ số tổng hợp trong kho, không cần tải mô hình hay dữ liệu tiếng nói.

```sh
python source-code/bsr05/check_report.py
```

Chương trình tính lại WER và CER từ số lỗi, so sánh hai mô hình theo từng nhóm và đối chiếu vòng huấn luyện được chọn với bảng 13 lần chấm. Đây là phép kiểm tra tính nhất quán của báo cáo. Việc xác minh từng lỗi nhận dạng cần bản ghi và lời đối chiếu.

## Mã dùng trong thí nghiệm

| Tệp | Vai trò |
| --- | --- |
| [benchmark_chunkformer.py](benchmark_chunkformer.py) | Kiểm tra danh sách ViMD, giải mã trên CPU và tính khoảng tin cậy theo người nói hoặc cặp đổi lượt. |
| [compare_v6.py](compare_v6.py) | Đối chiếu V4 với ChunkFormer gốc và V6 trên cùng danh sách, kiểm tra thứ tự mẫu và lời đối chiếu. |
| [v6-training.patch](v6-training.patch) | Ghi các thay đổi khi huấn luyện V6, gồm cách xử lý từ ngoài từ vựng và kiểm tra tập train, validation. |
| [Thu-V5A.cmd](Thu-V5A.cmd) | Mở trình thử V5-A của nhóm trên Windows khi đã có môi trường cục bộ. |

Để chạy lại quá trình nhận dạng cần môi trường nghiên cứu BSR05, các mô-đun trong `src` và `scripts`, dữ liệu được phép sử dụng và trọng số tương ứng. Các tệp này được quản lý riêng. Biến `BSR05_HOME` trỏ tới thư mục môi trường nghiên cứu. Xem [cách thử ChunkFormer](../../result/bsr05/chunkformer/README.md) và [quy trình so sánh V6](../../result/bsr05/v6/README.md).

## Đọc kết quả

WER tính tổng số thao tác chèn, xóa và thay thế trên tổng số từ đối chiếu sau chuẩn hóa. CER tính theo ký tự. Cách ghi “15” và “mười lăm” vẫn tính khác nhau. Cần kiểm tra câu chứa số, mã, đơn vị và từ phủ định trước khi kết luận về nghĩa.
