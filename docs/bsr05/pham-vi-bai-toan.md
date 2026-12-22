# BSR05 · Phạm vi nhận dạng lời nói trong cuộc họp

**GREENOVA 2027 · Dự thảo 1.0 · 21/12/2026**

Chuyển từ `BSR05-Pham-vi-bai-toan.docx` · Xem thêm [Thể lệ và hồ sơ Bảng B](rang-buoc-bang-b.md).

Bản đầu ưu tiên chép đúng lời phát biểu và đối thoại luân phiên. Theo đề bài BSR05 của GREENOVA, nhóm cần kiểm chứng khả năng nhận dạng tiếng Việt theo vùng miền, đặc biệt là giọng Quảng Ngãi, trong điều kiện họp thực tế.

## Đầu vào và đầu ra dự kiến

- **Đầu vào.** Một tệp ghi âm cuộc họp trực tiếp, thu qua một micrô chung và lưu thành một kênh. Hệ thống xử lý ngoại tuyến sau cuộc họp. Người dùng không cần chọn giọng vùng miền.
- **Đầu ra.** Bản chép lời theo thời gian, có mốc bắt đầu và kết thúc để thư ký nghe lại. Khi nội dung không rõ, giữ phần nghe được và đánh dấu phần cần kiểm tra.

## Phạm vi theo cách người tham gia phát biểu

| Kịch bản | Ưu tiên | Kết quả mong đợi |
| --- | --- | --- |
| S01–S07 | Cốt lõi | Chép lời một người, giữ số liệu, từ phủ định và cả phần tự sửa. |
| S08–S14 | Cốt lõi | Giữ đúng thứ tự phát biểu và câu đáp ngắn khi người nói thay phiên nhau. |
| S15–S20 | Hỗ trợ có giới hạn | Giữ phần nghe rõ và đánh dấu chỗ chen lời có thể làm thay đổi ý nghĩa. |
| S21–S26 | Thử nghiệm | Đánh dấu đoạn hai giọng chồng kéo dài. Đánh giá riêng khả năng tách hai giọng. |
| S27–S32 | Ngoài phạm vi chép đầy đủ | Chỉ ra chỗ cần nghe lại hoặc mất tín hiệu. Không suy đoán phần lời bị che mất. |

## Giới hạn của phiên bản đầu

Chưa cam kết nhận diện tên người, gán từng câu cho từng người, tách mọi giọng đồng thời, chép trực tiếp theo thời gian thực hoặc tự lập biên bản quyết định.

> Các mức trên là mục tiêu thiết kế đề xuất. Nhóm sẽ xác định ngưỡng chất lượng sau khi đo trên bản ghi thử nghiệm có lời chép đối chiếu.

## 1. Phát biểu độc lập và hội thoại luân phiên

Các tình huống S01–S14 đều có một người nói tại mỗi thời điểm. Dùng nhóm này để đo khả năng chép lời cơ bản trước khi thử nghiệm giọng nói chồng lấn.

### Mức 1. Một người phát biểu

| Mã | Tình huống | Cách xử lý hoặc điểm cần kiểm tra |
| --- | --- | --- |
| S01 | Thuyết trình tiến độ | Theo dõi trọn câu dài và các ý liệt kê. Kiểm tra chỗ nối giữa hai đoạn âm thanh. |
| S02 | Đọc biên bản hoặc báo cáo | Giữ nguyên tên đơn vị, ngày tháng và chữ viết tắt theo quy ước chép lời. |
| S03 | Phát biểu tự nhiên | Giữ cách diễn đạt của người nói, kể cả khi họ bỏ dở câu hoặc chuyển ý. |
| S04 | Ngập ngừng, lặp từ | Với “ờ… thì… theo tôi”, giữ lời theo quy ước và phân biệt với lỗi lặp do mô hình. |
| S05 | Tự đính chính | Với “ngày 15, à không, ngày 16”, giữ cả hai mốc và cụm từ sửa lời. |
| S06 | Thay đổi tốc độ nói | Kiểm tra các từ dễ mất khi người nói tăng tốc hoặc chậm lại giữa câu. |
| S07 | Xen thuật ngữ tiếng Anh | Với “kiểm tra pressure của hệ thống”, đối chiếu riêng thuật ngữ tiếng Anh. |

### Mức 2. Nhiều người phát biểu lần lượt

