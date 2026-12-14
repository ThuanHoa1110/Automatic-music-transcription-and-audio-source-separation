"""
Generate reproducible ground-truth datasets (audio + MIDI) for:
1. Monophonic AMT (e.g., solo flute/trumpet melody)
2. Polyphonic AMT (e.g., piano-like chords & two-voice counterpoint)
3. Audio Source Separation:
   - 2-channel instantaneous linear mixture (for ICA)
   - 1-channel mixture of two distinct musical sources (for NMF + AMT pipeline)
"""

from pathlib import Path
from typing import List, Tuple, Dict, Optional

import numpy as np

from src.utils import (
    DEFAULT_SR,
    ensure_dir,
    midi_to_hz,
    notes_to_pretty_midi,
    save_audio,
)


def synthesize_note(
    freq_hz: float,
    duration: float,
    sr: int = DEFAULT_SR,
    harmonics: Optional[List[float]] = None,
    attack_s: float = 0.015,
    decay_rate: float = 2.0,
) -> np.ndarray:
    """Synthesize a musical note with harmonics and an attack-decay envelope."""
    if harmonics is None:
        harmonics = [1.0, 0.5, 0.25, 0.12, 0.06]
    n_samples = int(np.round(duration * sr))
    t = np.arange(n_samples) / sr

    signal = np.zeros(n_samples, dtype=np.float64)
    for idx, amp in enumerate(harmonics, start=1):
        f_h = freq_hz * idx
        if f_h >= sr / 2.0:
            break
        # Higher harmonics decay slightly faster (realistic timbre track)
        h_env = np.exp(-decay_rate * (0.4 * idx) * t)
        signal += amp * h_env * np.sin(2.0 * np.pi * f_h * t)

    # Sharp attack transient (important for onset detection) + smooth release
    attack_n = max(1, int(attack_s * sr))
    release_n = max(1, int(0.03 * sr))
    env = np.ones(n_samples, dtype=np.float64)
    if n_samples > attack_n:
        env[:attack_n] = np.linspace(0.0, 1.0, attack_n)
    if n_samples > release_n:
        env[-release_n:] = np.linspace(1.0, 0.0, release_n)

    out = signal * env
    peak = np.max(np.abs(out))
    if peak > 1e-8:
        out = 0.8 * out / peak
    return out


def render_notes_to_audio(
    notes: List[Tuple[float, float, int, int]],
    total_duration: float,
    sr: int = DEFAULT_SR,
    harmonics: Optional[List[float]] = None,
    decay_rate: float = 1.5,
) -> np.ndarray:
    """Render a list of (start, end, pitch, velocity) notes into a mono waveform."""
    total_samples = int(np.ceil(total_duration * sr))
    audio = np.zeros(total_samples, dtype=np.float64)

    for start, end, pitch, vel in notes:
        dur = max(0.05, end - start)
        freq = midi_to_hz(pitch)
        note_wav = synthesize_note(freq, dur, sr=sr, harmonics=harmonics, decay_rate=decay_rate)
        amp = (vel / 127.0) * 0.7
        start_idx = int(np.round(start * sr))
        end_idx = min(total_samples, start_idx + len(note_wav))
        if end_idx > start_idx:
            audio[start_idx:end_idx] += amp * note_wav[: end_idx - start_idx]

    peak = np.max(np.abs(audio))
    if peak > 1.0:
        audio = 0.9 * audio / peak
    return audio


