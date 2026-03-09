from __future__ import annotations

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

from .io_bin import list_bin_files, load_cube_from_bin
from .fft import range_fft


def _ensure_plot_dir(out_dir: Path):
    plot_dir = out_dir / "plots"
    plot_dir.mkdir(parents=True, exist_ok=True)
    return plot_dir


def run_rti_heatmaps(
    cfg,
    bin_dir,
    out_dir,
    max_range_cm=30,
    keyword="",
    show=True,
):
    """
    Range Time Intensity (RTI) heatmap
    """

    out_dir = Path(out_dir)
    plot_dir = _ensure_plot_dir(out_dir)

    bins = list_bin_files(bin_dir, keyword)

    if not bins:
        raise FileNotFoundError("No .bin files found")

    for bin_path in bins:

        cube = load_cube_from_bin(
            bin_path,
            cfg.num_adc_samples,
            cfg.num_chirps_per_frame,
            cfg.num_tx,
            cfg.num_rx,
        )

        rfft = range_fft(cube, cfg.num_adc_samples)

        # magnitude
        mag = np.abs(rfft)

        # average chirps
        mag = mag.mean(axis=1)

        # sum antennas
        mag = mag.sum(axis=(1, 2))

        frames = mag.shape[0]
        range_bins = mag.shape[1]

        ranges_cm = np.linspace(0, max_range_cm, range_bins)

        plt.figure(figsize=(10, 5))

        plt.imshow(
            mag.T,
            aspect="auto",
            origin="lower",
            extent=[0, frames, ranges_cm[0], ranges_cm[-1]],
        )

        plt.title(f"RTI Heatmap - {bin_path.name}")
        plt.xlabel("Frame")
        plt.ylabel("Range (cm)")

        plt.colorbar(label="Magnitude")

        plt.tight_layout()

        plot_path = plot_dir / f"{bin_path.stem}_rti.png"
        plt.savefig(plot_path, dpi=150)

        if show:
            plt.show()
        else:
            plt.close()