| Mã | Tình huống | Cách xử lý hoặc điểm cần kiểm tra |
| --- | --- | --- |
| S08 | Các đơn vị lần lượt báo cáo | Đánh dấu mốc chuyển lượt, tránh làm mất phần cuối báo cáo trước. |
| S09 | Chủ trì hỏi, nhân viên đáp | Giữ đủ câu hỏi và câu trả lời theo thứ tự. |
| S10 | Tranh luận luân phiên | Tách các lượt phản biện để tránh ghép hai ý đối lập thành một phát biểu. |
| S11 | Đổi lượt gần như không nghỉ | Kiểm tra từ cuối của A và từ đầu của B dù giữa hai lượt không có khoảng lặng. |
| S12 | Đổi giọng vùng miền | Cho người giọng Bắc, Quảng Ngãi và Nam nói nối tiếp. Đo lỗi riêng từng nhóm. |
| S13 | Câu đáp cực ngắn | Kiểm tra “có”, “không”, “chưa” có bị bộ lọc âm thanh loại bỏ hay không. |
| S14 | A nói lại sau B và C | Giữ đủ bốn lượt A, B, C, A. Việc nhận ra A ở cả hai lượt thuộc bước gán người nói. |

## 2. Hai người nói chồng nhau

Xếp theo diễn biến của cuộc hội thoại. Nếu một người sớm nhường lượt, ghi nhận là chen lời ngắn. Nếu cả hai tiếp tục trình bày ý riêng, ghi nhận là nói chồng kéo dài. Lưu thời lượng thực tế của từng lần chồng giọng.

### Mức 3. Chen lời ngắn hoặc chuyển lượt có chồng giọng

| Mã | Tình huống | Cách xử lý hoặc điểm cần kiểm tra |
| --- | --- | --- |
| S15 | Phản hồi trong lúc nghe | B nói “ừ”, “đúng rồi” khi A đang trình bày. Giữ mạch lời của A, ghi B nếu nghe rõ. |
| S16 | Nói nối đuôi | B bắt đầu khi A còn vài từ cuối. Kiểm tra cả phần cuối của A và đầu của B. |
| S17 | Ngắt lời để giành lượt | A dừng giữa câu khi B chen vào. Giữ câu dở của A và lời tiếp theo của B. |
| S18 | Chen vào để sửa số liệu | A nói “15 ngày”, B nói “20 ngày”. Nếu chưa rõ, đánh dấu cả khoảng cần xác minh. |
| S19 | Hai người cùng mở lời | A và B cùng bắt đầu rồi A nhường. Kiểm tra lời đầu của B có bị cắt mất không. |
| S20 | Người nghe hoàn thành câu | B nói tiếp “thứ sáu” rồi A lặp lại. Giữ đúng những gì nghe được theo thời gian. |

### Mức 4. Hai luồng lời nói cùng tiếp diễn

| Mã | Tình huống | Cách xử lý hoặc điểm cần kiểm tra |
| --- | --- | --- |
| S21 | Hai bên cùng phản biện | Đánh dấu toàn bộ khoảng giao nhau. Khi thử tách giọng, đối chiếu riêng từng bên. |
| S22 | Một giọng lấn át giọng kia | Ghi phần nghe rõ, báo có thể thiếu lời nhỏ. Đo riêng mức bỏ sót giọng yếu. |
| S23 | Hai giọng lớn tương đương | Kiểm tra lỗi trộn hai câu thành một câu mới. Giữ mốc nghe lại nếu chưa phân biệt được. |
| S24 | Hội thoại riêng khi có người trình bày | Đo mức lời nói bên lề lọt vào nội dung chính. Ghi rõ ai trình bày trong nhãn đối chiếu. |
| S25 | Hai người có giọng tương tự | Nếu thử tách giọng, kiểm tra hiện tượng đổi nhầm người giữa chừng. |
| S26 | Tranh cãi gay gắt, ngắt lời liên tục | Đánh dấu những đoạn khó nghe. Kiểm tra riêng lỗi do âm thanh bị vỡ khi nói lớn. |

## 3. Nhiều giọng đồng thời và tín hiệu bị mất

Mức 5 gồm những đoạn mà bản đầu không cam kết chép đủ từng người. Mục tiêu là giúp thư ký tìm đúng đoạn cần nghe lại và biết phần nào bản ghi không còn lưu được.

