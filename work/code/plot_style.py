"""Self-contained publication-grade Matplotlib styling helper (preset: math).

Zero external dependencies beyond matplotlib. Compatible with offline/CI runs
(text.usetex=False, mathtext.fontset='cm', pdf.fonttype=42).
"""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt

# Colorblind-safe high-contrast academic palette (paired with distinct linestyles/markers)
PALETTE = {
    "navy":   "#004488",
    "red":    "#BB5566",
    "ochre":  "#DDAA33",
    "teal":   "#009988",
    "purple": "#773399",
    "slate":  "#444444",
    "gray":   "#888888",
}


def apply_math_style(width: float = 6.2, height_ratio: float = 0.44) -> tuple[float, float]:
    """Configure crisp mathematical-physics journal styling."""
    height = round(width * height_ratio, 3)
    plt.rcParams.update(
        {
            "figure.figsize": (width, height),
            "figure.dpi": 150,
            "font.family": "serif",
            "font.serif": ["DejaVu Serif", "Times New Roman", "Computer Modern Roman"],
            "font.size": 8.5,
            "axes.titlesize": 9.0,
            "axes.labelsize": 8.5,
            "xtick.labelsize": 7.8,
            "ytick.labelsize": 7.8,
            "legend.fontsize": 7.2,
            "legend.frameon": True,
            "legend.framealpha": 0.92,
            "legend.edgecolor": "#CCCCCC",
            "legend.handlelength": 2.0,
            "mathtext.fontset": "cm",
            "text.usetex": False,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "axes.linewidth": 0.75,
            "axes.grid": True,
            "grid.color": "#D8D8D8",
            "grid.linestyle": ":",
            "grid.linewidth": 0.55,
            "xtick.direction": "in",
            "ytick.direction": "in",
            "xtick.top": True,
            "ytick.right": True,
            "xtick.major.width": 0.7,
            "ytick.major.width": 0.7,
            "xtick.minor.visible": True,
            "ytick.minor.visible": True,
            "lines.linewidth": 1.35,
            "lines.markersize": 4.2,
            "savefig.bbox": "tight",
        }
    )
    return (width, height)


def save_figure(fig: plt.Figure, out_dir: Path, stem: str, dpi: int = 300) -> tuple[Path, Path]:
    """Save vector PDF and 300 DPI PNG visual-inspection preview."""
    out_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = out_dir / f"{stem}.pdf"
    png_path = out_dir / f"{stem}_preview.png"
    fig.savefig(pdf_path, format="pdf", bbox_inches="tight", pad_inches=0.04)
    fig.savefig(png_path, format="png", dpi=dpi, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)
    return pdf_path, png_path
