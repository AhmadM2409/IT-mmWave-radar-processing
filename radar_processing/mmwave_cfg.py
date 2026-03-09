from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Any


@dataclass(frozen=True)
class MmwaveConfig:
    # parsed essentials
    num_adc_samples: int
    num_rx: int
    num_tx: int
    chirp_start_idx: int
    chirp_end_idx: int
    num_loops: int  # loops per frame
    num_chirps_per_frame: int

    # optional radar params (useful for axis scaling)
    start_freq_ghz: float | None = None
    freq_slope_mhz_us: float | None = None
    dig_out_sample_rate_ksps: float | None = None

    @property
    def num_chirps_configured(self) -> int:
        """chirps per loop in chirpCfg space (end-start+1)."""
        return (self.chirp_end_idx - self.chirp_start_idx + 1)

    @property
    def num_virtual_ant(self) -> int:
        return self.num_rx * self.num_tx


def _count_bits(x: int) -> int:
    return bin(x).count("1")


def parse_mmwave_cfg(cfg_path: str | Path) -> MmwaveConfig:
    """
    Parses a TI mmWave .cfg file (e.g. xWR1843 mmWave demo format).
    We extract:
      - numAdcSamples from profileCfg
      - rx/tx enables from channelCfg
      - chirp indices and loops from frameCfg
    """
    cfg_path = Path(cfg_path)
    if not cfg_path.exists():
        raise FileNotFoundError(f"cfg not found: {cfg_path}")

    # Defaults / placeholders
    num_adc_samples: int | None = None
    rx_mask: int | None = None
    tx_mask: int | None = None
    chirp_start_idx: int | None = None
    chirp_end_idx: int | None = None
    num_loops: int | None = None

    start_freq_ghz: float | None = None
    freq_slope_mhz_us: float | None = None
    dig_out_sample_rate_ksps: float | None = None

    with cfg_path.open("r", encoding="utf-8", errors="ignore") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("%") or line.startswith("#"):
                continue

            parts = line.split()
            cmd = parts[0]

            if cmd == "profileCfg":
                # Common format (mmWave demo):
                # profileCfg <profileId> <startFreqGHz> <idleTime> <adcStartTime> <rampEndTime>
                #           <txOutPower> <txPhaseShifter> <freqSlopeMHz/us> <txStartTime>
                #           <numAdcSamples> <digOutSampleRate> ...
                # Indices can vary in custom configs, but in TI demo this is consistent:
                # startFreq at [2], slope at [8], numAdcSamples at [10], digOutSampleRate at [11]
                try:
                    start_freq_ghz = float(parts[2])
                except Exception:
                    pass
                try:
                    freq_slope_mhz_us = float(parts[8])
                except Exception:
                    pass
                try:
                    num_adc_samples = int(parts[10])
                except Exception:
                    pass
                try:
                    dig_out_sample_rate_ksps = float(parts[11])
                except Exception:
                    pass

            elif cmd == "channelCfg":
                # channelCfg <rxChannelEn> <txChannelEn> <cascading>
                # rxChannelEn is bitmask of enabled RX channels, txChannelEn bitmask of enabled TX.
                try:
                    rx_mask = int(parts[1])
                    tx_mask = int(parts[2])
                except Exception:
                    pass

            elif cmd == "frameCfg":
                # frameCfg <chirpStartIdx> <chirpEndIdx> <numLoops> <numFrames> <framePeriodicity> ...
                try:
                    chirp_start_idx = int(parts[1])
                    chirp_end_idx = int(parts[2])
                    num_loops = int(parts[3])
                except Exception:
                    pass

    if num_adc_samples is None:
        raise ValueError("Could not parse numAdcSamples from profileCfg in .cfg")
    if rx_mask is None or tx_mask is None:
        raise ValueError("Could not parse channelCfg rx/tx masks from .cfg")
    if chirp_start_idx is None or chirp_end_idx is None or num_loops is None:
        raise ValueError("Could not parse frameCfg (chirp indices / loops) from .cfg")

    num_rx = _count_bits(rx_mask)
    num_tx = _count_bits(tx_mask)
    if num_rx <= 0 or num_tx <= 0:
        raise ValueError(f"Invalid rx/tx enable masks. rx_mask={rx_mask}, tx_mask={tx_mask}")

    num_chirps_per_frame = (chirp_end_idx - chirp_start_idx + 1) * num_loops

    return MmwaveConfig(
        num_adc_samples=num_adc_samples,
        num_rx=num_rx,
        num_tx=num_tx,
        chirp_start_idx=chirp_start_idx,
        chirp_end_idx=chirp_end_idx,
        num_loops=num_loops,
        num_chirps_per_frame=num_chirps_per_frame,
        start_freq_ghz=start_freq_ghz,
        freq_slope_mhz_us=freq_slope_mhz_us,
        dig_out_sample_rate_ksps=dig_out_sample_rate_ksps,
    )