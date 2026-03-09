from __future__ import annotations

from pathlib import Path
import numpy as np
from typing import Iterator


def list_bin_files(bin_dir: str | Path, keyword: str = "") -> list[Path]:
    bin_dir = Path(bin_dir)
    if not bin_dir.exists():
        raise FileNotFoundError(f"bin_dir not found: {bin_dir}")
    files = sorted([p for p in bin_dir.iterdir() if p.is_file() and p.suffix.lower() == ".bin"])
    if keyword:
        files = [p for p in files if keyword in p.name]
    return files


def read_bin_as_iq_int16(path: str | Path) -> np.ndarray:
    """
    Read raw .bin as interleaved int16 I/Q samples.
    Returns a 1D array of int16.
    """
    path = Path(path)
    data = np.fromfile(str(path), dtype=np.int16)
    if data.size % 2 != 0:
        # drop the last sample if odd (shouldn't happen but keeps robustness)
        data = data[: data.size - 1]
    return data


def iq_to_complex(iq_int16: np.ndarray) -> np.ndarray:
    """
    Convert interleaved int16 IQ to complex64.
    """
    i = iq_int16[0::2].astype(np.float32)
    q = iq_int16[1::2].astype(np.float32)
    return (i + 1j * q).astype(np.complex64)


def reshape_frames(
    iq_complex: np.ndarray,
    num_adc_samples: int,
    num_chirps_per_frame: int,
    num_tx: int,
    num_rx: int,
) -> np.ndarray:
    """
    Reshape into:
      frames x chirps x tx x rx x samples

    Assumes chirps are ordered with TX cycling inside chirps.
    """
    samples_per_frame = num_chirps_per_frame * num_rx * num_adc_samples
    total_frames = iq_complex.size // samples_per_frame
    if total_frames <= 0:
        raise ValueError("Not enough samples for even one frame. Check cfg vs recording.")

    trimmed = iq_complex[: total_frames * samples_per_frame]
    # First reshape: frames x (chirps * rx * samples)
    x = trimmed.reshape((total_frames, num_chirps_per_frame, num_rx, num_adc_samples))

    # If MIMO, chirps are effectively (loops * chirps_in_loop) and TX may cycle.
    # Many TI demos interleave TX by chirp. We reshape chirps dimension into (chirps, tx?)
    # We handle this by splitting chirps into [num_chirps_per_frame/num_tx, num_tx]
    if num_chirps_per_frame % num_tx != 0:
        # Fall back: treat as tx=1 (or unknown); still return a tx axis of 1
        return x[:, :, None, :, :]

    chirps_per_tx = num_chirps_per_frame // num_tx
    x = x.reshape((total_frames, chirps_per_tx, num_tx, num_rx, num_adc_samples))
    return x


def load_cube_from_bin(
    bin_path: str | Path,
    num_adc_samples: int,
    num_chirps_per_frame: int,
    num_tx: int,
    num_rx: int,
) -> np.ndarray:
    """
    Returns cube: frames x chirps_per_tx x tx x rx x samples
    """
    iq_int16 = read_bin_as_iq_int16(bin_path)
    iq_complex = iq_to_complex(iq_int16)
    cube = reshape_frames(
        iq_complex=iq_complex,
        num_adc_samples=num_adc_samples,
        num_chirps_per_frame=num_chirps_per_frame,
        num_tx=num_tx,
        num_rx=num_rx,
    )
    return cube