"""Minutes as a Word document."""

import io
from datetime import datetime

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL
from docx.enum.text import WD_COLOR_INDEX
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

BLANK = "…" * 12


def clock(s):
    s = int(s)
    return (f"{s // 3600}:" if s >= 3600 else "") + f"{s % 3600 // 60:02}:{s % 60:02}"


def build(m):
    doc = Document()
    page = doc.sections[0]
    page.page_width, page.page_height = Cm(21), Cm(29.7)
    page.top_margin = page.bottom_margin = page.right_margin = Cm(2)
    page.left_margin = Cm(3)
    doc.core_properties.title = m["title"]
    doc.core_properties.author = m.get("secretary") or ""
    for name in ("Normal", "Heading 1", "Title"):
        st = doc.styles[name]
        st.font.name = "Times New Roman"
        fonts = st.element.get_or_add_rPr().get_or_add_rFonts()
        for a in ("ascii", "hAnsi", "eastAsia", "cs"):
            fonts.set(qn("w:" + a), "Times New Roman")
        for a in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            fonts.attrib.pop(qn("w:" + a), None)
    normal, head = doc.styles["Normal"], doc.styles["Heading 1"]
    normal.font.size = Pt(13)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15
    head.font.size, head.font.bold = Pt(13), True
    head.font.color.rgb = None
    head.paragraph_format.space_before = Pt(12)
    head.paragraph_format.space_after = Pt(6)

    def para(text="", bold=False, italic=False, align=None, size=None, to=doc):
        p = to.add_paragraph()
        if text:
            r = p.add_run(text)
            r.bold, r.italic = bold, italic
            if size:
                r.font.size = Pt(size)
        if align is not None:
            p.alignment = align
        return p

    def field(label, value):
        p = para(label + ": ", bold=True)
        p.add_run(value or BLANK)

    def speech(p, tokens):
        run = []

        def flush(mark):
            if run:
                r = p.add_run(" ".join(run))
                if mark:
                    r.font.highlight_color = WD_COLOR_INDEX.YELLOW
                run.clear()

        mark = False
        for i, z in enumerate(tokens):
            if z["low"] != mark:
                flush(mark)
                mark = z["low"]
                if i:
                    p.add_run(" ")
            run.append(z["t"])
        flush(mark)

    para("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM", True, align=AL.CENTER)
    p = para("Độc lập - Tự do - Hạnh phúc", True, align=AL.CENTER)
    p.paragraph_format.space_after = Pt(18)
    para("BIÊN BẢN CUỘC HỌP", True, align=AL.CENTER, size=16)
    p = para(m["title"], italic=True, align=AL.CENTER)
    p.paragraph_format.space_after = Pt(12)

    names, body = m["names"], m["blocks"]
    who = lambda b: names.get(str(b["speaker"]), f"Người nói {b['speaker'] + 1}")
    when = datetime.fromisoformat(m["date"])
    field("Thời gian", f"{when:%H} giờ {when:%M}, ngày {when:%d/%m/%Y}")
    field("Địa điểm", m.get("place"))
    field("Chủ trì", m.get("chair"))
    field("Thư ký", m.get("secretary"))
    people = list(dict.fromkeys(who(b) for b in body))
    field("Thành phần", m.get("attendees") or ", ".join(people))
    left = sum(
        z["low"] and not (i and b["tokens"][i - 1]["low"])
        for b in body
        for i, z in enumerate(b["tokens"])
    )
    if left:
        p = para(italic=True)
        r = p.add_run(
            f"Bản nháp do máy chép. Còn {left} chỗ tô vàng chưa được nghe lại."
        )
        r.italic = True

    part = 0

    def section(title):
        nonlocal part
        part += 1
        doc.add_heading(f"{['I', 'II', 'III'][part - 1]}. {title}", 1)

    section("NỘI DUNG CUỘC HỌP")
    last = None
    for b in body:
        p = doc.add_paragraph()
        p.alignment = AL.JUSTIFY
        if who(b) != last:
            last = who(b)
            p.add_run(f"{last}: ").bold = True
            p.paragraph_format.keep_together = False
        speech(p, b["tokens"])
    for tag, title in (("decision", "KẾT LUẬN"), ("task", "VIỆC CẦN LÀM")):
        rows = [b for b in body if b["tag"] == tag]
        if not rows:
            continue
        section(title)
        for n, b in enumerate(rows, 1):
            p = doc.add_paragraph(f"{n}. ")
            p.alignment = AL.JUSTIFY
            speech(p, b["tokens"])
            p.add_run(f" ({who(b)}, {clock(b['start'])})").italic = True

    table = doc.add_table(1, 2)
    for cell, role, name in zip(
        table.rows[0].cells,
        ("THƯ KÝ", "CHỦ TRÌ"),
        (m.get("secretary"), m.get("chair")),
    ):
        cell.paragraphs[0].paragraph_format.space_before = Pt(18)
        cell.paragraphs[0].alignment = AL.CENTER
        cell.paragraphs[0].add_run(role).bold = True
        para("(Ký, ghi rõ họ tên)", italic=True, align=AL.CENTER, to=cell)
        p = para(name or "", align=AL.CENTER, to=cell)
        p.paragraph_format.space_before = Pt(54)
    out = io.BytesIO()
    doc.save(out)
    return out.getvalue()
