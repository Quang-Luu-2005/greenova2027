# V5-A · Kết quả ghép LoRA ngày 22/12/2026

**Giữ V4 cho mục tiêu Quảng Ngãi.** Trên RTX 3050, V5-A2 giảm 9 lỗi từ trên 5.722 từ đơn thoại so với V4, nhưng tăng 3 lỗi trên 1.261 từ Quảng Ngãi. Trên T4, A2 giảm 3 lỗi đơn thoại và tăng 6 lỗi Quảng Ngãi. Cả bốn bản ghép đều tăng lỗi Quảng Ngãi và lỗi đơn vị so với V4 trên từng máy.

[Môi trường thử nghiệm](../../../source-code/bsr05/README.md)

## Cách đọc bảng

Hai bảng dùng cùng 96 đoạn ViMD từ 83 người, trong đó có 22 đoạn Quảng Ngãi và 26 đoạn Quảng Nam. Nhóm Trung bao gồm hai tỉnh này. Phần đổi lượt gồm 11 cặp ghép từ chính tập validation, gồm 5 cặp nghỉ 40 ms và 6 cặp nghỉ 350 ms. Các cột WER tính theo phần trăm, càng thấp càng tốt.

Điểm tổng hợp theo quy tắc V3/V4 bằng 40% trung bình WER ba miền, cộng 25% WER Quảng Ngãi, 10% Quảng Nam và 25% đổi lượt. Để thay V4, ứng viên phải giảm điểm tổng hợp, không tăng WER đơn thoại, Quảng Ngãi hoặc đổi lượt, đồng thời không tăng số lỗi phủ định, số, đơn vị và mã. Các cột lỗi đếm trên cả đơn thoại lẫn đổi lượt theo quy tắc từ khóa hiện hành. Không có mã thiết bị được gắn nhãn trong các mẫu này.

### Máy cá nhân · RTX 3050 Laptop · PyTorch 2.7.1+cu126

| Bản | V3/V4 | Điểm | Một người | Bắc | Trung | Nam | Quảng Ngãi | Quảng Nam | Đổi lượt | Lỗi phủ định / số / đơn vị |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| V3 | 100/0 | 17,390 | 17,37 | 9,62 | 19,01 | 19,32 | 19,43 | 16,83 | 17,82 | 4 / 53 / 8 |
| V4 | 0/100 | 16,309 | 16,32 | 10,20 | 19,28 | 10,73 | 19,35 | 17,37 | 17,49 | 4 / 59 / 7 |
| A1 | 25/75 | 16,317 | 16,25 | 10,30 | 19,14 | 10,73 | 19,51 | 17,10 | 17,49 | 4 / 59 / 8 |
| A2 | 50/50 | 16,283 | 16,17 | 10,30 | 19,07 | 10,51 | 19,59 | 16,97 | 17,49 | 3 / 57 / 8 |
| A3 | 75/25 | 17,522 | 17,51 | 9,72 | 18,75 | 21,24 | 19,43 | 16,63 | 17,49 | 4 / 52 / 8 |
| A4 | 40/60 | 16,362 | 16,32 | 10,59 | 19,22 | 10,51 | 19,67 | 17,23 | 17,38 | 4 / 59 / 8 |

### Kaggle · Tesla T4 · PyTorch 2.11.0+cu130

| Bản | V3/V4 | Điểm | Một người | Bắc | Trung | Nam | Quảng Ngãi | Quảng Nam | Đổi lượt | Lỗi phủ định / số / đơn vị |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| V3 | 100/0 | 16,670 | 16,52 | 9,62 | 18,99 | 13,90 | 19,43 | 16,90 | 17,82 | 3 / 52 / 8 |
| V4 | 0/100 | 16,308 | 16,31 | 10,11 | 19,25 | 10,85 | 19,35 | 17,37 | 17,49 | 4 / 59 / 7 |
| A1 | 25/75 | 16,270 | 16,22 | 10,20 | 19,14 | 10,62 | 19,43 | 17,10 | 17,49 | 3 / 60 / 8 |
| A2 | 50/50 | 16,374 | 16,25 | 10,30 | 19,20 | 10,51 | 19,83 | 17,10 | 17,49 | 3 / 57 / 8 |
| A3 | 75/25 | 17,533 | 17,51 | 9,72 | 18,72 | 21,36 | 19,43 | 16,63 | 17,49 | 4 / 52 / 8 |
| A4 | 40/60 | 16,330 | 16,31 | 10,30 | 19,28 | 10,51 | 19,67 | 17,23 | 17,38 | 3 / 59 / 8 |

## Diễn giải

- A2 đứng đầu theo điểm tổng hợp trên máy cá nhân, A1 đứng đầu trên T4. Chênh lệch nhỏ và thứ hạng thay đổi theo môi trường chạy. Chưa xác định được nguyên nhân chênh lệch giữa hai môi trường.
- Trên máy cá nhân, A2 giảm số lỗi ở 29 mẫu, tăng ở 27 mẫu và giữ nguyên số lỗi ở 51 mẫu so với V4. Một đoạn giọng Nam dài 68 từ gây 98 lỗi với A3, 77 với V3 và 10 với V4. Cần kiểm tra lỗi chèn từ trên đoạn này trước khi điều chỉnh cách giải mã.
- Nhóm chưa dùng bộ thu riêng để đánh giá hay chọn mô hình. Phép thử chỉ bao phủ đơn thoại và đổi lượt mô phỏng. Chưa xác minh việc tách người nói giữa các nguồn huấn luyện của V4 và chưa đo giọng chồng kéo dài.

## Tái lập

Hai checkpoint epoch 3 dùng chung Whisper large-v3-turbo và 20 lớp LoRA. Ghép bằng cách nối các ma trận rank 8 và nhân trọng số vào nhánh đầu ra, giữ hệ số alpha/rank bằng 2. Kết quả là adapter rank 16, alpha 32. Không huấn luyện lại. Cả hai lần đánh giá dùng tiếng Việt, nhiệt độ 0, giải mã có mốc thời gian và batch 4.

Tại `D:\GREENOVA\BSR05-VietMeeting-ASR`, mã nằm trong `scripts/v5a.py`, `scripts/local_dev_v5a.py` và `scripts/try_v5a.py`. Số đo gốc ở `runs/v5a/dev-local.json` và `runs/v5a/kaggle/v5a.json`. Danh sách validation có SHA-256 `491bbfd09e2991fb7b03babd49771584e498ce34e67d8992c09df90ba687984a`. Các trọng số trong `runs/v5a/weights` chỉ phục vụ nghiên cứu riêng tư.
