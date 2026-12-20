# Automatic Music Transcription and Audio Source Separation

Đồ án môn **Xử lý Âm thanh và Tiếng nói**, tham khảo bài tổng quan của M. D. Plumbley và cộng sự (2002), *Automatic music transcription and audio source separation*, *Cybernetics and Systems*, 33(6), 603–627.

## Dự án làm gì?

Dự án cài đặt hai nhóm chức năng xử lý âm thanh:

- **Automatic Music Transcription (AMT):** nhận diện cao độ và thời điểm các nốt, sau đó xuất piano-roll và MIDI. Có pipeline đơn âm dùng autocorrelation + HFC onset detector, và pipeline đa âm dùng từ điển họa âm cùng sparse NMF.
- **Tách nguồn âm thanh:** ICA/FastICA cho hai kênh; sparse NMF và Wiener soft mask cho một kênh. Pipeline NMF hiện gom các thành phần thành **nhóm phổ cao/thấp** theo spectral centroid; hai nhóm này không đảm bảo tương ứng với từng nhạc cụ riêng biệt.

## Cấu trúc

- `src/amt_monophonic.py`: AMT đơn âm — FFT autocorrelation, HFC onset detector và collector.
- `src/amt_polyphonic.py`: AMT đa âm — sparse harmonic dictionary, activation matrix và MIDI.
- `src/separation_ica.py`: làm trắng tín hiệu và tách hai kênh bằng FastICA.
- `src/separation_nmf.py`: sparse NMF, nhóm phổ cao/thấp, Wiener soft mask và ISTFT.
- `src/collect_real_data.py`: lấy các đoạn nguồn mẫu và tạo bộ dữ liệu thử nghiệm.
- `src/evaluate.py`: tính SDR/SIR/SAR và các chỉ số so khớp nốt.
- `run_real_experiments.py`: chạy thí nghiệm nhiều mẫu, lưu kết quả và biểu đồ trong `outputs/real/`.
- `app.py`: demo Streamlit cho AMT, NMF một kênh và ICA hai kênh.
- `DEPLOY_STREAMLIT.md`: hướng dẫn tạo link demo công khai riêng trên Streamlit Community Cloud.
- `build_report_docx.py`: tạo báo cáo Word cập nhật từ metrics và biểu đồ hiện có.

## Dữ liệu và cách hiểu kết quả

Collector tạo **15 đoạn nguồn** dài tối đa 12 giây ở 22.05 kHz: 2 nguồn đơn âm, 3 nguồn đa âm, 3 cặp nguồn ICA và 2 cặp nguồn NMF. Các đoạn nguồn được lấy qua `librosa.example`.

Các **hỗn hợp dùng trong đánh giá là hỗn hợp mô phỏng bằng phép trộn số**:

- ICA: hai nguồn được trộn bằng ma trận tuyến tính 2×2; ba cặp dùng các ma trận khác nhau.
- NMF: hai nguồn đơn âm được cộng theo `0.55 × nguồn_1 + 0.55 × nguồn_2`.

Vì vậy đây không phải dữ liệu ghi đồng thời bằng nhiều micro trong phòng. Chỉ số ICA phản ánh mô hình trộn tức thời đã biết trong thí nghiệm, không thể suy rộng trực tiếp thành chất lượng thu âm thực địa.

Trong pipeline AMT sau NMF, “ground truth” về nốt được tạo bằng cách chạy cùng bộ nhận diện đơn âm trên nguồn mục tiêu sạch. Đây là **mốc tham chiếu tự sinh**, không phải bản chép MIDI được gán nhãn thủ công; F1 nên được đọc như mức đồng thuận với mốc đó. Các thí nghiệm AMT đơn âm/đa âm hiện báo cáo số nốt và dải cao độ, chưa có đánh giá bằng MIDI chuẩn được gán nhãn.

## Cài đặt

Yêu cầu Python 3.10 trở lên.

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Chạy

Tạo lại dữ liệu nguồn và các hỗn hợp mô phỏng. Lần chạy đầu có thể cần kết nối mạng để `librosa` tải các ví dụ âm thanh:

```powershell
python -m src.collect_real_data
```

Chạy toàn bộ thí nghiệm và sinh metrics/biểu đồ:

```powershell
python run_real_experiments.py
```

Mở demo tương tác:

```powershell
streamlit run app.py
```

Tạo báo cáo Word cập nhật từ kết quả đã có:

```powershell
python build_report_docx.py
```

Script báo cáo ghi ra bản chính `BaoCao_DoAn.docx`. Báo cáo đã xuất PDF nằm tại `BaoCao_DoAn.pdf`. Bộ slide bảo vệ chi tiết nằm tại `Slide_Bao_Ve_Do_An_AMT_BSS.pptx`.

## Báo cáo và trình bày

- `BaoCao_DoAn.docx`: báo cáo chính của đồ án.
- `BaoCao_DoAn.pdf`: bản PDF của báo cáo.
- `Slide_Bao_Ve_Do_An_AMT_BSS.pptx`: slide bảo vệ 18 trang, có ghi chú lời dẫn.

## Đầu ra

- `outputs/real/real_metrics_summary.json`: kết quả metrics theo từng mẫu và giá trị trung bình.
- `outputs/real/figures/`: các biểu đồ tín hiệu, phổ, piano-roll và minh họa ICA.
- `outputs/real/*_pred.mid`: MIDI dự đoán cho các track AMT.
- `outputs/real/*_sep*.wav`: các kênh hoặc nhóm phổ sau tách.

`requirements.txt` liệt kê các thư viện cần cho ứng dụng, thí nghiệm và sinh báo cáo.
