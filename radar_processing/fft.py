from __future__ import annotations
import numpy as np


def range_fft(cube: np.ndarray, n: int | None = None) -> np.ndarray:
    """
    Range FFT over last axis (samples).
    cube shape: (..., samples)
    """
    return np.fft.fft(cube, n=n, axis=-1)


def doppler_fft(range_fft_cube: np.ndarray) -> np.ndarray:
    """
    Doppler FFT over chirp axis.
    Expected shape: frames x chirps x tx x rx x range_bins
    We apply FFT over axis=1 (chirps).
    """
    return np.fft.fftshift(np.fft.fft(range_fft_cube, axis=1), axes=1)


def angle_fft(virt_ant_data: np.ndarray, n_angle: int = 64) -> np.ndarray:
    """
    Angle FFT over virtual antenna axis.
    virt_ant_data shape: (..., num_virtual_ant)
    Returns: (..., n_angle)
    """
    return np.fft.fftshift(np.fft.fft(virt_ant_data, n=n_angle, axis=-1), axes=-1)