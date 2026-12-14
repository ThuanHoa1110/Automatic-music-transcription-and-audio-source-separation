# BÁO CÁO BÀI TẬP LỚN MÔN XỬ LÝ ÂM THANH VÀ TIẾNG NÓI

**Đề tài:** Chuyển đổi Âm nhạc Tự động và Tách Nguồn Âm thanh (*Automatic Music Transcription and Audio Source Separation*)  
**Tài liệu tham khảo chính:** Plumbley, M. D., Abdallah, S. A., Bello, J. P., Davies, M. E., Monti, G., & Sandler, M. B. (2002). *Automatic music transcription and audio source separation*. Cybernetics and Systems, 33(6), 603–627.

---

## GIỚI THIỆU / MỞ ĐẦU

Âm thanh và âm nhạc trong thực tế hiếm khi tồn tại ở dạng đơn lẻ mà thường là sự pha trộn của nhiều nguồn âm khác nhau (nhiều nhạc cụ, giọng hát, tiếng ồn môi trường). Con người có khả năng tập trung lắng nghe một nguồn âm riêng biệt trong môi trường ồn ào (*hiệu ứng tiệc cocktail — cocktail party effect*), nhưng việc mô phỏng khả năng này trên máy tính là một thách thức lớn của lĩnh vực **Xử lý Âm thanh và Tiếng nói**.

Báo cáo này trình bày việc nghiên cứu, thiết kế và cài đặt một hệ thống hoàn chỉnh giải quyết hai bài toán liên kết chặt chẽ với nhau dựa trên công trình nền tảng của Plumbley et al. (2002):
1. **Tách nguồn âm thanh (Audio Source Separation):** Tách tín hiệu âm thanh hỗn hợp thành các nguồn thành phần độc lập (hỗ trợ cả trường hợp đa kênh bằng *Independent Component Analysis — ICA* và đơn kênh bằng *Non-negative Matrix Factorization — NMF* / *Sparse Coding*).
2. **Chuyển đổi âm nhạc tự động (Automatic Music Transcription — AMT):** Phân tích tín hiệu âm thanh để nhận diện cao độ, thời điểm bắt đầu/kết thúc nốt nhạc và xuất ra ký hiệu MIDI chuẩn (cho cả nhạc đơn âm và đa âm).

Điểm nhấn của hệ thống là **pipeline kết hợp**: sử dụng tách nguồn âm thanh làm bước tiền xử lý trước khi thực hiện AMT, giúp cải thiện rõ rệt độ chính xác nhận diện nốt nhạc trong bản phối nhiều nhạc cụ.

---

## CHƯƠNG 1: CƠ SỞ LÝ THUYẾT

### 1.1 Đặt vấn đề: Tại sao làm đề tài
* **Tính cấp thiết thực tiễn:** Nhu cầu trích xuất bản nhạc (sheet music / MIDI) từ bản thu âm phục vụ học tập, phối khí, tìm kiếm thông tin âm nhạc (MIR), tách nhạc nền karaoke (tách vocal/nhạc cụ), và nén âm thanh hướng đối tượng (như chuẩn MPEG-4 Structured Audio được đề cập trong bài báo).
* **Khó khăn của bài toán đơn lẻ:**
  * Nếu chạy **AMT trực tiếp** trên bản thu hỗn hợp có nhiều nhạc cụ (ví dụ giai điệu chính + bass/trống), các thuật toán ước lượng cao độ truyền thống như *Autocorrelation* sẽ bị nhiễu nặng bởi tần số cơ bản và họa âm của nhạc cụ nền, dẫn đến nhận diện sai hoàn toàn.
  * Con người ngay cả khi được đào tạo chuyên sâu cũng chỉ ký âm thủ công hiệu quả với dưới 5 nốt vang lên cùng lúc và cần nghe lặp lại nhiều lần.
