"""
Streamlit Demo Application for:
Automatic Music Transcription (AMT) and Audio Source Separation
Based on Plumbley et al. (2002) - Audio and Speech Processing Course Project.
"""

import io
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import soundfile as sf
import streamlit as st

from src.amt_monophonic import transcribe_monophonic
from src.amt_polyphonic import transcribe_polyphonic
from src.separation_ica import separate_ica
from src.separation_nmf import separate_nmf
from src.utils import DEFAULT_SR, load_audio, midi_to_name, plot_waveform_and_spectrogram


st.set_page_config(page_title="AMT & Audio Source Separation", layout="wide")
st.title("🎵 Chuyển đổi Âm nhạc Tự động (AMT) & Tách Nguồn Âm thanh")
st.caption("Đề tài môn Xử lý Âm thanh và Tiếng nói — Tham khảo Plumbley et al. (2002)")

tab1, tab2, tab3 = st.tabs([
    "1️⃣ Chuyển đổi Âm nhạc (AMT)",
    "2️⃣ Tách nguồn 1 kênh (NMF) + AMT",
    "3️⃣ Tách nguồn 2 kênh (ICA)",
])


def _midi_to_bytes(pm) -> bytes:
    with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as tmp:
        tmp_path = Path(tmp.name)
    pm.write(str(tmp_path))
    data = tmp_path.read_bytes()
    tmp_path.unlink(missing_ok=True)
    return data


def _audio_to_wav_bytes(y: np.ndarray, sr: int) -> bytes:
    buf = io.BytesIO()
    peak = np.max(np.abs(y))
    out = 0.9 * y / peak if peak > 1e-8 else y
    sf.write(buf, out, sr, format="WAV")
    return buf.getvalue()


with tab1:
    st.subheader("Chuyển đổi Âm thanh sang Nốt nhạc (MIDI)")
    mode = st.radio("Chế độ phân tích:", ["Monophonic (Autocorrelation + Onset + Collector)", "Polyphonic (Sparse Harmonic NMF)"], horizontal=True)

    source_opt = st.selectbox(
        "Chọn bản thu thật hoặc tải file lên:",
        ["Bản thu thật: real_trumpet.wav", "Bản thu thật: real_piano.wav", "Tải file .wav lên"],
    )
    y_in, sr_in = None, DEFAULT_SR

    if source_opt == "Tải file .wav lên":
        uploaded = st.file_uploader("Chọn file WAV", type=["wav"], key="amt_up")
        if uploaded is not None:
            y_in, sr_in = sf.read(uploaded)
            if y_in.ndim > 1:
                y_in = np.mean(y_in, axis=1)
    else:
        fname = "data/real/real_trumpet.wav" if "real_trumpet" in source_opt else "data/real/real_piano.wav"
        if Path(fname).exists():
            y_in, sr_in = load_audio(fname, sr=DEFAULT_SR)
        else:
            st.warning(f"Chưa tìm thấy `{fname}`. Hãy chạy `python run_real_experiments.py` trước.")

    if y_in is not None:
        st.audio(_audio_to_wav_bytes(y_in, sr_in), format="audio/wav")
        if st.button("Chạy Chuyển đổi (Transcribe)", key="btn_amt"):
            with st.spinner("Đang phân tích tín hiệu..."):
                if mode.startswith("Monophonic"):
                    res = transcribe_monophonic(y_in, sr=sr_in)
                else:
                    res = transcribe_polyphonic(y_in, sr=sr_in)

            notes = res["notes"]
            st.success(f"Đã nhận diện được **{len(notes)}** nốt nhạc!")

            col1, col2 = st.columns([2, 1])
            with col1:
                fig, ax = plt.subplots(figsize=(9, 4))
                for s, e, p, _ in notes:
                    ax.barh(p, e - s, left=s, height=0.7, color="#1f77b4", edgecolor="black", linewidth=0.4)
                ax.set_title("Piano-roll kết quả")
                ax.set_xlabel("Thời gian (s)")
                ax.set_ylabel("MIDI Pitch")
                ax.grid(True, alpha=0.3)
                st.pyplot(fig)
                plt.close(fig)

            with col2:
                st.write("**Danh sách nốt đầu tiên:**")
                rows = [
                    {"Bắt đầu (s)": round(s, 2), "Kết thúc (s)": round(e, 2), "Nốt": midi_to_name(p), "MIDI": p}
                    for s, e, p, _ in notes[:15]
                ]
                st.dataframe(rows, use_container_width=True)
                st.download_button(
                    "⬇️ Tải file MIDI (.mid)",
                    data=_midi_to_bytes(res["midi"]),
                    file_name="transcribed.mid",
                    mime="audio/midi",
                )


