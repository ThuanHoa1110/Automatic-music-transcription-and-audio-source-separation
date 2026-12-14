"""
Quantitative evaluation metrics for:
1. Audio Source Separation: SDR, SIR, SAR (via mir_eval.separation.bss_eval_sources)
2. Automatic Music Transcription: Note-level Precision, Recall, F1-score (via mir_eval.transcription)
"""

from typing import Dict, List, Tuple

import mir_eval
import numpy as np

from src.utils import midi_to_hz


def evaluate_separation(
    ref_sources: np.ndarray,
    est_sources: np.ndarray,
) -> Dict[str, object]:
    """
    Compute SDR, SIR, SAR (in dB) for separated sources.
    Both arrays must have shape (n_sources, n_samples).
    """
    min_len = min(ref_sources.shape[1], est_sources.shape[1])
    ref = ref_sources[:, :min_len]
    est = est_sources[:, :min_len]

    sdr, sir, sar, perm = mir_eval.separation.bss_eval_sources(ref, est, compute_permutation=True)
    return {
        "SDR_per_source": sdr.tolist(),
        "SIR_per_source": sir.tolist(),
        "SAR_per_source": sar.tolist(),
        "SDR_mean": float(np.mean(sdr)),
        "SIR_mean": float(np.mean(sir)),
        "SAR_mean": float(np.mean(sar)),
        "permutation": perm.tolist(),
    }


def evaluate_transcription(
    gt_notes: List[Tuple[float, float, int]],
    pred_notes: List[Tuple[float, float, int, int]] | List[Tuple[float, float, int]],
    onset_tolerance: float = 0.05,
) -> Dict[str, float]:
    """
    Evaluate note-level AMT Precision, Recall, and F1-score (onset + pitch matching).
    """
    if not gt_notes or not pred_notes:
        return {"precision": 0.0, "recall": 0.0, "f1": 0.0, "avg_overlap": 0.0}

    ref_intervals = np.array([[n[0], n[1]] for n in gt_notes], dtype=np.float64)
    ref_pitches = np.array([midi_to_hz(n[2]) for n in gt_notes], dtype=np.float64)

    est_intervals = np.array([[n[0], max(n[0] + 0.01, n[1])] for n in pred_notes], dtype=np.float64)
    est_pitches = np.array([midi_to_hz(n[2]) for n in pred_notes], dtype=np.float64)

    # Onset-only + pitch evaluation (standard MIREX metric)
    p, r, f1, avg_overlap = mir_eval.transcription.precision_recall_f1_overlap(
        ref_intervals,
        ref_pitches,
        est_intervals,
        est_pitches,
        onset_tolerance=onset_tolerance,
        offset_ratio=None,
    )
    return {
        "precision": float(p),
        "recall": float(r),
        "f1": float(f1),
        "avg_overlap": float(avg_overlap),
    }
