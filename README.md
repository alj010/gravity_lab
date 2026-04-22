# tilt-analysis

Python port of two Mathematica 12.1 notebooks used for tilt-control calibration
and run-data visualization in the HSU Gravity experiment (Oct 11 2022).

| Original notebook | What it did |
|---|---|
| `tilt_calibration_plot_10_11_2022.nb` | Scatter plot of applied voltage vs. tilt (μrad) with quadratic fit |
| `tilt_plots_10_11_2022.nb` | Import and plot tilt data from a `.dat` run file |

---

## Outputs

Running the script produces three PNG files in the current directory:

| File | Description |
|---|---|
| `tilt_calibration_plot.png` | Calibration scatter + quadratic fit curve |
| `tilt_plot_ch1.png` | Run data – channel 1 |
| `tilt_plot_ch2.png` | Run data – channel 2 (requires ≥ 3 columns in `.dat`) |

---

## Requirements

```
numpy
matplotlib
```

Install with:

```bash
pip install numpy matplotlib
```

---

## Usage

```bash
# Basic — uses the hardcoded default path for the .dat file
python tilt_analysis.py

# Specify a different run file
python tilt_analysis.py --dat path/to/RunXXXX.dat

# Save figures without displaying them (useful on headless servers)
python tilt_analysis.py --no-show

# Combine flags
python tilt_analysis.py --dat data/Run1295.dat --no-show
```

---

## Data format

### Calibration data

| Applied Voltage (V) | Tilt (μrad) |
|---|---|
| 0 | −2.0 |
| 1 | −7.0 |
| 2 | −29.0 |
| 3 | −86.0 |
| 4 | −155.0 |
| 5 | −281.0 |

### Run `.dat` files

Expected format: whitespace-delimited, no header row.

```
<sample_index>  <channel_1>  [channel_2]  ...
```

- Column 0 → x-axis (sample index or time)
- Column 1 → tilt channel 1 (μrad)
- Column 2 → tilt channel 2 (optional)

## Repository structure

```
tilt-analysis/
├── tilt_analysis.py          # main script
├── README.md
└── data/                     # put your .dat files here (not tracked by git)
    └── .gitkeep
```

Add a `.gitignore` to exclude data files and generated PNGs if needed:

```gitignore
data/
*.png
__pycache__/
*.pyc
```
