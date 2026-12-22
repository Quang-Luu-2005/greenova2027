# ChunkFormer tiếng Việt trên ViMD · 22/12/2026

**Giữ V4 làm mốc. Ưu tiên thử tiếp RNN-T trên hội thoại thật.** RNN-T giảm 34 lỗi trên 1.261 từ Quảng Ngãi, nhưng tăng 29 lỗi trên 909 từ trong các cặp đổi lượt. Cả RNN-T và CTC đều chưa đạt điều kiện thay V4 của dự án.

[Số đo chi tiết](metrics.json) · [Mã chạy](../../../source-code/bsr05/benchmark_chunkformer.py) · [Kết quả V4 và V5-A trên máy này](../v5a/README.md)

## Tỷ lệ lỗi từ (WER, %, thấp hơn là tốt hơn)

| Nhóm | Đoạn hoặc cặp | Từ | V4 | RNN-T | CTC |
|---|---:|---:|---:|---:|---:|
| Đơn thoại | 96 | 5.722 | 16,32 | **15,17** | 16,92 |
| Bắc | 16 | 1.029 | **10,20** | 11,18 | 13,41 |
| Trung | 64 | 3.808 | 19,28 | **16,70** | 18,17 |
| Nam | 16 | 885 | **10,73** | 13,22 | 15,59 |
| Quảng Ngãi | 22 | 1.261 | 19,35 | **16,65** | 18,16 |
| Quảng Nam | 26 | 1.497 | 17,37 | **15,50** | 16,37 |
| Đổi lượt mô phỏng | 11 | 909 | **17,49** | 20,68 | 20,46 |
| Nghỉ 40 ms | 5 | 442 | 18,78 | 19,23 | **18,33** |
| Nghỉ 350 ms | 6 | 467 | **16,27** | 22,06 | 22,48 |

Nhãn vùng miền do ViMD cung cấp (F01). Trong 83 người nói có 19 người thuộc nhóm Quảng Ngãi. Trung đã bao gồm Quảng Ngãi và Quảng Nam. Trên 22 đoạn Quảng Ngãi, RNN-T ít lỗi hơn V4 ở 15 đoạn và nhiều lỗi hơn ở 7 đoạn. Chênh lệch WER là −2,70 điểm phần trăm. Khoảng bootstrap 95% theo người nói từ −6,12 đến +0,74 điểm vẫn chứa 0. Cần thêm người nói để xác nhận mức cải thiện.

11 cặp dùng lại 22 đoạn trong bộ đơn thoại. Trên riêng 22 đoạn này, V4 có 160 lỗi, RNN-T 175 và CTC 170 khi chấm tách rời. Sau khi ghép, số lỗi lần lượt là 159, 188 và 186. Do đó chỉ một phần chênh lệch xuất hiện sau ghép. Hai mức nghỉ dùng các câu khác nhau nên chưa thể quy sai khác cho độ dài khoảng nghỉ.

## Lỗi cần nghe lại

| Mô hình | Điểm tổng hợp ↓ | Phủ định | Số | Đơn vị | CER đơn thoại |
|---|---:|---:|---:|---:|---:|
| V4 | 16,309 | 4 | 59 | 7 | 10,45% |
| RNN-T | 16,363 | 10 | 67 | 15 | 10,84% |
| CTC | 17,582 | 7 | 54 | 12 | 11,28% |

Các cột lỗi cộng cả hai phép thử theo quy tắc từ khóa của V4. Từ “không” có thể chỉ số 0 và được tính ở cả hai nhóm. Các con số trên đo độ lệch chuỗi từ khóa, chưa qua xác nhận ngữ nghĩa. Không có mã thiết bị trong lời đối chiếu. Điểm tổng hợp dùng 40% trung bình WER ba miền, 25% Quảng Ngãi, 10% Quảng Nam và 25% đổi lượt.

Hai mô hình đều có trường hợp bỏ sót hoặc thêm từ phủ định. Những chỗ nhãn còn nghi vấn cần được người nghe kiểm tra lại trước khi kết luận về nghĩa. Nhóm giữ nguyên nhãn trong lần chấm này.

## Phạm vi và cách chạy

Hai mô hình gốc [RNN-T](https://huggingface.co/khanhld/chunkformer-rnnt-large-vie/tree/9863592e00d6c02634c4ce2db8a4f3414f1ba7d6) và [CTC](https://huggingface.co/khanhld/chunkformer-ctc-large-vie/tree/311fc03558a895dc2b32957f2fb4236c7fb1455b) chạy ngoại tuyến, chưa tinh chỉnh thêm. Dùng kết quả V4 lưu từ RTX 3050 trong `runs/v5a/dev-local.json`. Đã đối chiếu SHA-256 danh sách và từng bản ghi, số từ từng nhóm, cùng quy tắc chuẩn hóa và tách theo khoảng trắng. Kiểm tra lại 214 số lỗi từng mẫu bằng JiWER. Bootstrap ghép cặp 10.000 lần, seed 2027, lấy mẫu theo người nói hoặc theo cặp đổi lượt.

Tổng âm thanh đưa vào mỗi mô hình là 31 phút 56 giây, gồm cả phần ghép. Trên i5-12450H, 2 luồng CPU, RNN-T mất 136,5 giây (RTF 0,071), CTC mất 60,1 giây (RTF 0,031). Đo một lượt gọi giải mã cho từng tệp, gồm đọc WAV, chưa tính nạp mô hình và chuẩn bị tệp. Máy có tác vụ khác chạy đồng thời. Không so tốc độ với V4. Cả 415 khoảng của RNN-T và 771 khoảng của CTC đều đúng thứ tự và nằm trong tệp. Chưa đo độ lệch so với mốc do người đánh dấu.

Phép thử chỉ đại diện một phần S01–S14, F01–F02 và F10. Đoạn ngắn nhất có 11 từ. Chưa đo câu đáp một từ, họp trực tiếp qua micrô chung, nói chồng hay tệp dài. Thử riêng 10 giây im lặng số cho đầu ra rỗng ở cả hai bản, chưa đủ đánh giá S32. Chưa xác minh trùng người nói với dữ liệu huấn luyện gốc. Không chấm bộ thu riêng hoặc dùng tập test để chọn mô hình.

Chạy từ Greenova trên máy Windows đã có dữ liệu, môi trường và trọng số ở ổ D.

```powershell
$root = "D:\GREENOVA\BSR05-VietMeeting-ASR"
$env:PYTHONUTF8 = "1"
& "$root\.cache\chunkformer\venv\Scripts\python.exe" -B -u source-code/bsr05/benchmark_chunkformer.py
```

Dùng `chunkformer==1.2.2`, Torch và torchaudio 2.7.1+cu126, `endless_decode` có mốc thời gian, WAV 16 kHz mono PCM16. Bản CTC có cảnh báo tên tham số của bộ giải mã attention phụ. Đã kiểm tra đủ 645 tensor encoder và 2 tensor CTC trùng trọng số gốc trên đường giải mã đang dùng.

Các tệp âm thanh, lời chép, mốc thời gian và trang nghe lại được lưu riêng trên máy.
