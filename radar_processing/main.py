from __future__ import annotations

import argparse
from pathlib import Path

from .mmwave_cfg import parse_mmwave_cfg
from .phase_pipeline import run_phase_pipeline
from .rti_heatmap import run_rti_heatmaps
from .xy_heatmap import run_xy_motion_map
from .doppler_gif import run_doppler_gifs


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="radar-processing",
        description="Run TI mmWave raw ADC processing pipelines using a TI .cfg file.",
    )
    p.add_argument("--cfg", required=True, help="Path to TI mmWave .cfg file (e.g., 1843RangeDoppler.cfg)")
    p.add_argument("--bin-dir", required=True, help="Folder containing .bin recordings")
    p.add_argument("--out", default="outputs", help="Output folder (default: outputs)")
    p.add_argument(
        "--mode",
        default="all",
        choices=["phase", "rti", "xy", "doppler-gif", "all"],
        help="Which pipeline to run",
    )
    p.add_argument("--keyword", default="", help="Only process .bin files whose filename contains this substring")
    p.add_argument("--no-show", action="store_true", help="Do not open interactive plot windows")

    # Phase options
    p.add_argument(
        "--range-gate",
        nargs=2,
        type=int,
        default=[1, 4],
        metavar=("START_BIN", "END_BIN"),
        help="Phase pipeline range gate (inclusive). Default: 1 4",
    )

    # RTI options
    p.add_argument("--max-range-cm", type=float, default=30.0, help="RTI max range for plot scaling (cm)")

    # XY options
    p.add_argument("--xy-angle-bins", type=int, default=64, help="XY angle FFT bins (default 64)")
    p.add_argument("--xy-range-bins", type=int, default=20, help="XY number of range bins to use (default 20)")
    p.add_argument("--xy-blind-zone", type=int, default=2, help="XY blind zone bins to zero (default 2)")
    p.add_argument("--xy-xlim", nargs=2, type=float, default=[-20.0, 20.0], help="XY x limits (cm)")
    p.add_argument("--xy-ylim", nargs=2, type=float, default=[0.0, 30.0], help="XY y limits (cm)")

    # GIF options
    p.add_argument("--gif-fps", type=int, default=10, help="GIF frames per second (default 10)")
    p.add_argument("--gif-range-crop", nargs=2, type=int, default=[0, 30], help="GIF range bin crop [start end)")
    p.add_argument("--cfar-guard", type=int, default=1, help="CFAR guard length (default 1)")
    p.add_argument("--cfar-noise", type=int, default=4, help="CFAR noise length (default 4)")

    return p


def main() -> None:
    args = build_parser().parse_args()
    show = not args.no_show

    cfg = parse_mmwave_cfg(args.cfg)

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    mode = args.mode
    keyword = args.keyword

    if mode in ("phase", "all"):
        start_bin, end_bin = args.range_gate
        run_phase_pipeline(
            cfg=cfg,
            bin_dir=args.bin_dir,
            out_dir=out_dir,
            range_gate_start=start_bin,
            range_gate_end=end_bin,
            keyword=keyword,
            show=show,
        )

    if mode in ("rti", "all"):
        run_rti_heatmaps(
            cfg=cfg,
            bin_dir=args.bin_dir,
            out_dir=out_dir,
            max_range_cm=args.max_range_cm,
            keyword=keyword,
            show=show,
        )

    if mode in ("xy", "all"):
        run_xy_motion_map(
            cfg=cfg,
            bin_dir=args.bin_dir,
            out_dir=out_dir,
            keyword=keyword,
            num_angle_bins=args.xy_angle_bins,
            num_range_bins=args.xy_range_bins,
            blind_zone_bins=args.xy_blind_zone,
            x_cm_lim=(args.xy_xlim[0], args.xy_xlim[1]),
            y_cm_lim=(args.xy_ylim[0], args.xy_ylim[1]),
            show=show,
        )

    if mode in ("doppler-gif", "all"):
        run_doppler_gifs(
            cfg=cfg,
            bin_dir=args.bin_dir,
            out_dir=out_dir,
            keyword=keyword,
            fps=args.gif_fps,
            range_bins_crop=(args.gif_range_crop[0], args.gif_range_crop[1]),
            guard_len=args.cfar_guard,
            noise_len=args.cfar_noise,
            show=False,  # GIF mode shouldn't pop windows by default
        )


if __name__ == "__main__":
    main()