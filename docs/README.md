# Hồ sơ GREENOVA Challenge 2027

## BSR05 · Bảng B · Sản phẩm hiện hữu / Prototype

[Ràng buộc Bảng B, lịch thi, thang điểm và checklist nộp hồ sơ](bsr05/rang-buoc-bang-b.md)

[Đọc bản thuyết minh PDF](bsr05/main.pdf) · [Mở mã LaTeX](bsr05/main.tex) · [Đọc phần giới thiệu](bsr05/sections/01-gioi-thieu.tex)

Bản thuyết minh Bảng B gồm 16 trang theo tám phần của Phụ lục 2. Phần I–III trình bày vấn đề và phương pháp. Phần IV–VI mô tả nguồn lực, tác động và hướng áp dụng. [Phần VII](bsr05/sections/07-kiem-chung.tex) nêu kết quả đã đo và các phép thử còn thiếu. [Phần VIII](bsr05/sections/08-cam-ket.tex) dành cho đại diện dự thi ký. Ba phụ lục kỹ thuật trình bày quy trình đánh giá, kết quả thử trên GPU và phép kiểm tra lỗi phủ định.

### Chỉnh sửa và biên dịch

Nguồn chính nằm trong `bsr05/`. Dùng **XeLaTeX**, BibTeX và **Times New Roman**. Khổ A4, lề trái 30 mm và ba lề còn lại 20 mm theo mẫu. Mã nguồn dùng `13bp` tương ứng cỡ chữ 13 trong Word, riêng tiêu đề bìa dùng cỡ 14 và 16 theo Phụ lục 2.

Trên Overleaf, đưa `main.tex`, [references.bib](bsr05/references.bib) và toàn bộ [sections/](bsr05/sections/) vào cùng dự án. Chọn XeLaTeX. Nếu môi trường chưa có Times New Roman, cần cung cấp bộ phông có quyền sử dụng trong thư mục `fonts/` cạnh `main.tex` với bốn tệp `times.ttf`, `timesbd.ttf`, `timesi.ttf`, `timesbi.ttf`. Kho mã không phân phối các tệp phông.

Biên dịch cục bộ từ thư mục gốc repo bằng các lệnh sau.

~~~sh
cd docs/bsr05
xelatex -halt-on-error main.tex
bibtex main
xelatex -halt-on-error main.tex
xelatex -halt-on-error main.tex
~~~

### Đối chiếu hồ sơ trước khi nộp

- [Đề bài BSR05](https://greenova.tdtu.vn/bai-toan/bsr05) yêu cầu đánh giá riêng giọng Quảng Ngãi. Mẫu [ViMD](../dataset/vimd/) hiện có chỉ gồm giọng Quảng Bình.
- [Phụ lục 2 về thuyết minh](https://docs.google.com/document/d/1Wwg9MHTDlIxhxiyvCGrcBTyt9bG1coEJ/edit) khuyến nghị 15–100 trang tính cả minh chứng. Trước khi nộp, xác nhận tên dự án, thành viên, vai trò, lịch dự kiến, kinh phí và thông tin hỗ trợ. Kiểm tra nguồn số liệu, quyền sử dụng, ngày ký và nội dung cam kết. Bản LaTeX mô phỏng bố cục biểu mẫu. Đối chiếu yêu cầu định dạng tệp khi nộp.
- [Phụ lục 3 về poster](https://docs.google.com/document/d/1dBU2V7JBW1byjvitW2JazlUlGTtNz88M/edit) quy định khổ A1, 594 × 841 mm, PNG hoặc JPG. Poster cần có thông tin dự thi, lý do chọn đề tài, mô tả, hình ảnh, hướng dẫn nếu có, mã QR dẫn đến sản phẩm và logo theo bộ nhận diện.
- [Phụ lục hình ảnh](https://docs.google.com/document/d/1P1hlD8N8YllPcPxwnvN5kxU75daVHGFB/edit) hướng dẫn ảnh chân dung và ảnh nhóm. Quản lý riêng ảnh cá nhân, phiếu đồng ý, chữ ký và các tệp chứa thông tin định danh.