* **Lý do kết hợp hai bài toán:** Tách nguồn âm thanh giúp cô lập từng nhạc cụ/giọng hát thành tín hiệu sạch, từ đó bài toán AMT phía sau đạt độ chính xác cao hơn nhiều. Đây cũng là hướng phát triển trọng tâm được Plumbley et al. (2002) đề xuất.

### 1.2 Phân tích cảnh thính giác tính toán (CASA) và Biểu diễn tín hiệu âm thanh
* **Computational Auditory Scene Analysis (CASA):** Lấy cảm hứng từ Bregman (1990), CASA nghiên cứu cách xây dựng mô hình máy tính phân tích cảnh âm thanh phức tạp thành các luồng âm thanh riêng biệt dựa trên quy luật vật lý âm học và sinh lý học thính giác.
* **Phân biệt Monophonic và Polyphonic:**
  * *Monophonic (Đơn âm):* Tại mỗi thời điểm chỉ có tối đa 1 nốt nhạc vang lên (ví dụ: kèn trumpet solo, sáo solo, giọng hát đơn).
  * *Polyphonic (Đa âm):* Có từ 2 nốt nhạc trở lên vang lên đồng thời (ví dụ: piano, dàn nhạc). Cần phân biệt *monophonic* với bản thu *mono* (1 kênh vật lý nhưng có thể chứa nhạc đa âm).
* **Biểu diễn thời gian – tần số (STFT):** Tín hiệu âm thanh $x(t)$ được chia thành các khung (*frame*) có độ dài $N$ mẫu, nhân với hàm cửa sổ Hann/Hamming để giảm rò rỉ phổ, sau đó biến đổi Fourier ngắn hạn:
  $$X(k, m) = \sum_{n=0}^{N-1} x(n + mH) \, w(n) \, e^{-j 2\pi k n / N}$$
  trong đó $H$ là bước nhảy (*hop length*), $|X(k,m)|$ là phổ biên độ (*magnitude spectrogram*) và $\angle X(k,m)$ là phổ pha.

### 1.3 Lý thuyết Tách nguồn âm thanh (Audio Source Separation)
1. **Tách mù nguồn âm thanh đa kênh bằng ICA (Blind Source Separation & ICA):**
   * Mô hình trộn tuyến tính tức thời với $n$ micro và $n$ nguồn độc lập:
     $$\mathbf{x}(t) = \mathbf{A}\mathbf{s}(t), \quad p(\mathbf{s}) = \prod_{i=1}^{n} p(s_i)$$
   * Quy trình ICA gồm 2 giai đoạn:
     1. **Whitening (Làm trắng):** Biến đổi tuyến tính $\mathbf{z}(t) = \mathbf{Q}\mathbf{x}(t)$ để khử tương quan và đưa ma trận hiệp phương sai của $\mathbf{z}$ về ma trận đơn vị $\mathbf{I}$.
     2. **Rotation (Xoay trục):** Tìm ma trận trực giao xoay các trục sao cho các đầu ra độc lập thống kê tối đa (dựa trên thống kê bậc cao như Kurtosis hoặc Negentropy — đo độ phi Gauss).
   * **Hạn chế của ICA:** Không tách được nếu có nhiều hơn 1 nguồn phân phối Gauss; tồn tại bất định về tỉ lệ/dấu (*scaling ambiguity*) và thứ tự nguồn (*permutation ambiguity*); và trong phòng thực tế có tiếng vang sẽ trở thành bài toán trộn chập (*convolutive mixing*): $\mathbf{x}(t) = \sum_\tau \mathbf{A}(\tau)\mathbf{s}(t-\tau)$.
2. **Tách nguồn đơn kênh bằng Sparse Coding / NMF:**
   * Kế thừa mô hình *Multiple-Cause Model* và *Sparse Coding* trong Plumbley et al. (2002), biểu diễn phổ biên độ không âm $\mathbf{V} \in \mathbb{R}_{\ge 0}^{F \times T}$ dưới dạng tích hai ma trận không âm:
     $$\mathbf{V} \approx \mathbf{W}\mathbf{H}, \quad \mathbf{W} \in \mathbb{R}_{\ge 0}^{F \times K}, \; \mathbf{H} \in \mathbb{R}_{\ge 0}^{K \times T}$$
     trong đó $\mathbf{W}$ chứa $K$ mẫu phổ đặc trưng (*basis/timbre*) và $\mathbf{H}$ là ma trận kích hoạt thưa theo thời gian.

