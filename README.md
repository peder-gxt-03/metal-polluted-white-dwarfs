# Searching for metal-polluted white dwarfs in LAMOST and SDSS

[中文](README_zh.md)

We cross-matched the Gaia EDR3 white dwarf catalogue of Gentile Fusillo et al. (2021)
with LAMOST and SDSS spectra. We searched for Ca II K (3933.7 Å) and H (3968.5 Å)
absorption by comparing the mean flux at each line with the flux on either side.

Of the 3,729 SDSS spectra we examined, [478 passed the selection](data/sdss_candidates.csv).
In LAMOST, we restricted the [initial sample](data/lamost_preliminary.csv) to spectra with
`SNRU > 10` and `SUBCLASS == 'WD'`. This left [161 spectra](data/lamost_candidates.csv)
of 145 distinct targets. The [catalogue notes](data/README.md) describe the selection
and how repeated observations are counted.

## Ca II line fits

We also examined [190 SDSS spectra](data/sdss_reference.csv) from Kepler et al. (2021).
For this separate sample, we fitted a linear continuum with and without a Gaussian
in each line window and compared the fits using the Akaike information criterion (AIC).

![SDSS 11277-58450-872 with the Ca II K and H lines marked and the H window enlarged](figures/sdss-11277-58450-872.png)

*SDSS 11277-58450-872. The right panel shows the fits to the scaled flux around Ca II H.
The catalogue labels use the unscaled flux in both windows.*

## Running the notebooks

From the repository root, run

```bash
python -m pip install -r requirements.txt
python -m jupyterlab
```

1. [Gaia sample selection and cross-matching](notebooks/01_sample_and_spectra.ipynb)
2. [Candidate catalogues and Ca II screening](notebooks/02_catalogs_and_screening.ipynb)
3. [Model comparison on the SDSS reference sample](notebooks/03_reference_comparison.ipynb)

The notebooks run offline with the included examples. To process spectra, download
the FITS files separately and put them under `work/` as shown in the notebooks.
The first notebook describes the manual LAMOST search and download. Live SDSS
queries require `astroquery`.

To print the catalogue counts, run `python -m src.catalogs` with Python 3.10 or later.
This command uses only the standard library.
