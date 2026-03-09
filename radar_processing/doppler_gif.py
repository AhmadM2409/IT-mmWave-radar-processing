from __future__ import annotations

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import imageio.v2 as imageio

from .io_bin import list_bin_files, load_cube_from_bin
from .fft import range_fft, doppler_fft


def _ensure_gif_dir(out_dir: Path) -> Path:
    gif_dir = out_dir / "gifs"
    gif_dir.mkdir(parents=True, exist_ok=True)
    return gif_dir


def cfar_1d(signal: np.ndarray, guard_len: int = 1, noise_len: int = 4, scale: float = 2.0) -> np.ndarray:
    """
    Basic CA-CFAR style detector on 1D magnitude array.
    Returns boolean array of detections.
    """
    n = signal.size
    det = np.zeros(n, dtype=bool)
    for i in range(n):
        left_start = max(0, i - guard_len - noise_len)
        left_end = max(0, i - guard_len)
        right_start = min(n, i + guard_len + 1)
        right_end = min(n, i + guard_len + noise_len + 1)

        noise_cells = []
        if left_end > left_start:
            noise_cells.append(signal[left_start:left_end])
        if right_end > right_start:
            noise_cells.append(signal[right_start:right_end])

        if not noise_cells:
            continue
        noise = np.concatenate(noise_cells)
        thr = scale * (noise.mean() + 1e-9)
        det[i] = signal[i] > thr
    return det


def run_doppler_gifs(
    cfg,
    bin_dir: str | Path,
    out_dir: str | Path,
    keyword: str = "",
    fps: int = 10,
    range_bins_crop: tuple[int, int] = (0, 30),
    vel_xlim: tuple[float, float] = (-2.0, 2.0),
    guard_len: int = 1,
    noise_len: int = 4,
    show: bool = False,
) -> None:
    """
    Builds a GIF per .bin:
      - range FFT
      - doppler FFT over chirps
      - collapse antennas
      - show range-doppler magnitude + simple CFAR detections by range bin (example)
    """
    out_dir = Path(out_dir)
    gif_dir = _ensure_gif_dir(out_dir)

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

        # Need doppler FFT over chirps_per_tx dimension:
        # rfft: frames x chirps_per_tx x tx x rx x range
        dfft = doppler_fft(rfft)  # frames x doppler_bins x tx x rx x range

        # Collapse antennas
        rd = np.abs(dfft).sum(axis=(2, 3))  # frames x doppler_bins x range

        r0, r1 = range_bins_crop
        r0 = max(0, int(r0))
        r1 = min(rd.shape[-1], int(r1))
        if r1 <= r0:
            r0, r1 = 0, min(rd.shape[-1], 30)

        frames = rd.shape[0]
        images = []

        for t in range(frames):
            img = rd[t, :, r0:r1].T  # range x doppler

            # Simple CFAR on a single collapsed slice (peak over doppler per range)
            peak_per_range = img.max(axis=1)
            det = cfar_1d(peak_per_range, guard_len=guard_len, noise_len=noise_len)

            fig = plt.figure(figsize=(7, 5))
            ax = fig.add_subplot(1, 1, 1)
            ax.imshow(img, aspect="auto", origin="lower")
            ax.set_title(f"Range-Doppler | {bin_path.name} | frame {t}")
            ax.set_xlabel("Doppler bin")
            ax.set_ylabel("Range bin (cropped)")

            # overlay detections
            det_idx = np.where(det)[0]
            if det_idx.size > 0:
                ax.scatter(
                    np.full(det_idx.size, img.shape[1] // 2),
                    det_idx,
                    s=10,
                )

            fig.tight_layout()

            # render to image array
            fig.canvas.draw()
            w, h = fig.canvas.get_width_height()

            # Works across backends more reliably
            buf = np.asarray(fig.canvas.buffer_rgba())
            frame_img = np.array(buf)[..., :3].copy()

            images.append(frame_img)

            if show:
                plt.show()
            else:
                plt.close(fig)

        gif_path = gif_dir / f"{bin_path.stem}_doppler.gif"
        imageio.mimsave(gif_path, images, fps=fps)