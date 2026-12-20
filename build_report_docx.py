"""
Generate the comprehensive, detailed academic Word (.docx) report `BaoCao_DoAn.docx`
strictly following the blackboard structure:
- Giới thiệu / Mở đầu
- Chương 1: Cơ sở lý thuyết (1.1 - 1.4)
- Chương 2: Giải pháp tách nguồn âm thanh và chuyển đổi âm nhạc tự động (2.1 - 2.2)
- Chương 3: Thiết kế hệ thống và Thử nghiệm (3.1 - 3.3 + System Architecture + 7 experimental figures)
- Kết luận
- Tài liệu tham khảo (TLTK)
"""

import json
import os
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor


def set_cell_shading(cell, fill_hex: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    tcPr.append(shd)


def add_heading_1(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(15)
    run.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)


def add_heading_2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(13.5)
    run.font.color.rgb = RGBColor(0x2B, 0x54, 0x7E)


def add_heading_3(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    run.bold = True
    run.italic = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(13)
    run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x52)


def add_body(doc: Document, text: str, bold_prefix: str = "", space_after: int = 5) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.25
    p.paragraph_format.space_after = Pt(space_after)
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        r0.bold = True
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(13)
    r1 = p.add_run(text)
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(13)


def add_bullet(doc: Document, text: str, bold_prefix: str = "") -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_after = Pt(3)
    if bold_prefix:
        r0 = p.add_run(bold_prefix)
        r0.bold = True
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(13)
    r1 = p.add_run(text)
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(13)


def add_equation(doc: Document, eq_text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(eq_text)
    run.italic = True
    run.font.name = "Cambria Math"
    run.font.size = Pt(12.5)


def add_figure(doc: Document, img_path: Path, caption: str, width_inches: float = 5.8) -> None:
    if not img_path.exists():
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_inches))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(8)
    r_cap = p_cap.add_run(caption)
    r_cap.italic = True
    r_cap.font.name = "Times New Roman"
    r_cap.font.size = Pt(11.5)


def add_styled_table(doc: Document, headers: list[str], rows: list[list[str]], center_from_col: int = 2) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    hdr_cells = table.rows[0].cells
    for idx, h_text in enumerate(headers):
        set_cell_shading(hdr_cells[idx], "1B365D")
        p = hdr_cells[idx].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_text)
        r.bold = True
        r.font.name = "Times New Roman"
        r.font.size = Pt(11.5)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for r_idx, row_vals in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        bg = "F4F7FA" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row_vals):
            set_cell_shading(row_cells[c_idx], bg)
            p = row_cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx < center_from_col else WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(11.5)


