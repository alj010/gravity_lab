"""
tilt_analysis.py

Translated from two Mathematica 12.1 notebooks (Oct 11 2022):
  - tilt_calibration_plot_10_11_2022.nb
  - tilt_plots_10_11_2022.nb

Usage
-----
    python tilt_analysis.py                        # uses default DATA_PATH
    python tilt_analysis.py --dat path/to/Run.dat  # specify .dat file
    python tilt_analysis.py --no-show              # save only, do not display

Outputs
-------
    tilt_calibration_plot.png   Calibration scatter + quadratic fit
    tilt_plot_ch1.png           Run data channel 1 (if .dat file found)
    tilt_plot_ch2.png           Run data channel 2 (if .dat file found / ≥3 cols)
"""

import argparse
import os
import sys

import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams

# ---------------------------------------------------------------------------
# Global plot style
# Mirrors Mathematica's SetOptions[{Plot, ListPlot, ...}, BaseStyle->{12,
#   Directive[FontFamily->"Times New Roman"]}]
# ---------------------------------------------------------------------------
rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 12,
    "axes.edgecolor": "black",
    "axes.labelcolor": "black",
    "xtick.color": "black",
    "ytick.color": "black",
    "text.color": "black",
})

GOLDEN = 1.618
FIG_W  = 6.76  # inches (~485 px @ 72 dpi, matching notebook ImageSize)


# ===========================================================================
# 1.  CALIBRATION PLOT
#     Source: tilt_calibration_plot_10_11_2022.nb
#
#     Applied voltage (0–5 V) vs. tilt in μrad.  Two slightly different
#     measurement passes exist in the notebook; data_y is used for the fit
#     (as in the original), while tilt is kept for reference.
# ===========================================================================

def plot_calibration(show: bool = True) -> None:
    """Scatter plot of calibration data overlaid with a quadratic fit."""

    # Raw data from notebook  ------------------------------------------------
    # appvol / tilt  →  first pass (reference, not used in fit)
    appvol = np.array([0, 1, 2, 3, 4, 5], dtype=float)   # noqa: F841
    tilt   = np.array([-2, -8, -29, -85.5, -155, -280], dtype=float)  # noqa: F841

    # data_x / data_y  →  second pass (used for Fit[] in original)
    data_x = np.array([0, 1, 2, 3, 4, 5], dtype=float)
    data_y = np.array([-2.0, -7, -29, -86, -155, -281], dtype=float)

    # Quadratic fit  (Mathematica: Fit[data, {1, x, x^2}, x])  --------------
    coeffs = np.polyfit(data_x, data_y, deg=2)   # [a2, a1, a0]
    poly   = np.poly1d(coeffs)
    x_fit  = np.linspace(0, 5.5, 400)

    print("Calibration — quadratic fit:")
    print(f"  tilt = {coeffs[0]:.4f}·V² + {coeffs[1]:.4f}·V + {coeffs[2]:.4f}  (μrad)")

    # Plot  ------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(FIG_W, FIG_W / GOLDEN))

    ax.scatter(data_x, data_y,
               color="orange", zorder=5, label="Data")
    ax.plot(x_fit, poly(x_fit),
            color="#5E81C8", linewidth=1.6, label="Quadratic fit")

    ax.set_xlabel("Applied Voltage (V)")
    ax.set_ylabel("Tilt (\u03bcrad)")
    ax.set_title("Tilt Control Calibration Results")
    ax.legend(frameon=False)

    plt.tight_layout()
    plt.savefig("tilt_calibration_plot.png", dpi=150)
    print("  Saved → tilt_calibration_plot.png")
    if show:
        plt.show()
    plt.close(fig)


# ===========================================================================
# 2.  RUN DATA PLOTS
#     Source: tilt_plots_10_11_2022.nb
#
#     The original notebook set a working directory and called
#     Import["Run1295.dat"], which returned {} (file not present at run time).
#     Both ListPlot cells were therefore empty graphics.
#
#     This script loads the file if it exists, plots whatever columns are
#     present, and falls back to empty axes otherwise — matching the original
#     notebook behaviour.
# ===========================================================================

