"""
Collect 15 COMPLETELY DISTINCT real-world audio recordings (no track reused across experiments)
into `data/real/` for multi-sample evaluation:

- Exp 1 (Monophonic AMT - 2 tracks):
    1. `real_mono_1_trumpet.wav` (Mihai Sorohan - Trumpet loop)
    2. `real_mono_2_robin.wav` (Bird whistling - Robin)
- Exp 2 (Polyphonic AMT - 3 tracks):
    3. `real_poly_1_piano.wav` (The Piano Lady - Pistachio Ice Cream Ragtime)
    4. `real_poly_2_nutcracker.wav` (Tchaikovsky - Dance of the Sugar Plum Fairy)
    5. `real_poly_3_vibeace.wav` (Kevin MacLeod - Vibe Ace)
- Exp 3 (2-Channel ICA Separation - 3 pairs = 6 tracks):
    6 & 7.  Pair 1: `real_ica_p1_brahms.wav` + `real_ica_p1_libri2.wav`
    8 & 9.  Pair 2: `real_ica_p2_choice.wav` + `real_ica_p2_libri3.wav`
    10 & 11. Pair 3: `real_ica_p3_drese.wav`  + `real_ica_p3_snare.wav`
- Exp 4 (1-Channel NMF Separation + AMT Pipeline - 2 pairs = 4 tracks):
    12 & 13. Pair 1: `real_nmf_p1_drese2.wav` + `real_nmf_p1_libri1.wav`
    14 & 15. Pair 2: `real_nmf_p2_sweetwaltz.wav` + `real_nmf_p2_fishin.wav`
"""

from pathlib import Path
from typing import Dict, Tuple

import librosa
import numpy as np

from src.utils import DEFAULT_SR, ensure_dir, save_audio


def collect_real_audio(out_dir: str | Path = "data/real", sr: int = DEFAULT_SR, max_sec: float = 12.0) -> Dict[str, object]:
    real_dir = ensure_dir(out_dir)
    max_samples = int(max_sec * sr)

    def _fetch(example_key: str, filename: str) -> Tuple[np.ndarray, Path]:
        src_path = librosa.example(example_key)
        y, _ = librosa.load(src_path, sr=sr, mono=True)
        y = y[:max_samples].astype(np.float64)
        peak = np.max(np.abs(y))
        if peak > 1e-8:
            y = 0.85 * y / peak
        dst = real_dir / filename
        save_audio(dst, y, sr=sr, normalize=False)
        return y, dst

    # Exp 1: Monophonic AMT
    _, p_m1 = _fetch("trumpet", "real_mono_1_trumpet.wav")
    _, p_m2 = _fetch("robin", "real_mono_2_robin.wav")

    # Exp 2: Polyphonic AMT
    _, p_p1 = _fetch("pistachio", "real_poly_1_piano.wav")
    _, p_p2 = _fetch("nutcracker", "real_poly_2_nutcracker.wav")
    _, p_p3 = _fetch("vibeace", "real_poly_3_vibeace.wav")

    # Exp 3: 2-Channel ICA (3 distinct pairs)
    ica_specs = [
        ("p1", "brahms", "libri2", np.array([[0.75, 0.35], [0.30, 0.80]])),
        ("p2", "choice", "libri3", np.array([[0.80, 0.25], [0.35, 0.75]])),
        ("p3", "drese", "snare", np.array([[0.70, 0.40], [0.25, 0.85]])),
    ]
    ica_pairs = []
    for tag, k1, k2, A in ica_specs:
        y1, p1 = _fetch(k1, f"real_ica_{tag}_{k1}.wav")
        y2, p2 = _fetch(k2, f"real_ica_{tag}_{k2}.wav")
        n_min = min(len(y1), len(y2))
        s1, s2 = y1[:n_min], y2[:n_min]
        save_audio(p1, s1, sr=sr, normalize=False)
        save_audio(p2, s2, sr=sr, normalize=False)
        X = A @ np.vstack([s1, s2])
        pm1 = real_dir / f"real_ica_{tag}_mic1.wav"
        pm2 = real_dir / f"real_ica_{tag}_mic2.wav"
        save_audio(pm1, X[0], sr=sr, normalize=False)
        save_audio(pm2, X[1], sr=sr, normalize=False)
        ica_pairs.append({"tag": tag, "name": f"{k1} + {k2}", "src1": p1, "src2": p2, "mic1": pm1, "mic2": pm2})

    # Exp 4: 1-Channel NMF + AMT (2 distinct pairs)
    nmf_specs = [
        ("p1", "drese2", "libri1"),
        ("p2", "sweetwaltz", "fishin"),
    ]
    nmf_pairs = []
    for tag, k1, k2 in nmf_specs:
        y1, p1 = _fetch(k1, f"real_nmf_{tag}_{k1}.wav")
        y2, p2 = _fetch(k2, f"real_nmf_{tag}_{k2}.wav")
        n_min = min(len(y1), len(y2))
        s1, s2 = y1[:n_min], y2[:n_min]
        save_audio(p1, s1, sr=sr, normalize=False)
        save_audio(p2, s2, sr=sr, normalize=False)
        mix = 0.55 * s1 + 0.55 * s2
        pmix = real_dir / f"real_nmf_{tag}_mix_mono.wav"
        save_audio(pmix, mix, sr=sr, normalize=False)
        nmf_pairs.append({"tag": tag, "name": f"{k1} + {k2}", "src1": p1, "src2": p2, "mix": pmix})

    return {
        "mono": [p_m1, p_m2],
        "poly": [p_p1, p_p2, p_p3],
        "ica_pairs": ica_pairs,
        "nmf_pairs": nmf_pairs,
    }


if __name__ == "__main__":
    res = collect_real_audio("data/real")
    print("Collected 15 distinct real audio recordings + mixtures in data/real/!")
    print("  Mono tracks:", [p.name for p in res["mono"]])
    print("  Poly tracks:", [p.name for p in res["poly"]])
    print("  ICA pairs:", [x["name"] for x in res["ica_pairs"]])
    print("  NMF pairs:", [x["name"] for x in res["nmf_pairs"]])