### 1.4 Lý thuyết Chuyển đổi âm nhạc tự động (Automatic Music Transcription)
1. **Ước lượng cao độ đơn âm bằng Tự tương quan (Autocorrelation):**
   * Với khung tín hiệu độ dài $N$ (trong bài báo $N = 4096$):
     $$r_{xx}(n) = \frac{1}{N} \sum_{t=0}^{N-n-1} x(t)x(t+n)$$
   * Tính nhanh qua FFT (định lý Wiener–Khinchin). Loại bỏ vùng trễ $\tau$ nhỏ quanh 0, vị trí đỉnh lớn nhất $\tau_{\max}$ cho chu kỳ sóng $\Rightarrow f_0 = f_s / \tau_{\max}$.
   * Quy đổi tần số $f_0$ (Hz) sang số hiệu nốt MIDI:
     $$m = \text{round}\left(69 + 12 \log_2\left(\frac{f_0}{440}\right)\right)$$
2. **Phát hiện điểm khởi đầu nốt (Onset Detection) & Bộ tổng hợp (Collector):**
   * Onset detector nhấn mạnh thành phần tần số cao (HFC — *High-Frequency Content*) đặc trưng cho xung quá độ (*attack transient*) khi nốt mới bắt đầu.
   * Collector kết hợp đường $f_0$, điểm onset và đường bao năng lượng để lọc nốt nhiễu ngắn hơn $100\text{ ms}$ và ngắt nốt khi có onset mới hoặc năng lượng rơi dưới ngưỡng im lặng.
3. **Ký âm đa âm (Polyphonic AMT) với Sparse Coding:**
   * Khắc phục vấn đề *họa âm chồng lấn* (ví dụ quãng 8 tỷ lệ $2:1$, quãng 5 tỷ lệ $3:2$) bằng mô hình sinh (*analysis-by-synthesis*): phân rã phổ đầu vào trên từ điển họa âm $\mathbf{W}$ gắn nhãn theo cao độ MIDI với ràng buộc thưa L1 trên $\mathbf{H}$ để thu trực tiếp biểu diễn *piano-roll*.

---

## CHƯƠNG 2: GIẢI PHÁP TÁCH NGUỒN ÂM THANH VÀ CHUYỂN ĐỔI ÂM NHẠC TỰ ĐỘNG

### 2.1 Giải pháp Tách nguồn âm thanh
* **Luồng 1 — Tách nguồn 2 kênh bằng FastICA (`src/separation_ica.py`):**
  * Tiền xử lý: Trừ trung bình (centering) và tính ma trận làm trắng $\mathbf{V} = \mathbf{E}\mathbf{D}^{-1/2}\mathbf{E}^T$ bằng phân rã trị riêng hiệp phương sai.
  * Tối ưu hóa tính độc lập phi Gauss bằng `FastICA` (`whiten='unit-variance'`).
  * Đối chiếu đánh giá: Giải quyết bất định hoán vị và dấu bằng cách tối đa hóa hệ số tương quan Pearson với nguồn tham chiếu.
