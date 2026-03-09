from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from .io_bin import list_bin_files, load_cube_from_bin
from .fft import range_fft


def _ensure_dirs(out_dir: Path):
    csv_dir = out_dir / "csv"
    plot_dir = out_dir / "plots"

    csv_dir.mkdir(parents=True, exist_ok=True)
    plot_dir.mkdir(parents=True, exist_ok=True)

    return csv_dir, plot_dir


def run_phase_pipeline(
    cfg,
    bin_dir,
    out_dir,
    range_gate_start=1,
    range_gate_end=4,
    keyword="",
    show=True,
):
    """
    Phase extraction pipeline.

    Steps
    -----
    1. Load bin file
    2. Range FFT
    3. Select range gate
    4. Average complex signal
    5. Compute unwrapped phase
    6. Save CSV + plot
    """

    out_dir = Path(out_dir)
    csv_dir, plot_dir = _ensure_dirs(out_dir)

    bins = list_bin_files(bin_dir, keyword=keyword)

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

        # Range FFT
        rfft = range_fft(cube, cfg.num_adc_samples)

        start = int(range_gate_start)
        end = int(range_gate_end)

        gate = rfft[..., start : end + 1]

        # average complex signal
        sig = gate.mean(axis=(1, 2, 3, 4))

        phase = np.unwrap(np.angle(sig))
        amplitude = np.abs(sig)

        df = pd.DataFrame(
            {
                "frame": np.arange(len(phase)),
                "phase_unwrapped": phase,
                "amplitude": amplitude,
            }
        )

        csv_path = csv_dir / f"{bin_path.stem}_phase.csv"
        df.to_csv(csv_path, index=False)

        # Plot
        fig = plt.figure(figsize=(10, 6))

        ax1 = fig.add_subplot(2, 1, 1)
        ax1.plot(df["frame"], df["phase_unwrapped"])
        ax1.set_title(f"Unwrapped Phase - {bin_path.name}")
        ax1.set_xlabel("Frame")
        ax1.set_ylabel("Phase (rad)")
        ax1.grid(True)

        ax2 = fig.add_subplot(2, 1, 2)
        ax2.plot(df["frame"], df["amplitude"])
        ax2.set_title("Signal Amplitude")
        ax2.set_xlabel("Frame")
        ax2.set_ylabel("Magnitude")
        ax2.grid(True)

        fig.tight_layout()

        plot_path = plot_dir / f"{bin_path.stem}_phase.png"
        fig.savefig(plot_path, dpi=150)

        if show:
            plt.show()
        else:
            plt.close(fig)