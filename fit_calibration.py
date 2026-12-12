"""Reproduce the selected 12-feature spectrograph calibration from reduced data."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy import odr

COLOR = {"Helium": "#2a6f97", "Hydrogen": "#d1495b",
         "Neon": "#7a5195", "Nitrogen": "#59a14f"}


def fit_table(path):
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    x = np.array([float(r["pixel"]) for r in rows])
    y = np.array([float(r["wavelength_nm"]) for r in rows])
    sx = np.array([float(r["pixel_error"]) for r in rows])
    if len(rows) < 3 or np.any(sx <= 0) or not np.all(np.isfinite([x, y, sx])):
        raise ValueError("Need at least three finite features with positive pixel uncertainties.")
    model = odr.Model(lambda beta, x: beta[0] * x + beta[1])
    fit = odr.ODR(odr.RealData(x, y, sx=sx), model, beta0=[.38, 487]).run()
    slope, intercept = fit.beta
    slope_error, intercept_error = fit.sd_beta
    residuals = y - (slope * x + intercept)
    he = next(r for r in rows if r["element"] == "Helium" and abs(float(r["wavelength_nm"]) - 706.5195) < .01)
    width, width_error = float(he["fwhm_pixels"]), float(he["fwhm_error_pixels"])
    delta = abs(slope) * width
    delta_error = np.hypot(width * slope_error, slope * width_error)
    resolving = float(he["wavelength_nm"]) / delta
    summary = {
        "features": len(rows),
        "dispersion_nm_per_pixel": float(slope),
        "dispersion_formal_error": float(slope_error),
        "intercept_nm": float(intercept),
        "intercept_formal_error": float(intercept_error),
        "r_squared": float(1 - np.sum(residuals**2) / np.sum((y-y.mean())**2)),
        "chi_square": float(fit.sum_square),
        "degrees_of_freedom": len(rows)-2,
        "reduced_chi_square": float(fit.sum_square / (len(rows)-2)),
        "He_line_FWHM_pixels": width,
        "He_line_resolution_nm": float(delta),
        "He_line_resolution_formal_error_nm": float(delta_error),
        "He_line_resolving_power": float(resolving),
        "He_line_resolving_power_formal_error": float(resolving * delta_error / delta),
        "caveat": "Formal errors do not include all calibration systematics; feature assignments are tentative.",
    }
    return rows, x, y, sx, residuals, fit, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("calibration-points.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("reproduced"))
    args = parser.parse_args()
    rows, x, y, sx, residuals, fit, result = fit_table(args.input)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    grid = np.linspace(0, 719, 500)
    slope, intercept = fit.beta
    fig, ax = plt.subplots(2, 1, figsize=(9, 7), sharex=True,
                           gridspec_kw={"height_ratios": [3, 1]}, layout="constrained")
    for element, color in COLOR.items():
        mask = np.array([r["element"] == element for r in rows])
        ax[0].errorbar(x[mask], y[mask], xerr=sx[mask], fmt="o", color=color, capsize=4, label=element)
        ax[1].errorbar(x[mask], residuals[mask], xerr=sx[mask], fmt="o", color=color, capsize=4)
    ax[0].plot(grid, slope*grid+intercept, color="#f28e2b", label="ODR linear fit")
    ax[0].set(ylabel="Reference wavelength (nm)", title=f"Wavelength calibration · reduced χ² = {result['reduced_chi_square']:.2f}")
    ax[0].legend()
    ax[1].axhline(0, color="black", lw=.8)
    ax[1].set(xlabel="Column pixel", ylabel="Residual (nm)")
    for axes in ax:
        axes.grid(alpha=.25)
    fig.savefig(args.output_dir / "calibration.png", dpi=180)
    plt.close(fig)
    summary = json.dumps(result, indent=2)
    (args.output_dir / "summary.json").write_text(summary+"\n")
    print(summary)


if __name__ == "__main__":
    main()
