"""
Monophonic Automatic Music Transcription (AMT) following Plumbley et al. (2002), Sec. "Monophonic Transcription":
1. Framing (N = 4096 samples)
2. Pitch tracking via FFT-based Autocorrelation (suppressing small lags near tau = 0)
3. Onset detection via High-Frequency Content (HFC) energy differences
4. Collector: combines pitch, onset, and RMS envelope; enforces 100 ms minimum note duration;
   quantizes to nearest MIDI note; outputs MIDI sequence.
"""

from typing import Dict, List, Tuple

import librosa
import numpy as np
from scipy.signal import find_peaks

from src.utils import hz_to_midi, notes_to_pretty_midi


def compute_autocorrelation_fft(frame: np.ndarray) -> np.ndarray:
    """
    Compute autocorrelation r_xx(n) efficiently via FFT (Wiener-Khinchin theorem).
    """
    n = len(frame)
    f_x = np.fft.rfft(frame, n=2 * n)
    power = np.abs(f_x) ** 2
    acf = np.fft.irfft(power, n=2 * n)[:n]
    if acf[0] > 1e-12:
        acf = acf / acf[0]
    return acf


def estimate_pitch_autocorr(
    frame: np.ndarray,
    sr: int,
    fmin: float = 65.0,
    fmax: float = 1200.0,
    clarity_thresh: float = 0.35,
) -> Tuple[float, float, np.ndarray]:
    """
    Estimate fundamental frequency f0 of a single frame using autocorrelation.
    Suppresses small lags (tau < sr / fmax) to avoid the tau=0 peak (Plumbley et al. Fig. 2).

    Returns:
        f0_hz: Estimated frequency in Hz (0.0 if unvoiced/unclear).
        clarity: Normalized peak height in [0, 1].
        acf: Autocorrelation curve for visualization.
    """
    acf = compute_autocorrelation_fft(frame)
    min_lag = max(1, int(np.floor(sr / fmax)))
    max_lag = min(len(acf) - 1, int(np.ceil(sr / fmin)))

    if max_lag <= min_lag:
        return 0.0, 0.0, acf

    acf_masked = acf.copy()
    acf_masked[:min_lag] = 0.0
    acf_masked[max_lag + 1 :] = 0.0

    best_lag = int(np.argmax(acf_masked))
    clarity = float(acf_masked[best_lag])

    if clarity < clarity_thresh or best_lag == 0:
        return 0.0, clarity, acf

    # Parabolic interpolation around best_lag for sub-sample frequency precision
    if 0 < best_lag < len(acf) - 1:
        alpha = acf[best_lag - 1]
        beta = acf[best_lag]
        gamma = acf[best_lag + 1]
        denom = alpha - 2.0 * beta + gamma
        if abs(denom) > 1e-12:
            shift = 0.5 * (alpha - gamma) / denom
            refined_lag = best_lag + np.clip(shift, -0.5, 0.5)
        else:
            refined_lag = float(best_lag)
    else:
        refined_lag = float(best_lag)

    f0_hz = float(sr / refined_lag)
    return f0_hz, clarity, acf


