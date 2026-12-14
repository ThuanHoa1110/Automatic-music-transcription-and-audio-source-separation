"""
Collect completely DISTINCT real-world audio recordings (no track reused across experiments):
- Exp 1 (Monophonic AMT): `real_trumpet.wav` (Mihai Sorohan - Trumpet loop)
- Exp 2 (Polyphonic AMT): `real_piano.wav` (The Piano Lady - Pistachio Ice Cream Ragtime)
- Exp 3 (2-Channel ICA Separation):
    - src1: `real_ica_src1_brahms.wav` (Brahms - Hungarian Dance #5)
    - src2: `real_ica_src2_speech2.wav` (LibriVox - The Age of Chivalry, Anders Lankford)
- Exp 4 (1-Channel NMF Separation + AMT Pipeline):
    - src1: `real_nmf_src1_drese2.wav` (Real solo trumpet recording `drese2`, distinct from `trumpet`)
    - src2: `real_nmf_src2_speech1.wav` (LibriVox - The Ashiel Mystery, Garth Comira)
- Extra demo track: `real_guitar_vocal.wav` (Karissa Hobbs - Let's Go Fishin')
"""

from pathlib import Path
from typing import Dict

import librosa
import numpy as np

from src.utils import DEFAULT_SR, ensure_dir, save_audio


def collect_real_audio(out_dir: str | Path = "data/real", sr: int = DEFAULT_SR, max_sec: float = 12.0) -> Dict[str, Path]:
    real_dir = ensure_dir(out_dir)
    max_samples = int(max_sec * sr)

    def _fetch_and_save(example_key: str, filename: str) -> tuple[np.ndarray, Path]:
        src_path = librosa.example(example_key)
        y, _ = librosa.load(src_path, sr=sr, mono=True)
        y = y[:max_samples].astype(np.float64)
        peak = np.max(np.abs(y))
        if peak > 1e-8:
            y = 0.85 * y / peak
        dst = real_dir / filename
        save_audio(dst, y, sr=sr, normalize=False)
        return y, dst

    # Exp 1 & Exp 2
    _, p_trumpet = _fetch_and_save("trumpet", "real_trumpet.wav")
    _, p_piano = _fetch_and_save("pistachio", "real_piano.wav")
    _, p_gv = _fetch_and_save("fishin", "real_guitar_vocal.wav")

    # Exp 3: 2-Channel ICA (Brahms + Libri2)
    y_brahms, p_brahms = _fetch_and_save("brahms", "real_ica_src1_brahms.wav")
    y_speech2, p_speech2 = _fetch_and_save("libri2", "real_ica_src2_speech2.wav")
    n_ica = min(len(y_brahms), len(y_speech2))
    s_ica_1 = y_brahms[:n_ica]
    s_ica_2 = y_speech2[:n_ica]
    save_audio(p_brahms, s_ica_1, sr=sr, normalize=False)
    save_audio(p_speech2, s_ica_2, sr=sr, normalize=False)

    A = np.array([[0.75, 0.35], [0.30, 0.80]], dtype=np.float64)
    X_ica = A @ np.vstack([s_ica_1, s_ica_2])
    p_mic1 = real_dir / "real_ica_mic1.wav"
    p_mic2 = real_dir / "real_ica_mic2.wav"
    save_audio(p_mic1, X_ica[0], sr=sr, normalize=False)
    save_audio(p_mic2, X_ica[1], sr=sr, normalize=False)

    # Exp 4: 1-Channel NMF + AMT (Drese2 Trumpet + Libri1 Speech)
    y_drese2, p_drese2 = _fetch_and_save("drese2", "real_nmf_src1_drese2.wav")
    y_speech1, p_speech1 = _fetch_and_save("libri1", "real_nmf_src2_speech1.wav")
    n_nmf = min(len(y_drese2), len(y_speech1))
    s_nmf_1 = y_drese2[:n_nmf]
    s_nmf_2 = y_speech1[:n_nmf]
    save_audio(p_drese2, s_nmf_1, sr=sr, normalize=False)
    save_audio(p_speech1, s_nmf_2, sr=sr, normalize=False)

    mix_mono = 0.55 * s_nmf_1 + 0.55 * s_nmf_2
    p_mix_mono = real_dir / "real_mix_mono.wav"
    save_audio(p_mix_mono, mix_mono, sr=sr, normalize=False)

    return {
        "trumpet": p_trumpet,
        "piano": p_piano,
        "guitar_vocal": p_gv,
        "ica_src1": p_brahms,
        "ica_src2": p_speech2,
        "ica_mic1": p_mic1,
        "ica_mic2": p_mic2,
        "nmf_src1": p_drese2,
        "nmf_src2": p_speech1,
        "mix_mono": p_mix_mono,
    }


if __name__ == "__main__":
    paths = collect_real_audio("data/real")
    print("Collected DISTINCT real audio files:")
    for k, v in paths.items():
        print(f"  {k}: {v}")
