# TI mmWave Radar Processing Toolkit

A lightweight Python toolkit for processing **TI mmWave radar raw ADC recordings (.bin)** using the radar configuration `.cfg` file.

This project provides modular pipelines for analyzing radar recordings from sensors such as **TI IWR1843 / AWR1843**. It converts raw radar ADC recordings into interpretable visualizations and signals including phase extraction, motion maps, RTI heatmaps, and Doppler animations.

---

# Features

The toolkit includes several radar processing pipelines.

| Mode | Description |
|-----|-------------|
| `phase` | Extract phase and amplitude signals from a range gate |
| `rti` | Generate Range-Time Intensity heatmaps |
| `xy` | Convert angle-range maps into XY motion maps |
| `doppler-gif` | Generate Doppler map animations with CFAR detection |
| `all` | Run every processing pipeline |

Outputs are automatically saved into structured folders:

```
outputs/
├─ csv/
├─ plots/
└─ gifs/
```

---

# Installation

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/radar-processing.git
cd radar-processing
```

Create a virtual environment.

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

# Project Structure

```
radar-processing/
│
├─ radar_processing/
│  ├─ main.py
│  ├─ mmwave_cfg.py
│  ├─ io_bin.py
│  ├─ fft.py
│  ├─ phase_pipeline.py
│  ├─ rti_heatmap.py
│  ├─ xy_heatmap.py
│  └─ doppler_gif.py
│
├─ configs/
│  └─ 1843RangeDoppler.cfg
│
├─ bin_files/
│
├─ outputs/
│
├─ requirements.txt
└─ README.md
```

---

# Required Inputs

Two inputs are required to run the processing pipelines.

## 1. Radar Configuration File

A **TI mmWave radar configuration file**.

Example:

```
configs/1843RangeDoppler.cfg
```

This file defines radar parameters including:

- ADC samples
- chirps per frame
- transmit and receive antennas
- radar bandwidth
- frame configuration

The toolkit parses this file automatically to configure the processing pipeline.

---

## 2. Raw Radar Data

Radar ADC recordings saved as:

```
.bin
```

Place your recordings inside:

```
bin_files/
```

Example:

```
bin_files/
├─ breathing.bin
├─ movement.bin
└─ experiment1.bin
```

---

# Basic Usage

Run commands from the **root project directory**.

## Run all processing pipelines

```bash
python -m radar_processing.main \
--cfg configs/1843RangeDoppler.cfg \
--bin-dir bin_files \
--mode all
```

---

## Run a specific pipeline

Example: generate only the XY motion map.

```bash
python -m radar_processing.main \
--cfg configs/1843RangeDoppler.cfg \
--bin-dir bin_files \
--mode xy
```

---

# Processing Parameters

Processing behavior can be customized using command line parameters.

---

## Phase extraction

Define the **range bins used for phase extraction**.

```
--range-gate START END
```

Example:

```
--range-gate 1 4
```

This extracts phase from range bins **1 through 4**.

---

## RTI range scaling

Control the maximum plotted range.

```
--max-range-cm
```

Example:

```
--max-range-cm 50
```

---

## XY motion map parameters

Control resolution and blind zone removal.

```
--xy-angle-bins
--xy-range-bins
--xy-blind-zone
```

Example:

```
--xy-angle-bins 64
--xy-range-bins 20
--xy-blind-zone 2
```

---

## Doppler animation settings

Configure Doppler GIF generation.

```
--gif-fps
--gif-range-crop
--cfar-guard
--cfar-noise
```

Example:

```
--gif-fps 10
--gif-range-crop 0 30
```

---

# Example Commands

## Phase extraction only

```bash
python -m radar_processing.main \
--cfg configs/1843RangeDoppler.cfg \
--bin-dir bin_files \
--mode phase \
--range-gate 1 4
```

---

## Generate Doppler animation

```bash
python -m radar_processing.main \
--cfg configs/1843RangeDoppler.cfg \
--bin-dir bin_files \
--mode doppler-gif
```

---

# Output Files

| Output | Description |
|------|-------------|
| `phase.csv` | Phase vs frame data |
| `phase.png` | Phase and amplitude plot |
| `rti.png` | Range-Time intensity heatmap |
| `xy.png` | XY motion map |
| `doppler.gif` | Doppler animation |

All results are saved automatically inside the **outputs** folder.

---

# Notes

- The toolkit assumes **interleaved I/Q int16 radar data**
- The `.cfg` file must match the radar recording configuration
- Minor Matplotlib warnings may appear for fan-shaped XY plots depending on backend (these are harmless)

---

# Future Improvements

Potential extensions for this toolkit include:

- real-time radar streaming support
- 3D angle estimation
- radar point-cloud generation
- target tracking filters
- micro-Doppler analysis
- calibrated physical range estimation

---

# License

MIT License

---

# Author

Ahmad Mostafa

GitHub

https://github.com/AhmadM2409

Radar signal processing experiments and research tools.