"""
End-to-end experiment runner for:
1. Monophonic AMT (Autocorrelation + HFC Onset + Collector)
2. Polyphonic AMT (Sparse Harmonic NMF)
3. 2-Channel Blind Source Separation (ICA)
4. Combined Pipeline: 1-Channel NMF Source Separation -> Monophonic AMT (Before vs After comparison)

Saves all audio outputs, MIDI files, high-res figures, and JSON metrics to `outputs/`.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from src.amt_monophonic import transcribe_monophonic
from src.amt_polyphonic import transcribe_polyphonic
from src.evaluate import evaluate_separation, evaluate_transcription
from src.generate_data import generate_all_datasets
from src.separation_ica import align_sources_to_reference, separate_ica
from src.separation_nmf import separate_nmf
from src.utils import (
    DEFAULT_SR,
    ensure_dir,
    load_audio,
    plot_piano_roll_comparison,
    plot_waveform_and_spectrogram,
    read_midi_notes,
    save_audio,
)


def main() -> None:
    out_dir = ensure_dir("outputs")
    fig_dir = ensure_dir(out_dir / "figures")
    metrics = {}

    print("[1/5] Generating benchmark datasets in data/ ...")
    paths = generate_all_datasets("data", sr=DEFAULT_SR)

    # ---------------------------------------------------------
    # Experiment 1: Monophonic AMT
    # ---------------------------------------------------------
    print("[2/5] Running Experiment 1: Monophonic AMT ...")
    y_mono, sr = load_audio(paths["mono_wav"], sr=DEFAULT_SR)
    gt_mono = read_midi_notes(paths["mono_mid"])
    res_mono = transcribe_monophonic(y_mono, sr=sr)
    res_mono["midi"].write(str(out_dir / "pred_mono.mid"))
    metrics["monophonic_amt"] = evaluate_transcription(gt_mono, res_mono["notes"])
    print("  Monophonic AMT metrics:", metrics["monophonic_amt"])

    # Plot Autocorrelation curve (like Fig. 2 in Plumbley et al. 2002)
    if res_mono["sample_acf"] is not None:
        acf = res_mono["sample_acf"]
        lags = np.arange(len(acf))
        fig, ax = plt.subplots(figsize=(9, 3.5))
        ax.plot(lags[:600], acf[:600], color="#1f77b4", linewidth=1.2)
        min_lag = int(sr / 1200.0)
        best_lag = min_lag + int(np.argmax(acf[min_lag:600]))
        ax.axvline(best_lag, color="#d62728", linestyle="--", label=f"Peak lag = {best_lag} mẫu (f0 ≈ {sr/best_lag:.1f} Hz)")
        ax.set_title("Hàm tự tương quan (Autocorrelation) của 1 frame có cao độ")
        ax.set_xlabel("Độ trễ τ (mẫu)")
        ax.set_ylabel("Hệ số tự tương quan chuẩn hóa")
        ax.legend()
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(str(fig_dir / "fig1_monophonic_autocorr.png"), dpi=180)
        plt.close(fig)

    fig = plot_piano_roll_comparison(
        gt_mono,
        [(n[0], n[1], n[2]) for n in res_mono["notes"]],
        title="Monophonic AMT (Autocorrelation + Onset + Collector)",
        save_path=fig_dir / "fig2_monophonic_pianoroll.png",
    )
    plt.close(fig)

    # ---------------------------------------------------------
    # Experiment 2: Polyphonic AMT (Sparse Harmonic NMF)
    # ---------------------------------------------------------
    print("[3/5] Running Experiment 2: Polyphonic AMT ...")
    y_poly, sr = load_audio(paths["poly_wav"], sr=DEFAULT_SR)
    gt_poly = read_midi_notes(paths["poly_mid"])
    res_poly = transcribe_polyphonic(y_poly, sr=sr)
    res_poly["midi"].write(str(out_dir / "pred_poly.mid"))
    metrics["polyphonic_amt"] = evaluate_transcription(gt_poly, res_poly["notes"])
    print("  Polyphonic AMT metrics:", metrics["polyphonic_amt"])

    # Plot Sparse Activation Matrix H (like Fig. 13b in Plumbley et al. 2002)
    fig, ax = plt.subplots(figsize=(10, 4.5))
    H_norm = res_poly["H"] / (np.max(res_poly["H"]) + 1e-12)
    im = ax.imshow(
        H_norm,
        aspect="auto",
        origin="lower",
        cmap="hot_r",
        extent=[0, res_poly["frame_times"][-1], res_poly["pitches"][0], res_poly["pitches"][-1]],
    )
    ax.set_title("Ma trận kích hoạt thưa H (Sparse Coding Piano-roll) - Polyphonic AMT")
    ax.set_xlabel("Thời gian (s)")
    ax.set_ylabel("MIDI Pitch")
    fig.colorbar(im, ax=ax, label="Cường độ kích hoạt chuẩn hóa")
    fig.tight_layout()
    fig.savefig(str(fig_dir / "fig3_polyphonic_sparse_H.png"), dpi=180)
    plt.close(fig)

    fig = plot_piano_roll_comparison(
        gt_poly,
        [(n[0], n[1], n[2]) for n in res_poly["notes"]],
        title="Polyphonic AMT (Sparse Harmonic NMF)",
        save_path=fig_dir / "fig4_polyphonic_pianoroll.png",
    )
    plt.close(fig)

    # ---------------------------------------------------------
    # Experiment 3: 2-Channel ICA Source Separation
    # ---------------------------------------------------------
    print("[4/5] Running Experiment 3: 2-Channel ICA Source Separation ...")
    s1, _ = load_audio(paths["src1_wav"], sr=DEFAULT_SR)
    s2, _ = load_audio(paths["src2_wav"], sr=DEFAULT_SR)
    x1, _ = load_audio(paths["ica_mic1_wav"], sr=DEFAULT_SR)
    x2, _ = load_audio(paths["ica_mic2_wav"], sr=DEFAULT_SR)

    mixtures = np.vstack([x1, x2])
    ref_sources = np.vstack([s1, s2])
    res_ica = separate_ica(mixtures)
    aligned_ica = align_sources_to_reference(res_ica["sources"], ref_sources)

    save_audio(out_dir / "ica_sep_src1.wav", aligned_ica[0], sr=sr, normalize=False)
    save_audio(out_dir / "ica_sep_src2.wav", aligned_ica[1], sr=sr, normalize=False)
    metrics["ica_separation"] = evaluate_separation(ref_sources, aligned_ica)
    print("  ICA Separation metrics:", metrics["ica_separation"])

    # Scatter plot of Mixed -> Whitened -> ICA Separated (like Fig. 10 in Plumbley et al. 2002)
    step = max(1, len(x1) // 4000)
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
    axes[0].scatter(x1[::step], x2[::step], s=3, alpha=0.4, color="#1f77b4")
    axes[0].set_title("(a) Tín hiệu trộn (Mic 1 vs Mic 2)")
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
    fig.savefig(str(fig_dir / "fig5_ica_stages.png"), dpi=180)
    plt.close(fig)

    # ---------------------------------------------------------
    # Experiment 4: Combined Pipeline (1-Ch NMF Separation -> AMT)
    # ---------------------------------------------------------
    print("[5/5] Running Experiment 4: Combined Pipeline (NMF Separation -> AMT) ...")
    y_mix_mono, _ = load_audio(paths["mix_mono_wav"], sr=DEFAULT_SR)

    # Baseline: Monophonic AMT directly on the raw mixture (before separation)
    res_amt_before = transcribe_monophonic(y_mix_mono, sr=sr)
    res_amt_before["midi"].write(str(out_dir / "pred_mix_before_sep.mid"))
    metrics["amt_on_raw_mixture"] = evaluate_transcription(gt_mono, res_amt_before["notes"])

    # Separate 1-channel mixture via NMF
    res_nmf = separate_nmf(y_mix_mono, sr=sr, n_components=16, centroid_split_hz=240.0)
    est_lead = res_nmf["source_high"]
    est_bass = res_nmf["source_low"]
    save_audio(out_dir / "nmf_sep_lead.wav", est_lead, sr=sr, normalize=False)
    save_audio(out_dir / "nmf_sep_bass.wav", est_bass, sr=sr, normalize=False)

    est_nmf_stack = np.vstack([est_lead, est_bass])
    metrics["nmf_separation"] = evaluate_separation(ref_sources, est_nmf_stack)

    # Run Monophonic AMT on the separated Lead track (after separation)
    res_amt_after = transcribe_monophonic(est_lead, sr=sr)
    res_amt_after["midi"].write(str(out_dir / "pred_lead_after_sep.mid"))
    metrics["amt_after_nmf_separation"] = evaluate_transcription(gt_mono, res_amt_after["notes"])

    print("  NMF Separation metrics:", metrics["nmf_separation"])
    print("  AMT BEFORE separation:", metrics["amt_on_raw_mixture"])
    print("  AMT AFTER  separation:", metrics["amt_after_nmf_separation"])

    # Plot spectrograms of Mix vs Separated Lead
    fig1 = plot_waveform_and_spectrogram(
        y_mix_mono, sr, "Hỗn hợp đơn kênh (Lead + Bass)", save_path=fig_dir / "fig6_nmf_mix_spec.png"
    )
    plt.close(fig1)
    fig2 = plot_waveform_and_spectrogram(
        est_lead, sr, "Nguồn Lead sau khi tách NMF", save_path=fig_dir / "fig7_nmf_sep_lead_spec.png"
    )
    plt.close(fig2)

    with open(out_dir / "metrics_summary.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)

    print("\nAll experiments completed! Metrics saved to outputs/metrics_summary.json")


if __name__ == "__main__":
    main()
