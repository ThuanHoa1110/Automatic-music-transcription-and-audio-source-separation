"""Streamlit demo for automatic music transcription and source separation."""

import io
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import soundfile as sf
import streamlit as st

from src.amt_monophonic import transcribe_monophonic
from src.amt_polyphonic import transcribe_polyphonic
from src.collect_real_data import collect_real_audio
from src.separation_ica import separate_ica
from src.separation_nmf import separate_nmf
from src.utils import DEFAULT_SR, load_audio, midi_to_name, plot_waveform_and_spectrogram


PROJECT_ROOT = Path(__file__).resolve().parent
REAL_DATA_DIR = PROJECT_ROOT / "data" / "real"
MONOPHONIC_TRACKS = {
    "Trumpet — solo đơn âm": "real_mono_1_trumpet.wav",
    "Robin — tiếng chim huýt sáo": "real_mono_2_robin.wav",
}
POLYPHONIC_TRACKS = {
    "Piano — Pistachio Ice Cream Ragtime": "real_poly_1_piano.wav",
    "Nutcracker — Tchaikovsky": "real_poly_2_nutcracker.wav",
    "Vibe Ace — Kevin MacLeod": "real_poly_3_vibeace.wav",
}
NMF_MIXTURES = {
    "Trumpet Drese2 + giọng nói Libri1 (mô phỏng)": "real_nmf_p1_mix_mono.wav",
    "Sweetwaltz + Fishin (mô phỏng)": "real_nmf_p2_mix_mono.wav",
}
ICA_PAIRS = {
    "Brahms + Libri2 (mô phỏng)": (
        "real_ica_p1_mic1.wav",
        "real_ica_p1_mic2.wav",
    ),
    "Choice + Libri3 (mô phỏng)": (
        "real_ica_p2_mic1.wav",
        "real_ica_p2_mic2.wav",
    ),
    "Drese + Snare (mô phỏng)": (
        "real_ica_p3_mic1.wav",
        "real_ica_p3_mic2.wav",
    ),
}


def _midi_to_bytes(pm) -> bytes:
    """Serialize PrettyMIDI using a temporary file and always clean it up."""
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".mid", delete=False) as tmp:
            tmp_path = Path(tmp.name)
        pm.write(str(tmp_path))
        return tmp_path.read_bytes()
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)


def _audio_to_wav_bytes(y: np.ndarray, sr: int) -> bytes:
    audio = np.asarray(y, dtype=np.float64)
    audio = np.nan_to_num(audio, copy=False)
    peak = float(np.max(np.abs(audio))) if audio.size else 0.0
    out = 0.9 * audio / peak if peak > 1e-8 else audio
    buf = io.BytesIO()
    sf.write(buf, out, sr, format="WAV")
    return buf.getvalue()


def _read_uploaded_audio(uploaded) -> tuple[np.ndarray, int]:
    audio, sample_rate = sf.read(uploaded, dtype="float64", always_2d=False)
    if audio.ndim == 2:
        audio = np.mean(audio, axis=1)
    if audio.ndim != 1 or audio.size == 0:
        raise ValueError("Tệp WAV không chứa tín hiệu âm thanh hợp lệ.")
    return np.nan_to_num(audio), int(sample_rate)


def _load_demo_audio(filename: str) -> tuple[np.ndarray, int] | None:
    path = REAL_DATA_DIR / filename
    if not path.is_file():
        return None
    return load_audio(path, sr=DEFAULT_SR)


@st.cache_resource(show_spinner=False)
def _prepare_sample_data():
    """Fetch and cache the demo clips, then build the simulated mixtures."""
    return collect_real_audio(REAL_DATA_DIR, sr=DEFAULT_SR, max_sec=12.0)


def _show_data_setup_hint(key: str) -> None:
    st.info(
        "Chưa có bộ dữ liệu mẫu trong `data/real/`. Tạo bộ mẫu một lần để dùng các track "
        "AMT, hỗn hợp NMF và cặp ICA có sẵn."
    )
    if st.button("Tạo bộ dữ liệu mẫu", key=key):
        try:
            with st.spinner("Đang tải và chuẩn bị các ví dụ âm thanh; lần đầu có thể mất vài phút..."):
                _prepare_sample_data()
        except Exception as exc:
            st.error(f"Không chuẩn bị được bộ dữ liệu mẫu: {exc}")
        else:
            st.rerun()


def _show_piano_roll(notes, title: str = "Piano-roll kết quả") -> None:
    fig, ax = plt.subplots(figsize=(9, 4))
    for start, end, pitch, _ in notes:
        ax.barh(
            pitch,
            end - start,
            left=start,
            height=0.7,
            color="#1f77b4",
            edgecolor="black",
            linewidth=0.4,
        )
    ax.set_title(title)
    ax.set_xlabel("Thời gian (s)")
    ax.set_ylabel("Cao độ MIDI")
    ax.grid(True, alpha=0.3)
    st.pyplot(fig)
    plt.close(fig)


