# V6 · ChunkFormer RNN-T so với V4

**V6 giảm 615 lỗi từ trên 438 đoạn ViMD, trong đó có 83 lỗi ở Quảng Ngãi.** Đề xuất thử V6 song song với V4 trên hội thoại có lời đối chiếu. Giữ V4 làm mốc vì V6 vẫn tăng lỗi từ khóa phủ định và số khi tính cả đổi lượt.

[Số đo đầy đủ](comparison.json) · [13 lần chấm trong quá trình học](epochs.csv) · [Mã so sánh](../../../source-code/bsr05/compare_v6.py)

## So sánh trên bốn tệp validation của V3

WER tính bằng phần trăm. Giá trị thấp hơn tốt hơn. Cột cuối tính bằng số lỗi V6 trừ số lỗi V4. Nhóm Trung đã bao gồm Quảng Ngãi và Quảng Nam.

| Nhóm | Mẫu | Từ | V4 | RNN-T gốc | V6 | Chênh lệch lỗi |
|---|---:|---:|---:|---:|---:|---:|
| Đơn thoại | 438 | 26.189 | 12,43 | 13,33 | **10,08** | −615 |
| Bắc | 169 | 10.364 | 8,74 | 10,38 | **7,85** | −92 |
| Trung | 155 | 9.244 | 18,30 | 17,09 | **13,09** | −482 |
| Nam | 114 | 6.581 | 9,98 | 12,67 | **9,36** | −41 |
| Quảng Ngãi | 22 | 1.261 | 19,35 | 16,73 | **12,77** | −83 |
| Quảng Nam | 26 | 1.497 | 17,37 | 15,50 | **10,75** | −99 |
| Đổi lượt mô phỏng | 20 | 1.148 | 16,46 | 20,64 | **14,20** | −26 |
| Nghỉ 40 ms | 10 | 578 | 18,34 | 22,66 | **17,99** | −2 |
| Nghỉ 350 ms | 10 | 570 | 14,56 | 18,60 | **10,35** | −24 |

Trên 344 người nói, V6 giảm lỗi ở 245 đoạn, tăng ở 120 và hòa ở 73. Riêng 19 người nói Quảng Ngãi, V6 giảm lỗi ở 17 đoạn, tăng ở 3 và hòa ở 2. Nhãn giọng do ViMD cung cấp. Hai nhóm đổi lượt ghép từ các câu khác nhau trong cùng bộ đơn thoại. Chưa đủ căn cứ quy chênh lệch cho độ dài khoảng nghỉ.

Khoảng bootstrap 95% cho chênh lệch WER của V6 trừ V4 là −3,13 đến −1,63 điểm phần trăm ở đơn thoại và −9,55 đến −3,77 ở Quảng Ngãi. Với đổi lượt, khoảng −4,49 đến +0,18 còn chứa 0. Tính bằng 10.000 lần lấy mẫu lại theo người nói hoặc theo cặp, seed 2027. Các khoảng này mô tả độ biến động trên chính tập chọn mô hình.

## Các lỗi cần kiểm tra trước khi thay V4

| Mô hình | Điểm tổng hợp ↓ | Lỗi phủ định | Lỗi số | Lỗi đơn vị | Lỗi mã |
|---|---:|---:|---:|---:|---:|
| V4 | 15,627 | 21 | 138 | 36 | 12 |
| RNN-T gốc | 16,247 | 43 | 208 | 66 | 9 |
| V6 | 11,858 | 23 | 141 | 35 | 9 |

Quy tắc chọn mô hình của nhóm yêu cầu giảm điểm tổng hợp, giữ hoặc giảm WER ở đơn thoại, Quảng Ngãi và đổi lượt, đồng thời không tăng lỗi trong từng nhóm từ khóa. V6 đạt yêu cầu so với RNN-T gốc. Cả 13 lần chấm đều chưa đạt toàn bộ yêu cầu so với V4.

- Lỗi số giảm từ 129 xuống 127 ở đơn thoại, nhưng tăng từ 9 lên 14 ở đổi lượt. Lỗi phủ định tăng từ 21 lên 23 ở đơn thoại. Cả hai mô hình đều không sai từ khóa phủ định ở 20 cặp ghép.
- V6 thay sai ít từ hơn (995 so với 1.757) và chèn ít hơn (699 so với 814), nhưng bỏ sót nhiều hơn (946 so với 684). Cần nghe lại các câu ngắn và lời tự sửa.
- Cả hai bản có trường hợp nhận sai từ phủ định. Một nhãn còn nghi vấn cần được người nghe kiểm tra trước khi kết luận về nghĩa.
- Các cột lỗi đếm thao tác sửa chuỗi từ khóa trên cả hai phép thử, có lặp mẫu. “Không” cũng có thể chỉ số 0. Bộ chấm mã nhận cả CO2 và COVID-19. Cả V4 và V6 đều chưa khớp nguyên dạng mã nào trong sáu đoạn đơn thoại có mã. Không dùng bảng này để kết luận về mã thiết bị BSR.