* **Luồng 2 — Tách nguồn 1 kênh bằng Sparse NMF + Wiener Soft Mask (`src/separation_nmf.py`):**
  * Tính phổ biên độ STFT $\mathbf{V} = |\mathbf{X}|$ (`n_fft=2048`, `hop_length=512`).
  * Phân rã $\mathbf{V} \approx \mathbf{W}\mathbf{H}$ với hàm mất mát Kullback–Leibler và chuẩn hóa L1 (`l1_ratio=0.5`, `alpha_H=0.05`) để ép kích hoạt $\mathbf{H}$ thưa.
  * Tính **Spectral Centroid** cho từng cột cơ sở $\mathbf{W}_{:,k}$ để tự động phân nhóm thành phần tần số cao (Lead/Giai điệu) và tần số thấp (Bass/Đệm).
  * Tái tạo tín hiệu miền thời gian bằng **Wiener Soft Mask**:
    $$M_{\text{high}} = \frac{\mathbf{W}_{\text{high}}\mathbf{H}_{\text{high}}}{\mathbf{W}_{\text{high}}\mathbf{H}_{\text{high}} + \mathbf{W}_{\text{low}}\mathbf{H}_{\text{low}} + \epsilon}, \quad \hat{X}_{\text{high}} = M_{\text{high}} \odot \mathbf{V} \odot e^{j\angle \mathbf{X}}$$
    sau đó áp dụng ISTFT để thu lại file `.wav`.

### 2.2 Giải pháp Chuyển đổi âm nhạc tự động và Pipeline kết hợp
* **Monophonic AMT (`src/amt_monophonic.py`):**
  * Chia frame $N=4096$, `hop_length=512`, cửa sổ Hann.
  * Tính Autocorrelation qua FFT, chặn vùng $\tau < f_s / 1200\text{ Hz}$, nội suy parabol quanh đỉnh $\tau_{\max}$ để tăng độ phân giải tần số.
  * Kết hợp **HFC Onset Detector** và **Collector** (`min_note_duration = 0.10 s`, ngưỡng im lặng `-38 dB`, lấy trung vị cao độ trong đoạn nốt để chống trôi cao độ cuối nốt) $\rightarrow$ xuất `.mid` qua `pretty_midi`.
* **Polyphonic AMT (`src/amt_polyphonic.py`):**
  * Xây dựng từ điển họa âm $\mathbf{W}_{\text{notes}}$ cho dải MIDI 36–84 (C2–C6), mỗi nốt gồm 6 họa âm với độ rộng băng tần tỉ lệ theo bán cung.
  * Giải bài toán cập nhật nhân (*multiplicative update*) tối ưu $D_{\text{KL}}(\mathbf{V} \,\|\, \mathbf{W}\mathbf{H}) + \lambda_1 \|\mathbf{H}\|_1$ thu ma trận kích hoạt thưa $\mathbf{H}$.
  * Giải mã piano-roll $\mathbf{H}$ theo ngưỡng chuẩn hóa (`threshold_ratio=0.22`, `min_note_duration=0.10 s`) thành các nốt MIDI đa âm.
* **Pipeline kết hợp:** `Audio hỗn hợp 1 kênh` $\rightarrow$ `NMF Separation (tách nguồn Lead)` $\rightarrow$ `Monophonic AMT` $\rightarrow$ `MIDI giai điệu`.

---

## CHƯƠNG 3: THIẾT KẾ HỆ THỐNG VÀ THỬ NGHIỆM

### 3.1 Kiến trúc hệ thống và Môi trường cài đặt
Hệ thống được xây dựng bằng **Python 3.12.3** trong môi trường ảo `venv` với các thư viện chính: `numpy`, `scipy`, `librosa`, `soundfile`, `scikit-learn`, `pretty_midi`, `mir_eval`, `matplotlib`, và `streamlit`.

