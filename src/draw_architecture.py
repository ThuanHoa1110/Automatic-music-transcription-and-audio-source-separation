"""
Generate a clean, publication-quality System Architecture Block Diagram
for Chapter 3.1 of the report (`outputs/real/figures/fig0_system_architecture.png`).
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


def _draw_box(ax, x, y, w, h, text, fc="#EAF2F8", ec="#1B365D", text_color="#0B1F3A", fontsize=9.5, bold=False):
    box = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.04",
        facecolor=fc,
        edgecolor=ec,
        linewidth=1.5,
    )
    ax.add_patch(box)
    ax.text(
        x + w / 2,
        y + h / 2,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        color=text_color,
        fontweight="bold" if bold else "normal",
        family="DejaVu Sans",
    )


def _draw_arrow(ax, x1, y1, x2, y2, color="#2C3E50"):
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.25,head_length=0.4", color=color, lw=1.4),
    )


def draw_architecture(save_path: str | Path = "outputs/real/figures/fig0_system_architecture.png") -> None:
    fig, ax = plt.subplots(figsize=(12, 7.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 7.5)
    ax.axis("off")

    # Title
    ax.text(
        6.0,
        7.2,
        "SƠ ĐỒ KIẾN TRÚC TỔNG THỂ HỆ THỐNG (AMT & AUDIO SOURCE SEPARATION)",
        ha="center",
        va="center",
        fontsize=12.5,
        fontweight="bold",
        color="#1B365D",
    )

    # Layer 1: Input & Preprocessing
    _draw_box(ax, 0.4, 5.5, 2.5, 1.1, "Đầu vào Âm thanh\n(WAV 22050 Hz)\n1 kênh / 2 kênh", fc="#D6EAF8", bold=True)
    _draw_box(ax, 3.5, 5.5, 3.0, 1.1, "Tiền xử lý Tín hiệu (DSP)\nFraming (N=4096 / 2048)\nHann Window & STFT", fc="#E8F8F5", ec="#117864", bold=True)
    _draw_box(ax, 7.2, 5.5, 4.4, 1.1, "Tầng Dữ liệu & Giao diện\n• data/real/ (6 bản thu thật riêng biệt)\n• Streamlit Web App (app.py)", fc="#FEF9E7", ec="#B7950B")

    _draw_arrow(ax, 2.95, 6.05, 3.45, 6.05)

    # Layer 2: Two Core Modules
    # Left: Source Separation
    _draw_box(ax, 0.4, 2.7, 5.3, 2.2, "", fc="#F4F6F7", ec="#2874A6")
    ax.text(3.05, 4.65, "MODULE 1: TÁCH NGUỒN ÂM THANH (SOURCE SEPARATION)", ha="center", va="center", fontsize=9.5, fontweight="bold", color="#1B4F72")
    _draw_box(ax, 0.65, 3.6, 2.25, 0.8, "Đa kênh (2 mic):\nCentering → Whitening\n→ FastICA", fc="#D4E6F1", ec="#2874A6", fontsize=8.5)
    _draw_box(ax, 3.2, 3.6, 2.25, 0.8, "Đơn kênh (1 mic):\nSparse NMF (V ≈ WH)\n+ Centroid Grouping", fc="#D4E6F1", ec="#2874A6", fontsize=8.5)
    _draw_box(ax, 1.4, 2.85, 3.3, 0.55, "Wiener Soft Mask & ISTFT\n→ Tín hiệu nguồn sạch (.wav)", fc="#EBF5FB", ec="#2874A6", fontsize=8.5)
    _draw_arrow(ax, 4.3, 3.55, 3.6, 3.45)

    # Right: AMT
    _draw_box(ax, 6.3, 2.7, 5.3, 2.2, "", fc="#F4F6F7", ec="#1E8449")
    ax.text(8.95, 4.65, "MODULE 2: CHUYỂN ĐỔI ÂM NHẠC TỰ ĐỘNG (AMT)", ha="center", va="center", fontsize=9.5, fontweight="bold", color="#145A32")
    _draw_box(ax, 6.55, 3.55, 2.3, 0.85, "Đơn âm (Monophonic):\nFFT Autocorrelation (f0)\n+ HFC Onset Detector", fc="#D5F5E3", ec="#1E8449", fontsize=8.5)
    _draw_box(ax, 9.15, 3.55, 2.2, 0.85, "Đa âm (Polyphonic):\nTừ điển họa âm W\n+ Sparse NMF (H)", fc="#D5F5E3", ec="#1E8449", fontsize=8.5)
    _draw_box(ax, 7.1, 2.85, 3.7, 0.55, "Collector (lọc < 100 ms) & Piano-roll\n→ Chuỗi nốt MIDI chuẩn (.mid)", fc="#EAFAF1", ec="#1E8449", fontsize=8.5)
    _draw_arrow(ax, 7.7, 3.5, 8.2, 3.45)
    _draw_arrow(ax, 10.25, 3.5, 9.7, 3.45)

    # Arrows from Preprocessing to Modules
    _draw_arrow(ax, 4.5, 5.45, 3.05, 4.95)
    _draw_arrow(ax, 5.5, 5.45, 8.95, 4.95)

    # Combined Pipeline arrow from Separation to AMT
    _draw_arrow(ax, 5.75, 3.12, 6.25, 3.95, color="#C0392B")
    ax.text(6.0, 3.7, "Pipeline\nkết hợp", ha="center", va="center", fontsize=8, fontweight="bold", color="#C0392B", bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="#C0392B", lw=0.8))

    # Layer 3: Evaluation & Outputs
    _draw_box(ax, 0.8, 0.5, 4.5, 1.4, "Đánh giá Tách nguồn (mir_eval)\n• SDR (Signal-to-Distortion Ratio)\n• SIR (Signal-to-Interference Ratio)\n• SAR (Signal-to-Artifacts Ratio)", fc="#FDEDEC", ec="#922B21", fontsize=9)
    _draw_box(ax, 6.7, 0.5, 4.5, 1.4, "Đánh giá AMT (mir_eval)\n• Note-level Precision, Recall, F1-score\n• Average Overlap & Piano-roll\n• Xuất file MIDI & Biểu đồ phân tích", fc="#F4ECF7", ec="#6C3483", fontsize=9)

    _draw_arrow(ax, 3.05, 2.65, 3.05, 1.95)
    _draw_arrow(ax, 8.95, 2.65, 8.95, 1.95)

    fig.tight_layout()
    out = Path(save_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(out), dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved architecture diagram to {out}")


if __name__ == "__main__":
    draw_architecture()