### Mức 5. Giới hạn nhận dạng

| Mã | Tình huống | Cách xử lý hoặc điểm cần kiểm tra |
| --- | --- | --- |
| S27 | Từ ba người trở lên cùng nói kéo dài | Gắn mốc bắt đầu và kết thúc vùng nhiều giọng. Chép tiếp khi lời nói rõ trở lại. |
| S28 | Nhiều nhóm thảo luận riêng cùng lúc | Đánh dấu các luồng hội thoại lẫn nhau. Tránh gộp ý kiến khác nhóm thành kết luận chung. |
| S29 | Cả phòng đồng thanh | Có thể ghi lời chung nếu rõ. Không quy câu trả lời cho từng người hoặc suy ra số phiếu. |
| S30 | Nhiều người la hét, liên tục đè giọng | Đánh dấu vùng khó nghe, giữ phần lời riêng lẻ nếu xác định được. Không suy diễn thái độ. |
| S31 | Nhiều giọng trong phòng vang lớn | Đánh dấu phần lời bị tiếng vang che. Kiểm tra xem tiếng dội có tạo ra câu lặp hay không. |
| S32 | Lời bị che hoàn toàn hoặc bản ghi mất tín hiệu | Phân biệt “không nghe rõ” với “mất tín hiệu” khi có bằng chứng. Không tự điền từ còn thiếu. |

### Quy tắc xử lý thông tin có thể làm đổi nghĩa

Khi nghe thấy hai số liệu khác nhau, giữ cả hai nếu rõ. Nếu từ phủ định, mã thiết bị hoặc con số bị che, đánh dấu đúng vị trí để người đọc xác minh. Thư ký xác nhận nội dung trước khi đưa vào biên bản.

### Ví dụ bản chép lời có mốc nghe lại

| Thời gian | Nội dung minh họa |
| --- | --- |
| 09:15:20–09:15:25 | Dự kiến bảo trì vào ngày 25 tháng 12. |
| 09:15:26–09:15:29 | Tôi đề xuất dời lại vì… |
| 09:15:29–09:15:35 | [Nói chồng, chưa rõ ngày đề xuất. Cần nghe lại.] |
| 09:15:36–09:15:40 | Vậy thống nhất chuyển sang ngày 28 tháng 12. |

## 4. Các yếu tố ảnh hưởng đến chất lượng nhận dạng

Mỗi đoạn ghi âm có một kịch bản chính và nhiều yếu tố đi kèm. Ví dụ, S13 có thể là câu “chưa” của người nói giọng Quảng Ngãi ngồi cách micrô 3 m trong phòng có tiếng điều hòa.

| Yếu tố | Điều kiện cần thử | Thông tin cần ghi hoặc lỗi cần tìm |
| --- | --- | --- |
| F01 · Vùng miền | Bắc, Trung, Nam, có nhóm Quảng Ngãi riêng. | Ghi nguồn xác nhận giọng. Đánh dấu “chưa rõ” nếu thiếu dữ liệu. Không suy từ địa điểm ghi âm. |
| F02 · Người nói | Giọng cao, trầm, nhỏ, khàn, nhiều độ tuổi và giới tính. | Dùng mã người nói ẩn danh. So sánh giữa nhiều người trong cùng một nhóm giọng. |
| F03 · Vị trí | Ngồi gần, xa, đứng dậy, quay lưng, di chuyển. | Ghi khoảng cách ước tính và hướng nói. Kiểm tra từ bị mất khi đổi vị trí. |
| F04 · Phòng họp | Phòng nhỏ, rộng, ít vang, vang nhiều. | Ghi mã phòng và mức vang. Kiểm tra câu lặp, lời dính nhau. |
| F05 · Nhiễu nền | Điều hòa, quạt, máy móc, xe cộ. | Ghi loại nhiễu và mức nhiễu nếu đo được. So sánh với bản sạch. |
| F06 · Nhiễu đột ngột | Ho, hắt hơi, kéo ghế, gõ bàn, lật giấy. | Đánh dấu thời điểm nhiễu. Kiểm tra từ bị che và chữ sinh thêm. |
| F07 · Thiết bị | Điện thoại, máy tính xách tay, micrô hội nghị. | Lưu loại thiết bị, số kênh, tần số lấy mẫu và chế độ lọc ồn. |
| F08 · Tín hiệu | Rè, méo, vỡ tiếng, nén mạnh, mất đoạn. | Phân biệt mất tín hiệu với khoảng nghỉ tự nhiên. Đánh dấu đoạn còn nghe được. |
| F09 · Ngôn ngữ | Từ địa phương, tiếng Anh xen tiếng Việt, tên riêng, chữ viết tắt. | Thống nhất cách viết trước khi chấm. Kiểm tra từ bị đổi sang từ tiếng Việt gần âm. |
| F10 · Chuyên ngành | Thuật ngữ lọc hóa dầu, mã V-102, áp suất 15 bar, thời hạn. | Chấm riêng mã, số, đơn vị và từ phủ định như “không”, “chưa”. |
| F11 · Hình thức họp | Trực tiếp, trực tuyến, kết hợp hai hình thức. | Ưu tiên họp trực tiếp. Thử riêng âm thanh qua loa, tiếng vọng và mất tiếng do đường truyền. |
| F12 · Thời lượng | Tệp 15 phút, 1 giờ và 3 giờ. | Kiểm tra bỏ sót, lặp câu khi ghép đoạn, lệch mốc thời gian và thời gian xử lý. |