Cấu trúc mã nguồn tại `e:\Audio\`:
* `src/generate_data.py`: Sinh bộ dữ liệu âm thanh và MIDI chuẩn (ground truth).
* `src/separation_ica.py` & `src/separation_nmf.py`: Hai module tách nguồn đa kênh và đơn kênh.
* `src/amt_monophonic.py` & `src/amt_polyphonic.py`: Hai module ký âm đơn âm và đa âm.
* `src/evaluate.py` & `src/utils.py`: Tính toán chỉ số đánh giá và vẽ biểu đồ.
* `run_experiments.py`: Script chạy toàn bộ 4 thực nghiệm và lưu kết quả vào `outputs/`.
* `app.py`: Giao diện web demo tương tác bằng Streamlit.

### 3.2 Dữ liệu thử nghiệm và Chỉ số đánh giá
* **Dữ liệu thử nghiệm (`sr = 22050 Hz`):**
  1. `mono_melody.wav` + `mono_melody.mid`: Giai điệu đơn âm 13 nốt (C4–A4) với phổ họa âm kiểu kèn, có đường bao attack–decay.
  2. `poly_piano.wav` + `poly_piano.mid`: Bản nhạc đa âm 24 nốt (2 bè gồm bè trầm + hợp âm 2–3 nốt kiểu piano).
  3. `sep_src1_lead.wav` & `sep_src2_bass.wav`: Hai nguồn sạch (Lead + Bass) dùng để trộn thành hỗn hợp 1 kênh (`sep_mix_mono.wav`) và hỗn hợp 2 kênh (`sep_ica_mic1.wav`, `sep_ica_mic2.wav` với ma trận trộn $\mathbf{A} = [[0.75, 0.35], [0.30, 0.80]]$).
* **Chỉ số đánh giá chuẩn (`mir_eval`):**
  * *Tách nguồn:* **SDR** (*Signal-to-Distortion Ratio*), **SIR** (*Signal-to-Interference Ratio*), **SAR** (*Signal-to-Artifacts Ratio*) (đơn vị dB, càng cao càng tốt).
  * *Ký âm (AMT):* **Precision**, **Recall**, **F1-score** ở mức nốt (sai số onset $\pm 50\text{ ms}$, khớp cao độ MIDI) và **Average Overlap**.

### 3.3 Kết quả thực nghiệm và Phân tích lỗi

#### Bảng 1: Kết quả đánh giá Tách nguồn Âm thanh
| Phương pháp | Kịch bản | SDR trung bình (dB) | SIR trung bình (dB) | SAR trung bình (dB) |
| :--- | :--- | :---: | :---: | :---: |
| **ICA (FastICA)** | Hỗn hợp 2 kênh tuyến tính | **41.48** | **41.48** | **76.31** |
| **Sparse NMF + Wiener Mask** | Hỗn hợp 1 kênh (Lead + Bass) | **23.47** | **29.32** | **24.79** |

#### Bảng 2: Kết quả đánh giá Chuyển đổi Âm nhạc Tự động (AMT) & Pipeline Kết hợp
| Bài toán / Kịch bản | Precision | Recall | F1-score | Avg Overlap |
| :--- | :---: | :---: | :---: | :---: |
| **Monophonic AMT** (trên file đơn âm sạch) | 76.92% | 76.92% | **76.92%** | 91.38% |
| **Polyphonic AMT** (Sparse Harmonic NMF) | 90.00% | 37.50% | **52.94%** | 75.88% |
| **AMT trực tiếp trên hỗn hợp** (trước tách nguồn) | 0.00% | 0.00% | **0.00%** | 0.00% |
| **Pipeline: NMF Separation $\rightarrow$ AMT** (sau tách nguồn) | 78.57% | 84.62% | **81.48%** | 90.92% |

#### Phân tích kết quả và các biểu đồ minh họa
1. **Tách nguồn ICA (Hình `outputs/figures/fig5_ica_stages.png`):** ICA tách gần như hoàn hảo 2 nguồn trộn tuyến tính với SDR đạt **41.48 dB**. Biểu đồ phân tán 3 giai đoạn minh họa rõ quá trình từ dữ liệu trộn tương quan $\rightarrow$ làm trắng đẳng hướng $\rightarrow$ xoay trục độc lập.
2. **AMT đơn âm (Hình `fig1_monophonic_autocorr.png`, `fig2_monophonic_pianoroll.png`):** Hệ thống nhận diện đúng cao độ hầu hết các nốt với độ chồng lấp thời lượng lên tới **91.38%**. Một số nốt bị lệch biên onset vượt quá $\pm 50\text{ ms}$ do độ phân giải khung $N=4096$ ($\approx 186\text{ ms}$ cửa sổ) gây trễ nhẹ ở biên khung — đúng như nhận xét trong bài báo gốc (Plumbley et al., tr. 16).
3. **AMT đa âm (Hình `fig3_polyphonic_sparse_H.png`, `fig4_polyphonic_pianoroll.png`):** Ma trận kích hoạt thưa $\mathbf{H}$ thể hiện rõ cấu trúc piano-roll với **Precision đạt 90.00%** (rất ít báo động giả), tuy nhiên **Recall đạt 37.50%** do hiện tượng che lấp họa âm ở các hợp âm trùng quãng 8 và ngưỡng cắt cố định khiến các nốt có biên độ nhỏ bị bỏ qua.
4. **Hiệu quả của Pipeline kết hợp (Hình `fig6_nmf_mix_spec.png`, `fig7_nmf_sep_lead_spec.png`):** Khi chạy AMT đơn âm trực tiếp trên file hỗn hợp Lead + Bass, F1 rơi về **0.00%** vì hàm tự tương quan bị khóa vào tần số cơ bản năng lượng lớn của bè Bass. Sau khi tách nguồn bằng Sparse NMF (SDR = **23.47 dB**), AMT trên kênh Lead tách được đạt **F1 = 81.48%**, chứng minh vai trò quyết định của tách nguồn đối với bài toán ký âm tự động.

---

## KẾT LUẬN

Đề tài đã hoàn thành việc nghiên cứu lý thuyết từ bài báo *Plumbley et al. (2002)* và xây dựng thành công hệ thống thực nghiệm hoàn chỉnh bằng Python cho hai bài toán **Tách nguồn âm thanh** và **Chuyển đổi âm nhạc tự động**:
* Cài đặt thành công các thuật toán xử lý tín hiệu cốt lõi: ICA (Whitening + FastICA), Sparse NMF + Wiener Soft Mask, Autocorrelation qua FFT + HFC Onset Detector + Collector, và Sparse Harmonic NMF cho nhạc đa âm.
* Thực nghiệm định lượng bằng `mir_eval` khẳng định giải pháp kết hợp **Tách nguồn $\rightarrow$ AMT** nâng hiệu năng nhận diện nốt trên bản phối từ **0.00% lên 81.48% F1-score**.
* **Hướng phát triển:** Thay thế NMF tuyến tính bằng mạng học sâu tách nguồn miền thời gian/phổ (như Demucs, Conv-TasNet) để xử lý nhạc cụ có âm sắc biến đổi theo thời gian và bộ gõ phi điều hòa; kết hợp mô hình Transformer (như MT3 / Basic Pitch) cho bài toán ký âm đa âm phức tạp.

---

## TÀI LIỆU THAM KHẢO

1. Plumbley, M. D., Abdallah, S. A., Bello, J. P., Davies, M. E., Monti, G., & Sandler, M. B. (2002). *Automatic music transcription and audio source separation*. Cybernetics and Systems, 33(6), 603–627.
2. Bregman, A. S. (1990). *Auditory Scene Analysis: The Perceptual Organization of Sound*. MIT Press.
3. Bell, A. J., & Sejnowski, T. J. (1995). *An information-maximization approach to blind separation and blind deconvolution*. Neural Computation, 7(6), 1129–1159.
4. Brown, J. C., & Zhang, B. (1991). *Musical frequency tracking using the methods of conventional and 'narrowed' autocorrelation*. Journal of the Acoustical Society of America, 89(5), 2346–2354.
5. Abdallah, S. A., & Plumbley, M. D. (2001). *Sparse coding of music signals*.
6. Raffel, C., McFee, B., Humphrey, E. J., Salamon, J., Nieto, O., Liang, D., & Ellis, D. P. W. (2014). *mir_eval: A Transparent Implementation of Common MIR Metrics*. ISMIR.
