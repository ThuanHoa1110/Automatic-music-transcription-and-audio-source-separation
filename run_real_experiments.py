"""
Run multi-sample experiments on 15 COMPLETELY DISTINCT REAL audio recordings in `data/real/`:
- Exp 1: Monophonic AMT on 2 real monophonic tracks (trumpet, robin)
- Exp 2: Polyphonic AMT on 3 real polyphonic tracks (piano ragtime, nutcracker, vibeace)
- Exp 3: 2-Channel ICA Separation on 3 distinct real pairs (brahms+libri2, choice+libri3, drese+snare)
- Exp 4: 1-Channel NMF Separation + AMT Pipeline on 2 distinct real pairs (drese2+libri1, sweetwaltz+fishin)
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

    print("[1/5] Collecting 15 distinct real audio tracks in data/real/ ...")
    data = collect_real_audio("data/real", sr=DEFAULT_SR, max_sec=12.0)

    # ---------------------------------------------------------
    # Exp 1: Monophonic AMT (2 real tracks)
    # ---------------------------------------------------------
    print("[2/5] Running Exp 1: Monophonic AMT on 2 real tracks ...")
    mono_results = []
    for idx, wav_path in enumerate(data["mono"], start=1):
        y, sr = load_audio(wav_path, sr=DEFAULT_SR)
        fmax = 3000.0 if "robin" in wav_path.name else 1200.0
        res = transcribe_monophonic(y, sr=sr, fmax=fmax)
        res["midi"].write(str(out_dir / f"{wav_path.stem}_pred.mid"))
        notes = res["notes"]
        pitches = [n[2] for n in notes]
        durs = [n[1] - n[0] for n in notes]
        info = {
            "track": wav_path.name,
            "num_notes": len(notes),
            "pitch_range_str": f"{midi_to_name(min(pitches))} - {midi_to_name(max(pitches))}" if pitches else "N/A",
            "avg_duration_s": float(np.mean(durs)) if durs else 0.0,
        }
        mono_results.append(info)
        print(f"  {wav_path.name}: {info}")

        # Save figures for the primary trumpet track
        if idx == 1:
            if res["sample_acf"] is not None:
                acf = res["sample_acf"]
                lags = np.arange(len(acf))
                fig, ax = plt.subplots(figsize=(9, 3.5))
                ax.plot(lags[:600], acf[:600], color="#1f77b4", linewidth=1.2)
                min_lag = int(sr / fmax)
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

            fig, axes = plt.subplots(3, 1, figsize=(11, 7), sharex=True)
            times_wav = np.arange(len(y)) / sr
            axes[0].plot(times_wav, y, linewidth=0.6, color="#1f77b4")
            axes[0].set_title("(a) Dạng sóng bản thu Trumpet thật (Mihai Sorohan)")
            axes[0].set_ylabel("Biên độ")
            axes[0].grid(True, alpha=0.3)

            ft = res["frame_times"]
            f0_plot = np.where(res["f0_hz"] > 0, res["f0_hz"], np.nan)
            axes[1].plot(ft, f0_plot, ".", markersize=3, color="#ff7f0e")
            axes[1].set_title("(b) Đường tần số cơ bản f0 ước lượng bằng Autocorrelation")
            axes[1].set_ylabel("Tần số (Hz)")
            axes[1].grid(True, alpha=0.3)

            for s, e, p, _ in notes:
                axes[2].barh(p, e - s, left=s, height=0.7, color="#2ca02c", edgecolor="black", linewidth=0.4)
            axes[2].set_title("(c) Chuỗi nốt MIDI sau bộ lọc Onset & Collector")
            axes[2].set_xlabel("Thời gian (s)")
            axes[2].set_ylabel("MIDI Pitch")
            axes[2].grid(True, alpha=0.3)

            fig.tight_layout()
            fig.savefig(str(fig_dir / "fig2_real_trumpet_transcription.png"), dpi=180)
            plt.close(fig)

    metrics["real_monophonic_list"] = mono_results
    metrics["real_monophonic_trumpet"] = mono_results[0]

    # ---------------------------------------------------------
    # Exp 2: Polyphonic AMT (3 real tracks)
    # ---------------------------------------------------------
    print("[3/5] Running Exp 2: Polyphonic AMT on 3 real tracks ...")
    poly_results = []
    for idx, wav_path in enumerate(data["poly"], start=1):
        y, sr = load_audio(wav_path, sr=DEFAULT_SR)
        res = transcribe_polyphonic(y, sr=sr, l1_penalty=0.18, threshold_ratio=0.24)
        res["midi"].write(str(out_dir / f"{wav_path.stem}_pred.mid"))
        notes = res["notes"]
        pitches = [n[2] for n in notes]
        info = {
            "track": wav_path.name,
            "num_notes": len(notes),
            "pitch_range_str": f"{midi_to_name(min(pitches))} - {midi_to_name(max(pitches))}" if pitches else "N/A",
        }
        poly_results.append(info)
        print(f"  {wav_path.name}: {info}")

        if idx == 1:
            fig, ax = plt.subplots(figsize=(10, 4.5))
            H_norm = res["H"] / (np.max(res["H"]) + 1e-12)
            im = ax.imshow(
                H_norm,
                aspect="auto",
                origin="lower",
                cmap="hot_r",
                extent=[0, res["frame_times"][-1], res["pitches"][0], res["pitches"][-1]],
            )
            ax.set_title("Ma trận kích hoạt thưa H (Sparse Coding Piano-roll) trên bản thu Piano thật")
            ax.set_xlabel("Thời gian (s)")
            ax.set_ylabel("MIDI Pitch")
            fig.colorbar(im, ax=ax, label="Cường độ chuẩn hóa")
            fig.tight_layout()
            fig.savefig(str(fig_dir / "fig3_real_piano_sparse_H.png"), dpi=180)
            plt.close(fig)

            fig, ax = plt.subplots(figsize=(10, 4.2))
            for s, e, p, _ in notes:
                ax.barh(p, e - s, left=s, height=0.75, color="#d62728", alpha=0.85, edgecolor="black", linewidth=0.3)
            ax.set_title("Piano-roll MIDI dự đoán trên bản thu Piano thật (Pistachio Ragtime)")
            ax.set_xlabel("Thời gian (s)")
            ax.set_ylabel("MIDI Pitch")
            ax.grid(True, alpha=0.3)
            fig.tight_layout()
            fig.savefig(str(fig_dir / "fig4_real_piano_pianoroll.png"), dpi=180)
            plt.close(fig)

    metrics["real_polyphonic_list"] = poly_results
    metrics["real_polyphonic_piano"] = poly_results[0]

    # ---------------------------------------------------------
    # Exp 3: 2-Channel ICA on 3 distinct real pairs
    # ---------------------------------------------------------
    print("[4/5] Running Exp 3: 2-Channel ICA on 3 distinct real pairs ...")
    ica_results = []
    for idx, pair in enumerate(data["ica_pairs"], start=1):
        s1, sr = load_audio(pair["src1"], sr=DEFAULT_SR)
        s2, _ = load_audio(pair["src2"], sr=DEFAULT_SR)
        x1, _ = load_audio(pair["mic1"], sr=DEFAULT_SR)
        x2, _ = load_audio(pair["mic2"], sr=DEFAULT_SR)

        ref = np.vstack([s1, s2])
        res_ica = separate_ica(np.vstack([x1, x2]))
        aligned = align_sources_to_reference(res_ica["sources"], ref)

        save_audio(out_dir / f"real_ica_{pair['tag']}_sep1.wav", aligned[0], sr=sr, normalize=False)
        save_audio(out_dir / f"real_ica_{pair['tag']}_sep2.wav", aligned[1], sr=sr, normalize=False)
        ev = evaluate_separation(ref, aligned)
        ev["pair"] = pair["name"]
        ica_results.append(ev)
        print(f"  ICA Pair {pair['tag']} ({pair['name']}): SDR={ev['SDR_mean']:.2f} dB, SIR={ev['SIR_mean']:.2f} dB")

        if idx == 1:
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

            axes[2].scatter(aligned[0, ::step], aligned[1, ::step], s=3, alpha=0.4, color="#2ca02c")
            axes[2].set_title("(c) Sau khi tách ICA")
            axes[2].set_xlabel("s1_est(t)")
            axes[2].set_ylabel("s2_est(t)")
            axes[2].grid(True, alpha=0.3)

            fig.tight_layout()
            fig.savefig(str(fig_dir / "fig5_real_ica_stages.png"), dpi=180)
            plt.close(fig)

    metrics["real_ica_list"] = ica_results
    metrics["real_ica_mean"] = {
        "SDR_mean": float(np.mean([x["SDR_mean"] for x in ica_results])),
        "SIR_mean": float(np.mean([x["SIR_mean"] for x in ica_results])),
        "SAR_mean": float(np.mean([x["SAR_mean"] for x in ica_results])),
    }
    metrics["real_ica_separation"] = ica_results[0]

    # ---------------------------------------------------------
    # Exp 4: 1-Channel NMF + AMT Pipeline on 2 distinct real pairs
    # ---------------------------------------------------------
    print("[5/5] Running Exp 4: 1-Channel NMF + AMT on 2 distinct real pairs ...")
    nmf_results = []
    for idx, pair in enumerate(data["nmf_pairs"], start=1):
        s1, sr = load_audio(pair["src1"], sr=DEFAULT_SR)
        s2, _ = load_audio(pair["src2"], sr=DEFAULT_SR)
        y_mix, _ = load_audio(pair["mix"], sr=DEFAULT_SR)

        ref = np.vstack([s1, s2])
        split_hz = 1200.0 if idx == 1 else 900.0
        res_nmf = separate_nmf(y_mix, sr=sr, n_components=20, centroid_split_hz=split_hz)
        est_high = res_nmf["source_high"]
        est_low = res_nmf["source_low"]
        save_audio(out_dir / f"real_nmf_{pair['tag']}_sep_high.wav", est_high, sr=sr, normalize=False)
        save_audio(out_dir / f"real_nmf_{pair['tag']}_sep_low.wav", est_low, sr=sr, normalize=False)

        ev_sep = evaluate_separation(ref, np.vstack([est_high, est_low]))
        perm = ev_sep["permutation"]
        est_s1 = est_high if perm[0] == 0 else est_low

        clean_amt = transcribe_monophonic(s1, sr=sr)
        gt_ref = [(n[0], n[1], n[2]) for n in clean_amt["notes"]]
        amt_before = evaluate_transcription(gt_ref, transcribe_monophonic(y_mix, sr=sr)["notes"], onset_tolerance=0.08)
        amt_after = evaluate_transcription(gt_ref, transcribe_monophonic(est_s1, sr=sr)["notes"], onset_tolerance=0.08)

        entry = {
            "pair": pair["name"],
            "separation": ev_sep,
            "amt_before": amt_before,
            "amt_after": amt_after,
        }
        nmf_results.append(entry)
        print(f"  NMF Pair {pair['tag']} ({pair['name']}): SDR={ev_sep['SDR_mean']:.2f} dB | AMT F1: {amt_before['f1']*100:.2f}% -> {amt_after['f1']*100:.2f}%")

        if idx == 1:
            fig1 = plot_waveform_and_spectrogram(
                y_mix, sr, "Hỗn hợp thật 1 kênh (Drese2 Trumpet + Speech 1)", save_path=fig_dir / "fig6_real_nmf_mix_spec.png"
            )
            plt.close(fig1)
            fig2 = plot_waveform_and_spectrogram(
                est_s1, sr, "Nguồn Drese2 Trumpet sau khi tách NMF", save_path=fig_dir / "fig7_real_nmf_sep_trumpet_spec.png"
            )
            plt.close(fig2)

    metrics["real_nmf_list"] = nmf_results
    metrics["real_nmf_mean"] = {
        "SDR_mean": float(np.mean([x["separation"]["SDR_mean"] for x in nmf_results])),
        "SIR_mean": float(np.mean([x["separation"]["SIR_mean"] for x in nmf_results])),
        "SAR_mean": float(np.mean([x["separation"]["SAR_mean"] for x in nmf_results])),
        "f1_before_mean": float(np.mean([x["amt_before"]["f1"] for x in nmf_results])),
        "f1_after_mean": float(np.mean([x["amt_after"]["f1"] for x in nmf_results])),
    }
    metrics["real_nmf_separation"] = nmf_results[0]["separation"]
    metrics["real_amt_before_sep"] = nmf_results[0]["amt_before"]
    metrics["real_amt_after_sep"] = nmf_results[0]["amt_after"]

    with open(out_dir / "real_metrics_summary.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)

    print("\nAll 15-track REAL audio experiments completed! Saved to outputs/real/real_metrics_summary.json")


if __name__ == "__main__":
    main()
