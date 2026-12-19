# Hồ sơ GREENOVA Challenge 2027

## BSR05 · Bảng B · Sản phẩm hiện hữu / Prototype

[Ràng buộc Bảng B, lịch thi, thang điểm và checklist nộp hồ sơ](bsr05/rang-buoc-bang-b.md)

[Đọc bản thuyết minh PDF](bsr05/main.pdf) · [Mở mã LaTeX](bsr05/main.tex) · [Đọc phần giới thiệu](bsr05/sections/01-gioi-thieu.tex)

Bản dự thảo trình bày theo tám phần của Phụ lục 2. Phần I tóm tắt dự án, phần II giới thiệu vấn đề và câu hỏi nghiên cứu, phần III trình bày phương pháp. Các phần IV–VI mô tả nguồn lực, tác động và hướng áp dụng. Phần VII ghi rõ điều đã kiểm chứng trên nguyên mẫu. Phần VIII dành cho đại diện dự thi rà soát và ký.

### Chỉnh sửa và biên dịch

Nguồn chính nằm trong `bsr05/`. Trên Overleaf, đưa `main.tex`, [references.bib](bsr05/references.bib) và toàn bộ [sections/](bsr05/sections/) vào cùng dự án, giữ cấu trúc thư mục và chọn **XeLaTeX**. Có thể biên dịch cục bộ từ thư mục gốc repo bằng các lệnh sau.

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
