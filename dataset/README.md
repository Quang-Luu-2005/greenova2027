# Danh mục dữ liệu

| Bộ dữ liệu | Phạm vi trong BSR05 |
| --- | --- |
| [ViMD](vimd/) | Đã dùng một phần tập train để thử nghiệm |
| [VietSpeech](vietspeech/) | Cần rà soát quyền truy cập và dữ liệu |
| [BUD500](bud500/) | Cần rà soát quyền truy cập và dữ liệu |
| [GigaSpeech2](gigaspeech2/) | Dự kiến dùng phần tiếng Việt đã căn nhãn |

Mỗi thư mục mô tả nguồn và phiên bản theo cấu hình BSR05. Dữ liệu thực được lưu riêng.

| Thư mục con | Nội dung lưu tại máy |
| --- | --- |
| `raw/` | Tệp gốc tải từ nguồn |
| `processed/` | Dữ liệu đã lọc, chuẩn hóa hoặc chuyển đổi |
| `splits/` | Danh sách mẫu train, dev và test theo từng phiên bản |

## Thêm bộ dữ liệu

Từ thư mục gốc của repo, chạy trong PowerShell và thay `ten-bo-moi` bằng tên viết thường, không dấu.

~~~powershell
Copy-Item -LiteralPath dataset/_template -Destination dataset/ten-bo-moi -Recurse
~~~

Điền thông tin trong README của bộ mới và thêm liên kết vào bảng trên. Git chỉ theo dõi mô tả và tệp giữ chỗ trong từng bộ. Trước khi chia sẻ, kiểm tra nội dung bằng `git status --short` và tránh đưa liên kết có token vào README.