def build_detailed_report() -> None:
    metrics_path = Path("outputs/real/real_metrics_summary.json")
    metrics = json.loads(metrics_path.read_text(encoding="utf-8"))

    doc = Document()
    doc.core_properties.author = "Nguyễn Thuận Hòa"
    doc.core_properties.last_modified_by = "Nguyễn Thuận Hòa"
    doc.core_properties.title = "Chuyển đổi âm nhạc tự động và tách nguồn âm thanh"
    for sec in doc.sections:
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.8)
        sec.right_margin = Cm(2.0)

    # =========================================================
    # TRANG BÌA — recreated from the supplied academic report sample.
    # =========================================================
    p_inst = doc.add_paragraph()
    p_inst.paragraph_format.tab_stops.add_tab_stop(Cm(16), WD_TAB_ALIGNMENT.RIGHT)
    p_inst.paragraph_format.space_after = Pt(2)
    for text in ("BỘ GIÁO DỤC VÀ ĐÀO TẠO", "\tBỘ NÔNG NGHIỆP VÀ MÔI TRƯỜNG"):
        run = p_inst.add_run(text)
        run.bold = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(11)

    def cover_text(text: str, size: float, *, bold: bool = False, italic: bool = False,
                   align=WD_ALIGN_PARAGRAPH.CENTER, before: float = 0, after: float = 0):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.keep_together = True
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(size)
        run.bold = bold
        run.italic = italic
        run.font.color.rgb = RGBColor(0, 0, 0)
        return p

    cover_text("TRƯỜNG ĐẠI HỌC THỦY LỢI", 12, bold=True, after=14)
    logo_path = Path("assets/report_logo_thuyloi.png")
    if not logo_path.exists():
        raise FileNotFoundError(f"Required cover logo is missing: {logo_path}")
    p_logo = doc.add_paragraph()
    p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_logo.paragraph_format.space_after = Pt(20)
    p_logo.add_run().add_picture(str(logo_path), width=Inches(1.85))

    cover_text("NGUYỄN THUẬN HÒA", 12, after=46)
    cover_text(
        "CHUYỂN ĐỔI ÂM NHẠC TỰ ĐỘNG VÀ TÁCH NGUỒN ÂM THANH",
        14.5, bold=True, before=0, after=4,
    )
    cover_text(
        "(Automatic Music Transcription and Audio Source Separation)",
        12, italic=True, after=44,
    )
    cover_text("BÁO CÁO ĐỒ ÁN MÔN HỌC", 13, bold=True, after=5)
    cover_text("HỌC PHẦN: XỬ LÝ ÂM THANH VÀ TIẾNG NÓI", 12)
    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_meta.paragraph_format.left_indent = Inches(1.25)
    p_meta.paragraph_format.line_spacing = 1.35
    p_meta.paragraph_format.space_before = Pt(38)
    p_meta.paragraph_format.space_after = Pt(0)
    rm = p_meta.add_run(
        "Giảng viên hướng dẫn: TS. Nguyễn Trịnh Đông\n"
        "Sinh viên thực hiện: Nguyễn Thuận Hòa\n"
        "Mã số sinh viên: 2351260652"
    )
    rm.font.name = "Times New Roman"
    rm.font.size = Pt(12)
    cover_text("HÀ NỘI, NĂM 2026", 12, bold=True, before=119)

    doc.add_page_break()

    # =========================================================
    # GIỚI THIỆU / MỞ ĐẦU
    # =========================================================
    add_heading_1(doc, "MỞ ĐẦU")
    add_body(
        doc,
        "Trong đời sống hàng ngày, tín hiệu âm thanh mà tai người tiếp nhận hiếm khi đến từ một nguồn đơn lẻ mà thường là "
        "sự chồng chập phức tạp của nhiều nguồn âm khác nhau: giọng nói, tiếng nhạc cụ, âm thanh môi trường và tiếng vang "
        "phòng. Hệ thống thính giác của con người có khả năng phi thường trong việc phân tách và tập trung vào một nguồn âm "
        "quan trọng giữa đám đông ồn ào — hiện tượng được gọi là hiệu ứng tiệc cocktail (cocktail party effect). Tuy nhiên, "
        "việc xây dựng hệ thống máy tính có thể tự động phân tích, tách nguồn và trích xuất cấu trúc âm nhạc từ tín hiệu âm "
        "thanh vẫn là một bài toán đầy thách thức trong lĩnh vực Xử lý Âm thanh và Tiếng nói."
    )
    add_body(
        doc,
        "Xuất phát từ công trình tổng quan kinh điển của M. D. Plumbley và cộng sự (2002), đề tài tập trung nghiên cứu, "
        "thiết kế và cài đặt hoàn chỉnh hệ thống giải quyết hai bài toán cốt lõi có mối quan hệ tương hỗ chặt chẽ:"
    )
    add_bullet(
        doc,
        "Tách hỗn hợp âm thanh thành các nguồn thành phần, khảo sát bằng hai kịch bản mô phỏng: trộn tuyến tính hai kênh "
        "cho ICA và trộn cộng đơn kênh cho Sparse NMF + Wiener Soft Mask. Các hỗn hợp này được tạo từ các đoạn nguồn mẫu, "
        "không phải tín hiệu thu đồng thời bằng micro trong phòng.",
        "1. Tách nguồn âm thanh (Audio Source Separation): ",
    )
    add_bullet(
        doc,
        "Phân tích tín hiệu âm thanh để xác định cao độ (pitch), thời điểm bắt đầu (onset), thời lượng (duration) của từng "
        "nốt nhạc và chuyển đổi thành ký hiệu MIDI chuẩn, áp dụng cho cả nhạc đơn âm (Monophonic) và nhạc đa âm (Polyphonic).",
        "2. Chuyển đổi âm nhạc tự động (Automatic Music Transcription — AMT): ",
    )
    add_body(
        doc,
        "Đóng góp trọng tâm của đồ án là xây dựng Pipeline kết hợp (Tách nguồn → AMT) và so sánh AMT trước/sau tách trên hai "
        "hỗn hợp mô phỏng. Mốc tham chiếu nốt được tạo bởi cùng bộ AMT chạy trên nguồn mục tiêu sạch, do đó đây là đánh giá "
        "đồng thuận với tham chiếu tự sinh, chưa phải đánh giá với bản MIDI chuẩn được gán nhãn thủ công."
    )
    add_heading_2(doc, "Mục tiêu, phạm vi và phương pháp thực hiện")
    add_body(doc, "Mục tiêu của đồ án là xây dựng một quy trình có thể chạy lại, trong đó các bước nạp âm thanh, chuẩn hóa và phân tích được tách thành mô-đun độc lập. Hệ thống cần minh họa được hai trường hợp quan sát khác nhau: khi có hai kênh trộn, FastICA khai thác tính độc lập thống kê; khi chỉ có một kênh, Sparse NMF phân nhóm các thành phần phổ rồi tái tạo tín hiệu bằng mặt nạ mềm. Sau xử lý, hai nhánh AMT đơn âm và đa âm chuyển âm thanh thành các sự kiện MIDI.")
    add_body(doc, "Phạm vi thực nghiệm giới hạn ở các đoạn âm thanh mẫu ngắn, được lấy mẫu lại ở 22.050 Hz và cắt tối đa 12 giây. Các phép trộn ICA và NMF được tạo bằng phép toán số trên những nguồn đã biết. Thiết kế này giúp lưu được tín hiệu tham chiếu để tính chỉ số, nhưng không mô phỏng đầy đủ vị trí micro, phản xạ phòng, nhiễu nền hay đáp ứng thiết bị trong môi trường thu thực tế.")
    add_body(doc, "Quy trình nghiên cứu gồm bốn bước. Trước hết, khảo sát biểu diễn thời gian–tần số và giả thiết của từng thuật toán. Tiếp theo, hiện thực hóa các mô-đun và thống nhất giao diện đầu vào/đầu ra. Sau đó chạy bộ dữ liệu nhiều mẫu, lưu âm thanh kết quả, MIDI, hình minh họa và JSON chỉ số. Cuối cùng, đối chiếu kết quả, phân tích tình huống thuật toán hoạt động tốt hoặc suy giảm, đồng thời ghi rõ giới hạn của cách tạo tham chiếu.")
    add_body(doc, "Các câu hỏi được dùng để định hướng đánh giá là: (i) ICA có tách được các nguồn trong mô hình trộn tuyến tính tức thời hay không; (ii) các bộ AMT tạo ra cấu trúc nốt hợp lý trên các đoạn nguồn mẫu như thế nào; và (iii) NMF có làm tăng mức đồng thuận của AMT với tham chiếu nốt tự sinh trên các hỗn hợp một kênh hay không. Những câu hỏi này không đồng nghĩa với khẳng định hệ thống đạt chất lượng sản phẩm thương mại.")
    add_heading_2(doc, "Cấu trúc báo cáo")
    add_body(doc, "Chương 1 trình bày nền tảng về biểu diễn âm thanh, ICA, NMF và AMT. Chương 2 mô tả quy trình thuật toán được cài đặt cùng các tham số chính. Chương 3 trình bày kiến trúc mã nguồn, dữ liệu, phép đo, kết quả định lượng và phân tích sai số. Phần kết luận tổng hợp các kết quả đã đạt được, chỉ ra giới hạn và đề xuất các hướng phát triển có thể kiểm chứng tiếp.")

    # =========================================================
    # CHƯƠNG 1: CƠ SỞ LÝ THUYẾT
    # =========================================================
    add_heading_1(doc, "CHƯƠNG 1. CƠ SỞ LÝ THUYẾT")

    add_heading_2(doc, "1.1. Đặt vấn đề: Tại sao làm đề tài")
    add_bullet(
        doc,
        "Ký âm tự động và tách nguồn âm thanh có ứng dụng trực tiếp trong nhiều bài toán công nghiệp: chuyển bản thu âm thành "
        "sheet music/MIDI phục vụ học tập và phối khí; tách vocal/nhạc cụ cho karaoke và remix; tìm kiếm thông tin âm nhạc (MIR); "
        "và đặc biệt là mã hóa/nén âm thanh hướng đối tượng (như chuẩn MPEG-4 Structured Audio gửi mô tả nhạc cụ + bản nhạc thay "
        "vì truyền toàn bộ dạng sóng).",
        "Nhu cầu thực tiễn: ",
    )
    add_bullet(
        doc,
        "Khác với khả năng nghe hiểu thông thường, việc ký âm chính xác đòi hỏi khả năng nhận diện cao độ tuyệt đối (perfect pitch) "
        "và người được đào tạo bài bản cũng thường chỉ ký âm tốt với dưới 5 nốt vang cùng lúc. Trên máy tính, khi tín hiệu chứa "
        "nhiều nguồn âm trộn lẫn, các thuật toán ước lượng cao độ truyền thống bị nhiễu nặng bởi tần số cơ bản và họa âm chéo của "
        "nhiều nguồn.",
        "Thách thức của bài toán đơn lẻ: ",
    )
    add_bullet(
        doc,
        "Như Plumbley et al. (2002) đã chỉ ra, nếu tách được các nguồn âm thanh riêng biệt trước khi đưa vào bộ ký âm, bài toán "
        "đa nguồn phức tạp sẽ được quy về bài toán đơn nguồn sạch hơn, giúp cải thiện đồng thời cả độ chính xác cao độ lẫn thời điểm "
        "bắt đầu nốt.",
        "Lý do kết hợp hai bài toán: ",
    )

    add_heading_2(doc, "1.2. Phân tích cảnh thính giác tính toán (CASA) và Biểu diễn tín hiệu âm thanh")
    add_body(
        doc,
        "Phân tích cảnh thính giác tính toán (Computational Auditory Scene Analysis — CASA), khởi nguồn từ công trình của Bregman (1990), "
        "nghiên cứu các mô hình máy tính mô phỏng cơ chế phân nhóm âm thanh của tai và não người (dựa trên sự tương đồng tần số, "
        "thời điểm khởi đầu chung, điều biến tần số và âm sắc)."
    )
    add_bullet(
        doc,
        "Nhạc đơn âm (Monophonic) là bản nhạc tại mỗi thời điểm chỉ có tối đa một nốt vang lên (ví dụ: sáo solo, kèn trumpet solo). "
        "Nhạc đa âm (Polyphonic) cho phép nhiều nốt vang lên đồng thời từ một hoặc nhiều nhạc cụ (ví dụ: piano, dàn nhạc). Cần phân biệt "
        "khái niệm monophonic (cấu trúc nốt) với mono (bản thu 1 kênh vật lý).",
        "Phân biệt Monophonic và Polyphonic: ",
    )
    add_bullet(
        doc,
        "Tín hiệu âm thanh số x(n) lấy mẫu ở tần số fs được chia thành các khung ngắn (frame) độ dài N mẫu với bước nhảy H (hop length), "
        "nhân với hàm cửa sổ Hann w(n) để giảm hiện tượng rò rỉ phổ, sau đó biến đổi sang miền thời gian–tần số bằng Biến đổi Fourier ngắn hạn (STFT):",
        "Biểu diễn thời gian – tần số (STFT): ",
    )
    add_equation(doc, "X(k, m) = ∑_{n=0}^{N-1} x(n + mH) · w(n) · e^{ -j 2π k n / N }")
    add_body(
        doc,
        "Trong đó k là chỉ số bin tần số (tương ứng tần số f_k = k·fs/N), m là chỉ số khung thời gian. Phổ biên độ V(k,m) = |X(k,m)| "
        "thể hiện phân bố năng lượng theo tần số, còn ∠X(k,m) lưu thông tin pha phục vụ tái tạo tín hiệu qua biến đổi ngược ISTFT."
    )

    add_heading_2(doc, "1.3. Lý thuyết Tách nguồn âm thanh (Audio Source Separation)")
    add_heading_3(doc, "1.3.1. Tách mù nguồn âm thanh đa kênh bằng ICA (Blind Source Separation)")
    add_body(
        doc,
        "Bài toán tách mù nguồn (Blind Source Separation — BSS) giả định có n micro thu được n tín hiệu trộn x(t) = [x1(t),...,xn(t)]^T "
        "từ n nguồn gốc độc lập s(t) = [s1(t),...,sn(t)]^T mà không biết trước quá trình trộn:"
    )
    add_equation(doc, "x(t) = A · s(t),     p(s) = ∏_{i=1}^{n} p(s_i)")
    add_body(
        doc,
        "Một quy trình ICA chuẩn (Bell & Sejnowski 1995; Plumbley et al. 2002) gồm 2 giai đoạn chính: "
        "(1) Whitening (Làm trắng): biến đổi tuyến tính z(t) = Q·x(t) để khử tương quan và đưa ma trận hiệp phương sai của z về ma trận đơn vị I; "
        "(2) Rotation (Xoay trục): tìm ma trận trực giao W để xoay các trục sao cho các thành phần đầu ra y = W·z độc lập thống kê tối đa, "
        "dựa trên cực đại hóa tính phi Gauss (thống kê bậc cao như Kurtosis hoặc Negentropy)."
    )
    add_body(
        doc,
        "Ba hạn chế kinh điển của ICA được phân tích trong bài báo: (i) không thể tách nếu có từ hai nguồn phân phối Gauss trở lên; "
        "(ii) tồn tại bất định tỉ lệ/dấu (scaling ambiguity) và bất định thứ tự (permutation ambiguity); "
        "(iii) trong phòng có tiếng vang/dội âm, mô hình trở thành trộn chập (convolutive mixing): x(t) = ∑_τ A(τ)·s(t−τ), tương đương "
        "nhiều bài toán tách song song trên từng băng tần X(ω) = F(ω)·S(ω) dễ gặp lỗi hoán vị chéo giữa các băng tần."
    )

    add_heading_3(doc, "1.3.2. Tách nguồn đơn kênh bằng Multiple-Cause Model / Sparse Coding (NMF)")
    add_body(
        doc,
        "Khi chỉ có 1 kênh thu (mono), ICA cổ điển không đủ số phương trình để tách trực tiếp. Kế thừa mô hình Multiple-Cause Model "
        "và Sparse Coding trong bài báo, phổ biên độ không âm V ∈ R^{F×T}_{≥0} được biểu diễn dưới dạng tổ hợp tuyến tính dương của "
        "K mẫu phổ cơ sở (basis/timbre) W ∈ R^{F×K}_{≥0} và ma trận kích hoạt thưa theo thời gian H ∈ R^{K×T}_{≥0}:"
    )
    add_equation(doc, "V ≈ W · H,     W ≥ 0, H ≥ 0")
    add_body(
        doc,
        "Ràng buộc không âm và tính thưa (sparse prior — phần lớn phần tử của H bằng 0 tại mỗi thời điểm) phản ánh đúng bản chất vật lý "
        "của âm nhạc: năng lượng các nguồn cộng tính trên phổ và tại mỗi thời điểm chỉ có một số ít nốt hoặc nguồn âm hoạt động."
    )
    add_heading_3(doc, "1.3.3. Hàm mất mát, tính thưa và giới hạn của phổ biên độ")
    add_body(doc, "NMF không có nghiệm duy nhất nếu chỉ yêu cầu W và H không âm; các cột của W có thể đổi thứ tự hoặc đổi tỷ lệ nếu H được bù tương ứng. Vì vậy, kết quả phụ thuộc vào khởi tạo, số thành phần K, số vòng cập nhật và mức phạt. Trong bài toán này, các thành phần được gom nhóm hậu nghiệm theo trọng tâm phổ, nên chỉ số thành phần không mang ý nghĩa nguồn nhạc cụ cố định trước khi phân cụm.")
    add_body(doc, "Với phân kỳ Kullback–Leibler, sai khác giữa phổ quan sát V và phổ tái tạo WH được đo theo tỷ số và log tỷ số ở từng ô thời gian–tần số. Phạt L1 trên H khuyến khích số ít thành phần hoạt động trong một khung. Mức phạt quá nhỏ có thể làm nhiều mẫu cơ sở cùng kích hoạt; mức phạt quá lớn có thể triệt tiêu nốt yếu hoặc phần phổ có âm lượng thấp. Đây là sự đánh đổi giữa độ khớp phổ và tính gọn của biểu diễn.")
    add_body(doc, "Một giới hạn quan trọng là phép cộng gần đúng áp dụng trên phổ biên độ, trong khi tín hiệu vật lý cộng trong miền thời gian và pha. Sau khi phân rã, mặt nạ Wiener dùng pha của hỗn hợp ban đầu để tái tạo. Cách làm này thực dụng và bảo toàn tính liên tục pha, nhưng nếu hai nguồn chồng lấn mạnh cùng một bin tần số thì phép chia nhóm phổ không thể khôi phục thông tin nguồn đã mất chỉ từ một kênh.")

    add_heading_2(doc, "1.4. Lý thuyết Chuyển đổi âm nhạc tự động (Automatic Music Transcription)")
    add_heading_3(doc, "1.4.1. Monophonic AMT: Tự tương quan, Onset Detector và Collector")
    add_body(
        doc,
        "Theo mục Monophonic Transcription của Plumbley et al. (2002), tín hiệu đơn âm được chia thành các khung N = 4096 mẫu và tính "
        "hàm tự tương quan (Autocorrelation):"
    )
    add_equation(doc, "r_xx(n) = (1 / N) ∑_{t=0}^{N-n-1} x(t) · x(t + n)")
    add_body(
        doc,
        "Trong thực tế, r_xx(n) được tính hiệu quả với độ phức tạp O(N log N) qua FFT nhờ định lý Wiener–Khinchin: "
        "r_xx = IFFT(|FFT(x)|^2). Để tránh đỉnh cực đại giả tại trễ τ = 0, vùng trễ nhỏ (τ < fs / f_max) được gán về 0; "
        "độ trễ τ_max của đỉnh lớn nhất kế tiếp cho chu kỳ cơ bản của sóng âm, từ đó suy ra tần số cơ bản f0 = fs / τ_max và quy đổi "
        "sang số hiệu nốt MIDI gần nhất:"
    )
    add_equation(doc, "m = round( 69 + 12 · log2( f0 / 440 ) )")
    add_body(
        doc,
        "Để chuyển chuỗi cao độ theo frame thành các nốt rời rạc, hệ thống dùng bộ phát hiện điểm bắt đầu nốt (Onset Detector) lọc nhấn "
        "mạnh năng lượng tần số cao (đặc trưng cho xung quá độ đầu nốt) kết hợp với bộ tổng hợp (Collector): áp dụng tri thức tiên nghiệm "
        "như thời lượng nốt tối thiểu 100 ms, ngắt nốt khi có onset mới hoặc khi đường bao âm lượng rơi xuống dưới ngưỡng nghe thấy."
    )

    add_heading_3(doc, "1.4.2. Polyphonic AMT: Thách thức họa âm chồng lấn và Sparse Coding")
    add_body(
        doc,
        "Với nhạc đa âm, tín hiệu tổng hợp không còn lặp lại theo một chu kỳ duy nhất nên Autocorrelation không còn phù hợp. "
        "Khó khăn lớn nhất là hiện tượng chồng lấn họa âm: ví dụ hai nốt cách nhau 1 quãng tám (100 Hz và 200 Hz, tỷ lệ 2:1) hoặc "
        "quãng năm (3:2) sẽ có các họa âm trùng khít lên nhau (họa âm bậc 2 của 200 Hz trùng họa âm bậc 4 của 100 Hz tại 400 Hz). "
        "Hướng tiếp cận Sparse Coding (mô hình sinh / analysis-by-synthesis) giải quyết bằng cách học/dùng từ điển mẫu phổ W và tìm "
        "ma trận kích hoạt thưa H sao cho tái tạo tốt nhất phổ đầu vào — trực tiếp tạo ra biểu diễn dạng piano-roll."
    )
    add_heading_3(doc, "1.4.3. Độ phân giải thời gian–tần số và lượng tử hóa nốt")
    add_body(doc, "Độ dài cửa sổ ảnh hưởng trực tiếp đến cân bằng giữa định vị thời gian và phân biệt cao độ. Cửa sổ dài chứa nhiều chu kỳ hơn, hữu ích cho nốt trầm nhưng làm mờ thời điểm onset; cửa sổ ngắn định vị chuyển tiếp tốt hơn nhưng làm các đỉnh phổ gần nhau khó phân biệt. Bước nhảy nhỏ tạo nhiều khung và đường bao mượt hơn, đồng thời tăng chi phí tính toán. Vì thế kết quả AMT chịu ảnh hưởng đồng thời từ kích thước cửa sổ, hop, ngưỡng năng lượng và quy tắc gộp khung.")
    add_body(doc, "Quy đổi cao độ liên tục sang số MIDI gần nhất lượng tử hóa tần số theo thang bán cung. Sai số nhỏ quanh biên giữa hai nốt có thể làm nhãn đổi một bán cung; rung cao độ và độ lệch nhạc cụ cũng gây ra chuyển nhãn nếu không có làm trơn. Ở nhạc đa âm, từ điển rời rạc xử lý các nốt ngoài dải MIDI 36–84 không đầy đủ; ở nhạc đơn âm, tín hiệu có họa âm trội hơn cơ bản có thể khiến autocorrelation chọn nhầm chu kỳ con.")
    add_heading_3(doc, "1.4.4. Các chỉ số đánh giá và cách diễn giải")
    add_body(doc, "Precision là tỷ lệ nốt dự đoán được ghép đúng trong tổng nốt dự đoán; Recall là tỷ lệ nốt tham chiếu được tìm thấy; F1 là trung bình điều hòa của Precision và Recall. Trong mã đánh giá, một cặp nốt phải có cao độ trùng nhau và onset nằm trong dung sai 80 ms mới được tính là khớp. Average Overlap phản ánh phần giao thời lượng của các cặp nốt được ghép. Các chỉ số này phụ thuộc vào chính bộ tạo tham chiếu và quy tắc ghép nốt, vì vậy cần đọc cùng mô tả giao thức thay vì diễn giải như độ chính xác tuyệt đối.")
    add_body(doc, "SDR gộp ảnh hưởng của méo, nhiễu còn sót và nhiễu chéo; SIR tập trung vào mức nhiễu từ các nguồn khác; SAR phản ánh phần méo/tạp âm nhân tạo. Giá trị cao hơn thường cho thấy kết quả gần tham chiếu hơn trong giao thức đánh giá đang dùng. Tuy nhiên, điểm số rất cao trên tín hiệu trộn tổng hợp có thể đến từ phép trộn dễ nghịch đảo và căn chỉnh tham chiếu, không tự động chứng minh khả năng tách trong phòng có vang.")
    add_heading_3(doc, "1.4.5. Lấy mẫu, cửa sổ và độ phân giải STFT")
    add_body(doc, "Tần số lấy mẫu quy định giới hạn Nyquist bằng một nửa tần số lấy mẫu; mọi thành phần cao hơn phải được loại trước khi giảm tần số để tránh chồng phổ. Collector chuẩn hóa các ví dụ về 22.050 Hz, đủ biểu diễn dải tần hữu ích của các track trong bộ thử nghiệm. Khi một tín hiệu stereo được chuyển thành mono bằng trung bình kênh trong giao diện, phép cộng có thể làm suy giảm thành phần ngược pha; đây là quyết định tiện dụng cho AMT chứ không phải thao tác bảo toàn mọi thông tin không gian.")
    add_body(doc, "Với STFT có độ dài FFT N, khoảng cách giữa các bin xấp xỉ fs/N. Cửa sổ Hann giảm rò rỉ phổ nhưng làm năng lượng của một thành phần phân tán qua các bin lân cận; việc chuẩn hóa phổ và lựa chọn ngưỡng cần tính đến hiệu ứng đó. Hop nhỏ làm tăng số frame và độ phân giải định vị onset, nhưng khiến NMF phải xử lý ma trận H lớn hơn. Các cấu hình 2048/512 cho NMF tách nguồn và 4096/512 trong AMT phản ánh ưu tiên khác nhau giữa tốc độ và khả năng phân biệt phổ.")

    # =========================================================
    # CHƯƠNG 2: GIẢI PHÁP
    # =========================================================
    add_heading_1(doc, "CHƯƠNG 2. GIẢI PHÁP TÁCH NGUỒN ÂM THANH VÀ CHUYỂN ĐỔI ÂM NHẠC TỰ ĐỘNG")

    add_heading_2(doc, "2.1. Giải pháp Tách nguồn âm thanh")
    add_heading_3(doc, "2.1.1. Tách nguồn đa kênh bằng FastICA (src/separation_ica.py)")
    add_bullet(doc, "Chuẩn hóa 0-trung bình trên từng kênh thu và tính ma trận làm trắng Z = V·X_centered qua phân rã trị riêng hiệp phương sai cov(X).", "Bước 1 — Centering & Whitening: ")
    add_bullet(doc, "Áp dụng thuật toán FastICA tối đa hóa tính phi Gauss (hàm tương phản logcosh) để tìm ma trận tách W và thu về các nguồn ước lượng độc lập.", "Bước 2 — Tối ưu độc lập thống kê: ")
    add_bullet(doc, "Trong bước đánh giá định lượng, hệ thống dùng hàm align_sources_to_reference() tính tương quan Pearson chéo để giải quyết bất định hoán vị và dấu của ICA.", "Bước 3 — Khử bất định đánh giá: ")
    add_body(doc, "Cài đặt dùng hai thành phần cho tín hiệu hai kênh, giới hạn 1.000 vòng lặp, dung sai hội tụ 10⁻⁵ và random_state cố định bằng 42. Trước khi tách, mỗi kênh được trừ trung bình; ma trận hiệp phương sai được phân rã trị riêng để tạo phép biến đổi làm trắng. Giá trị riêng được chặn dưới nhằm tránh chia cho số quá nhỏ khi dữ liệu gần suy biến. Sau FastICA, biên độ đầu ra được chuẩn hóa để thuận tiện lưu nghe.")
    add_body(doc, "Hai bất định về dấu và thứ tự là thuộc tính của ICA: đổi dấu một nguồn hoặc hoán đổi hai hàng đầu ra vẫn biểu diễn cùng một nghiệm. Khi tính điểm, hàm căn chỉnh so sánh tương quan chéo với nguồn tham chiếu, chọn ghép cặp có tương quan tuyệt đối lớn nhất, rồi xử lý dấu và tỷ lệ RMS. Bước này chỉ phục vụ phép đo có tham chiếu; trong ứng dụng không có nguồn sạch, hệ thống không biết trước thứ tự nhạc cụ ở đầu ra.")
    add_body(doc, "Giả thiết độc lập thống kê có thể không đúng với các nhạc cụ cùng nhịp hoặc các đoạn có cấu trúc tương quan. Ngoài ra, phép trộn trong phòng thường có trễ và phản xạ nên không còn dạng ma trận tức thời duy nhất. Do đó, FastICA ở đây được xem như minh họa có thể tái lập cho trường hợp trộn hai kênh tuyến tính, chưa phải bộ tách tổng quát cho âm thanh đa kênh thực tế.")

    add_heading_3(doc, "2.1.2. Tách nguồn đơn kênh bằng Sparse NMF + Wiener Soft Mask (src/separation_nmf.py)")
    add_bullet(doc, "Biến đổi tín hiệu hỗn hợp đơn kênh qua STFT (n_fft = 2048, hop_length = 512, cửa sổ Hann), tách riêng phổ biên độ V = |X| và phổ pha ∠X.", "Bước 1 — Biến đổi STFT: ")
    add_bullet(doc, "Phân rã V ≈ W·H với K = 20 thành phần bằng hàm mất mát Kullback–Leibler (phù hợp với dữ liệu phổ âm thanh) kết hợp chuẩn hóa thưa L1/L2 (l1_ratio = 0.5, alpha_H = 0.05).", "Bước 2 — Phân rã Sparse NMF: ")
    add_bullet(doc, "Tính trọng tâm phổ (Spectral Centroid) cho từng vector cơ sở W[:, k] để tự động phân cụm các thành phần thuộc nguồn tần số cao (ví dụ kèn/giai điệu) và nguồn tần số thấp/trung (giọng đọc/đệm) dựa trên ngưỡng tách f_split.", "Bước 3 — Gom nhóm theo Spectral Centroid: ")
    add_bullet(doc, "Tính mặt nạ mềm Wiener bảo toàn năng lượng và kết hợp pha gốc của hỗn hợp trước khi biến đổi ngược ISTFT:", "Bước 4 — Wiener Soft Mask & Tái tạo ISTFT: ")
    add_equation(doc, "M_high = (W_high·H_high) / (W_high·H_high + W_low·H_low + ε),    X̂_high = M_high ⊙ V ⊙ e^{ j∠X }")
    add_body(doc, "Trong lần chạy thực nghiệm, K được đặt bằng 20 và ngưỡng phân nhóm trọng tâm phổ thay đổi theo cặp: 1.200 Hz cho cặp Drese2 + Libri1 và 900 Hz cho cặp Sweetwaltz + Fishin. Nếu một phía của ngưỡng không nhận được thành phần nào, mã có nhánh chia dự phòng theo trung vị để tránh mặt nạ rỗng. Cách gom theo trọng tâm phổ phù hợp khi hai nguồn có dải năng lượng khác nhau, nhưng có thể trộn lẫn nếu chúng cùng chia sẻ vùng tần số.")
    add_body(doc, "Mặt nạ mềm cho phép mỗi bin được phân bổ theo tỷ lệ ước lượng thay vì gán cứng hoàn toàn cho một nguồn. Vì thế tín hiệu đầu ra có thể giữ một phần của nguồn đối nghịch, đặc biệt tại bin giao nhau; đổi lại, biên phổ bớt đứt đoạn hơn mặt nạ nhị phân. Pha hỗn hợp được giữ nguyên khi dựng từng nguồn, và ISTFT đưa tín hiệu về miền thời gian với chiều dài khớp đầu vào.")

    add_heading_2(doc, "2.2. Giải pháp Chuyển đổi âm nhạc tự động và Pipeline kết hợp")
    add_heading_3(doc, "2.2.1. Monophonic AMT: Autocorrelation + HFC Onset + Collector (src/amt_monophonic.py)")
    add_bullet(doc, "Chia tín hiệu thành các khung N = 4096 mẫu (hop_length = 512), nhân cửa sổ Hann. Tính hàm tự tương quan chuẩn hóa qua FFT, đặt ngưỡng f_min = 65 Hz, f_max = 1200 Hz để chặn vùng trễ nhỏ τ < fs/1200. Dùng nội suy parabol quanh đỉnh τ_max nhằm đạt độ phân giải tần số dưới mức 1 mẫu.", "Ước lượng cao độ (Pitch Tracking): ")
    add_bullet(doc, "Tính năng lượng trọng số cao tần HFC(m) = ∑ (f_k / (fs/2)) · |X(k,m)|^2, lấy sai phân dương của log(1 + HFC) và tìm đỉnh cục bộ vượt ngưỡng động để xác định chính xác thời điểm bắt đầu nốt.", "Phát hiện khởi đầu nốt (HFC Onset Detector): ")
    add_bullet(doc, "Kết hợp đường cao độ, điểm onset và đường bao RMS (ngưỡng im lặng -38 dB). Mọi phân đoạn ngắn hơn min_note_duration = 0.10 s bị loại bỏ; trong mỗi đoạn nốt, lấy trung vị cao độ để chống trôi cao độ cuối nốt (pitch drift) và xuất ra tệp .mid qua thư viện pretty_midi.", "Bộ tổng hợp (Collector): ")

    add_heading_3(doc, "2.2.2. Polyphonic AMT: Sparse Harmonic NMF (src/amt_polyphonic.py)")
    add_bullet(doc, "Xây dựng từ điển cơ sở W gồm 49 mẫu phổ họa âm chuẩn tương ứng dải nốt MIDI 36–84 (C2–C6). Mỗi cột mẫu gồm 6 họa âm với độ rộng băng tần mở rộng theo thang bán cung (0.25 semitone). Việc cố định từ điển W theo cao độ MIDI giúp loại bỏ hoàn toàn bài toán hoán vị nhãn nốt như Plumbley et al. (tr. 15) đã gặp phải.", "Từ điển họa âm W: ")
    add_bullet(doc, "Cập nhật nhân ma trận kích hoạt H theo quy tắc tối ưu D_KL(V || W·H) + λ1·||H||_1 với λ1 = 0.18 trong 150 vòng lặp, sau đó chuẩn hóa và giải mã piano-roll với ngưỡng 0.24 và thời lượng tối thiểu 0.10 s thành các nốt MIDI đa âm.", "Giải mã Piano-roll: ")
    add_body(doc, "Mỗi cột từ điển được tạo từ các dải năng lượng quanh tần số cơ bản và các bội số nguyên của nó. NMF tìm cường độ kích hoạt theo từng khung; các đường kích hoạt được chuẩn hóa theo mức lớn nhất, ngưỡng hóa rồi gộp các khung liền nhau thành nốt. Quy trình này giải thích được đầu ra và dễ quan sát bằng piano-roll, nhưng từ điển điều hòa lý tưởng không mô hình hóa đầy đủ phổ tấn công, tiếng gõ, nhiễu nền hoặc sự thay đổi âm sắc theo cường độ.")
    add_body(doc, "Tham số l1_penalty = 0,18 và threshold_ratio = 0,24 là các giá trị của lần chạy nhiều mẫu. Tăng ngưỡng giúp hạn chế nốt giả nhưng làm tăng nguy cơ bỏ sót nốt nhỏ; giảm ngưỡng giúp thu hồi nốt yếu nhưng có thể kéo dài đuôi nốt hoặc tạo sự kiện dư. Việc chọn tham số hiện dựa trên cấu hình thực nghiệm cố định, chưa có tập xác thực độc lập để tối ưu tự động.")

    add_heading_3(doc, "2.2.3. Pipeline kết hợp (Source Separation → AMT)")
    add_body(
        doc,
        "Đối với bản thu hỗn hợp đơn kênh chứa đồng thời nhạc cụ giai điệu và nguồn âm gây nhiễu (như giọng nói hoặc nhạc cụ đệm), "
        "tín hiệu đi qua Module Tách nguồn Sparse NMF để trích xuất kênh nhạc cụ mục tiêu sạch, sau đó đưa trực tiếp qua Module "
        "Monophonic AMT để trích xuất chuỗi nốt MIDI chính xác."
    )
    add_body(doc, "Pipeline được chia thành các bước có thể kiểm tra riêng: nạp và lấy mẫu lại nguồn; tạo hỗn hợp; chạy bộ tách; đối chiếu và chọn đầu ra tương ứng nguồn mục tiêu trong phép đánh giá; chạy AMT trên hỗn hợp và trên nguồn ước lượng; cuối cùng ghép sự kiện nốt để tính Precision, Recall, F1 và Average Overlap. Trình tự giúp xác định mức cải thiện đến từ khâu tách hay khâu giải mã nốt, thay vì chỉ nghe một tệp kết quả cuối.")
    add_body(doc, "Trong phiên bản hiện tại, NMF phân nhóm theo phổ chứ không nhận diện danh tính nhạc cụ. Vì vậy, việc chọn đúng nhóm mục tiêu được hỗ trợ bằng nguồn tham chiếu trong thí nghiệm; giao diện hoặc một hệ thống triển khai thực tế sẽ cần quy tắc chọn nhóm dựa trên người dùng, mô hình phân loại hoặc đặc trưng âm sắc bổ sung. Điểm F1 sau tách cần được hiểu trong điều kiện đã căn chỉnh nhóm nguồn như mô tả.")

    add_heading_2(doc, "2.3. Giao diện tương tác và cách sử dụng hệ thống")
    add_body(doc, "Ứng dụng app.py được tổ chức thành ba thẻ chức năng để người dùng khám phá từng nhánh thay vì phải chạy script dòng lệnh. Thẻ đầu dành cho ký âm, thẻ thứ hai cho hỗn hợp một kênh NMF nối với AMT, thẻ thứ ba dành cho tách hai kênh ICA. Ứng dụng dùng Streamlit, NumPy, SoundFile và Matplotlib; các thuật toán lõi vẫn nằm trong các mô-đun src để giao diện chỉ đảm nhiệm lựa chọn dữ liệu, gọi hàm và trình bày kết quả.")
    add_heading_3(doc, "2.3.1. Ký âm trực tiếp từ bản WAV")
    add_body(doc, "Trong thẻ AMT, người dùng chọn chế độ đơn âm hoặc đa âm, sau đó chọn một track mẫu hoặc tải WAV lên. WAV stereo được chuyển về mono bằng trung bình hai kênh; dữ liệu rỗng hoặc không đọc được sẽ hiển thị thông báo lỗi. Âm thanh đầu vào được phát lại trước khi xử lý. Khi bấm nút nhận diện, giao diện gọi đúng hàm transcribe_monophonic hoặc transcribe_polyphonic, hiển thị số nốt, piano-roll và bảng tối đa 15 nốt đầu tiên gồm thời điểm bắt đầu, kết thúc, tên nốt và số MIDI. Nút tải xuống đóng gói đối tượng MIDI thành tệp .mid.")
    add_heading_3(doc, "2.3.2. NMF một kênh và MIDI")
    add_body(doc, "Thẻ NMF cung cấp lựa chọn một trong hai hỗn hợp mẫu hoặc tải WAV. Hai thanh điều chỉnh cho phép thay đổi số thành phần K trong khoảng 6–32 và ngưỡng phân nhóm phổ trong khoảng 200–2.000 Hz. Sau khi chạy, ứng dụng nghe và quan sát được hai nhóm phổ, rồi áp dụng bộ đơn âm lên nhóm đầu ra được chọn. Nhãn trong giao diện giải thích rằng nhóm cao/thấp là phân nhóm theo trọng tâm phổ, không cam kết hai nhạc cụ riêng biệt; đây là thông tin cần thiết để tránh diễn giải sai kết quả.")
    add_heading_3(doc, "2.3.3. ICA hai kênh và dữ liệu đầu vào")
    add_body(doc, "Thẻ ICA cho phép chọn một cặp mẫu đã có hoặc tải hai WAV tương ứng với hai kênh quan sát. Hai mảng đầu vào cần có độ dài phù hợp để tạo ma trận hai kênh trước khi gọi FastICA. Đầu ra được biểu diễn bằng âm thanh trước/sau tách và các thông tin trực quan tương ứng. Với dữ liệu mẫu, ứng dụng ghi rõ đây là hỗn hợp mô phỏng; đối với tệp người dùng tải lên, thứ tự nguồn đầu ra vẫn không được xác định trước do bất định hoán vị của ICA.")
    add_body(doc, "Các đoạn mẫu được cache sau lần chuẩn bị đầu tiên nhằm tránh tải lại trong mỗi lượt tương tác. Nếu data/real chưa có, giao diện đưa ra nút tạo dữ liệu mẫu và thông báo lần chạy đầu có thể cần mạng. Việc xử lý ngoại lệ khi đọc WAV giúp tránh dừng toàn ứng dụng khi tệp sai định dạng. Các bước này làm demo dễ dùng hơn, nhưng giới hạn dung lượng tải lên, thời gian tính toán và khả năng chạy trên hosting miễn phí vẫn phụ thuộc môi trường triển khai.")
    add_heading_2(doc, "2.4. Độ phức tạp tính toán và tiêu chí kiểm soát đầu ra")
    add_body(doc, "Với L frame và N mẫu mỗi frame, FFT từng frame có chi phí xấp xỉ O(LN log N). Autocorrelation dùng FFT giúp tránh tính trực tiếp tổng tích trên mọi độ trễ; HFC lại cần phổ cho từng frame nhưng chỉ tổng hợp theo trục tần số. NMF lặp cập nhật H và W trên ma trận F×T với K thành phần, nên chi phí tăng theo số bin, số frame, K và số vòng lặp. Điều này giải thích vì sao giới hạn thời lượng 12 giây và cố định cấu hình giúp lượt chạy nghiên cứu lặp lại được.")
    add_body(doc, "FastICA cũng lặp cập nhật các thành phần theo số mẫu; với hai kênh, phần ma trận nhỏ nhưng xử lý toàn bộ chuỗi có thể tiêu tốn bộ nhớ đáng kể nếu tăng thời lượng. Giao diện dùng nút bấm rõ ràng để chỉ chạy khi người dùng yêu cầu, còn cache dữ liệu mẫu tránh lặp thao tác tải. Phiên bản hiện tại chưa triển khai hàng đợi hay xử lý nền cho tệp dài, do đó thời gian phản hồi phụ thuộc nền tảng và kích thước tín hiệu.")
    add_body(doc, "Các kiểm tra đầu ra nên gồm: không có NaN/Inf sau tách; thời lượng nguồn ước lượng khớp hỗn hợp; file MIDI mở được và chứa sự kiện; các bảng metrics ghi đủ cặp; và tên track được giữ xuyên suốt các bước. Những kiểm tra này giúp phân biệt lỗi thuật toán với lỗi dữ liệu hoặc lưu tệp. Trong các phép so sánh, mọi chỉ số cần gắn với đúng nguồn tham chiếu, thứ tự kênh, tỷ lệ chuẩn hóa và đơn vị thời gian.")

    # =========================================================
    # CHƯƠNG 3: THIẾT KẾ HỆ THỐNG VÀ THỬ NGHIỆM
    # =========================================================
    add_heading_1(doc, "CHƯƠNG 3. THIẾT KẾ HỆ THỐNG VÀ THỬ NGHIỆM")

    add_heading_2(doc, "3.1. Thiết kế kiến trúc hệ thống và Môi trường cài đặt")
    add_body(
        doc,
        "Hệ thống được thiết kế theo kiến trúc module hóa 3 tầng: "
        "(1) Tầng Tiền xử lý tín hiệu số (Framing, Hann Windowing, STFT); "
        "(2) Tầng Xử lý lõi gồm Module Tách nguồn (ICA đa kênh / Sparse NMF đơn kênh) và Module AMT (Monophonic / Polyphonic) có thể "
        "hoạt động độc lập hoặc nối tiếp theo Pipeline kết hợp; "
        "(3) Tầng Đánh giá định lượng (mir_eval), trực quan hóa biểu đồ và giao diện tương tác web (Streamlit)."
    )
    add_body(doc, "Ở tầng dữ liệu, collect_real_data.py gọi các ví dụ âm thanh, chuyển về tần số lấy mẫu mặc định và ghi các tệp vào data/real. Các hàm tiện ích đảm nhiệm nạp mono, lưu WAV, đổi tên cao độ MIDI và vẽ phổ. Ở tầng thuật toán, mỗi mô-đun nhận mảng NumPy cùng tần số lấy mẫu và trả về tín hiệu, ma trận trung gian hoặc danh sách nốt. Cách chia này giúp chạy thuật toán trong script thí nghiệm và tái sử dụng trong giao diện Streamlit.")
    add_body(doc, "Script run_real_experiments.py lưu kết quả vào outputs/real: bản tách WAV, MIDI dự đoán, hình minh họa và real_metrics_summary.json. Các chỉ số được tổng hợp từ những đầu ra này, thuận tiện để truy nguyên kết quả của từng cặp. Để tái lập một lần chạy, cần dùng cùng phiên bản thư viện, tệp nguồn và tham số; ICA có random_state cố định, còn việc thay đổi thư viện hoặc thao tác tải dữ liệu có thể làm sai khác đầu ra số.")
    add_heading_3(doc, "3.1.1. Luồng xử lý và hợp đồng giữa các mô-đun")
    add_body(doc, "Luồng xử lý bắt đầu từ tín hiệu dạng mảng một hoặc hai chiều và tần số lấy mẫu. Hàm tách nguồn trả về nguồn ước lượng cùng thông tin trung gian để vẽ hoặc đánh giá. Bộ AMT trả về danh sách nốt theo thời điểm bắt đầu, kết thúc, số MIDI và độ tin cậy nếu có, đồng thời xuất đối tượng MIDI. Bộ đánh giá nhận cặp tham chiếu–ước lượng đã căn chỉnh; do đó trách nhiệm căn chỉnh nguồn và đơn vị thời gian phải hoàn tất trước khi so sánh.")
    add_heading_3(doc, "3.1.2. Tái lập và kiểm soát tham số")
    add_body(doc, "Các tham số ảnh hưởng lớn như số thành phần NMF, ngưỡng tách phổ, dải cao độ, penalty và ngưỡng giải mã được truyền trực tiếp tại lời gọi hàm hoặc đặt mặc định trong mô-đun. Việc ghi rõ chúng trong script giúp phân biệt tham số của từng thí nghiệm. Khi muốn so sánh hai cấu hình, nên giữ nguyên cặp nguồn, độ dài, mức âm lượng và quy tắc đánh giá, chỉ thay một nhóm tham số trong mỗi lượt chạy.")
    add_figure(
        doc,
        Path("outputs/real/figures/fig0_system_architecture.png"),
        "Hình 1: Sơ đồ kiến trúc tổng thể hệ thống Tách nguồn Âm thanh và Chuyển đổi Âm nhạc Tự động.",
        width_inches=6.2,
    )

    add_body(doc, "Bảng 1: Tổ chức mã nguồn và các tham số cấu hình chính của hệ thống.", bold_prefix="")
    add_styled_table(
        doc,
        ["Thành phần / File", "Chức năng chính", "Tham số kỹ thuật cốt lõi"],
        [
            ["src/collect_real_data.py", "Thu thập 15 đoạn nguồn mẫu; tạo các hỗn hợp mô phỏng", "sr = 22050 Hz, mono, tối đa 12s/đoạn"],
            ["src/separation_ica.py", "Tách nguồn 2 kênh (Whitening + FastICA)", "whiten='unit-variance', max_iter=1000"],
            ["src/separation_nmf.py", "Tách nguồn 1 kênh (Sparse NMF + Wiener)", "n_fft=2048, hop=512, K=20, l1_ratio=0.5"],
            ["src/amt_monophonic.py", "Ký âm đơn âm (ACF + HFC + Collector)", "N=4096, hop=512, min_dur=0.10s, -38 dB"],
            ["src/amt_polyphonic.py", "Ký âm đa âm (Sparse Harmonic NMF)", "n_fft=4096, MIDI 36–84, λ1=0.18, thresh=0.24"],
            ["src/evaluate.py & app.py", "Đo SDR/SIR/SAR, F1 & Web Demo Streamlit", "Thư viện mir_eval, pretty_midi, streamlit"],
        ],
        center_from_col=2,
    )

    add_heading_2(doc, "3.2. Dữ liệu thử nghiệm và Chỉ số đánh giá")
    add_body(
        doc,
        "Collector lấy các đoạn nguồn từ ví dụ âm thanh mở của librosa vào data/real/. Bộ dữ liệu gồm 2 đoạn đơn âm, 3 đoạn đa âm, "
        "3 cặp nguồn ICA và 2 cặp nguồn NMF (15 đoạn nguồn; tối đa 12 giây mỗi đoạn). Các cặp dùng hai nguồn khác nhau, sau đó "
        "tạo hỗn hợp số để đánh giá; vì vậy cần phân biệt bản thân đoạn nguồn với hỗn hợp mô phỏng:"
    )
    add_bullet(doc, "AMT đơn âm: real_mono_1_trumpet.wav (ví dụ trumpet của Mihai Sorohan) và real_mono_2_robin.wav (ví dụ tiếng chim robin).", "2 đoạn nguồn: ")
    add_bullet(doc, "AMT đa âm: real_poly_1_piano.wav (Pistachio Ice Cream Ragtime), real_poly_2_nutcracker.wav và real_poly_3_vibeace.wav.", "3 đoạn nguồn: ")
    add_bullet(doc, "ICA dùng ba cặp brahms + libri2, choice + libri3 và drese + snare. Mỗi cặp được trộn bằng ma trận 2×2 riêng trong src/collect_real_data.py để tạo hai kênh đầu vào.", "3 cặp ICA mô phỏng: ")
    add_bullet(doc, "NMF dùng hai cặp drese2 + libri1 và sweetwaltz + fishin; hỗn hợp mono được tạo theo công thức 0.55 × nguồn 1 + 0.55 × nguồn 2.", "2 cặp NMF mô phỏng: ")
    add_heading_3(doc, "3.2.1. Phân chia bộ thử nghiệm")
    add_body(doc, "Hai đoạn trumpet và robin được dùng cho nhánh AMT đơn âm; piano, Nutcracker và Vibeace tạo thành ba trường hợp đa âm. Ba cặp ICA chứa các kết hợp âm nhạc với lời nói hoặc bộ gõ để đánh giá hai kênh. Hai cặp NMF là trường hợp một kênh với nguồn mục tiêu và nguồn gây nhiễu khác nhau. Các đoạn được lưu tách biệt theo tên track, còn hỗn hợp được tạo trong collector nên có thể đối chiếu đúng nguồn gốc.")
    add_heading_3(doc, "3.2.2. Quy trình tạo hỗn hợp và chuẩn bị tín hiệu")
    add_body(doc, "Với ICA, hai nguồn được ghép qua ma trận 2×2 để tạo hai tín hiệu quan sát. Với NMF, mỗi hỗn hợp là tổng có trọng số 0,55 của hai nguồn. Đây là các phép trộn được tạo từ tín hiệu tham chiếu, không phải bản ghi độc lập tại hiện trường. Mọi phép đo nguồn cần thống nhất độ dài các mảng, thứ tự nguồn và mức lấy mẫu; script đánh giá căn chỉnh hoán vị trước khi tổng hợp điểm.")
    add_heading_3(doc, "3.2.3. Giao thức so sánh NMF–AMT")
    add_body(doc, "Để đánh giá tác động của tách nguồn lên ký âm, bộ đơn âm được chạy ba lần cho mỗi cặp: trên nguồn mục tiêu sạch để tạo tham chiếu tự sinh, trên hỗn hợp để có kết quả trước tách và trên nguồn ước lượng sau tách. Các nốt được ghép theo cao độ cùng dung sai onset 80 ms. Thiết kế này cô lập được thay đổi tương đối của đầu ra AMT, song không thay thế đánh giá với MIDI được chuyên gia gán nhãn.")
    add_body(
        doc,
        "Các chỉ số đánh giá định lượng chuẩn từ thư viện mir_eval: "
        "(i) Với Tách nguồn: SDR (Signal-to-Distortion Ratio — chất lượng tổng thể), SIR (Signal-to-Interference Ratio — mức triệt nhiễu chéo giữa các nguồn) và SAR (Signal-to-Artifacts Ratio — mức ít méo/tạp âm nhân tạo), tính theo dB; "
        "(ii) Với AMT: Precision, Recall, F1-score ở mức nốt (sai số thời điểm onset ±80 ms, khớp cao độ MIDI) và Average Overlap (độ chồng lấp thời lượng nốt)."
    )

    add_heading_2(doc, "3.3. Kết quả thực nghiệm nhiều mẫu và Phân tích lỗi")

    ica = metrics["real_ica_mean"]
    nmf = metrics["real_nmf_mean"]
    mono_tracks = metrics["real_monophonic_list"]
    poly_tracks = metrics["real_polyphonic_list"]
    nmf_runs = metrics["real_nmf_list"]
    amt_metric_names = ("precision", "recall", "f1", "avg_overlap")
    raw_amt = {
        name: sum(run["amt_before"][name] for run in nmf_runs) / len(nmf_runs)
        for name in amt_metric_names
    }
    aft_amt = {
        name: sum(run["amt_after"][name] for run in nmf_runs) / len(nmf_runs)
        for name in amt_metric_names
    }

    add_body(doc, "Bảng 2: Metrics tách nguồn trung bình theo các cặp trộn mô phỏng.", bold_prefix="")
    add_styled_table(
        doc,
        ["Phương pháp", "Số cặp / nguồn", "SDR TB (dB)", "SIR TB (dB)", "SAR TB (dB)"],
        [
            ["ICA (FastICA)", "3 cặp / 6 nguồn", f"{ica['SDR_mean']:.2f}", f"{ica['SIR_mean']:.2f}", f"{ica['SAR_mean']:.2f}"],
            ["Sparse NMF + Wiener Mask", "2 cặp / 4 nguồn", f"{nmf['SDR_mean']:.2f}", f"{nmf['SIR_mean']:.2f}", f"{nmf['SAR_mean']:.2f}"],
        ],
    )

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)

    add_body(doc, "Bảng 3: Số nốt do AMT dự đoán trên từng đoạn nguồn.", bold_prefix="")
    add_styled_table(
        doc,
        ["Track", "Số nốt dự đoán", "Dải cao độ"],
        [[item["track"], str(item["num_notes"]), item["pitch_range_str"]] for item in mono_tracks + poly_tracks],
    )

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)
    add_body(doc, "Bảng 4: Precision/Recall/F1 trung bình trên hai cặp NMF → AMT.", bold_prefix="")
    add_styled_table(
        doc,
        ["Giai đoạn", "Precision", "Recall", "F1-score", "Avg Overlap"],
        [
            ["AMT trên hỗn hợp, trước tách", f"{raw_amt['precision']*100:.2f}%", f"{raw_amt['recall']*100:.2f}%", f"{raw_amt['f1']*100:.2f}%", f"{raw_amt['avg_overlap']*100:.2f}%"],
            ["AMT trên nguồn mục tiêu ước lượng, sau tách", f"{aft_amt['precision']*100:.2f}%", f"{aft_amt['recall']*100:.2f}%", f"{aft_amt['f1']*100:.2f}%", f"{aft_amt['avg_overlap']*100:.2f}%"],
        ],
    )

    add_body(doc, "Phân tích chi tiết kết quả và nguyên nhân sai số:", bold_prefix="")
    add_heading_3(doc, "3.3.1. Kết quả AMT trên các đoạn nguồn")
    add_body(doc, "Ở nhánh đơn âm, trumpet tạo 18 nốt trong dải A#3–D#5 với thời lượng trung bình khoảng 0,184 giây; robin tạo 15 nốt trong dải C#6–G7 với thời lượng trung bình khoảng 0,147 giây. Khác biệt dải tần nhắc lại yêu cầu chọn giới hạn tần số phù hợp với nguồn; script dùng fmax cao hơn cho track robin. Các kết quả này mô tả đầu ra do thuật toán phát hiện, không khẳng định mọi nốt đều đúng vì chưa có bản chuẩn độc lập.")
    add_body(doc, "Ở nhánh đa âm, ba track tạo lần lượt 34, 27 và 38 nốt dự đoán. Dải nốt của Vibeace trong lần chạy tập trung ở C2–G2, hẹp hơn hai track còn lại. Điều này có thể phản ánh nội dung âm thanh của đoạn mẫu hoặc giới hạn của từ điển và ngưỡng giải mã; cần nghe đối chiếu và có MIDI chuẩn trước khi kết luận về chất lượng ký âm.")
    add_heading_3(doc, "3.3.2. Phân tích kết quả FastICA")
    add_body(doc, f"Trên ba cặp mô phỏng, FastICA đạt SDR trung bình {ica['SDR_mean']:.2f} dB, SIR {ica['SIR_mean']:.2f} dB và SAR {ica['SAR_mean']:.2f} dB. SDR từng cặp là {metrics['real_ica_list'][0]['SDR_mean']:.2f}, {metrics['real_ica_list'][1]['SDR_mean']:.2f} và {metrics['real_ica_list'][2]['SDR_mean']:.2f} dB. Mức chênh lệch giữa các cặp cho thấy kết quả phụ thuộc nội dung và ma trận trộn; điểm trung bình không nên che đi biến thiên giữa các trường hợp.")
    add_body(doc, "Vì phép trộn có dạng tức thời và hai kênh cho hai nguồn, bài toán thỏa số phương trình cần thiết cho ICA cổ điển. Điểm cao vì vậy chỉ xác nhận hoạt động trong điều kiện thiết kế. Một phép thử tiếp theo cần dùng ma trận trộn đa đường, thêm vang/nhiễu và đánh giá độ bền theo nhiều mức SNR để phản ánh môi trường thu khó hơn.")
    add_heading_3(doc, "3.3.3. Phân tích kết quả NMF và AMT sau tách")
    add_body(doc, f"Trên cặp Drese2 + Libri1, SDR tách trung bình là {nmf_runs[0]['separation']['SDR_mean']:.2f} dB và F1 AMT tăng từ {nmf_runs[0]['amt_before']['f1']*100:.2f}% lên {nmf_runs[0]['amt_after']['f1']*100:.2f}%. Cặp Sweetwaltz + Fishin có SDR {nmf_runs[1]['separation']['SDR_mean']:.2f} dB và F1 tăng từ {nmf_runs[1]['amt_before']['f1']*100:.2f}% lên {nmf_runs[1]['amt_after']['f1']*100:.2f}%. Cặp thứ nhất cho cải thiện lớn hơn; sự khác nhau nhấn mạnh rằng gom theo trọng tâm phổ phù hợp hơn khi nguồn mục tiêu và nguồn nhiễu có cấu trúc phổ phân biệt.")
    add_body(doc, f"Tính trung bình hai cặp, F1 tăng {aft_amt['f1']*100-raw_amt['f1']*100:.2f} điểm phần trăm. Tuy nhiên, Average Overlap chỉ thay đổi từ {raw_amt['avg_overlap']*100:.2f}% lên {aft_amt['avg_overlap']*100:.2f}%, do đó lợi ích rõ hơn nằm ở số lượng nốt được khớp thay vì sự thay đổi lớn về độ phủ thời lượng của các nốt đã ghép. Mức cải thiện là bằng chứng theo giao thức tham chiếu tự sinh, cần kiểm chứng thêm với nhãn MIDI độc lập.")
    add_heading_3(doc, "3.3.4. Nguồn sai số và giới hạn suy luận")
    add_body(doc, "Ở AMT đơn âm, các lỗi có thể xuất hiện khi âm lượng thấp dưới ngưỡng, nốt ngắn bị loại, chuyển tiếp cao độ nằm giữa hai frame hoặc họa âm gây chọn nhầm chu kỳ. Ở AMT đa âm, các họa âm trùng nhau làm kích hoạt lan sang nốt lân cận; các mẫu phổ lý tưởng khác phổ nhạc cụ thật và ngưỡng chung không phù hợp đồng đều với mọi bản thu. Ở NMF, các thành phần phổ của hai nguồn có thể cùng nằm trên một phía của ngưỡng trọng tâm nên bị gom nhầm; mặt nạ cũng làm suy giảm một phần âm sắc nguồn mục tiêu.")
    add_body(doc, "Thử nghiệm hiện chưa có tập kiểm định độc lập, chưa báo cáo khoảng tin cậy và chỉ dùng số lượng cặp nhỏ. Nốt tham chiếu cho so sánh trước/sau được bộ AMT tạo từ nguồn sạch, nên lỗi của chính bộ AMT có thể được kế thừa vào cả tham chiếu lẫn phép đo. Cần xem các bảng như mô tả định lượng cho bộ mẫu cụ thể, không khái quát trực tiếp ra mọi thể loại nhạc hoặc tình huống thu.")
    add_heading_3(doc, "3.3.5. Đề xuất thí nghiệm mở rộng")
    add_body(doc, "Một bước mở rộng có thể bổ sung MIDI gán nhãn thủ công cho từng đoạn, tách tập điều chỉnh tham số và tập đánh giá cuối, rồi báo cáo kết quả theo từng track cùng độ biến thiên. Với NMF nên khảo sát K, penalty và ngưỡng phân nhóm theo lưới cấu hình, đồng thời thêm baseline không tách và baseline tách phổ đơn giản. Với ICA nên thay đổi ma trận trộn, mức vang, nhiễu nền và vị trí nguồn. Các thay đổi này sẽ làm rõ hệ thống cải thiện trong điều kiện nào và thất bại ở đâu.")
    add_heading_3(doc, "3.3.6. Kết quả theo từng cặp nguồn")
    add_body(doc, "Bảng 5 phân tách các phép đo trung bình theo cặp để tránh che khuất khác biệt giữa các hỗn hợp. Với ICA, các con số được tính sau căn chỉnh permutation và sign với nguồn tham chiếu. Với NMF, bảng ghép chất lượng tách âm thanh và F1 của nhánh AMT trước/sau tách để quan sát liệu cải thiện phổ có đi cùng cải thiện đồng thuận nốt hay không.")
    add_body(doc, "Bảng 5: Chỉ số tách nguồn và F1 AMT theo từng cặp thử nghiệm.")
    doc.paragraphs[-1].paragraph_format.keep_with_next=True
    add_styled_table(
        doc,
        ["Nhánh / cặp", "SDR (dB)", "SIR (dB)", "SAR (dB)", "F1 trước → sau"],
        [[item["pair"],f"{item['SDR_mean']:.2f}",f"{item['SIR_mean']:.2f}",f"{item['SAR_mean']:.2f}","—"] for item in metrics["real_ica_list"]] +
        [[item["pair"],f"{item['separation']['SDR_mean']:.2f}",f"{item['separation']['SIR_mean']:.2f}",f"{item['separation']['SAR_mean']:.2f}",f"{item['amt_before']['f1']*100:.2f}% → {item['amt_after']['f1']*100:.2f}%"] for item in metrics["real_nmf_list"]],
    )
    add_body(doc, "Ở các cặp ICA, SDR thấp nhất nằm ở Choice + Libri3, trong khi SIR của cặp này cũng thấp hơn hai cặp còn lại. Trong nhóm NMF, cặp Drese2 + Libri1 có SDR và SIR cao hơn rõ rệt so với Sweetwaltz + Fishin; F1 sau tách cũng cao hơn. Xu hướng cùng chiều này phù hợp với giả thuyết rằng việc phân nhóm phổ dễ hơn khi nguồn mục tiêu và nhiễu có đặc trưng phân biệt, nhưng chỉ có hai cặp NMF nên chưa đủ để thiết lập quan hệ tổng quát giữa SDR và F1.")
    add_body(doc, "Các phép đo của ICA cao hơn đáng kể so với NMF trong bảng này, song hai thí nghiệm khác nhau về số kênh và cách tạo hỗn hợp. Không nên xếp hạng trực tiếp hai thuật toán như cùng một bài toán: ICA biết hai quan sát cho hai nguồn trong mô hình tuyến tính, còn NMF phải chia một phổ quan sát thành nhóm dựa trên cấu trúc phổ. Mỗi điểm số chỉ có ý nghĩa cùng với giả thiết và giao thức của nhánh tương ứng.")

    add_heading_1(doc, "PHỤ LỤC A. QUY TRÌNH THUẬT TOÁN VÀ KIỂM TRA KẾT QUẢ")
    add_body(doc, "Phụ lục tóm tắt trình tự xử lý ở mức triển khai để người đọc có thể lần theo mã nguồn. Các bước dưới đây mô tả luồng của phiên bản hiện tại, không thay thế chi tiết hàm trong các tệp src.")
    add_heading_2(doc, "A.1. Quy trình FastICA hai kênh")
    for label,text in [
        ("Đầu vào: ","hai kênh quan sát đã đồng bộ thời gian và có cùng số mẫu."),
        ("Tiền xử lý: ","trừ trung bình từng hàng, tính hiệp phương sai, phân rã trị riêng và tạo ma trận làm trắng có chặn giá trị riêng nhỏ."),
        ("Ước lượng: ","chạy FastICA hai thành phần với seed cố định, giới hạn vòng lặp và dung sai hội tụ đã khai báo."),
        ("Chuẩn hóa: ","điều chỉnh biên độ nguồn ước lượng để có thể lưu và nghe; khi đánh giá, căn chỉnh hoán vị, dấu và RMS với nguồn tham chiếu."),
        ("Kiểm tra: ","xác nhận hai đầu ra hữu hạn, có cùng chiều dài, nghe được và tạo được các chỉ số SDR/SIR/SAR."),
    ]: add_bullet(doc,label+text)
    add_heading_2(doc, "A.2. Quy trình NMF và tái tạo bằng mặt nạ")
    for label,text in [
        ("Phân tích: ","tính STFT hỗn hợp, tách phổ biên độ và lưu pha của tín hiệu đầu vào."),
        ("Phân rã: ","ước lượng W và H không âm với K thành phần, hàm mất mát KL và mức phạt thưa; kiểm tra số vòng lặp và giá trị ma trận."),
        ("Gom nhóm: ","tính trọng tâm phổ của từng cột W, phân vào nhóm theo ngưỡng cấu hình; nếu một nhóm rỗng, dùng nhánh dự phòng trong mã."),
        ("Tái tạo: ","tạo phổ ước lượng theo nhóm, chuẩn hóa thành mặt nạ mềm, nhân với phổ hỗn hợp có pha gốc rồi chạy ISTFT."),
        ("Hậu kiểm: ","đảm bảo đầu ra cùng độ dài với hỗn hợp, kiểm tra biên độ hữu hạn và nghe đối chiếu hai nhóm."),
    ]: add_bullet(doc,label+text)
    add_heading_2(doc, "A.3. Quy trình AMT và kiểm tra MIDI")
    add_body(doc, "Với nhánh đơn âm, quy trình gồm chia khung có cửa sổ, ước lượng autocorrelation và f0, xác định onset bằng HFC, loại vùng dưới ngưỡng RMS, gom các frame liền nhau và loại nốt quá ngắn. Cao độ đại diện được lấy bằng trung vị trong đoạn, sau đó thời gian và pitch được chuyển vào đối tượng MIDI. Kiểm tra đầu ra cần xác nhận thời điểm bắt đầu nhỏ hơn thời điểm kết thúc, pitch nằm trong dải hợp lệ và thời lượng không âm.")
    add_body(doc, "Với nhánh đa âm, từ điển cố định chứa các mẫu họa âm trong dải MIDI cấu hình. NMF ước lượng ma trận kích hoạt; sau chuẩn hóa và threshold, các frame liên tiếp được gộp thành nốt độc lập theo từng pitch. Tệp MIDI được sinh từ danh sách sự kiện này. Khi kiểm tra piano-roll, nên đối chiếu cả cụm nốt, nốt đơn lẻ và vùng im lặng vì một ngưỡng toàn cục có thể tạo nốt rời hoặc kéo dài đuôi âm.")
    add_heading_2(doc, "A.4. Danh sách kiểm tra một lượt chạy có thể tái lập")
    for text in [
        "Ghi tên track, tần số lấy mẫu, số mẫu và công thức trộn trước khi chạy thuật toán.",
        "Ghi phiên bản mã nguồn và các tham số đã truyền; không thay đồng thời nhiều cấu hình nếu cần so sánh nguyên nhân.",
        "Lưu riêng kết quả WAV, MIDI, biểu đồ và JSON metrics để có thể truy lại từng phép đo.",
        "Với phép đánh giá có tham chiếu, kiểm tra thứ tự nguồn, dấu, căn chỉnh thời gian và quy tắc ghép nốt trước khi đọc chỉ số.",
        "Báo cáo cả trường hợp thất bại hoặc suy giảm, không chỉ trung bình; ghi rõ tham chiếu tự sinh hay gán nhãn thủ công.",
    ]: add_bullet(doc,text)
    add_heading_1(doc, "PHỤ LỤC B. BẢNG CẤU HÌNH VÀ ĐẦU RA THỰC NGHIỆM")
    doc.paragraphs[-1].paragraph_format.page_break_before=True
    add_body(doc, "Bảng phụ lục liên kết các nhóm thí nghiệm với tệp mã nguồn, tham số chính và loại đầu ra. Tham số của ứng dụng tương tác có thể khác cấu hình script chạy toàn bộ thí nghiệm; khi tái lập kết quả trong Chương 3, ưu tiên tham số ghi trong run_real_experiments.py.")
    add_body(doc, "Bảng B.1: Cấu hình chạy và các tệp đầu ra chính theo nhóm thí nghiệm.")
    doc.paragraphs[-1].paragraph_format.keep_with_next=True
    add_styled_table(
        doc,
        ["Thí nghiệm", "Mã nguồn / lời gọi", "Cấu hình chạy", "Đầu ra được lưu"],
        [
            ["ICA hai kênh", "separate_ica / align_sources_to_reference", "2 thành phần; 1000 vòng; tol 1e-5; seed 42", "3 cặp WAV tách; SDR/SIR/SAR"],
            ["NMF tách một kênh", "separate_nmf", "K=20; STFT 2048/512; KL; split 1200/900 Hz", "4 nhóm WAV; metrics từng cặp"],
            ["AMT đơn âm", "transcribe_monophonic", "4096/512; f0 mặc định 65–1200 Hz; min 0.10 s", "MIDI trumpet và robin; thống kê nốt"],
            ["AMT đa âm", "transcribe_polyphonic", "49 pitch; 6 họa âm; penalty 0.18; threshold 0.24", "3 MIDI; piano-roll và thống kê"],
            ["Pipeline NMF → AMT", "evaluate_transcription", "onset tolerance 0.08 s; tham chiếu AMT nguồn sạch", "Precision/Recall/F1/Overlap trước–sau"],
        ],
    )
    add_heading_2(doc, "B.1. Tệp kết quả và cách truy nguyên")
    add_body(doc, "outputs/real/real_metrics_summary.json là bảng tổng hợp có thể đọc bằng máy, bao gồm số nốt, dải pitch, metrics tách và metrics AMT theo cặp. Thư mục figures lưu các biểu đồ được đưa vào báo cáo; các tệp *_pred.mid là kết quả AMT; các tệp *_sep*.wav là nguồn ICA hoặc nhóm phổ NMF được tái tạo. Tên tệp giữ tag của track/cặp, nhờ đó bảng trong báo cáo có thể truy về bản âm thanh tương ứng.")
    add_body(doc, "Khi kiểm tra một kết quả bất thường, nên bắt đầu từ record cặp trong JSON để đọc giá trị gốc, kiểm tra WAV hỗn hợp và WAV đầu ra, sau đó mở MIDI hoặc piano-roll để xem sự kiện nốt. Nếu điểm số khác, cần xác nhận dữ liệu đã được tạo lại cùng cách, tham số trong script không thay đổi và căn chỉnh nguồn đã được áp dụng. Chuỗi kiểm tra này giúp xác định sai khác phát sinh từ đầu vào, tách nguồn, AMT hay phép đánh giá.")
    add_bullet(doc, "Kiểm tra cuối cùng: các số liệu trong bảng và phần nhận xét được sinh từ cùng tệp metrics; mọi giá trị dB, phần trăm và dung sai thời gian đều được nêu cùng đơn vị.")
    add_bullet(doc, f"Trên ba cặp trộn tuyến tính mô phỏng, ICA đạt SDR trung bình {ica['SDR_mean']:.2f} dB và SIR trung bình {ica['SIR_mean']:.2f} dB. Đây là kết quả trên ma trận trộn tức thời được tạo trong collector; không đại diện cho thu âm hai micro có vang phòng.", "1. ICA trên hỗn hợp mô phỏng: ")
    add_bullet(doc, "Hai pipeline AMT đơn âm và ba pipeline AMT đa âm được chạy trên năm đoạn nguồn khác nhau. Bảng 3 báo cáo số nốt và dải cao độ dự đoán; do chưa có MIDI chuẩn gán nhãn cho các đoạn này, các con số không đo trực tiếp precision/recall.", "2. AMT trên đoạn nguồn: ")
    add_bullet(doc, f"Trung bình hai cặp NMF, F1 tăng từ {raw_amt['f1']*100:.2f}% lên {aft_amt['f1']*100:.2f}%. Tham chiếu nốt là kết quả AMT trên nguồn mục tiêu sạch, nên mức tăng phản ánh độ đồng thuận với tham chiếu tự sinh. Riêng cặp Drese2 + Libri1 tăng từ {nmf_runs[0]['amt_before']['f1']*100:.2f}% lên {nmf_runs[0]['amt_after']['f1']*100:.2f}%; cặp Sweetwaltz + Fishin tăng từ {nmf_runs[1]['amt_before']['f1']*100:.2f}% lên {nmf_runs[1]['amt_after']['f1']*100:.2f}%.", "3. NMF → AMT trên hai cặp mô phỏng: ")

    fig_dir = Path("outputs/real/figures")
    add_figure(doc, fig_dir / "fig5_real_ica_stages.png", "Hình 2: Phân tán tín hiệu qua các giai đoạn ICA trên cặp trộn mô phỏng Brahms + Libri2.")
    add_figure(doc, fig_dir / "fig1_real_trumpet_autocorr.png", "Hình 3: Hàm tự tương quan của một frame trong đoạn nguồn trumpet.")
    add_figure(doc, fig_dir / "fig2_real_trumpet_transcription.png", "Hình 4: AMT đơn âm trên đoạn nguồn trumpet: dạng sóng, f0 và nốt MIDI dự đoán.")
    add_figure(doc, fig_dir / "fig3_real_piano_sparse_H.png", "Hình 5: Ma trận kích hoạt thưa H trên đoạn nguồn piano.")
    add_figure(doc, fig_dir / "fig4_real_piano_pianoroll.png", "Hình 6: Piano-roll MIDI dự đoán trên đoạn Pistachio Ragtime.")
    add_figure(doc, fig_dir / "fig6_real_nmf_mix_spec.png", "Hình 7: Dạng sóng và phổ STFT của hỗn hợp mô phỏng một kênh Drese2 + Libri1.")
    add_figure(doc, fig_dir / "fig7_real_nmf_sep_trumpet_spec.png", "Hình 8: Dạng sóng và phổ STFT của nhóm được ghép với nguồn Drese2 sau NMF.")

    # =========================================================
    # KẾT LUẬN
    # =========================================================
    add_heading_1(doc, "KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN")
    add_body(
        doc,
        "Đề tài đã nghiên cứu có hệ thống cơ sở lý thuyết từ công trình nền tảng của Plumbley et al. (2002) và xây dựng hoàn chỉnh "
        "một hệ thống Xử lý Âm thanh phục vụ hai bài toán Tách nguồn Âm thanh và Chuyển đổi Âm nhạc Tự động trên các đoạn nguồn mẫu "
        "cùng các hỗn hợp được tạo bằng mô hình trộn số:"
    )
    add_bullet(doc, "Cài đặt đầy đủ và kiểm chứng các thuật toán DSP cốt lõi: FastICA (Whitening + Rotation), Sparse NMF + Wiener Soft Mask, FFT Autocorrelation + HFC Onset Detector + Collector, và Sparse Harmonic NMF cho nhạc đa âm.")
    add_bullet(doc, f"Đánh giá trên 3 cặp ICA và 2 cặp NMF mô phỏng cho SDR trung bình lần lượt {ica['SDR_mean']:.2f} dB và {nmf['SDR_mean']:.2f} dB. Với NMF → AMT, F1 trung bình so với tham chiếu tự sinh tăng từ {raw_amt['f1']*100:.2f}% lên {aft_amt['f1']*100:.2f}%; đây chưa phải phép đo so với MIDI thủ công.")
    add_bullet(doc, "Đã xây dựng giao diện web tương tác Streamlit (app.py) cho phép nghe trực tiếp âm thanh trước/sau tách, quan sát phổ STFT, piano-roll và tải tệp MIDI kết quả.")
    add_body(
        doc,
        "Hạn chế còn tồn tại và Hướng phát triển: Các phương pháp tuyến tính như NMF sử dụng từ điển phổ tĩnh nên gặp khó khăn với "
        "nhạc cụ có âm sắc biến đổi mạnh theo thời gian hoặc bộ gõ phi điều hòa, đồng thời ICA cổ điển nhạy cảm với vang phòng (convolutive mixing). "
        "Trong tương lai, hệ thống có thể nâng cấp bằng các mô hình học sâu hiện đại như Demucs / Conv-TasNet cho tách nguồn và Basic Pitch / MT3 "
        "cho ký âm đa âm đa nhạc cụ.",
        bold_prefix="Hướng phát triển: ",
    )

    # =========================================================
    # TÀI LIỆU THAM KHẢO
    # =========================================================
    add_heading_1(doc, "TÀI LIỆU THAM KHẢO")
    refs = [
        "[1] Plumbley, M. D., Abdallah, S. A., Bello, J. P., Davies, M. E., Monti, G., & Sandler, M. B. (2002). Automatic music transcription and audio source separation. Cybernetics and Systems, 33(6), 603–627.",
        "[2] Bregman, A. S. (1990). Auditory Scene Analysis: The Perceptual Organization of Sound. MIT Press.",
        "[3] Bell, A. J., & Sejnowski, T. J. (1995). An information-maximization approach to blind separation and blind deconvolution. Neural Computation, 7(6), 1129–1159.",
        "[4] Brown, J. C., & Zhang, B. (1991). Musical frequency tracking using the methods of conventional and 'narrowed' autocorrelation. Journal of the Acoustical Society of America, 89(5), 2346–2354.",
        "[5] Abdallah, S. A., & Plumbley, M. D. (2001). Sparse coding of music signals. Submitted for publication.",
        "[6] Smaragdis, P., & Brown, J. C. (2003). Non-negative matrix factorization for polyphonic music transcription. IEEE Workshop on Applications of Signal Processing to Audio and Acoustics (WASPAA).",
        "[7] Raffel, C., McFee, B., Humphrey, E. J., Salamon, J., Nieto, O., Liang, D., & Ellis, D. P. W. (2014). mir_eval: A Transparent Implementation of Common MIR Metrics. International Society for Music Information Retrieval Conference (ISMIR).",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(ref)
        r.font.name = "Times New Roman"
        r.font.size = Pt(12)

    # Keep the appendix after the conclusion and before the references while
    # retaining the source-oriented construction above.
    paragraph_order = list(doc.paragraphs)
    appendix_start = next(i for i,p in enumerate(paragraph_order) if p.text.strip().startswith("PHỤ LỤC A."))
    appendix_end = next(i for i,p in enumerate(paragraph_order[appendix_start:],start=appendix_start) if p.text.strip().startswith("Kiểm tra cuối cùng:"))
    refs_heading = next(p for p in paragraph_order if p.text.strip()=="TÀI LIỆU THAM KHẢO")
    appendix_paragraphs = paragraph_order[appendix_start:appendix_end+1]
    for p in appendix_paragraphs:
        p._p.getparent().remove(p._p)
        refs_heading._p.addprevious(p._p)
    appendix_table=next(t for t in doc.tables if t.rows and t.rows[0].cells[0].text.strip()=="Thí nghiệm")
    appendix_table._tbl.getparent().remove(appendix_table._tbl)
    caption=next(p for p in doc.paragraphs if p.text.strip().startswith("Bảng B.1:"))
    caption._p.addnext(appendix_table._tbl)

    out_docx = Path(os.environ.get("REPORT_OUTPUT_PATH", "BaoCao_DoAn.docx"))
    doc.save(str(out_docx))
    apply_reference_layout(out_docx)
    apply_template_finish(out_docx)
    print(f"Successfully generated {out_docx.resolve()}")



def apply_reference_layout(path):
    import re
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH,WD_BREAK
    from docx.shared import Cm,Pt,RGBColor
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    d=Document(str(path)); intro=next(p for p in d.paragraphs if p.text.strip()=="MỞ ĐẦU")
    def before(s=""): return intro.insert_paragraph_before(s)
    def title(s):
        p=before(s); p.paragraph_format.space_before=Pt(6); p.paragraph_format.space_after=Pt(10); p.paragraph_format.keep_with_next=True
        for r in p.runs: r.font.name="Times New Roman"; r.font.size=Pt(14); r.bold=True; r.font.color.rgb=RGBColor(0,0,0)
    def item(s):
        p=before(s); p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY; p.paragraph_format.line_spacing=1.15; p.paragraph_format.space_after=Pt(3)
        for r in p.runs: r.font.name="Times New Roman"; r.font.size=Pt(11.5); r.font.color.rgb=RGBColor(0,0,0)
    def br(): before().add_run().add_break(WD_BREAK.PAGE)
    def field(p,code,result):
        for kind,val in [("fldChar","begin"),("instr",code),("fldChar","separate"),("text",result),("fldChar","end")]:
            r=OxmlElement("w:r")
            if kind=="fldChar":
                x=OxmlElement("w:fldChar"); x.set(qn("w:fldCharType"),val)
            elif kind=="instr":
                x=OxmlElement("w:instrText"); x.set(qn("xml:space"),"preserve"); x.text=" "+val+" "
            else:
                x=OxmlElement("w:t"); x.text=val
            r.append(x); p._p.append(r)
    title("LỜI CẢM ƠN")
    item("Nhóm thực hiện xin chân thành cảm ơn giảng viên học phần Xử lý âm thanh và tiếng nói đã hướng dẫn, góp ý và tạo điều kiện trong quá trình thực hiện đồ án.")
    item("Nhóm cũng xin cảm ơn các tác giả và cộng đồng phát triển những thư viện, công cụ và bản ghi âm mẫu nguồn mở được sử dụng để xây dựng, thử nghiệm hệ thống.")
    item("Báo cáo nêu rõ phạm vi dữ liệu mô phỏng, kết quả đo được và giới hạn đánh giá để người đọc diễn giải kết quả phù hợp.")
    p=before("Nhóm sinh viên thực hiện"); p.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    br(); title("MỤC LỤC"); p=before(); field(p,'TOC \\o "1-3" \\h \\z \\u',"Mục lục tự cập nhật khi mở bằng Word.")
    br(); title("DANH MỤC HÌNH ẢNH")
    for s in ["Hình 1. Sơ đồ kiến trúc tổng thể hệ thống.","Hình 2. Các giai đoạn ICA trên cặp trộn mô phỏng.","Hình 3. Hàm tự tương quan đoạn trumpet.","Hình 4. Kết quả AMT đơn âm đoạn trumpet.","Hình 5. Ma trận kích hoạt NMF đoạn piano.","Hình 6. Piano-roll MIDI dự đoán.","Hình 7. Phổ hỗn hợp Drese2 và Libri1.","Hình 8. Kết quả tách NMF cho nguồn Drese2."]: item(s)
    title("DANH MỤC BẢNG")
    for s in ["Bảng 1. Tổ chức mã nguồn và tham số chính.","Bảng 2. Metrics tách nguồn trung bình.","Bảng 3. Số nốt AMT dự đoán theo đoạn.","Bảng 4. Precision, Recall và F1 trung bình trên hai cặp NMF sang AMT.","Bảng 5. Chỉ số tách nguồn và F1 AMT theo từng cặp.","Bảng B.1. Cấu hình chạy và đầu ra chính."]: item(s)
    title("DANH MỤC TỪ VIẾT TẮT VÀ THUẬT NGỮ")
    for s in ["AMT: Chuyển đổi âm nhạc tự động.","BSS: Tách mù nguồn âm thanh.","F0: Tần số cơ bản.","HFC: Nội dung năng lượng tần số cao dùng phát hiện onset.","ICA: Phân tích thành phần độc lập.","ISTFT: Biến đổi Fourier ngắn hạn ngược.","MIDI: Định dạng biểu diễn nốt và sự kiện âm nhạc.","NMF: Phân rã ma trận không âm.","SDR / SIR / SAR: Tỷ số méo, nhiễu chéo và tạp âm nhân tạo.","STFT: Biến đổi Fourier ngắn hạn."]: item(s)
    br()
    for s in d.sections:
        s.page_width=Cm(21); s.page_height=Cm(29.7); s.top_margin=Cm(2.5); s.bottom_margin=Cm(2.5); s.left_margin=Cm(3.0); s.right_margin=Cm(2.0); s.footer_distance=Cm(1.25)
    for p in d.paragraphs:
        t=p.text.strip()
        level=1 if t in ("MỞ ĐẦU","KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN","TÀI LIỆU THAM KHẢO") or t.startswith(("CHƯƠNG ","PHỤ LỤC ")) else 3 if re.match(r"^\d+\.\d+\.\d+",t) else 2 if re.match(r"^(?:\d+|[AB])\.\d+",t) else 0
        if level:
            p.style="Heading "+str(level); p.paragraph_format.keep_with_next=True
            for r in p.runs: r.font.name="Times New Roman"; r.font.size=Pt(15 if level==1 else 13.5 if level==2 else 13); r.bold=True; r.italic=level==3; r.font.color.rgb=RGBColor(0,0,0)
        elif t: p.paragraph_format.line_spacing=1.5
    for table in d.tables:
        if table.rows:
            for c in table.rows[0].cells:
                sh=c._tc.get_or_add_tcPr().find(qn("w:shd"))
                if sh is None: sh=OxmlElement("w:shd"); c._tc.get_or_add_tcPr().append(sh)
                sh.set(qn("w:fill"),"FFFFFF")
                for p in c.paragraphs:
                    for r in p.runs: r.font.color.rgb=RGBColor(0,0,0); r.bold=True
    s=d.sections[0]; s.different_first_page_header_footer=True
    f=s.footer.paragraphs[0]; f.clear(); f.alignment=WD_ALIGN_PARAGRAPH.CENTER; field(f,"PAGE","1"); s.first_page_footer.paragraphs[0].clear()
    sp=s._sectPr; n=sp.find(qn("w:pgNumType"))
    if n is None: n=OxmlElement("w:pgNumType"); sp.append(n)
    n.set(qn("w:fmt"),"decimal"); n.set(qn("w:start"),"0")
    sp.remove(n); ni=next((i for i,x in enumerate(sp) if x.tag in (qn("w:cols"),qn("w:docGrid"))),len(sp)); sp.insert(ni,n)
    borders=OxmlElement("w:pgBorders"); borders.set(qn("w:offsetFrom"),"page"); borders.set(qn("w:display"),"firstPage")
    for e in ("top","left","bottom","right"):
        x=OxmlElement("w:"+e); x.set(qn("w:val"),"double"); x.set(qn("w:sz"),"8"); x.set(qn("w:space"),"16"); x.set(qn("w:color"),"1B365D"); borders.append(x)
    ix=next((i for i,x in enumerate(sp) if x.tag in (qn("w:pgNumType"),qn("w:cols"),qn("w:docGrid"))),len(sp)); sp.insert(ix,borders)
    u=d.settings._element.find(qn("w:updateFields"))
    if u is None: u=OxmlElement("w:updateFields"); d.settings._element.append(u)
    u.set(qn("w:val"),"true"); d.save(str(path))



def apply_template_finish(path):
    from copy import deepcopy
    from docx import Document
    from docx.text.paragraph import Paragraph
    from docx.enum.text import WD_ALIGN_PARAGRAPH,WD_TAB_ALIGNMENT,WD_TAB_LEADER
    from docx.shared import Cm,Pt,RGBColor
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    doc=Document(str(path))
    def tab(p):
        p.paragraph_format.tab_stops.add_tab_stop(Cm(15.5),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS)
    def add_line(p,text,page,bold=False):
        if p.runs: p.clear()
        tab(p); r=p.add_run(text); r.font.name="Times New Roman"; r.font.size=Pt(11.5); r.bold=bold; r.font.color.rgb=RGBColor(0,0,0)
        r=p.add_run("\t"+str(page)); r.font.name="Times New Roman"; r.font.size=Pt(11.5); r.bold=bold; r.font.color.rgb=RGBColor(0,0,0)
    ps=doc.paragraphs
    intro=next(p for p in ps if p.text.strip()=="MỞ ĐẦU")
    breaks=[p for p in ps if p._p.xpath('.//w:br[@w:type="page"]')]
    if len(breaks)<2: raise RuntimeError("Expected cover and body page breaks")
    cover_break=breaks[0]; body_break=breaks[-1]

    toc=next(p for p in ps if p.text.strip().startswith("Mục lục tự cập nhật"))
    toc_entries=[
      ("MỞ ĐẦU",1,0),
      ("CHƯƠNG 1. CƠ SỞ LÝ THUYẾT",3,0),
      ("1.1. Đặt vấn đề: Tại sao làm đề tài",3,1),
      ("1.2. Phân tích cảnh thính giác tính toán (CASA) và Biểu diễn tín hiệu âm thanh",3,1),
      ("1.3. Lý thuyết Tách nguồn âm thanh (Audio Source Separation)",4,1),
      ("1.3.1. Tách mù nguồn âm thanh đa kênh bằng ICA (Blind Source Separation)",4,2),
      ("1.3.2. Tách nguồn đơn kênh bằng Multiple-Cause Model / Sparse Coding (NMF)",4,2),
      ("1.3.3. Hàm mất mát, tính thưa và giới hạn của phổ biên độ",5,2),
      ("1.4. Lý thuyết Chuyển đổi âm nhạc tự động (Automatic Music Transcription)",5,1),
      ("1.4.1. Monophonic AMT: Tự tương quan, Onset Detector và Collector",5,2),
      ("1.4.2. Polyphonic AMT: Thách thức họa âm chồng lấn và Sparse Coding",6,2),
      ("1.4.3. Độ phân giải thời gian–tần số và lượng tử hóa nốt",6,2),
      ("1.4.4. Các chỉ số đánh giá và cách diễn giải",7,2),
      ("1.4.5. Lấy mẫu, cửa sổ và độ phân giải STFT",7,2),
      ("CHƯƠNG 2. GIẢI PHÁP TÁCH NGUỒN ÂM THANH VÀ CHUYỂN ĐỔI ÂM NHẠC TỰ ĐỘNG",8,0),
      ("2.1. Giải pháp Tách nguồn âm thanh",8,1),
      ("2.1.1. Tách nguồn đa kênh bằng FastICA (src/separation_ica.py)",8,2),
      ("2.1.2. Tách nguồn đơn kênh bằng Sparse NMF + Wiener Soft Mask (src/separation_nmf.py)",9,2),
      ("2.2. Giải pháp Chuyển đổi âm nhạc tự động và Pipeline kết hợp",10,1),
      ("2.2.1. Monophonic AMT: Autocorrelation + HFC Onset + Collector (src/amt_monophonic.py)",10,2),
      ("2.2.2. Polyphonic AMT: Sparse Harmonic NMF (src/amt_polyphonic.py)",10,2),
      ("2.2.3. Pipeline kết hợp (Source Separation → AMT)",11,2),
      ("2.3. Giao diện tương tác và cách sử dụng hệ thống",11,1),
      ("2.3.1. Ký âm trực tiếp từ bản WAV",11,2),
      ("2.3.2. NMF một kênh và MIDI",12,2),
      ("2.3.3. ICA hai kênh và dữ liệu đầu vào",12,2),
      ("2.4. Độ phức tạp tính toán và tiêu chí kiểm soát đầu ra",12,1),
      ("CHƯƠNG 3. THIẾT KẾ HỆ THỐNG VÀ THỬ NGHIỆM",13,0),
      ("3.1. Thiết kế kiến trúc hệ thống và Môi trường cài đặt",13,1),
      ("3.1.1. Luồng xử lý và hợp đồng giữa các mô-đun",14,2),
      ("3.1.2. Tái lập và kiểm soát tham số",14,2),
      ("3.2. Dữ liệu thử nghiệm và Chỉ số đánh giá",16,1),
      ("3.2.1. Phân chia bộ thử nghiệm",16,2),
      ("3.2.2. Quy trình tạo hỗn hợp và chuẩn bị tín hiệu",17,2),
      ("3.2.3. Giao thức so sánh NMF–AMT",17,2),
      ("3.3. Kết quả thực nghiệm nhiều mẫu và Phân tích lỗi",17,1),
      ("3.3.1. Kết quả AMT trên các đoạn nguồn",18,2),
      ("3.3.2. Phân tích kết quả FastICA",18,2),
      ("3.3.3. Phân tích kết quả NMF và AMT sau tách",18,2),
      ("3.3.4. Nguồn sai số và giới hạn suy luận",19,2),
      ("3.3.5. Đề xuất thí nghiệm mở rộng",19,2),
      ("3.3.6. Kết quả theo từng cặp nguồn",19,2),
      ("KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN",24,0),
      ("PHỤ LỤC A. QUY TRÌNH THUẬT TOÁN VÀ KIỂM TRA KẾT QUẢ",25,0),
      ("A.1. Quy trình FastICA hai kênh",25,1),
      ("A.2. Quy trình NMF và tái tạo bằng mặt nạ",25,1),
      ("A.3. Quy trình AMT và kiểm tra MIDI",26,1),
      ("A.4. Danh sách kiểm tra một lượt chạy có thể tái lập",26,1),
      ("PHỤ LỤC B. BẢNG CẤU HÌNH VÀ ĐẦU RA THỰC NGHIỆM",27,0),
      ("B.1. Tệp kết quả và cách truy nguyên",27,1),
      ("TÀI LIỆU THAM KHẢO",28,0),
    ]
    headings={p.text.strip():p for p in doc.paragraphs if p.text.strip() and p.style.name.startswith("Heading ")}
    bookmark_ids={}
    for index,(label,_,_) in enumerate(toc_entries,start=1):
        target=headings.get(label)
        if target is None: raise RuntimeError(f"TOC target heading not found: {label}")
        name=f"toc_{index:02d}"
        start=OxmlElement("w:bookmarkStart"); start.set(qn("w:id"),str(index)); start.set(qn("w:name"),name)
        end=OxmlElement("w:bookmarkEnd"); end.set(qn("w:id"),str(index))
        target._p.insert(0,start); target._p.append(end); bookmark_ids[label]=name

    toc.clear(); cursor=toc._p
    for i,(label,page,depth) in enumerate(toc_entries):
        if i:
            el=OxmlElement("w:p"); cursor.addnext(el); cursor=el; p=Paragraph(el,toc._parent)
        else: p=toc
        p.paragraph_format.line_spacing=1.1; p.paragraph_format.space_after=Pt(1)
        if depth: p.paragraph_format.left_indent=Cm(0.42*depth)
        tab(p)
        link=OxmlElement("w:hyperlink"); link.set(qn("w:anchor"),bookmark_ids[label]); link.set(qn("w:history"),"1")
        for value in (label,"\t",str(page)):
            run=OxmlElement("w:r"); props=OxmlElement("w:rPr")
            fonts=OxmlElement("w:rFonts"); fonts.set(qn("w:ascii"),"Times New Roman"); fonts.set(qn("w:hAnsi"),"Times New Roman"); props.append(fonts)
            size=OxmlElement("w:sz"); size.set(qn("w:val"),"21"); props.append(size)
            color=OxmlElement("w:color"); color.set(qn("w:val"),"000000"); props.append(color)
            underline=OxmlElement("w:u"); underline.set(qn("w:val"),"none"); props.append(underline)
            run.append(props)
            if value=="\t": run.append(OxmlElement("w:tab"))
            else:
                text=OxmlElement("w:t"); text.set(qn("xml:space"),"preserve"); text.text=value; run.append(text)
            link.append(run)
        p._p.append(link)

    refs={"Hình 1":14,"Hình 2":21,"Hình 3":21,"Hình 4":22,"Hình 5":22,"Hình 6":23,"Hình 7":23,"Hình 8":24,
          "Bảng 1":14,"Bảng 2":17,"Bảng 3":17,"Bảng 4":17,"Bảng 5":20,"Bảng B.1":27}
    for p in doc.paragraphs:
        t=p.text.strip()
        key=next((k for k in refs if t.startswith(k+".")),None)
        if key: add_line(p,t,refs[key])

    # Native sections: unnumbered cover, Roman front matter, Arabic body restarting at 1.
    sec=doc.sections[0]; body=doc._element.body; final=body.sectPr
    default_ref=next((x for x in final.findall(qn("w:footerReference")) if x.get(qn("w:type"))=="default"),None)
    front=deepcopy(final); cover=deepcopy(final)
    def clean(sect,keep_footer):
        for x in list(sect):
            if x.tag in (qn("w:pgBorders"),qn("w:titlePg"),qn("w:pgNumType"),qn("w:type")):
                sect.remove(x)
            elif x.tag==qn("w:footerReference"):
                if not (keep_footer and x.get(qn("w:type"))=="default"): sect.remove(x)
    clean(front,True); clean(cover,False)
    def page_num(sect,fmt,start):
        for x in list(sect):
            if x.tag==qn("w:pgNumType"): sect.remove(x)
        n=OxmlElement("w:pgNumType"); n.set(qn("w:fmt"),fmt); n.set(qn("w:start"),str(start))
        ix=next((i for i,x in enumerate(sect) if x.tag in (qn("w:cols"),qn("w:docGrid"))),len(sect)); sect.insert(ix,n)
    page_num(front,"lowerRoman",1); page_num(final,"decimal",1)
    for x in list(final):
        if x.tag in (qn("w:pgBorders"),qn("w:titlePg")): final.remove(x)
        elif x.tag==qn("w:footerReference") and x.get(qn("w:type"))=="first": final.remove(x)
    # Front matter reuses the PAGE footer, with numbering format set by the section.
    def next_page(sect):
        n=OxmlElement("w:type"); n.set(qn("w:val"),"nextPage")
        ix=0
        while ix<len(sect) and sect[ix].tag==qn("w:footerReference"): ix+=1
        sect.insert(ix,n)
    next_page(cover); next_page(front)
    border=OxmlElement("w:pgBorders"); border.set(qn("w:offsetFrom"),"page"); border.set(qn("w:display"),"allPages")
    for edge in ("top","left","bottom","right"):
        x=OxmlElement("w:"+edge); x.set(qn("w:val"),"double"); x.set(qn("w:sz"),"8"); x.set(qn("w:space"),"26"); x.set(qn("w:color"),"1B365D"); border.append(x)
    ix=next((i for i,x in enumerate(cover) if x.tag in (qn("w:pgNumType"),qn("w:cols"),qn("w:docGrid"))),len(cover)); cover.insert(ix,border)
    for p,sect in ((cover_break,cover),(body_break,front)):
        for r in list(p.runs): r._element.getparent().remove(r._element)
        pp=p._p.get_or_add_pPr()
        old=pp.find(qn("w:sectPr"))
        if old is not None: pp.remove(old)
        pp.append(sect)
    # Make all table headers repeat and keep each row together across pages.
    for table in doc.tables:
        if not table.rows: continue
        trpr=table.rows[0]._tr.get_or_add_trPr()
        if trpr.find(qn("w:tblHeader")) is None:
            x=OxmlElement("w:tblHeader"); x.set(qn("w:val"),"true"); trpr.append(x)
        for row in table.rows:
            pr=row._tr.get_or_add_trPr()
            if pr.find(qn("w:cantSplit")) is None: pr.append(OxmlElement("w:cantSplit"))
    # Split the long source-architecture table and repeat its header on page two.
    for table in doc.tables:
        if not table.rows or table.rows[0].cells[0].text.strip() != "Thành phần / File":
            continue
        rows=list(table.rows)
        split_index=3
        if len(rows) > split_index:
            source_tbl=table._tbl
            continuation=deepcopy(source_tbl)
            for child in list(continuation):
                if child.tag == qn("w:tr"):
                    continuation.remove(child)
            continuation.append(deepcopy(rows[0]._tr))
            for row in rows[split_index:]:
                continuation.append(deepcopy(row._tr))
                source_tbl.remove(row._tr)
            page=OxmlElement("w:p")
            ppr=OxmlElement("w:pPr")
            ppr.append(OxmlElement("w:pageBreakBefore"))
            page.append(ppr)
            source_tbl.addnext(page)
            page.addnext(continuation)
        break
    # The reference uses black title text.
    for p in doc.paragraphs:
        if p.text.strip().startswith("ĐỀ TÀI:"):
            for r in p.runs: r.font.color.rgb=RGBColor(0,0,0)
    doc.save(str(path))


if __name__ == "__main__":
    build_detailed_report()
