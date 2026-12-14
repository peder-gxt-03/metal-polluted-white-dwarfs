"""Historical Ca II K and H flux-contrast screen for local survey spectra.

Each file represents one observation. The caller retains the observation ID
and handles any duplicate matches when building a catalog.
"""

from pathlib import Path

import cv2
import numpy as np
from astropy.io import fits
from scipy.interpolate import splev, splrep


CA_LINES = (3933.7, 3968.5)  # K, H in angstroms
MIN_CONTRAST = 3.5e-6


def line_contrast(wavelength: np.ndarray, flux: np.ndarray, center: float) -> float:
    """Return the project's dimensionless flux difference at one line.

    The central window extends 5 angstroms on either side. Each adjacent
    window is 15 angstroms wide. The original code excluded all endpoints
    and pooled pixels from both side windows before computing the mean.
    """
    left = center - 5
    right = center + 5
    core = flux[(left < wavelength) & (wavelength < right)]
    blue = flux[(left - 15 < wavelength) & (wavelength < left)]
    red = flux[(right < wavelength) & (wavelength < right + 15)]

    # Keep the notebooks' summation order and full-spectrum normalization.
    core_mean = sum(core) / len(core)
    side_mean = (sum(red) + sum(blue)) / (len(red) + len(blue))
    span = max(flux) - min(flux)
    # A flat spectrum originally yielded 0/0 and failed the contrast cut.
    return (side_mean - core_mean) / span if span != 0 else np.nan


def passes_ca_screen(wavelength: np.ndarray, flux: np.ndarray, redshift: float) -> bool:
    """Apply the historical filter to a single pair of 1-D spectral arrays.

    The inputs are increasing wavelengths in angstroms and their fluxes.
    A covered line must pass on both the original and smoothed flux.
    At least one of the two line centers must be covered.
    """
    if redshift == -9999:
        redshift = 0

    spline = splrep(wavelength, flux, k=3)
    interpolated = splev(wavelength, spline)
    smoothed = cv2.GaussianBlur(interpolated, (29, 29), sigmaX=5).ravel()

    covered = False
    for rest_wavelength in CA_LINES:
        # Retain the division used in the original screening notebooks.
        center = rest_wavelength / (1 + redshift)
        if not min(wavelength) <= center <= max(wavelength):
            continue
        covered = True
        raw = line_contrast(wavelength, flux, center)
        smooth = line_contrast(wavelength, smoothed, center)
        if not (raw >= MIN_CONTRAST and smooth >= MIN_CONTRAST):
            return False
    return covered


def screen_lamost(path: str | Path, *, strict: bool = False) -> bool:
    """Screen one LAMOST FITS file, including gzip-compressed FITS files.

    The preliminary run passed sn=0 to a notebook function whose default
    was 10. The later strict run required SNRU > 10 and SUBCLASS == 'WD'.
    """
    with fits.open(path) as hdus:
        header = hdus[0].header
        if strict:
            eligible = header["SNRU"] > 10 and header["SUBCLASS"] == "WD"
        else:
            eligible = header["SNRU"] > 0
        if not eligible:
            return False

        row = hdus[1].data[0]
        return passes_ca_screen(row["WAVELENGTH"], row["FLUX"], header["Z"])


def screen_sdss(path: str | Path) -> bool:
    """Screen one SDSS spectrum using the rule shared by the two batches.

    Both batches used the same flux test without an SNR or subclass cut.
    The second notebook also saved the subclass as a catalog field.
    """
    with fits.open(path) as hdus:
        spectrum = hdus[1].data
        wavelength = 10 ** spectrum["loglam"]
        redshift = hdus[2].data["Z"][0]
        return passes_ca_screen(wavelength, spectrum["flux"], redshift)
