"""
Multi-channel Blind Source Separation using Independent Component Analysis (ICA).
Implements the two-stage ICA pipeline described in Plumbley et al. (2002):
1. Centering & Whitening (decorrelation via PCA / ZCA)
2. Rotation to statistical independence (FastICA maximizing non-Gaussianity)
"""

from typing import Tuple, Dict

import numpy as np
from sklearn.decomposition import FastICA


def whiten_signals(X: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """
    Center and whiten a 2D array X of shape (n_channels, n_samples).
    Returns:
        Z: Whitened signals with identity covariance (n_channels, n_samples)
        V: Whitening matrix (n_channels, n_channels)
    """
    X_centered = X - np.mean(X, axis=1, keepdims=True)
    cov = np.cov(X_centered)
    eigvals, eigvecs = np.linalg.eigh(cov)
    # Guard against tiny eigenvalues
    eigvals = np.maximum(eigvals, 1e-12)
    D_inv_sqrt = np.diag(1.0 / np.sqrt(eigvals))
    V = eigvecs @ D_inv_sqrt @ eigvecs.T
    Z = V @ X_centered
    return Z, V


def separate_ica(
    mixtures: np.ndarray,
    random_state: int = 42,
    max_iter: int = 1000,
) -> Dict[str, np.ndarray]:
    """
    Separate n instantaneous linear mixtures into n independent sources.

    Args:
        mixtures: Array of shape (n_channels, n_samples).
        random_state: Random seed for reproducibility.
        max_iter: Maximum FastICA iterations.

    Returns:
        Dictionary containing:
            - 'whitened': Whitened signals (n_channels, n_samples)
            - 'sources': Estimated sources normalized to [-0.9, 0.9]
            - 'unmixing_matrix': Estimated W matrix
    """
    if mixtures.ndim != 2:
        raise ValueError("mixtures must have shape (n_channels, n_samples)")

    Z, _ = whiten_signals(mixtures)

    ica = FastICA(
        n_components=mixtures.shape[0],
        whiten="unit-variance",
        max_iter=max_iter,
        tol=1e-5,
        random_state=random_state,
    )
    # FastICA expects (n_samples, n_features)
    S_est = ica.fit_transform(mixtures.T).T

    # Normalize each separated source to match standard audio dynamic range
    S_norm = np.zeros_like(S_est)
    for i in range(S_est.shape[0]):
        peak = np.max(np.abs(S_est[i]))
        S_norm[i] = 0.9 * S_est[i] / peak if peak > 1e-8 else S_est[i]

    return {
        "whitened": Z,
        "sources": S_norm,
        "unmixing_matrix": ica.components_,
    }


def align_sources_to_reference(
    est_sources: np.ndarray,
    ref_sources: np.ndarray,
) -> np.ndarray:
    """
    Resolve ICA permutation and sign ambiguity for evaluation against ground truth
    by maximizing absolute Pearson correlation.
    """
    n_src = ref_sources.shape[0]
    used = set()
    aligned = np.zeros_like(ref_sources)

    for i in range(n_src):
        best_j = -1
        best_corr = -1.0
        best_sign = 1.0
        ref_i = ref_sources[i] - np.mean(ref_sources[i])
        for j in range(est_sources.shape[0]):
            if j in used:
                continue
            est_j = est_sources[j] - np.mean(est_sources[j])
            denom = (np.linalg.norm(ref_i) * np.linalg.norm(est_j)) + 1e-12
            corr = float(np.dot(ref_i, est_j) / denom)
            if abs(corr) > best_corr:
                best_corr = abs(corr)
                best_j = j
                best_sign = 1.0 if corr >= 0 else -1.0
        used.add(best_j)
        aligned[i] = best_sign * est_sources[best_j]
        # Scale to match reference RMS for fair waveform comparison
        ref_rms = np.sqrt(np.mean(ref_sources[i] ** 2)) + 1e-12
        est_rms = np.sqrt(np.mean(aligned[i] ** 2)) + 1e-12
        aligned[i] *= ref_rms / est_rms

    return aligned
