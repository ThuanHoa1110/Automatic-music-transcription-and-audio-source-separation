"""
Single-channel Audio Source Separation using Non-negative Matrix Factorization (NMF)
with Sparse Coding regularization and Wiener Soft Masking.
Directly extends the Multiple-Cause / Sparse Coding model in Plumbley et al. (2002):
    V ≈ W @ H,  V >= 0, W >= 0, H >= 0
where W holds spectral basis templates and H holds sparse temporal activations.
"""

from typing import Dict, List, Tuple

import librosa
import numpy as np
from sklearn.decomposition import NMF


def separate_nmf(
    y_mix: np.ndarray,
    sr: int,
    n_components: int = 16,
    n_fft: int = 2048,
    hop_length: int = 512,
    l1_ratio: float = 0.5,
    alpha_H: float = 0.05,
    centroid_split_hz: float = 240.0,
    random_state: int = 42,
) -> Dict[str, object]:
    """
    Separate a single-channel mixture into 2 grouped sources (high/lead vs low/bass)
    using sparse NMF on the magnitude spectrogram and Wiener soft masking.

    Args:
        y_mix: 1D mono mixture waveform.
        sr: Sample rate.
        n_components: Number of NMF spectral basis vectors.
        n_fft: STFT window size.
        hop_length: STFT hop length.
        l1_ratio: Mix of L1/L2 regularization (encourages sparse activations).
        alpha_H: Regularization strength on activation matrix H.
        centroid_split_hz: Frequency threshold (Hz) to cluster basis vectors into low vs high source.
        random_state: Random seed.

    Returns:
        Dictionary with 'source_high', 'source_low', 'W', 'H', 'centroids_hz', 'freqs'.
    """
    S_complex = librosa.stft(y_mix, n_fft=n_fft, hop_length=hop_length)
    V = np.abs(S_complex) + 1e-10
    phase = np.angle(S_complex)

    # Fit sparse NMF: V (n_freq, n_frames) ≈ W (n_freq, K) @ H (K, n_frames)
    model = NMF(
        n_components=n_components,
        init="nndsvda",
        solver="mu",
        beta_loss="kullback-leibler",
        max_iter=400,
        alpha_W=0.0,
        alpha_H=alpha_H,
        l1_ratio=l1_ratio,
        random_state=random_state,
    )
    W = model.fit_transform(V)
    H = model.components_

    # Compute spectral centroid of each learned basis vector W[:, k]
    freqs = librosa.fft_frequencies(sr=sr, n_fft=n_fft)
    centroids = np.sum(freqs[:, None] * W, axis=0) / (np.sum(W, axis=0) + 1e-10)

    # Group components into High (lead/melody) vs Low (bass/accompaniment)
    high_idx: List[int] = [k for k in range(n_components) if centroids[k] >= centroid_split_hz]
    low_idx: List[int] = [k for k in range(n_components) if centroids[k] < centroid_split_hz]

    # Fallback if all components fall on one side: split by median centroid
    if not high_idx or not low_idx:
        order = np.argsort(centroids)
        mid = n_components // 2
        low_idx = order[:mid].tolist()
        high_idx = order[mid:].tolist()

    V_high = W[:, high_idx] @ H[high_idx, :]
    V_low = W[:, low_idx] @ H[low_idx, :]
    V_total = V_high + V_low + 1e-10

    # Wiener soft masks preserve phase and ensure energy conservation
    mask_high = V_high / V_total
    mask_low = V_low / V_total

    S_high = (mask_high * V) * np.exp(1j * phase)
    S_low = (mask_low * V) * np.exp(1j * phase)

    y_high = librosa.istft(S_high, hop_length=hop_length, length=len(y_mix))
    y_low = librosa.istft(S_low, hop_length=hop_length, length=len(y_mix))

    return {
        "source_high": y_high,
        "source_low": y_low,
        "W": W,
        "H": H,
        "centroids_hz": centroids,
        "freqs": freqs,
        "high_idx": high_idx,
        "low_idx": low_idx,
    }