def generate_all_datasets(base_dir: str | Path = "data", sr: int = DEFAULT_SR) -> Dict[str, Path]:
    """Create all benchmark datasets in `base_dir` and return their paths."""
    data_dir = ensure_dir(base_dir)

    # 1. Monophonic melody (C major / A minor phrase, 10 seconds)
    mono_notes = [
        (0.20, 0.75, 60, 100),  # C4
        (0.80, 1.35, 62, 100),  # D4
        (1.40, 1.95, 64, 105),  # E4
        (2.00, 2.55, 67, 105),  # G4
        (2.60, 3.35, 69, 110),  # A4
        (3.50, 4.05, 67, 100),  # G4
        (4.10, 4.65, 64, 100),  # E4
        (4.70, 5.25, 62, 95),   # D4
        (5.30, 6.20, 60, 105),  # C4
        (6.40, 6.95, 65, 100),  # F4
        (7.00, 7.55, 64, 100),  # E4
        (7.60, 8.15, 62, 95),   # D4
        (8.20, 9.20, 60, 110),  # C4
    ]
    mono_dur = 9.6
    # Trumpet/reed-like harmonics
    mono_harmonics = [1.0, 0.75, 0.55, 0.35, 0.2, 0.1]
    y_mono = render_notes_to_audio(mono_notes, mono_dur, sr=sr, harmonics=mono_harmonics, decay_rate=0.6)
    mono_wav_path = data_dir / "mono_melody.wav"
    mono_mid_path = data_dir / "mono_melody.mid"
    save_audio(mono_wav_path, y_mono, sr=sr, normalize=False)
    notes_to_pretty_midi(mono_notes, program=56).write(str(mono_mid_path))

    # 2. Polyphonic piece (Two-voice + chords, Piano-like timbre)
    poly_notes = [
        # Bass voice (C3 - G2 - A2 - F2 - G2 - C3)
        (0.20, 1.70, 48, 95),   # C3
        (1.80, 3.30, 43, 95),   # G2
        (3.40, 4.90, 45, 95),   # A2
        (5.00, 6.50, 41, 95),   # F2
        (6.60, 8.10, 43, 95),   # G2
        (8.20, 9.50, 48, 100),  # C3
        # Upper melody / chords
        (0.20, 0.95, 60, 100),  # C4
        (0.20, 0.95, 64, 95),   # E4
        (1.00, 1.70, 67, 100),  # G4
        (1.80, 2.55, 59, 95),   # B3
        (1.80, 2.55, 62, 95),   # D4
        (2.60, 3.30, 67, 100),  # G4
        (3.40, 4.15, 60, 100),  # C4
        (3.40, 4.15, 69, 105),  # A4
        (4.20, 4.90, 64, 95),   # E4
        (5.00, 5.75, 60, 100),  # C4
        (5.00, 5.75, 65, 100),  # F4
        (5.80, 6.50, 69, 105),  # A4
        (6.60, 7.35, 62, 100),  # D4
        (6.60, 7.35, 67, 100),  # G4
        (7.40, 8.10, 71, 100),  # B4
        (8.20, 9.50, 60, 100),  # C4
        (8.20, 9.50, 64, 100),  # E4
        (8.20, 9.50, 72, 105),  # C5
    ]
    poly_dur = 9.8
    piano_harmonics = [1.0, 0.45, 0.25, 0.15, 0.08, 0.04]
    y_poly = render_notes_to_audio(poly_notes, poly_dur, sr=sr, harmonics=piano_harmonics, decay_rate=1.8)
    poly_wav_path = data_dir / "poly_piano.wav"
    poly_mid_path = data_dir / "poly_piano.mid"
    save_audio(poly_wav_path, y_poly, sr=sr, normalize=False)
    notes_to_pretty_midi(poly_notes, program=0).write(str(poly_mid_path))

    # 3. Source Separation datasets:
    # Source 1: Lead melody (mono_melody, high pitch)
    # Source 2: Bass / accompaniment pulse (low pitch)
    bass_notes = [
        (0.20, 0.90, 36, 100),  # C2
        (1.00, 1.70, 36, 95),
        (1.80, 2.50, 43, 100),  # G2
        (2.60, 3.30, 43, 95),
        (3.40, 4.10, 45, 100),  # A2
        (4.20, 4.90, 45, 95),
        (5.00, 5.70, 41, 100),  # F2
        (5.80, 6.50, 43, 100),  # G2
        (6.60, 7.30, 36, 100),  # C2
        (7.40, 8.10, 43, 100),  # G2
        (8.20, 9.30, 36, 105),  # C2
    ]
    bass_harmonics = [1.0, 0.8, 0.4, 0.2]
    y_bass = render_notes_to_audio(bass_notes, mono_dur, sr=sr, harmonics=bass_harmonics, decay_rate=2.2)

    s1 = y_mono.copy()
    s2 = y_bass.copy()
    save_audio(data_dir / "sep_src1_lead.wav", s1, sr=sr, normalize=False)
    save_audio(data_dir / "sep_src2_bass.wav", s2, sr=sr, normalize=False)

    # Single-channel (mono) mixture for NMF + Pipeline (Lead + Bass)
    mix_mono = 0.65 * s1 + 0.65 * s2
    save_audio(data_dir / "sep_mix_mono.wav", mix_mono, sr=sr, normalize=False)

    # 2-channel linear mixture for ICA: X = A * S
    A = np.array([[0.75, 0.35], [0.30, 0.80]], dtype=np.float64)
    S = np.vstack([s1, s2])
    X = A @ S
    save_audio(data_dir / "sep_ica_mic1.wav", X[0], sr=sr, normalize=False)
    save_audio(data_dir / "sep_ica_mic2.wav", X[1], sr=sr, normalize=False)
    np.save(str(data_dir / "sep_ica_mixing_matrix.npy"), A)

    return {
        "mono_wav": mono_wav_path,
        "mono_mid": mono_mid_path,
        "poly_wav": poly_wav_path,
        "poly_mid": poly_mid_path,
        "src1_wav": data_dir / "sep_src1_lead.wav",
        "src2_wav": data_dir / "sep_src2_bass.wav",
        "mix_mono_wav": data_dir / "sep_mix_mono.wav",
        "ica_mic1_wav": data_dir / "sep_ica_mic1.wav",
        "ica_mic2_wav": data_dir / "sep_ica_mic2.wav",
    }


if __name__ == "__main__":
    paths = generate_all_datasets("data")
    print("Generated datasets:")
    for k, v in paths.items():
        print(f"  {k}: {v}")
