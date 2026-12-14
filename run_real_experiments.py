"""
Run all experiments on REAL audio recordings in `data/real/`:
1. Monophonic AMT on real solo trumpet (`real_trumpet.wav`)
2. Polyphonic AMT on real solo piano (`real_piano.wav`)
3. 2-Channel ICA Source Separation on real Trumpet + real Speech
4. 1-Channel NMF Source Separation + AMT Pipeline on real Trumpet + real Speech
"""

import json

import matplotlib.pyplot as plt
import numpy as np

from src.amt_monophonic import transcribe_monophonic
from src.amt_polyphonic import transcribe_polyphonic
from src.collect_real_data import collect_real_audio
from src.evaluate import evaluate_separation, evaluate_transcription
from src.separation_ica import align_sources_to_reference, separate_ica
from src.separation_nmf import separate_nmf
from src.utils import (
    DEFAULT_SR,
    ensure_dir,
    load_audio,
    midi_to_name,
    plot_waveform_and_spectrogram,
    save_audio,
)


def main() -> None:
    out_dir = ensure_dir("outputs/real")
    fig_dir = ensure_dir(out_dir / "figures")
    metrics = {}

    print("[1/5] Collecting/verifying real audio files in data/real/ ...")
    paths = collect_real_audio("data/real", sr=DEFAULT_SR, max_sec=12.0)

    # ---------------------------------------------------------
    # Exp 1: Real Monophonic AMT (Solo Trumpet - Mihai Sorohan)
    # ---------------------------------------------------------
    print("[2/5] Running Exp 1: Monophonic AMT on real solo trumpet ...")
    y_trumpet, sr = load_audio(paths["trumpet"], sr=DEFAULT_SR)
    res_trumpet = transcribe_monophonic(y_trumpet, sr=sr)
    res_trumpet["midi"].write(str(out_dir / "real_trumpet_pred.mid"))

    notes_t = res_trumpet["notes"]
    pitches_t = [n[2] for n in notes_t]
    durs_t = [n[1] - n[0] for n in notes_t]
    metrics["real_monophonic_trumpet"] = {
        "num_notes": len(notes_t),
        "pitch_min_midi": int(min(pitches_t)) if pitches_t else 0,
        "pitch_max_midi": int(max(pitches_t)) if pitches_t else 0,
        "pitch_range_str": f"{midi_to_name(min(pitches_t))} - {midi_to_name(max(pitches_t))}" if pitches_t else "N/A",
        "avg_duration_s": float(np.mean(durs_t)) if durs_t else 0.0,
    }
    print("  Real Trumpet AMT:", metrics["real_monophonic_trumpet"])

    # Plot Autocorrelation of a voiced trumpet frame
    if res_trumpet["sample_acf"] is not None:
        acf = res_trumpet["sample_acf"]
        lags = np.arange(len(acf))
        fig, ax = plt.subplots(figsize=(9, 3.5))
        ax.plot(lags[:600], acf[:600], color="#1f77b4", linewidth=1.2)
        min_lag = int(sr / 1200.0)
        best_lag = min_lag + int(np.argmax(acf[min_lag:600]))
        ax.axvline(best_lag, color="#d62728", linestyle="--", label=f"Peak lag = {best_lag} mẫu (f0 ≈ {sr/best_lag:.1f} Hz)")
        ax.set_title("Hàm tự tương quan (Autocorrelation) trên bản thu Trumpet thật")
        ax.set_xlabel("Độ trễ τ (mẫu)")
        ax.set_ylabel("Hệ số tự tương quan chuẩn hóa")
        ax.legend()
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(str(fig_dir / "fig1_real_trumpet_autocorr.png"), dpi=180)
        plt.close(fig)

    # Plot 3-panel Monophonic Transcription (mirrors Fig. 3 of Plumbley et al. 2002)
    fig, axes = plt.subplots(3, 1, figsize=(11, 7), sharex=True)
    times_wav = np.arange(len(y_trumpet)) / sr
    axes[0].plot(times_wav, y_trumpet, linewidth=0.6, color="#1f77b4")
    axes[0].set_title("(a) Dạng sóng bản thu Trumpet thật (Mihai Sorohan)")
    axes[0].set_ylabel("Biên độ")
    axes[0].grid(True, alpha=0.3)

    ft = res_trumpet["frame_times"]
    f0_plot = np.where(res_trumpet["f0_hz"] > 0, res_trumpet["f0_hz"], np.nan)
    axes[1].plot(ft, f0_plot, ".", markersize=3, color="#ff7f0e")
    axes[1].set_title("(b) Đường tần số cơ bản f0 ước lượng bằng Autocorrelation")
    axes[1].set_ylabel("Tần số (Hz)")
    axes[1].grid(True, alpha=0.3)

    for s, e, p, _ in notes_t:
        axes[2].barh(p, e - s, left=s, height=0.7, color="#2ca02c", edgecolor="black", linewidth=0.4)
    axes[2].set_title("(c) Chuỗi nốt MIDI sau bộ lọc Onset & Collector")
    axes[2].set_xlabel("Thời gian (s)")
    axes[2].set_ylabel("MIDI Pitch")
    axes[2].grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(str(fig_dir / "fig2_real_trumpet_transcription.png"), dpi=180)
    plt.close(fig)

    # ---------------------------------------------------------
    # Exp 2: Real Polyphonic AMT (Solo Piano Ragtime)
    # ---------------------------------------------------------
    print("[3/5] Running Exp 2: Polyphonic AMT on real solo piano ...")
    y_piano, _ = load_audio(paths["piano"], sr=DEFAULT_SR)
    res_piano = transcribe_polyphonic(y_piano, sr=sr, l1_penalty=0.18, threshold_ratio=0.24)
    res_piano["midi"].write(str(out_dir / "real_piano_pred.mid"))

    notes_p = res_piano["notes"]
    pitches_p = [n[2] for n in notes_p]
    metrics["real_polyphonic_piano"] = {
        "num_notes": len(notes_p),
        "pitch_min_midi": int(min(pitches_p)) if pitches_p else 0,
        "pitch_max_midi": int(max(pitches_p)) if pitches_p else 0,
        "pitch_range_str": f"{midi_to_name(min(pitches_p))} - {midi_to_name(max(pitches_p))}" if pitches_p else "N/A",
    }
    print("  Real Piano AMT:", metrics["real_polyphonic_piano"])

    fig, ax = plt.subplots(figsize=(10, 4.5))
    H_norm = res_piano["H"] / (np.max(res_piano["H"]) + 1e-12)
    im = ax.imshow(
        H_norm,
        aspect="auto",
        origin="lower",
        cmap="hot_r",
        extent=[0, res_piano["frame_times"][-1], res_piano["pitches"][0], res_piano["pitches"][-1]],
    )
    ax.set_title("Ma trận kích hoạt thưa H (Sparse Coding Piano-roll) trên bản thu Piano thật")
    ax.set_xlabel("Thời gian (s)")
    ax.set_ylabel("MIDI Pitch")
    fig.colorbar(im, ax=ax, label="Cường độ chuẩn hóa")
    fig.tight_layout()
    fig.savefig(str(fig_dir / "fig3_real_piano_sparse_H.png"), dpi=180)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(10, 4.2))
    for s, e, p, _ in notes_p:
        ax.barh(p, e - s, left=s, height=0.75, color="#d62728", alpha=0.85, edgecolor="black", linewidth=0.3)
    ax.set_title("Piano-roll MIDI dự đoán trên bản thu Piano thật (Pistachio Ragtime)")
    ax.set_xlabel("Thời gian (s)")
    ax.set_ylabel("MIDI Pitch")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(str(fig_dir / "fig4_real_piano_pianoroll.png"), dpi=180)
    plt.close(fig)

    # ---------------------------------------------------------
    # Exp 3: 2-Channel ICA on Real Brahms + Real Speech 2
    # ---------------------------------------------------------
    print("[4/5] Running Exp 3: 2-Channel ICA on real Brahms + real Speech 2 ...")
    s1, _ = load_audio(paths["ica_src1"], sr=DEFAULT_SR)
    s2, _ = load_audio(paths["ica_src2"], sr=DEFAULT_SR)
    x1, _ = load_audio(paths["ica_mic1"], sr=DEFAULT_SR)
    x2, _ = load_audio(paths["ica_mic2"], sr=DEFAULT_SR)

    ref_ica = np.vstack([s1, s2])
    res_ica = separate_ica(np.vstack([x1, x2]))
    aligned_ica = align_sources_to_reference(res_ica["sources"], ref_ica)

    save_audio(out_dir / "real_ica_sep_brahms.wav", aligned_ica[0], sr=sr, normalize=False)
    save_audio(out_dir / "real_ica_sep_speech2.wav", aligned_ica[1], sr=sr, normalize=False)
    metrics["real_ica_separation"] = evaluate_separation(ref_ica, aligned_ica)
    print("  Real ICA Separation:", metrics["real_ica_separation"])

    step = max(1, len(x1) // 4000)
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
    axes[0].scatter(x1[::step], x2[::step], s=3, alpha=0.4, color="#1f77b4")
    axes[0].set_title("(a) Hỗn hợp thật (Mic 1 vs Mic 2)")
    axes[0].set_xlabel("x1(t)")
    axes[0].set_ylabel("x2(t)")
    axes[0].grid(True, alpha=0.3)

    Z = res_ica["whitened"]
    axes[1].scatter(Z[0, ::step], Z[1, ::step], s=3, alpha=0.4, color="#ff7f0e")
    axes[1].set_title("(b) Sau bước Whitening")
    axes[1].set_xlabel("z1(t)")
    axes[1].set_ylabel("z2(t)")
    axes[1].grid(True, alpha=0.3)

    axes[2].scatter(aligned_ica[0, ::step], aligned_ica[1, ::step], s=3, alpha=0.4, color="#2ca02c")
    axes[2].set_title("(c) Sau khi tách ICA")
    axes[2].set_xlabel("s1_est(t)")
    axes[2].set_ylabel("s2_est(t)")
    axes[2].grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(str(fig_dir / "fig5_real_ica_stages.png"), dpi=180)
    plt.close(fig)

    # ---------------------------------------------------------
    # Exp 4: 1-Channel NMF + AMT Pipeline on Real Mix (Drese2 Trumpet + Speech 1)
    # ---------------------------------------------------------
    print("[5/5] Running Exp 4: 1-Channel NMF + AMT on real Drese2 Trumpet + Speech 1 ...")
    y_drese2, _ = load_audio(paths["nmf_src1"], sr=DEFAULT_SR)
    y_speech1, _ = load_audio(paths["nmf_src2"], sr=DEFAULT_SR)
    y_mix_mono, _ = load_audio(paths["mix_mono"], sr=DEFAULT_SR)

    ref_nmf = np.vstack([y_drese2, y_speech1])
    res_nmf = separate_nmf(y_mix_mono, sr=sr, n_components=20, centroid_split_hz=1200.0)
    est_high = res_nmf["source_high"]
    est_low = res_nmf["source_low"]
    save_audio(out_dir / "real_nmf_sep_high.wav", est_high, sr=sr, normalize=False)
    save_audio(out_dir / "real_nmf_sep_low.wav", est_low, sr=sr, normalize=False)

    metrics["real_nmf_separation"] = evaluate_separation(ref_nmf, np.vstack([est_high, est_low]))
    print("  Real NMF Separation:", metrics["real_nmf_separation"])

    # Clean AMT reference on Drese2 Trumpet
    res_drese2_clean = transcribe_monophonic(y_drese2, sr=sr)
    gt_drese2_ref = [(n[0], n[1], n[2]) for n in res_drese2_clean["notes"]]
    res_amt_before = transcribe_monophonic(y_mix_mono, sr=sr)
    perm = metrics["real_nmf_separation"]["permutation"]
    est_trumpet = est_high if perm[0] == 0 else est_low
    res_amt_after = transcribe_monophonic(est_trumpet, sr=sr)

    metrics["real_amt_before_sep"] = evaluate_transcription(gt_drese2_ref, res_amt_before["notes"], onset_tolerance=0.08)
    metrics["real_amt_after_sep"] = evaluate_transcription(gt_drese2_ref, res_amt_after["notes"], onset_tolerance=0.08)
    print("  Real AMT BEFORE NMF sep:", metrics["real_amt_before_sep"])
    print("  Real AMT AFTER  NMF sep:", metrics["real_amt_after_sep"])

    fig1 = plot_waveform_and_spectrogram(
        y_mix_mono, sr, "Hỗn hợp thật 1 kênh (Drese2 Trumpet + Speech 1)", save_path=fig_dir / "fig6_real_nmf_mix_spec.png"
    )
    plt.close(fig1)
    fig2 = plot_waveform_and_spectrogram(
        est_trumpet, sr, "Nguồn Drese2 Trumpet sau khi tách NMF", save_path=fig_dir / "fig7_real_nmf_sep_trumpet_spec.png"
    )
    plt.close(fig2)

    with open(out_dir / "real_metrics_summary.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)

    print("\nAll REAL audio experiments completed! Saved to outputs/real/real_metrics_summary.json")


if __name__ == "__main__":
    main()