st.set_page_config(page_title="AMT & Tách nguồn âm thanh", page_icon="🎵", layout="wide")
st.title("🎵 Chuyển đổi Âm nhạc Tự động (AMT) & Tách nguồn âm thanh")
st.caption(
    "Đồ án Xử lý Âm thanh và Tiếng nói — tham khảo Plumbley et al. (2002). "
    "Các cặp trộn trong bộ demo được tạo bằng mô hình trộn số, không phải bản thu tại nhiều micro."
)
with st.expander("Nguồn âm thanh và thông tin ghi công"):
    st.markdown(
        "Các đoạn mẫu được lấy từ bộ [librosa example recordings] "
        "(https://librosa.org/doc/latest/recordings.html). Trang nguồn liên kết tới thông tin "
        "tác giả và giấy phép riêng cho từng bản ghi; các tệp được tải và chuyển đổi sang mono "
        "22.05 kHz để phục vụ demo."
    )

tab_amt, tab_nmf, tab_ica = st.tabs(
    [
        "1. Chuyển âm thanh thành MIDI",
        "2. NMF một kênh + AMT",
        "3. ICA hai kênh",
    ]
)


with tab_amt:
    st.subheader("Chuyển âm thanh thành nốt MIDI")
    mode = st.radio(
        "Chế độ phân tích",
        ["Đơn âm (Monophonic)", "Đa âm (Polyphonic)"],
        horizontal=True,
        key="amt_mode",
    )
    tracks = MONOPHONIC_TRACKS if mode.startswith("Đơn âm") else POLYPHONIC_TRACKS
    mode_suffix = "mono" if mode.startswith("Đơn âm") else "poly"
    track_labels = list(tracks)
    source_options = [*track_labels, "Tải tệp WAV lên"]
    source_choice = st.selectbox(
        "Nguồn âm thanh", source_options, key=f"amt_source_{mode_suffix}"
    )

    y_in, sr_in = None, DEFAULT_SR
    if source_choice == "Tải tệp WAV lên":
        uploaded = st.file_uploader(
            "Chọn tệp WAV", type=["wav"], key=f"amt_upload_{mode_suffix}"
        )
        if uploaded is not None:
            try:
                y_in, sr_in = _read_uploaded_audio(uploaded)
            except (RuntimeError, ValueError, sf.SoundFileError) as exc:
                st.error(f"Không đọc được tệp WAV: {exc}")
    else:
        loaded = _load_demo_audio(tracks[source_choice])
        if loaded is None:
            _show_data_setup_hint("prepare_amt_data")
        else:
            y_in, sr_in = loaded

    if y_in is not None:
        st.audio(_audio_to_wav_bytes(y_in, sr_in), format="audio/wav")
        if st.button("Chạy nhận diện nốt", key=f"run_amt_{mode_suffix}"):
            with st.spinner("Đang phân tích tín hiệu..."):
                if mode.startswith("Đơn âm"):
                    result = transcribe_monophonic(y_in, sr=sr_in)
                else:
                    result = transcribe_polyphonic(y_in, sr=sr_in)

            notes = result["notes"]
            st.success(f"Đã nhận diện {len(notes)} nốt.")
            col_roll, col_notes = st.columns([2, 1])
            with col_roll:
                _show_piano_roll(notes)
            with col_notes:
                st.write("**Các nốt đầu tiên**")
                rows = [
                    {
                        "Bắt đầu (s)": round(start, 2),
                        "Kết thúc (s)": round(end, 2),
                        "Tên nốt": midi_to_name(pitch),
                        "MIDI": pitch,
                    }
                    for start, end, pitch, _ in notes[:15]
                ]
                if rows:
                    st.dataframe(rows, use_container_width=True, hide_index=True)
                else:
                    st.caption("Không tìm thấy nốt nào với cấu hình hiện tại.")
            st.download_button(
                "Tải MIDI",
                data=_midi_to_bytes(result["midi"]),
                file_name="transcribed.mid",
                mime="audio/midi",
                key=f"download_amt_midi_{mode_suffix}",
            )


