# Automatic Music Transcription and Audio Source Separation

Đồ án / Bài tập lớn môn **Xử lý Âm thanh và Tiếng nói** — Tham khảo bài báo nền tảng:
> M. D. Plumbley, S. A. Abdallah, J. P. Bello, M. E. Davies, G. Monti, & M. B. Sandler (2002). *Automatic music transcription and audio source separation*. Cybernetics and Systems, 33(6), 603–627.

## Cấu trúc dự án
- `src/collect_real_data.py`: Thu thập 6 bản thu âm thanh thật độc lập (`data/real/`).
- `src/separation_ica.py`: Tách nguồn đa kênh (2 micro) bằng **Whitening + FastICA**.
- `src/separation_nmf.py`: Tách nguồn đơn kênh (1 micro) bằng **Sparse NMF + Wiener Soft Mask + ISTFT**.
- `src/amt_monophonic.py`: Ký âm đơn âm (**FFT Autocorrelation + HFC Onset Detector + Collector**) $\rightarrow$ MIDI.
- `src/amt_polyphonic.py`: Ký âm đa âm (**Sparse Harmonic NMF**) $\rightarrow$ Piano-roll $\rightarrow$ MIDI.
- `src/evaluate.py`: Đánh giá `mir_eval` (SDR, SIR, SAR; Precision, Recall, F1-score).
- `src/draw_architecture.py`: Vẽ sơ đồ kiến trúc tổng thể hệ thống.
- `run_real_experiments.py`: Chạy toàn bộ 4 thực nghiệm trên dữ liệu âm thanh thật và xuất biểu đồ vào `outputs/real/`.
- `app.py`: Giao diện web demo tương tác bằng **Streamlit**.
- `build_report_docx.py` & `BaoCao_BTL_ChiTiet.docx`: Script tạo báo cáo và file báo cáo Word hoàn chỉnh.

## Cài đặt & Chạy thử
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install python-docx

# Chạy toàn bộ thực nghiệm trên âm thanh thật
python run_real_experiments.py

# Mở giao diện demo Streamlit
streamlit run app.py
```
