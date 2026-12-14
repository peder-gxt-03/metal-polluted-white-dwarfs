"""Historical SDSS model comparison from the literature-sample notebook.

The classifier uses the original flux in two windows. The separate plotting
cell scaled the flux for display and fitted the H window again.
"""

from typing import NamedTuple

import numpy as np
from astropy.io import fits
from scipy.optimize import curve_fit


CA_LINES = (3933.7, 3968.5)  # K, H in angstroms
K_WINDOW = (3900, 3950)
H_WINDOW = (3950, 4000)


class _Fit(NamedTuple):
    params: np.ndarray
    aic: float
    bic: float


def _read_spectrum(path):
    """Read the three SDSS fields used in the original notebook."""
    with fits.open(path, memmap=False) as hdus:
        wavelength = 10 ** hdus[1].data["loglam"]
        flux = hdus[1].data["flux"]
        redshift = hdus[2].data["Z"][0]
    return wavelength, flux, redshift


def _gaussian(x, line, offset, slope, velocity, amplitude, sigma):
    """Gaussian on a sloping continuum, in the original parameter order."""
    shifted = (1 - velocity / 2.99792e5) * x
    return offset - np.multiply(slope, x) + amplitude * np.exp(
        -1.0 * (shifted - line) ** 2 / (2.0 * sigma**2)
    )


def _linear(x, slope, intercept):
    return slope * x + intercept


def _score(x, y, model, params):
    """Calculate both archived scores. Only AIC enters the decision."""
    n, k = len(y), len(params)
    mse = np.mean((y - model(x, *params)) ** 2)
    aic = n * np.log(mse) + 2 * k
    bic = n * np.log(mse) + k * np.log(n)
    return _Fit(params, aic, bic)


def _fit_window(wavelength, flux, bounds, center):
    lower, upper = bounds
    mask = (lower < wavelength) & (wavelength < upper)
    x, y = wavelength[mask], flux[mask]
    initial = [center, 4, 3.5e-4, -200, -0.4, 2]
    gaussian, _ = curve_fit(_gaussian, x, y, p0=initial, maxfev=100000)
    linear, _ = curve_fit(_linear, x, y, maxfev=100000)
    return _score(x, y, _gaussian, gaussian), _score(x, y, _linear, linear)


def classify_sdss(path, lines=CA_LINES):
    """Apply the historical two-window rule to one local SDSS FITS file.

    The line centers are redshifted initial guesses. The wavelength windows
    stay fixed. Return the original bool or string label. In particular,
    'False1' records a fitting RuntimeError and is distinct from False.
    """
    wavelength, flux, redshift = _read_spectrum(path)
    centers = np.copy(lines)
    for i in range(len(centers)):
        centers[i] = centers[i] * (redshift + 1)

    try:
        k_gauss, k_line = _fit_window(wavelength, flux, K_WINDOW, centers[0])
        h_gauss, h_line = _fit_window(wavelength, flux, H_WINDOW, centers[1])
    except RuntimeError:
        return "False1"

    if k_gauss.aic < k_line.aic and h_gauss.aic < h_line.aic:
        return True
    if k_gauss.aic < k_line.aic + 100 and h_gauss.aic < h_line.aic + 100:
        return "uncertain"
    return False


def plot_sdss_comparison(path):
    """Return the notebook's H-window diagnostic figure for one SDSS file.

    The plotted AIC values come from a separate fit to scaled flux. Call
    figure.savefig(...) explicitly to keep a copy.
    """
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MultipleLocator

    wavelength, flux, redshift = _read_spectrum(path)
    view = (3700 < wavelength) & (wavelength < 4200)
    x, y = wavelength[view], flux[view]
    y = y / (max(y) - min(y))
    k_center, h_center = [line * (redshift + 1) for line in CA_LINES]
    gaussian, linear = _fit_window(x, y, H_WINDOW, h_center)

    # Show the same H-window curves at two scales so they remain legible.
    fig, (full, detail) = plt.subplots(
        1, 2, figsize=(11.6, 4), dpi=130, width_ratios=(1.65, 1),
        sharey=True, layout="constrained",
    )
    full.set_xlim(3700, 4200)
    full.xaxis.set_minor_locator(MultipleLocator(10))
    full.set_ylabel("Relative flux")
    full.set_title("SDSS spectrum", loc="left", fontweight="bold")
    full.axvspan(*H_WINDOW, color="#e5f2ee")
    detail.set_xlim(*H_WINDOW)
    detail.set_title("Ca II H window", loc="left", fontweight="bold")
    for center, label in ((k_center, "K"), (h_center, "H")):
        full.axvline(center, color="#0b786a", ls="--", lw=1, ymax=0.90)
        full.text(center, 0.94, label, transform=full.get_xaxis_transform(),
                  color="#0b786a", ha="center", fontweight="bold")

    for ax in (full, detail):
        ax.set_xlabel("Wavelength (Å)")
        ax.spines[["top", "right"]].set_visible(False)
        ax.plot(x, y, color="#334861", lw=0.95)
        ax.margins(y=0.17)
    grid = np.arange(*H_WINDOW, 1)
    detail.plot(grid, _gaussian(grid, *gaussian.params), color="#c44c23", lw=2,
                label=f"Gaussian + line   AIC {gaussian.aic:.1f}")
    detail.plot(grid, _linear(grid, *linear.params), color="#0b786a", lw=2,
                ls="--", label=f"Line only   AIC {linear.aic:.1f}")
    detail.legend(loc="upper left", frameon=False, fontsize=9)
    return fig