def detect_onsets_hfc(
    y: np.ndarray,
    sr: int,
    n_fft: int = 2048,
    hop_length: int = 512,
    min_onset_gap_s: float = 0.08,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Onset detector emphasizing high-frequency content (HFC) present in note attack transients.
    Returns:
        onset_times: 1D array of detected onset timestamps (seconds).
        hfc_diff: Relative HFC difference curve.
        frame_times: Time axis for hfc_diff.
    """
    S = np.abs(librosa.stft(y, n_fft=n_fft, hop_length=hop_length))
    freqs = librosa.fft_frequencies(sr=sr, n_fft=n_fft)
    # Weight higher frequencies more strongly (linearly by frequency bin)
    weights = (freqs / (sr / 2.0))[:, None]
    hfc = np.sum(weights * (S ** 2), axis=0)
    hfc_log = np.log1p(100.0 * hfc / (np.max(hfc) + 1e-12))

    hfc_diff = np.maximum(0.0, np.diff(hfc_log, prepend=hfc_log[0]))
    frame_times = librosa.frames_to_time(np.arange(len(hfc_diff)), sr=sr, hop_length=hop_length)

    thresh = np.mean(hfc_diff) + 1.2 * np.std(hfc_diff)
    min_dist_frames = max(1, int(min_onset_gap_s * sr / hop_length))
    peaks, _ = find_peaks(hfc_diff, height=max(thresh, 0.05), distance=min_dist_frames)
    onset_times = frame_times[peaks]
    return onset_times, hfc_diff, frame_times


def transcribe_monophonic(
    y: np.ndarray,
    sr: int,
    frame_length: int = 4096,
    hop_length: int = 512,
    fmin: float = 65.0,
    fmax: float = 1200.0,
    min_note_duration: float = 0.10,
    silence_db: float = -38.0,
) -> Dict[str, object]:
    """
    Full monophonic transcription pipeline:
        Framing -> Autocorrelation Pitch Tracking -> HFC Onset Detection -> Collector -> MIDI.

    Returns:
        Dictionary with 'notes' [(start, end, pitch, velocity)], 'midi' (PrettyMIDI),
        'f0_hz', 'midi_track', 'frame_times', 'onset_times', 'rms_db', 'sample_acf'.
    """
    # Pad signal so frames align cleanly
    frames = librosa.util.frame(np.pad(y, (frame_length // 2, frame_length // 2)), frame_length=frame_length, hop_length=hop_length)
    window = np.hanning(frame_length)
    n_frames = frames.shape[1]

    f0_track = np.zeros(n_frames, dtype=np.float64)
    clarity_track = np.zeros(n_frames, dtype=np.float64)
    rms_track = np.zeros(n_frames, dtype=np.float64)
    sample_acf = None
    max_energy = -1.0

    for idx in range(n_frames):
        raw_frame = frames[:, idx]
        rms = float(np.sqrt(np.mean(raw_frame ** 2)) + 1e-12)
        rms_track[idx] = rms
        w_frame = raw_frame * window
        f0, clarity, acf = estimate_pitch_autocorr(w_frame, sr=sr, fmin=fmin, fmax=fmax)
        f0_track[idx] = f0
        clarity_track[idx] = clarity
        # Save autocorrelation of a strong voiced frame for reporting/plotting
        if f0 > 0 and rms > max_energy:
            max_energy = rms
            sample_acf = acf

    rms_db = 20.0 * np.log10(rms_track / (np.max(rms_track) + 1e-12) + 1e-12)
    frame_times = librosa.frames_to_time(np.arange(n_frames), sr=sr, hop_length=hop_length)
    midi_track = np.array([hz_to_midi(f) if (f > 0 and db > silence_db) else 0 for f, db in zip(f0_track, rms_db)])

    onset_times, hfc_diff, _ = detect_onsets_hfc(y, sr=sr, hop_length=hop_length)

    # Collector: segment into discrete MIDI notes using onset boundaries & pitch changes
    onset_frames = set(int(np.argmin(np.abs(frame_times - t))) for t in onset_times)

    raw_notes: List[Tuple[float, float, int, int]] = []
    active_pitch = 0
    note_start_idx = 0

    def _flush_note(start_i: int, end_i: int, pitch_val: int) -> None:
        if pitch_val <= 0 or end_i <= start_i:
            return
        t_start = float(frame_times[start_i])
        t_end = float(frame_times[min(end_i, n_frames - 1)])
        if (t_end - t_start) >= min_note_duration:
            seg_pitches = midi_track[start_i:end_i]
            valid_pitches = seg_pitches[seg_pitches > 0]
            if len(valid_pitches) > 0:
                # Median pitch in segment prevents end-of-note drift (Plumbley et al. p. 6)
                med_pitch = int(np.median(valid_pitches))
                avg_rms = float(np.mean(rms_track[start_i:end_i]))
                vel = int(np.clip(50 + 70 * (avg_rms / (np.max(rms_track) + 1e-12)), 40, 120))
                raw_notes.append((t_start, t_end, med_pitch, vel))

    for i in range(n_frames):
        p = int(midi_track[i])
        is_onset = i in onset_frames

        if active_pitch == 0:
            if p > 0:
                active_pitch = p
                note_start_idx = i
        else:
            # End current note if silence, onset of new note, or large pitch jump
            if p == 0:
                _flush_note(note_start_idx, i, active_pitch)
                active_pitch = 0
            elif is_onset and (frame_times[i] - frame_times[note_start_idx]) >= min_note_duration:
                _flush_note(note_start_idx, i, active_pitch)
                active_pitch = p
                note_start_idx = i
            elif abs(p - active_pitch) >= 1 and (frame_times[i] - frame_times[note_start_idx]) >= min_note_duration:
                # Confirm pitch change over at least 2 consecutive frames to avoid transient jitter
                next_p = int(midi_track[i + 1]) if i + 1 < n_frames else p
                if next_p == p:
                    _flush_note(note_start_idx, i, active_pitch)
                    active_pitch = p
                    note_start_idx = i

    if active_pitch > 0:
        _flush_note(note_start_idx, n_frames - 1, active_pitch)

    pm = notes_to_pretty_midi(raw_notes)
    return {
        "notes": raw_notes,
        "midi": pm,
        "f0_hz": f0_track,
        "midi_track": midi_track,
        "frame_times": frame_times,
        "onset_times": onset_times,
        "rms_db": rms_db,
        "hfc_diff": hfc_diff,
        "sample_acf": sample_acf,
    }
