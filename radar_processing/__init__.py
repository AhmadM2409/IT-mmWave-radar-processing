"""
radar_processing package.

Run via:
    python -m radar_processing.main --cfg <path.cfg> --bin-dir <bin_folder> --out outputs --mode all
"""

from .mmwave_cfg import MmwaveConfig, parse_mmwave_cfg

__all__ = [
    "MmwaveConfig",
    "parse_mmwave_cfg",
]