## Dữ liệu và huấn luyện

Phiên riêng tư ngày 22/12/2026 dùng [ChunkFormer RNN-T Large Vie](https://huggingface.co/khanhld/chunkformer-rnnt-large-vie/tree/9863592e00d6c02634c4ce2db8a4f3414f1ba7d6) và đúng 2.603 đoạn, 1.889 người nói, 12,5186 giờ ViMD của V3. Tệp kiểm kê khớp V3, gồm cả SHA-256 danh sách huấn luyện `baa3d8f98f3aaba51dfceb0ead090d49f5f98fcce0ec79ea0df1163e2c7de95d`. Giữ đủ các đoạn bằng cách dùng ký hiệu `<unk>` cho 17 phần từ ngoài từ vựng trên 15 đoạn. Không tự điền số hay sửa nhãn.

Đóng băng predictor, cập nhật 80.275.992 tham số, hàm mất mát 90% RNN-T và 10% CTC. Batch 16, tốc độ học tối đa 0,00003, khởi động 100 bước, seed 2027. Mỗi vòng có thêm khoảng 12% lượt nghe lại giọng Nam, cùng các cặp ghép và tăng cường âm thanh. Chọn vòng 4,5 (bước 1.161) theo điểm tổng hợp và điều kiện so với mô hình gốc. Dừng sớm ở vòng 6,5 (bước 1.676). Tổng phiên trên Tesla T4 khoảng 76 phút, gồm tải dữ liệu và chấm điểm.

V4 được giải mã lại trên RTX 3050 với batch 4, nhiệt độ 0. RNN-T gốc và V6 dùng greedy search trên cùng các đoạn. Đã kiểm tra thứ tự, dấu vân tay âm thanh và lời đối chiếu của 458 mẫu, chấm lại bằng cùng hàm chuẩn hóa và đối chiếu tổng số lỗi bằng JiWER. Số viết bằng chữ và chữ số tính khác nhau. Chỉ so chất lượng chép lời giữa hai máy.

Đây là validation dùng để chọn bản, gồm một phần S01–S14 và F01, F02, F10. Đã tách người nói và bản ghi của V3 giữa train và validation. ViMD thiếu mã cuộc họp để kiểm tra ở cấp buổi họp. Chưa xác minh trùng dữ liệu với quá trình tiền huấn luyện gốc và mọi nguồn của V4. Chưa chấm bộ thu riêng, họp thật, chồng giọng hoặc mất tín hiệu.

## Kiểm tra lại trọng số trên bộ cũ

Mở lại V6 trên CPU bằng `ChunkFormerModel.from_pretrained` và chạy `endless_decode` có mốc thời gian trên 96 đoạn cũ và 11 cặp ghép. 501 khoảng đều đúng thứ tự và nằm trong thời lượng tệp. Chưa đo độ chính xác mốc so với nhãn thủ công. Bộ nhỏ nằm trong bộ lớn và dùng cách giải mã khác, nên cần so theo từng bảng.

| WER (%) | V4 | RNN-T gốc | V6 |
|---|---:|---:|---:|
| 96 đoạn | 16,32 | 15,17 | 11,80 |
| Quảng Ngãi | 19,35 | 16,65 | 12,77 |
| 11 cặp đổi lượt | 17,49 | 20,68 | 14,19 |

[Bản vá V6](../../../source-code/bsr05/v6-training.patch) ghi các thay đổi so với mã trên ổ D tại thời điểm chạy. Không đưa trọng số và lời đối chiếu lên Git.

Để chấm lại trên máy đã có dữ liệu, chạy từ thư mục Greenova. Hai lệnh này ghi lại các tệp kết quả so sánh riêng trên ổ D.

```powershell
$python = 'D:\GREENOVA\BSR05-VietMeeting-ASR\.cache\chunkformer\venv\Scripts\python.exe'
$env:PYTHONUTF8 = '1'
& $python -B source-code/bsr05/compare_v6.py v4
& $python -B source-code/bsr05/compare_v6.py v6
```