DEFAULT_DAT = os.path.join(
    os.path.expanduser("~"),
    "Documents", "RESEARCH", "HSU_GRAVITY", "Data", "Run1295.dat",
)


def load_dat(path: str) -> np.ndarray:
    """Load a whitespace-delimited .dat file.  Returns empty array on failure."""
    if not os.path.exists(path):
        print(f"[INFO] .dat file not found: {path}")
        print("       Pass --dat <path> or update DEFAULT_DAT in this script.")
        return np.empty((0, 0))
    try:
        arr = np.loadtxt(path)
        if arr.ndim == 1:
            arr = arr.reshape(-1, 1)
        print(f"Loaded {path}  →  shape {arr.shape}")
        return arr
    except Exception as exc:
        print(f"[ERROR] Could not load {path}: {exc}", file=sys.stderr)
        return np.empty((0, 0))


def _empty_axes(ax: plt.Axes, title: str) -> None:
    """Render placeholder axes matching the notebook's empty graphics."""
    ax.set_xlim(-1, 1)
    ax.set_ylim(-1, 1)
    ax.text(0, 0, "No data loaded", ha="center", va="center", color="gray",
            fontsize=11)
    ax.set_title(title)


def plot_run_data(dat_path: str, show: bool = True) -> None:
    """Two tilt-data plots from a .dat run file."""
    data = load_dat(dat_path)
    has_data = data.size > 0

    # --- Plot 1: channel 1 (column index 1 if ≥2 cols, else col 0) ---------
    fig1, ax1 = plt.subplots(figsize=(FIG_W, FIG_W / GOLDEN))

    if has_data:
        x = data[:, 0]
        y = data[:, 1] if data.shape[1] >= 2 else data[:, 0]
        ax1.plot(x, y, marker="o", markersize=3, linewidth=1.2, color="#5E81C8")
        ax1.set_xlabel("Sample index")   # update once column meaning is confirmed
        ax1.set_ylabel("Tilt (\u03bcrad)")
        ax1.set_title(f"Tilt Data – {os.path.basename(dat_path)}")
    else:
        _empty_axes(ax1, "Tilt Data – Run 1295 (channel 1)")

    plt.tight_layout()
    plt.savefig("tilt_plot_ch1.png", dpi=150)
    print("  Saved → tilt_plot_ch1.png")
    if show:
        plt.show()
    plt.close(fig1)

    # --- Plot 2: channel 2 (column index 2 if ≥3 cols) ---------------------
    fig2, ax2 = plt.subplots(figsize=(FIG_W, FIG_W / GOLDEN))

    if has_data and data.shape[1] >= 3:
        ax2.plot(data[:, 0], data[:, 2], marker="o", markersize=3,
                 linewidth=1.2, color="orange")
        ax2.set_xlabel("Sample index")
        ax2.set_ylabel("Signal")
        ax2.set_title(f"Tilt Data – {os.path.basename(dat_path)} (ch 2)")
    else:
        _empty_axes(ax2, "Tilt Data – Run 1295 (channel 2)")

    plt.tight_layout()
    plt.savefig("tilt_plot_ch2.png", dpi=150)
    print("  Saved → tilt_plot_ch2.png")
    if show:
        plt.show()
    plt.close(fig2)


# ===========================================================================
# CLI entry point
# ===========================================================================

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Tilt control calibration and run-data plots (HSU Gravity)."
    )
    p.add_argument(
        "--dat", default=DEFAULT_DAT, metavar="PATH",
        help="Path to the run .dat file (default: %(default)s)",
    )
    p.add_argument(
        "--no-show", action="store_true",
        help="Save figures only; do not call plt.show()",
    )
    return p.parse_args()


def main() -> None:
    args = parse_args()
    show = not args.no_show

    print("=== Calibration plot ===")
    plot_calibration(show=show)

    print("\n=== Run data plots ===")
    plot_run_data(dat_path=args.dat, show=show)


if __name__ == "__main__":
    main()