with tab_nmf:
    st.subheader("Tách nhóm phổ bằng NMF, sau đó nhận diện AMT")
    st.caption(
        "NMF gom các thành phần phổ thành nhóm tần số cao và thấp. Hai nhóm này không nhất thiết "
        "tương ứng chính xác với hai nhạc cụ hoặc hai người nói."
    )
    n_components = st.slider(
        "Số thành phần phổ NMF (K)", min_value=6, max_value=32, value=20, step=2
    )
    split_hz = st.slider(
        "Ngưỡng phân nhóm phổ (Hz)", min_value=200, max_value=2000, value=1200, step=50
    )
    mixture_choice = st.selectbox(
        "Hỗn hợp mẫu",
        [*NMF_MIXTURES, "Tải tệp WAV lên"],
        key="nmf_source",
    )

    y_mix, sr_mix = None, DEFAULT_SR
    if mixture_choice == "Tải tệp WAV lên":
        uploaded_mix = st.file_uploader("Chọn tệp WAV hỗn hợp", type=["wav"], key="nmf_upload")
        if uploaded_mix is not None:
            try:
                y_mix, sr_mix = _read_uploaded_audio(uploaded_mix)
            except (RuntimeError, ValueError, sf.SoundFileError) as exc:
                st.error(f"Không đọc được tệp WAV: {exc}")
    else:
        loaded_mix = _load_demo_audio(NMF_MIXTURES[mixture_choice])
        if loaded_mix is None:
            _show_data_setup_hint("prepare_nmf_data")
        else:
            y_mix, sr_mix = loaded_mix

    if y_mix is not None:
        st.audio(_audio_to_wav_bytes(y_mix, sr_mix), format="audio/wav")
        if st.button("Tách nhóm phổ và nhận diện MIDI", key="run_nmf"):
            with st.spinner("Đang phân rã NMF và chạy AMT trên nhóm phổ cao..."):
                separated = separate_nmf(
                    y_mix,
                    sr=sr_mix,
                    n_components=n_components,
                    centroid_split_hz=float(split_hz),
                )
                amt_result = transcribe_monophonic(separated["source_high"], sr=sr_mix)

            col_high, col_low = st.columns(2)
            with col_high:
                st.write("**Nhóm phổ cao**")
                st.audio(_audio_to_wav_bytes(separated["source_high"], sr_mix), format="audio/wav")
                fig_high = plot_waveform_and_spectrogram(
                    separated["source_high"], sr_mix, "Nhóm phổ cao sau NMF"
                )
                st.pyplot(fig_high)
                plt.close(fig_high)
            with col_low:
                st.write("**Nhóm phổ thấp**")
                st.audio(_audio_to_wav_bytes(separated["source_low"], sr_mix), format="audio/wav")
                fig_low = plot_waveform_and_spectrogram(
                    separated["source_low"], sr_mix, "Nhóm phổ thấp sau NMF"
                )
                st.pyplot(fig_low)
                plt.close(fig_low)

            st.success(f"AMT nhận diện {len(amt_result['notes'])} nốt trên nhóm phổ cao.")
            st.download_button(
                "Tải MIDI của nhóm phổ cao",
                data=_midi_to_bytes(amt_result["midi"]),
                file_name="nmf_high_group.mid",
                mime="audio/midi",
                key="download_nmf_midi",
            )


with tab_ica:
    st.subheader("Tách mù nguồn bằng ICA hai kênh")
    st.caption(
        "Các kênh mẫu được tạo từ hai đoạn nguồn bằng ma trận trộn tuyến tính tức thời. "
        "Đây là mô phỏng có nguồn tham chiếu, không phải thu âm tại hai micro trong phòng."
    )
    pair_choice = st.selectbox("Cặp nguồn mô phỏng", list(ICA_PAIRS), key="ica_pair")
    mic1_name, mic2_name = ICA_PAIRS[pair_choice]
    loaded_mic1 = _load_demo_audio(mic1_name)
    loaded_mic2 = _load_demo_audio(mic2_name)

    if loaded_mic1 is None or loaded_mic2 is None:
        _show_data_setup_hint("prepare_ica_data")
    else:
        x1, sr_ica = loaded_mic1
        x2, sr_ica_2 = loaded_mic2
        if sr_ica != sr_ica_2:
            st.error("Hai kênh có tần số lấy mẫu khác nhau; không thể chạy ICA cùng lúc.")
        else:
            n_samples = min(len(x1), len(x2))
            if n_samples == 0:
                st.error("Một trong hai kênh không có mẫu âm thanh.")
            else:
                x1, x2 = x1[:n_samples], x2[:n_samples]
                col_mic1, col_mic2 = st.columns(2)
                with col_mic1:
                    st.write("**Kênh 1**")
                    st.audio(_audio_to_wav_bytes(x1, sr_ica), format="audio/wav")
                with col_mic2:
                    st.write("**Kênh 2**")
                    st.audio(_audio_to_wav_bytes(x2, sr_ica), format="audio/wav")

                if st.button("Chạy tách nguồn ICA", key="run_ica"):
                    with st.spinner("Đang chạy FastICA..."):
                        result_ica = separate_ica(np.vstack([x1, x2]))
                    sources = result_ica["sources"]
                    col_source1, col_source2 = st.columns(2)
                    with col_source1:
                        st.write("**Nguồn ước lượng 1**")
                        st.audio(_audio_to_wav_bytes(sources[0], sr_ica), format="audio/wav")
                    with col_source2:
                        st.write("**Nguồn ước lượng 2**")
                        st.audio(_audio_to_wav_bytes(sources[1], sr_ica), format="audio/wav")