## 5. Cách kiểm chứng phạm vi

Bắt đầu bằng bản ghi rõ tiếng. Thay đổi từng yếu tố trên cùng nội dung để tìm nguyên nhân gây lỗi, sau đó thử các tổ hợp thường gặp trên bản ghi cuộc họp tự nhiên. Các giá trị dưới đây là mức thử đề xuất, chưa phải giới hạn hệ thống đã đạt.

### Các mức thử cho dữ liệu thu hoặc phối trộn

| Biến cần khảo sát | Mức thử đề xuất |
| --- | --- |
| Số người tham gia cả buổi | 2, 3, 5, 10 hoặc 20 người. |
| Số người nói cùng lúc | 1, 2, 3 hoặc từ 4 người trở lên. |
| Tỷ lệ thời gian chồng giọng | 0%, 5%, 10%, 20%, 30%, 40% và 60% thời gian có lời nói. Mỗi khoảng chỉ tính một lần. |
| Độ dài một lần chồng giọng | 0,2 giây, 0,5 giây, 1 giây, 2 giây, 5 giây và 10 giây. |
| Tỷ số tín hiệu trên nhiễu (SNR) | 0, 5, 10, 15, 20 và 30 dB. Mức thấp tương ứng với nhiễu mạnh hơn so với lời nói. |
| Tỷ số giọng chính trên giọng gây nhiễu (SIR) | −10, −5, 0, 5 và 10 dB. Ở mức âm, giọng chính yếu hơn giọng chen vào. |
| Khoảng cách đến micrô | 0,5 m, 1 m, 2 m, 3 m và 5 m. |

### Cách thu và gán nhãn

Xin phép người tham gia trước khi ghi âm. Lưu mã cuộc họp, mã người nói, mốc thời gian, mã S, các yếu tố F và lời đối chiếu từng người. Giữ riêng các lượt trùng thời gian. Tách tập huấn luyện và kiểm thử theo cả người nói lẫn cuộc họp.

### Chỉ số cần báo cáo trước khi mở rộng

| Phạm vi | Cách đánh giá |
| --- | --- |
| S01–S14 | Đo tỷ lệ lỗi từ (WER) với cùng quy tắc tách từ. Báo riêng từng miền, nhóm Quảng Ngãi và lỗi số liệu, mã thiết bị, phủ định. |
| S15–S26 | Đo tỷ lệ phát hiện đúng và tỷ lệ bỏ sót vùng nói chồng theo thời lượng. So sánh lỗi chép lời trước và sau khi tách hai giọng trên cùng đoạn có nhãn. |
| S27–S32 | Đo thời lượng khó nghe bị bỏ sót, thời lượng cảnh báo nhầm và số lần hệ thống tự thêm nội dung vào đoạn mất tín hiệu. |
| Toàn cuộc họp | Báo thời gian xử lý, tỷ lệ thời lượng phải nghe lại và số mẫu từng nhóm. Chỉ mở rộng tách giọng khi giảm lỗi ở đoạn chồng mà vẫn giữ chất lượng đoạn một người. |
