"""
Shared utility functions for audio I/O, MIDI conversion, and visualization.
"""

from pathlib import Path
from typing import List, Tuple, Optional

import librosa
import librosa.display
import matplotlib.pyplot as plt
import numpy as np
import pretty_midi
import soundfile as sf


DEFAULT_SR = 22050


def ensure_dir(path: str | Path) -> Path:
    """Create directory if it does not exist and return Path."""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def load_audio(path: str | Path, sr: int = DEFAULT_SR, mono: bool = True) -> Tuple[np.ndarray, int]:
    """Load an audio file and normalize peak to <= 1.0 if needed."""
    y, actual_sr = librosa.load(str(path), sr=sr, mono=mono)
    return y.astype(np.float64), int(actual_sr)


def save_audio(path: str | Path, y: np.ndarray, sr: int = DEFAULT_SR, normalize: bool = True) -> None:
    """Save audio waveform to WAV file."""
    ensure_dir(Path(path).parent)
    out = np.asarray(y, dtype=np.float64)
    if normalize:
        peak = np.max(np.abs(out))
        if peak > 1e-8:
            out = 0.9 * out / peak
    sf.write(str(path), out, sr)


def hz_to_midi(freq_hz: float) -> int:
    """Convert frequency in Hz to nearest integer MIDI note number."""
    if freq_hz <= 0:
        return 0
    return int(np.round(69.0 + 12.0 * np.log2(freq_hz / 440.0)))


def midi_to_hz(midi_note: int | float) -> float:
    """Convert MIDI note number to frequency in Hz."""
    return float(440.0 * (2.0 ** ((midi_note - 69.0) / 12.0)))


def midi_to_name(midi_note: int) -> str:
    """Convert MIDI note number to human-readable pitch name (e.g., C4)."""
    return pretty_midi.note_number_to_name(int(midi_note))


def notes_to_pretty_midi(
    notes: List[Tuple[float, float, int, int]],
    program: int = 0,
    tempo: float = 120.0,
) -> pretty_midi.PrettyMIDI:
    """
    Build a PrettyMIDI object from a list of (start, end, pitch, velocity) tuples.
    """
    pm = pretty_midi.PrettyMIDI(initial_tempo=tempo)
    inst = pretty_midi.Instrument(program=program)
    for start, end, pitch, vel in notes:
        if end <= start:
            continue
        pitch_clamped = int(np.clip(pitch, 21, 108))
        vel_clamped = int(np.clip(vel, 1, 127))
        inst.notes.append(
            pretty_midi.Note(velocity=vel_clamped, pitch=pitch_clamped, start=float(start), end=float(end))
        )
    pm.instruments.append(inst)
    return pm


def read_midi_notes(midi_path: str | Path) -> List[Tuple[float, float, int]]:
    """Read (start, end, pitch) tuples from a MIDI file."""
    pm = pretty_midi.PrettyMIDI(str(midi_path))
    notes: List[Tuple[float, float, int]] = []
    for inst in pm.instruments:
        if inst.is_drum:
            continue
        for note in inst.notes:
            notes.append((float(note.start), float(note.end), int(note.pitch)))
    notes.sort(key=lambda x: (x[0], x[2]))
    return notes


def plot_waveform_and_spectrogram(
    y: np.ndarray,
    sr: int,
    title: str,
    save_path: Optional[str | Path] = None,
) -> plt.Figure:
    """Plot time-domain waveform and STFT magnitude spectrogram."""
    fig, axes = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
    times = np.arange(len(y)) / sr
    axes[0].plot(times, y, linewidth=0.7, color="#1f77b4")
    axes[0].set_title(f"{title} - Dạng sóng (Waveform)")
    axes[0].set_ylabel("Biên độ")
    axes[0].grid(True, alpha=0.3)

    D = librosa.amplitude_to_db(np.abs(librosa.stft(y, n_fft=2048, hop_length=512)), ref=np.max)
    img = librosa.display.specshow(D, sr=sr, hop_length=512, x_axis="time", y_axis="log", ax=axes[1], cmap="magma")
    axes[1].set_title(f"{title} - Phổ STFT (Log-frequency Spectrogram)")
    axes[1].set_xlabel("Thời gian (s)")
    axes[1].set_ylabel("Tần số (Hz)")
    fig.colorbar(img, ax=axes[1], format="%+2.0f dB")
    fig.tight_layout()
    if save_path is not None:
        ensure_dir(Path(save_path).parent)
        fig.savefig(str(save_path), dpi=180, bbox_inches="tight")
    return fig


def plot_piano_roll_comparison(
    gt_notes: List[Tuple[float, float, int]],
    pred_notes: List[Tuple[float, float, int]],
    title: str,
    save_path: Optional[str | Path] = None,
) -> plt.Figure:
    """Plot Ground Truth vs Predicted MIDI notes as a piano-roll."""
    fig, axes = plt.subplots(2, 1, figsize=(11, 6), sharex=True, sharey=True)

    all_pitches = [n[2] for n in gt_notes] + [n[2] for n in pred_notes]
    min_p = min(all_pitches) - 2 if all_pitches else 48
    max_p = max(all_pitches) + 2 if all_pitches else 84

    for start, end, pitch in gt_notes:
        axes[0].barh(pitch, end - start, left=start, height=0.75, color="#2ca02c", alpha=0.85, edgecolor="black", linewidth=0.4)
    axes[0].set_title(f"{title} — Ground Truth (MIDI chuẩn)")
    axes[0].set_ylabel("MIDI Pitch")
    axes[0].set_ylim(min_p, max_p)
    axes[0].grid(True, alpha=0.3)

    for start, end, pitch in pred_notes:
        axes[1].barh(pitch, end - start, left=start, height=0.75, color="#d62728", alpha=0.85, edgecolor="black", linewidth=0.4)
    axes[1].set_title(f"{title} — Dự đoán (Predicted MIDI)")
    axes[1].set_xlabel("Thời gian (s)")
    axes[1].set_ylabel("MIDI Pitch")
    axes[1].set_ylim(min_p, max_p)
    axes[1].grid(True, alpha=0.3)

    fig.tight_layout()
    if save_path is not None:
        ensure_dir(Path(save_path).parent)
        fig.savefig(str(save_path), dpi=180, bbox_inches="tight")
    return fig
