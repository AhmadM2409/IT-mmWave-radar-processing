from __future__ import annotations

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

from .io_bin import list_bin_files, load_cube_from_bin
from .fft import range_fft, angle_fft


def _ensure_plot_dir(out_dir: Path) -> Path:
    plot_dir = out_dir / "plots"
    plot_dir.mkdir(parents=True, exist_ok=True)
    return plot_dir


def run_xy_motion_map(
    cfg,
    bin_dir: str | Path,
    out_dir: str | Path,
    keyword: str = "",
    num_angle_bins: int = 64,
    num_range_bins: int = 20,
    blind_zone_bins: int = 2,
    x_cm_lim: tuple[float, float] = (-20.0, 20.0),
    y_cm_lim: tuple[float, float] = (0.0, 30.0),
    show: bool = True,
) -> None:
    """
    Angle-range -> XY "long exposure" motion map:
      - range FFT
      - form virtual antenna vector (tx*rx)
      - angle FFT
      - accumulate magnitude over time into an angle-range map
      - convert polar-like bins to XY fan plot
    """
    out_dir = Path(out_dir)
    plot_dir = _ensure_plot_dir(out_dir)

    bins = list_bin_files(bin_dir, keyword=keyword)
    if not bins:
        raise FileNotFoundError(f"No .bin files found in {bin_dir} (keyword={keyword!r})")

    for bin_path in bins:
        cube = load_cube_from_bin(
            bin_path=bin_path,
            num_adc_samples=cfg.num_adc_samples,
            num_chirps_per_frame=cfg.num_chirps_per_frame,
            num_tx=cfg.num_tx,
            num_rx=cfg.num_rx,
        )
        rfft = range_fft(cube, n=cfg.num_adc_samples)

        # Average over chirps to get (frames, tx, rx, range)
        rmean = rfft.mean(axis=1)  # frames x tx x rx x range

        # Select range bins
        rmean = rmean[..., :num_range_bins]

        # Create virtual antenna axis: (tx, rx) -> virt_ant
        frames = rmean.shape[0]
        virt = rmean.reshape(frames, cfg.num_tx * cfg.num_rx, num_range_bins)  # frames x virt_ant x range

        # For each range bin, angle FFT over virt_ant
        angle_range_accum = np.zeros((num_angle_bins, num_range_bins), dtype=np.float32)

        for f in range(frames):
            # shape: virt_ant x range
            v = virt[f].T  # range x virt_ant
            a = angle_fft(v, n_angle=num_angle_bins)  # range x angle
            a_mag = np.abs(a).T  # angle x range
            angle_range_accum += a_mag.astype(np.float32)

        # blind zone
        if blind_zone_bins > 0:
            angle_range_accum[:, :blind_zone_bins] = 0

        # Build fan plot in XY (rough mapping)
        # Angle bins -> [-90, 90] degrees
        angles = np.linspace(-np.pi / 2, np.pi / 2, num_angle_bins)
        # Range bins -> cm (simple linear mapping to y_cm_lim max)
        ranges_cm = np.linspace(0, float(y_cm_lim[1]), num_range_bins)

        X = np.zeros((num_angle_bins, num_range_bins), dtype=np.float32)
        Y = np.zeros((num_angle_bins, num_range_bins), dtype=np.float32)
        for i, ang in enumerate(angles):
            X[i, :] = ranges_cm * np.sin(ang)
            Y[i, :] = ranges_cm * np.cos(ang)

        plt.figure(figsize=(7, 6))
        plt.pcolormesh(X, Y, angle_range_accum, shading="auto")
        plt.title(f"XY Motion Map - {bin_path.name}")
        plt.xlabel("X (cm)")
        plt.ylabel("Y (cm)")
        plt.xlim(*x_cm_lim)
        plt.ylim(*y_cm_lim)
        plt.colorbar(label="Accumulated magnitude (a.u.)")
        plt.tight_layout()

        plot_path = plot_dir / f"{bin_path.stem}_xy.png"
        plt.savefig(plot_path, dpi=150)

        if show:
            plt.show()
        else:
            plt.close()