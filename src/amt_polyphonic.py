"""
Polyphonic Automatic Music Transcription using Sparse Coding / Harmonic-Template NMF.
Inspired by Plumbley et al. (2002), Sec. "Transcription from ICA and sparse coding":
    V ≈ W @ H,   V >= 0, W >= 0, H >= 0
with a sparse prior (L1 penalty) on note activations H.
Using harmonic spectral templates W keyed by MIDI pitch (C2..C6) resolves the
permutation ambiguity while producing a clean, sparse piano-roll activation matrix H.
"""

from typing import Dict, List, Tuple

import librosa
import numpy as np

from src.utils import midi_to_hz, notes_to_pretty_midi


def build_harmonic_dictionary(
    sr: int,
    n_fft: int = 4096,
    midi_min: int = 36,
    midi_max: int = 84,
    n_harmonics: int = 6,
    sigma_semitones: float = 0.25,
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Construct a normalized harmonic basis dictionary W of shape (n_freq, n_pitches)
    for MIDI pitches in [midi_min, midi_max].
    """
    freqs = librosa.fft_frequencies(sr=sr, n_fft=n_fft)
    pitches = np.arange(midi_min, midi_max + 1)
    W = np.zeros((len(freqs), len(pitches)), dtype=np.float64)

    for col, midi_p in enumerate(pitches):
        f0 = midi_to_hz(midi_p)
        template = np.zeros(len(freqs), dtype=np.float64)
        for h in range(1, n_harmonics + 1):
            f_h = f0 * h
            if f_h >= sr / 2.0:
                break
            # Bandwidth scales with frequency (constant-Q style in semitones)
            sigma_hz = max(4.0, f_h * (2.0 ** (sigma_semitones / 12.0) - 1.0))
            amp = 1.0 / (h ** 0.8)
            template += amp * np.exp(-0.5 * ((freqs - f_h) / sigma_hz) ** 2)
        norm = np.linalg.norm(template)
        if norm > 1e-12:
            W[:, col] = template / norm

    return W, pitches


def sparse_nmf_activations(
    V: np.ndarray,
    W: np.ndarray,
    l1_penalty: float = 0.15,
    n_iter: int = 120,
) -> np.ndarray:
    """
    Solve for sparse non-negative activations H given magnitude spectrogram V and fixed basis W
    using KL-divergence multiplicative updates with L1 sparsity regularization:
        min_{H >= 0} D_KL(V || W H) + l1_penalty * sum(H)
    """
    n_freq, n_frames = V.shape
    n_comp = W.shape[1]
    H = np.ones((n_comp, n_frames), dtype=np.float64) * (np.mean(V) / max(1, n_comp))
    W_col_sum = np.sum(W, axis=0, keepdims=True).T + l1_penalty + 1e-12

    for _ in range(n_iter):
        V_hat = W @ H + 1e-12
        ratio = V / V_hat
        H *= (W.T @ ratio) / W_col_sum
        H = np.maximum(H, 0.0)

    return H


def decode_pianoroll_to_notes(
    H: np.ndarray,
    pitches: np.ndarray,
    frame_times: np.ndarray,
    threshold_ratio: float = 0.22,
    min_note_duration: float = 0.10,
) -> List[Tuple[float, float, int, int]]:
    """
    Convert sparse activation matrix H (n_pitches, n_frames) into discrete MIDI note events.
    """
    max_act = np.max(H)
    if max_act <= 1e-12:
        return []

    H_norm = H / max_act
    active = H_norm >= threshold_ratio
    notes: List[Tuple[float, float, int, int]] = []

    n_pitches, n_frames = active.shape
    for p_idx in range(n_pitches):
        pitch_val = int(pitches[p_idx])
        in_note = False
        start_idx = 0
        for t_idx in range(n_frames):
            if active[p_idx, t_idx] and not in_note:
                in_note = True
                start_idx = t_idx
            elif not active[p_idx, t_idx] and in_note:
                in_note = False
                t_start = float(frame_times[start_idx])
                t_end = float(frame_times[t_idx])
                if (t_end - t_start) >= min_note_duration:
                    peak_act = float(np.max(H_norm[p_idx, start_idx:t_idx]))
                    vel = int(np.clip(45 + 75 * peak_act, 40, 120))
                    notes.append((t_start, t_end, pitch_val, vel))
        if in_note:
            t_start = float(frame_times[start_idx])
            t_end = float(frame_times[-1])
            if (t_end - t_start) >= min_note_duration:
                peak_act = float(np.max(H_norm[p_idx, start_idx:]))
                vel = int(np.clip(45 + 75 * peak_act, 40, 120))
                notes.append((t_start, t_end, pitch_val, vel))

    notes.sort(key=lambda x: (x[0], x[2]))
    return notes


def transcribe_polyphonic(
    y: np.ndarray,
    sr: int,
    n_fft: int = 4096,
    hop_length: int = 512,
    midi_min: int = 36,
    midi_max: int = 84,
    l1_penalty: float = 0.15,
    threshold_ratio: float = 0.22,
    min_note_duration: float = 0.10,
) -> Dict[str, object]:
    """
    Full polyphonic transcription pipeline:
        STFT Magnitude -> Sparse Harmonic NMF -> Piano-roll Activation -> MIDI.
    """
    S = np.abs(librosa.stft(y, n_fft=n_fft, hop_length=hop_length))
    frame_times = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr, hop_length=hop_length)

    W, pitches = build_harmonic_dictionary(sr=sr, n_fft=n_fft, midi_min=midi_min, midi_max=midi_max)
    H = sparse_nmf_activations(S, W, l1_penalty=l1_penalty, n_iter=150)

    notes = decode_pianoroll_to_notes(
        H=H,
        pitches=pitches,
        frame_times=frame_times,
        threshold_ratio=threshold_ratio,
        min_note_duration=min_note_duration,
    )
    pm = notes_to_pretty_midi(notes)

    return {
        "notes": notes,
        "midi": pm,
        "W": W,
        "H": H,
        "pitches": pitches,
        "frame_times": frame_times,
        "spectrogram": S,
    }