with tab2:
    st.subheader("Pipeline Kết hợp: Tách nguồn đơn kênh (NMF) → AMT")
    n_comp = st.slider("Số thành phần phổ NMF (K)", min_value=6, max_value=32, value=20, step=2)
    split_hz = st.slider("Ngưỡng tần số tách High/Low (Hz)", min_value=200, max_value=2000, value=1200, step=50)

    mix_path = Path("data/real/real_mix_mono.wav")
    uploaded_mix = st.file_uploader("Hoặc tải file hỗn hợp .wav lên", type=["wav"], key="nmf_up")

    y_mix = None
    if uploaded_mix is not None:
        y_mix, sr_mix = sf.read(uploaded_mix)
        if y_mix.ndim > 1:
            y_mix = np.mean(y_mix, axis=1)
    elif mix_path.exists():
        y_mix, sr_mix = load_audio(mix_path, sr=DEFAULT_SR)

    if y_mix is not None:
        st.write("**Âm thanh hỗn hợp đầu vào:**")
        st.audio(_audio_to_wav_bytes(y_mix, sr_mix), format="audio/wav")

        if st.button("Tách nguồn & Chuyển đổi MIDI", key="btn_nmf"):
            with st.spinner("Đang phân rã NMF và chuyển đổi MIDI..."):
                sep = separate_nmf(y_mix, sr=sr_mix, n_components=n_comp, centroid_split_hz=float(split_hz))
                amt_lead = transcribe_monophonic(sep["source_high"], sr=sr_mix)

            c1, c2 = st.columns(2)
            with c1:
                st.write("**Nguồn 1: Giai điệu chính (High / Lead)**")
                st.audio(_audio_to_wav_bytes(sep["source_high"], sr_mix), format="audio/wav")
                fig_h = plot_waveform_and_spectrogram(sep["source_high"], sr_mix, "Nguồn Lead sau tách")
                st.pyplot(fig_h)
                plt.close(fig_h)
            with c2:
                st.write("**Nguồn 2: Đệm trầm (Low / Bass)**")
                st.audio(_audio_to_wav_bytes(sep["source_low"], sr_mix), format="audio/wav")
                fig_l = plot_waveform_and_spectrogram(sep["source_low"], sr_mix, "Nguồn Bass sau tách")
                st.pyplot(fig_l)
                plt.close(fig_l)

            st.success(f"AMT trên nguồn Lead sau tách nhận diện được **{len(amt_lead['notes'])}** nốt!")
            st.download_button(
                "⬇️ Tải file MIDI nguồn Lead (.mid)",
                data=_midi_to_bytes(amt_lead["midi"]),
                file_name="separated_lead.mid",
                mime="audio/midi",
            )


with tab3:
    st.subheader("Tách mù nguồn âm thanh đa kênh (ICA)")
    mic1_p = Path("data/real/real_ica_mic1.wav")
    mic2_p = Path("data/real/real_ica_mic2.wav")
    if mic1_p.exists() and mic2_p.exists():
        x1, sr_ica = load_audio(mic1_p, sr=DEFAULT_SR)
        x2, _ = load_audio(mic2_p, sr=DEFAULT_SR)
        c1, c2 = st.columns(2)
        with c1:
            st.write("**Tín hiệu thu tại Mic 1:**")
            st.audio(_audio_to_wav_bytes(x1, sr_ica), format="audio/wav")
        with c2:
            st.write("**Tín hiệu thu tại Mic 2:**")
            st.audio(_audio_to_wav_bytes(x2, sr_ica), format="audio/wav")

        if st.button("Chạy tách nguồn ICA", key="btn_ica"):
            with st.spinner("Đang thực hiện Whitening & FastICA..."):
                res_ica = separate_ica(np.vstack([x1, x2]))
            s_est = res_ica["sources"]
            oc1, oc2 = st.columns(2)
            with oc1:
                st.write("**Nguồn tách được 1:**")
                st.audio(_audio_to_wav_bytes(s_est[0], sr_ica), format="audio/wav")
            with oc2:
                st.write("**Nguồn tách được 2:**")
                st.audio(_audio_to_wav_bytes(s_est[1], sr_ica), format="audio/wav")
    else:
        st.warning("Chưa có dữ liệu ICA. Hãy chạy `python run_experiments.py` trước.")
