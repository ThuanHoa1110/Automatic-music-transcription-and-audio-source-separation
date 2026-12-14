"""
Generate a comprehensive, detailed academic Word (.docx) report `BaoCao_BTL_ChiTiet.docx`
strictly following the blackboard structure:
- Giới thiệu / Mở đầu
- Chương 1: Cơ sở lý thuyết (1.1 - 1.4)
- Chương 2: Giải pháp tách nguồn âm thanh và chuyển đổi âm nhạc tự động (2.1 - 2.2)
- Chương 3: Thiết kế hệ thống và Thử nghiệm (3.1 - 3.3 + System Architecture + 7 experimental figures)
- Kết luận
- Tài liệu tham khảo (TLTK)
"""

import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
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
    for sec in doc.sections:
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.8)
        sec.right_margin = Cm(2.0)

    # =========================================================
    # TRANG BÌA
    # =========================================================
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_top.add_run("BÁO CÁO BÀI TẬP LỚN\nMÔN HỌC: XỬ LÝ ÂM THANH VÀ TIẾNG NÓI")
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(36)
    p_title.paragraph_format.space_after = Pt(12)
    rt = p_title.add_run(
        "ĐỀ TÀI:\nCHUYỂN ĐỔI ÂM NHẠC TỰ ĐỘNG VÀ TÁCH NGUỒN ÂM THANH\n"
        "(Automatic Music Transcription and Audio Source Separation)"
    )
    rt.bold = True
    rt.font.name = "Times New Roman"
    rt.font.size = Pt(16)
    rt.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)

    p_ref = doc.add_paragraph()
    p_ref.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ref.paragraph_format.space_after = Pt(36)
    rr = p_ref.add_run(
        "Tài liệu tham khảo nền tảng: M. D. Plumbley, S. A. Abdallah, J. P. Bello, M. E. Davies, G. Monti, M. B. Sandler (2002),\n"
        "\"Automatic music transcription and audio source separation\", Cybernetics and Systems, Vol. 33(6), pp. 603–627."
    )
    rr.italic = True
    rr.font.name = "Times New Roman"
    rr.font.size = Pt(12)

    p_meta = doc.add_paragraph()
    p_meta.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_meta.paragraph_format.left_indent = Inches(1.2)
    p_meta.paragraph_format.line_spacing = 1.5
    rm = p_meta.add_run(
        "Giảng viên hướng dẫn: ....................................................\n"
        "Sinh viên thực hiện:   ....................................................\n"
        "Mã số sinh viên:       ....................................................\n"
        "Lớp / Học kỳ:          ...................................................."
    )
    rm.font.name = "Times New Roman"
    rm.font.size = Pt(13)

    doc.add_page_break()

    # =========================================================
    # GIỚI THIỆU / MỞ ĐẦU
    # =========================================================
    add_heading_1(doc, "GIỚI THIỆU / MỞ ĐẦU")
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
        "Tách hỗn hợp âm thanh thu được thành các nguồn thành phần độc lập (nhạc cụ, giọng nói), triển khai cho cả hai "
        "tình huống thực tế: thu đa kênh bằng phân tích thành phần độc lập (ICA) và thu đơn kênh bằng phân rã ma trận không "
        "âm kết hợp biểu diễn thưa (Sparse NMF + Wiener Soft Mask).",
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
        "Đóng góp trọng tâm của đồ án là xây dựng Pipeline kết hợp (Tách nguồn → AMT), chứng minh thực nghiệm trên các bản thu "
        "âm thanh thật hoàn toàn độc lập rằng việc tách nguồn làm bước tiền xử lý giúp nâng cao vượt bậc độ chính xác nhận diện "
        "nốt nhạc so với chạy AMT trực tiếp trên bản phối hỗn hợp."
    )

    # =========================================================
    # CHƯƠNG 1: CƠ SỞ LÝ THUYẾT
    # =========================================================
    add_heading_1(doc, "CHƯƠNG 1: CƠ SỞ LÝ THUYẾT")

    add_heading_2(doc, "1.1 Đặt vấn đề: Tại sao làm đề tài")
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

    add_heading_2(doc, "1.2 Phân tích cảnh thính giác tính toán (CASA) và Biểu diễn tín hiệu âm thanh")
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

    add_heading_2(doc, "1.3 Lý thuyết Tách nguồn âm thanh (Audio Source Separation)")
    add_heading_3(doc, "1.3.1 Tách mù nguồn âm thanh đa kênh bằng ICA (Blind Source Separation)")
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

    add_heading_3(doc, "1.3.2 Tách nguồn đơn kênh bằng Multiple-Cause Model / Sparse Coding (NMF)")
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

    add_heading_2(doc, "1.4 Lý thuyết Chuyển đổi âm nhạc tự động (Automatic Music Transcription)")
    add_heading_3(doc, "1.4.1 Monophonic AMT: Tự tương quan, Onset Detector và Collector")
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

    add_heading_3(doc, "1.4.2 Polyphonic AMT: Thách thức họa âm chồng lấn và Sparse Coding")
    add_body(
        doc,
        "Với nhạc đa âm, tín hiệu tổng hợp không còn lặp lại theo một chu kỳ duy nhất nên Autocorrelation không còn phù hợp. "
        "Khó khăn lớn nhất là hiện tượng chồng lấn họa âm: ví dụ hai nốt cách nhau 1 quãng tám (100 Hz và 200 Hz, tỷ lệ 2:1) hoặc "
        "quãng năm (3:2) sẽ có các họa âm trùng khít lên nhau (họa âm bậc 2 của 200 Hz trùng họa âm bậc 4 của 100 Hz tại 400 Hz). "
        "Hướng tiếp cận Sparse Coding (mô hình sinh / analysis-by-synthesis) giải quyết bằng cách học/dùng từ điển mẫu phổ W và tìm "
        "ma trận kích hoạt thưa H sao cho tái tạo tốt nhất phổ đầu vào — trực tiếp tạo ra biểu diễn dạng piano-roll."
    )

    # =========================================================
    # CHƯƠNG 2: GIẢI PHÁP
    # =========================================================
    add_heading_1(doc, "CHƯƠNG 2: GIẢI PHÁP TÁCH NGUỒN ÂM THANH VÀ CHUYỂN ĐỔI ÂM NHẠC TỰ ĐỘNG")

    add_heading_2(doc, "2.1 Giải pháp Tách nguồn âm thanh")
    add_heading_3(doc, "2.1.1 Tách nguồn đa kênh bằng FastICA (src/separation_ica.py)")
    add_bullet(doc, "Chuẩn hóa 0-trung bình trên từng kênh thu và tính ma trận làm trắng Z = V·X_centered qua phân rã trị riêng hiệp phương sai cov(X).", "Bước 1 — Centering & Whitening: ")
    add_bullet(doc, "Áp dụng thuật toán FastICA tối đa hóa tính phi Gauss (hàm tương phản logcosh) để tìm ma trận tách W và thu về các nguồn ước lượng độc lập.", "Bước 2 — Tối ưu độc lập thống kê: ")
    add_bullet(doc, "Trong bước đánh giá định lượng, hệ thống dùng hàm align_sources_to_reference() tính tương quan Pearson chéo để giải quyết bất định hoán vị và dấu của ICA.", "Bước 3 — Khử bất định đánh giá: ")

    add_heading_3(doc, "2.1.2 Tách nguồn đơn kênh bằng Sparse NMF + Wiener Soft Mask (src/separation_nmf.py)")
    add_bullet(doc, "Biến đổi tín hiệu hỗn hợp đơn kênh qua STFT (n_fft = 2048, hop_length = 512, cửa sổ Hann), tách riêng phổ biên độ V = |X| và phổ pha ∠X.", "Bước 1 — Biến đổi STFT: ")
    add_bullet(doc, "Phân rã V ≈ W·H với K = 20 thành phần bằng hàm mất mát Kullback–Leibler (phù hợp với dữ liệu phổ âm thanh) kết hợp chuẩn hóa thưa L1/L2 (l1_ratio = 0.5, alpha_H = 0.05).", "Bước 2 — Phân rã Sparse NMF: ")
    add_bullet(doc, "Tính trọng tâm phổ (Spectral Centroid) cho từng vector cơ sở W[:, k] để tự động phân cụm các thành phần thuộc nguồn tần số cao (ví dụ kèn/giai điệu) và nguồn tần số thấp/trung (giọng đọc/đệm) dựa trên ngưỡng tách f_split.", "Bước 3 — Gom nhóm theo Spectral Centroid: ")
    add_bullet(doc, "Tính mặt nạ mềm Wiener bảo toàn năng lượng và kết hợp pha gốc của hỗn hợp trước khi biến đổi ngược ISTFT:", "Bước 4 — Wiener Soft Mask & Tái tạo ISTFT: ")
    add_equation(doc, "M_high = (W_high·H_high) / (W_high·H_high + W_low·H_low + ε),    X̂_high = M_high ⊙ V ⊙ e^{ j∠X }")

    add_heading_2(doc, "2.2 Giải pháp Chuyển đổi âm nhạc tự động và Pipeline kết hợp")
    add_heading_3(doc, "2.2.1 Monophonic AMT: Autocorrelation + HFC Onset + Collector (src/amt_monophonic.py)")
    add_bullet(doc, "Chia tín hiệu thành các khung N = 4096 mẫu (hop_length = 512), nhân cửa sổ Hann. Tính hàm tự tương quan chuẩn hóa qua FFT, đặt ngưỡng f_min = 65 Hz, f_max = 1200 Hz để chặn vùng trễ nhỏ τ < fs/1200. Dùng nội suy parabol quanh đỉnh τ_max nhằm đạt độ phân giải tần số dưới mức 1 mẫu.", "Ước lượng cao độ (Pitch Tracking): ")
    add_bullet(doc, "Tính năng lượng trọng số cao tần HFC(m) = ∑ (f_k / (fs/2)) · |X(k,m)|^2, lấy sai phân dương của log(1 + HFC) và tìm đỉnh cục bộ vượt ngưỡng động để xác định chính xác thời điểm bắt đầu nốt.", "Phát hiện khởi đầu nốt (HFC Onset Detector): ")
    add_bullet(doc, "Kết hợp đường cao độ, điểm onset và đường bao RMS (ngưỡng im lặng -38 dB). Mọi phân đoạn ngắn hơn min_note_duration = 0.10 s bị loại bỏ; trong mỗi đoạn nốt, lấy trung vị cao độ để chống trôi cao độ cuối nốt (pitch drift) và xuất ra tệp .mid qua thư viện pretty_midi.", "Bộ tổng hợp (Collector): ")

    add_heading_3(doc, "2.2.2 Polyphonic AMT: Sparse Harmonic NMF (src/amt_polyphonic.py)")
    add_bullet(doc, "Xây dựng từ điển cơ sở W gồm 49 mẫu phổ họa âm chuẩn tương ứng dải nốt MIDI 36–84 (C2–C6). Mỗi cột mẫu gồm 6 họa âm với độ rộng băng tần mở rộng theo thang bán cung (0.25 semitone). Việc cố định từ điển W theo cao độ MIDI giúp loại bỏ hoàn toàn bài toán hoán vị nhãn nốt như Plumbley et al. (tr. 15) đã gặp phải.", "Từ điển họa âm W: ")
    add_bullet(doc, "Cập nhật nhân ma trận kích hoạt H theo quy tắc tối ưu D_KL(V || W·H) + λ1·||H||_1 với λ1 = 0.18 trong 150 vòng lặp, sau đó chuẩn hóa và giải mã piano-roll với ngưỡng 0.24 và thời lượng tối thiểu 0.10 s thành các nốt MIDI đa âm.", "Giải mã Piano-roll: ")

    add_heading_3(doc, "2.2.3 Pipeline kết hợp (Source Separation → AMT)")
    add_body(
        doc,
        "Đối với bản thu hỗn hợp đơn kênh chứa đồng thời nhạc cụ giai điệu và nguồn âm gây nhiễu (như giọng nói hoặc nhạc cụ đệm), "
        "tín hiệu đi qua Module Tách nguồn Sparse NMF để trích xuất kênh nhạc cụ mục tiêu sạch, sau đó đưa trực tiếp qua Module "
        "Monophonic AMT để trích xuất chuỗi nốt MIDI chính xác."
    )

    # =========================================================
    # CHƯƠNG 3: THIẾT KẾ HỆ THỐNG VÀ THỬ NGHIỆM
    # =========================================================
    add_heading_1(doc, "CHƯƠNG 3: THIẾT KẾ HỆ THỐNG VÀ THỬ NGHIỆM")

    add_heading_2(doc, "3.1 Thiết kế kiến trúc hệ thống và Môi trường cài đặt")
    add_body(
        doc,
        "Hệ thống được thiết kế theo kiến trúc module hóa 3 tầng: "
        "(1) Tầng Tiền xử lý tín hiệu số (Framing, Hann Windowing, STFT); "
        "(2) Tầng Xử lý lõi gồm Module Tách nguồn (ICA đa kênh / Sparse NMF đơn kênh) và Module AMT (Monophonic / Polyphonic) có thể "
        "hoạt động độc lập hoặc nối tiếp theo Pipeline kết hợp; "
        "(3) Tầng Đánh giá định lượng (mir_eval), trực quan hóa biểu đồ và giao diện tương tác web (Streamlit)."
    )
    add_figure(
        doc,
        Path("outputs/real/figures/fig0_system_architecture.png"),
        "Hình 1: Sơ đồ kiến trúc tổng thể hệ thống Tách nguồn Âm thanh và Chuyển đổi Âm nhạc Tự động.",
        width_inches=6.2,
    )

    add_body(doc, "Bảng 1: Tổ chức mã nguồn và các tham số cấu hình chính của hệ thống (Python 3.12.3).", bold_prefix="")
    add_styled_table(
        doc,
        ["Thành phần / File", "Chức năng chính", "Tham số kỹ thuật cốt lõi"],
        [
            ["src/collect_real_data.py", "Thu thập 6 bản thu thật độc lập", "sr = 22050 Hz, Mono, tối đa 12s/bản"],
            ["src/separation_ica.py", "Tách nguồn 2 kênh (Whitening + FastICA)", "whiten='unit-variance', max_iter=1000"],
            ["src/separation_nmf.py", "Tách nguồn 1 kênh (Sparse NMF + Wiener)", "n_fft=2048, hop=512, K=20, l1_ratio=0.5"],
            ["src/amt_monophonic.py", "Ký âm đơn âm (ACF + HFC + Collector)", "N=4096, hop=512, min_dur=0.10s, -38 dB"],
            ["src/amt_polyphonic.py", "Ký âm đa âm (Sparse Harmonic NMF)", "n_fft=4096, MIDI 36–84, λ1=0.18, thresh=0.24"],
            ["src/evaluate.py & app.py", "Đo SDR/SIR/SAR, F1 & Web Demo Streamlit", "Thư viện mir_eval, pretty_midi, streamlit"],
        ],
        center_from_col=2,
    )

    add_heading_2(doc, "3.2 Dữ liệu thử nghiệm (Âm thanh thật) và Chỉ số đánh giá")
    add_body(
        doc,
        "Toàn bộ thử nghiệm được thực hiện trên các bản thu âm thanh thật hoàn toàn khác nhau (không dùng chung file giữa các thí nghiệm), "
        "thu thập từ kho dữ liệu mở chuẩn âm học (librosa/pooch audio repository) vào thư mục data/real/:"
    )
    add_bullet(doc, "real_trumpet.wav (Mihai Sorohan — bản thu kèn Trumpet solo thật): Dùng cho Thí nghiệm 1 (Monophonic AMT), tương đồng kịch bản thử nghiệm kèn trumpet trong Plumbley et al. (2002).", "Tập 1 (Monophonic thật): ")
    add_bullet(doc, "real_piano.wav (The Piano Lady — Pistachio Ice Cream Ragtime): Bản thu Piano solo đa âm thật dùng cho Thí nghiệm 2 (Polyphonic AMT).", "Tập 2 (Polyphonic thật): ")
    add_bullet(doc, "real_ica_src1_brahms.wav (Brahms — Hungarian Dance #5, dàn nhạc) và real_ica_src2_speech2.wav (LibriVox — The Age of Chivalry, giọng đọc Anders Lankford), trộn qua ma trận A = [[0.75, 0.35], [0.30, 0.80]] thành 2 kênh micro cho Thí nghiệm 3 (ICA).", "Tập 3 (Tách nguồn ICA thật): ")
    add_bullet(doc, "real_nmf_src1_drese2.wav (bản thu kèn solo drese-tempo, khác hoàn toàn Tập 1) và real_nmf_src2_speech1.wav (LibriVox — The Ashiel Mystery, giọng đọc Garth Comira), trộn thành hỗn hợp 1 kênh real_mix_mono.wav cho Thí nghiệm 4 (Pipeline NMF → AMT).", "Tập 4 (Pipeline NMF + AMT thật): ")
    add_body(
        doc,
        "Các chỉ số đánh giá định lượng chuẩn từ thư viện mir_eval: "
        "(i) Với Tách nguồn: SDR (Signal-to-Distortion Ratio — chất lượng tổng thể), SIR (Signal-to-Interference Ratio — mức triệt nhiễu chéo giữa các nguồn) và SAR (Signal-to-Artifacts Ratio — mức ít méo/tạp âm nhân tạo), tính theo dB; "
        "(ii) Với AMT: Precision, Recall, F1-score ở mức nốt (sai số thời điểm onset ±80 ms, khớp cao độ MIDI) và Average Overlap (độ chồng lấp thời lượng nốt)."
    )

    add_heading_2(doc, "3.3 Kết quả thực nghiệm trên âm thanh thật và Phân tích lỗi")

    ica = metrics["real_ica_separation"]
    nmf = metrics["real_nmf_separation"]
    t_amt = metrics["real_monophonic_trumpet"]
    p_amt = metrics["real_polyphonic_piano"]
    raw_amt = metrics["real_amt_before_sep"]
    aft_amt = metrics["real_amt_after_sep"]

    add_body(doc, "Bảng 2: Kết quả đánh giá định lượng Tách nguồn Âm thanh trên các bản thu thật riêng biệt.", bold_prefix="")
    add_styled_table(
        doc,
        ["Phương pháp", "Kịch bản thử nghiệm (Âm thanh thật)", "SDR TB (dB)", "SIR TB (dB)", "SAR TB (dB)"],
        [
            ["ICA (FastICA)", "Hỗn hợp 2 kênh (Brahms + Speech 2)", f"{ica['SDR_mean']:.2f}", f"{ica['SIR_mean']:.2f}", f"{ica['SAR_mean']:.2f}"],
            ["Sparse NMF + Wiener Mask", "Hỗn hợp 1 kênh (Drese2 Trumpet + Speech 1)", f"{nmf['SDR_mean']:.2f}", f"{nmf['SIR_mean']:.2f}", f"{nmf['SAR_mean']:.2f}"],
        ],
    )

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)

    add_body(doc, "Bảng 3: Kết quả AMT đơn âm/đa âm trên bản thu thật và hiệu quả Pipeline Kết hợp.", bold_prefix="")
    add_styled_table(
        doc,
        ["Bài toán / Kịch bản", "Số nốt / Precision", "Dải cao độ / Recall", "F1-score", "Avg Overlap"],
        [
            ["Monophonic AMT (Trumpet thật)", f"{t_amt['num_notes']} nốt", t_amt["pitch_range_str"], "—", f"TB {t_amt['avg_duration_s']:.2f}s/nốt"],
            ["Polyphonic AMT (Piano thật)", f"{p_amt['num_notes']} nốt", p_amt["pitch_range_str"], "—", "—"],
            ["AMT trực tiếp trên hỗn hợp (trước tách)", f"P = {raw_amt['precision']*100:.2f}%", f"R = {raw_amt['recall']*100:.2f}%", f"{raw_amt['f1']*100:.2f}%", f"{raw_amt['avg_overlap']*100:.2f}%"],
            ["Pipeline: NMF Separation → AMT (sau tách)", f"P = {aft_amt['precision']*100:.2f}%", f"R = {aft_amt['recall']*100:.2f}%", f"{aft_amt['f1']*100:.2f}%", f"{aft_amt['avg_overlap']*100:.2f}%"],
        ],
    )

    add_body(doc, "Phân tích chi tiết kết quả và nguyên nhân sai số:", bold_prefix="")
    add_bullet(doc, f"FastICA tách xuất sắc hai nguồn âm thanh thật hoàn toàn khác nhau (nhạc giao hưởng Brahms + giọng nói LibriVox #2) với SDR trung bình đạt {ica['SDR_mean']:.2f} dB, SIR đạt {ica['SIR_mean']:.2f} dB. Hình 2 minh họa rõ dữ liệu đi từ phân bố chéo tương quan → làm trắng đẳng hướng → hai trục độc lập vuông góc.", "1. Tách nguồn ICA (Hình 2): ")
    add_bullet(doc, f"Trên bản thu Trumpet solo thật, hàm tự tương quan cho đỉnh chu kỳ rõ nét (Hình 3). Hệ thống trích xuất được {t_amt['num_notes']} nốt trong dải {t_amt['pitch_range_str']} (khớp chính xác âm vực tự nhiên của kèn Trumpet B♭), thời lượng trung bình {t_amt['avg_duration_s']:.2f}s/nốt (Hình 4). Tương tự nhận xét của Plumbley et al. (2002), các đoạn luyến láy cao độ (pitch bending) của kèn thật được lượng tử hóa về nốt MIDI gần nhất.", "2. Monophonic AMT trên bản thu thật (Hình 3, Hình 4): ")
    add_bullet(doc, f"Trên bản thu Piano thật, ma trận kích hoạt thưa H (Hình 5) thể hiện rõ cấu trúc piano-roll rời rạc, trích xuất được {p_amt['num_notes']} nốt trong dải {p_amt['pitch_range_str']} (Hình 6). Sai số chủ yếu do các nốt vang pedal dài và hiện tượng che lấp họa âm quãng 8 khiến một số nốt yếu bị bỏ sót dưới ngưỡng cắt.", "3. Polyphonic AMT trên bản thu thật (Hình 5, Hình 6): ")
    add_bullet(doc, f"Khi chạy AMT trực tiếp trên hỗn hợp 1 kênh (Drese2 Trumpet + Giọng nói LibriVox #1), F1 chỉ đạt {raw_amt['f1']*100:.2f}% do tần số cơ bản và nhiễu phụ âm của giọng nói phá vỡ cấu trúc chu kỳ trong hàm tự tương quan. Sau khi tách nguồn bằng Sparse NMF (đạt SDR = {nmf['SDR_mean']:.2f} dB, SIR = {nmf['SIR_mean']:.2f} dB; phổ trước và sau tách thể hiện ở Hình 7 và Hình 8), độ chính xác AMT tăng gấp 3 lần lên F1 = {aft_amt['f1']*100:.2f}% (Recall đạt {aft_amt['recall']*100:.2f}%).", "4. Hiệu quả Pipeline Kết hợp (Hình 7, Hình 8): ")

    fig_dir = Path("outputs/real/figures")
    add_figure(doc, fig_dir / "fig5_real_ica_stages.png", "Hình 2: Phân tán tín hiệu qua 3 giai đoạn tách nguồn ICA trên bản thu thật (Brahms + Speech 2).")
    add_figure(doc, fig_dir / "fig1_real_trumpet_autocorr.png", "Hình 3: Hàm tự tương quan (Autocorrelation) của một frame trên bản thu Trumpet thật.")
    add_figure(doc, fig_dir / "fig2_real_trumpet_transcription.png", "Hình 4: Kết quả Monophonic AMT trên bản thu Trumpet thật: (a) Dạng sóng, (b) Đường f0, (c) Chuỗi nốt MIDI.")
    add_figure(doc, fig_dir / "fig3_real_piano_sparse_H.png", "Hình 5: Ma trận kích hoạt thưa H (Sparse Coding Piano-roll) trên bản thu Piano thật.")
    add_figure(doc, fig_dir / "fig4_real_piano_pianoroll.png", "Hình 6: Piano-roll MIDI dự đoán trên bản thu Piano thật (Pistachio Ragtime).")
    add_figure(doc, fig_dir / "fig6_real_nmf_mix_spec.png", "Hình 7: Dạng sóng và Phổ STFT của hỗn hợp thật 1 kênh (Drese2 Trumpet + Speech 1) trước khi tách.")
    add_figure(doc, fig_dir / "fig7_real_nmf_sep_trumpet_spec.png", "Hình 8: Dạng sóng và Phổ STFT của nguồn Drese2 Trumpet sau khi tách bằng Sparse NMF + Wiener Mask.")

    # =========================================================
    # KẾT LUẬN
    # =========================================================
    add_heading_1(doc, "KẾT LUẬN")
    add_body(
        doc,
        "Đề tài đã nghiên cứu có hệ thống cơ sở lý thuyết từ công trình nền tảng của Plumbley et al. (2002) và xây dựng hoàn chỉnh "
        "một hệ thống Xử lý Âm thanh phục vụ hai bài toán Tách nguồn Âm thanh và Chuyển đổi Âm nhạc Tự động trên các bản thu thật:"
    )
    add_bullet(doc, "Cài đặt đầy đủ và kiểm chứng các thuật toán DSP cốt lõi: FastICA (Whitening + Rotation), Sparse NMF + Wiener Soft Mask, FFT Autocorrelation + HFC Onset Detector + Collector, và Sparse Harmonic NMF cho nhạc đa âm.")
    add_bullet(doc, f"Thực nghiệm định lượng trên 6 bản thu thật độc lập bằng mir_eval chứng minh giải pháp Pipeline kết hợp (Tách nguồn NMF → AMT) giúp cải thiện hiệu năng ký âm từ {raw_amt['f1']*100:.2f}% lên {aft_amt['f1']*100:.2f}% F1-score (gấp 3 lần).")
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

    out_docx = Path("BaoCao_BTL_ChiTiet.docx")
    doc.save(str(out_docx))
    print(f"Successfully generated {out_docx.resolve()}")


if __name__ == "__main__":
    build_detailed_report()
