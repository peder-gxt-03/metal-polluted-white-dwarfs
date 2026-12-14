# Spectroscopic catalogues

## LAMOST

Each row pairs a Gaia white dwarf candidate with a LAMOST observation.

| Catalogue | Selection | Rows | Unique `obsid` | Unique `WDJ_name` |
|---|---|---:|---:|---:|
| [lamost_preliminary.csv](lamost_preliminary.csv) | Ca II flux cut and `SNRU > 0` | 2,367 | 2,360 | 2,046 |
| [lamost_candidates.csv](lamost_candidates.csv) | Preliminary sample with `SNRU > 10` and `SUBCLASS == 'WD'` | 161 | 161 | 145 |

`WDJ_name` gives the target designation in the Gaia EDR3 white dwarf catalogue.
`obsid` identifies a LAMOST observation and `fits_name` gives its spectrum filename.
Seven observations in the preliminary sample each match two WDJ names. Both matches
are included. A target observed several times has a separate row for each observation.

`SNRU` and `SUBCLASS` come from the FITS headers. The [screening code](../src/screening.py)
applies the flux cut to both the raw and smoothed spectra.

## SDSS

[sdss_candidates.csv](sdss_candidates.csv) lists 478 spectra selected by the Ca II flux cut.
We imposed no cut on the SDSS spectral subclass. The combination of `plate`, `mjd`
and `fiberID` identifies one observation.

| Column | Description |
|---|---|
| Unnamed | Row number, starting at 1. The [CSV reader](../src/catalogs.py) calls it `row_id`. |
| `plate` | Spectroscopic plate number |
| `mjd` | Modified Julian date of the observation |
| `fiberID` | Fiber number on the plate |
| `subclass` | SDSS spectral subclass, stored as a string such as `['WD']`. Three entries contain `['']`. |

## SDSS reference sample

[sdss_reference.csv](sdss_reference.csv) contains the fit results for 190 spectra from
Kepler et al. (2021). The two SDSS tables have no observations in common.
`P-M-F` combines plate, MJD and fiber number, for example `11277-58450-872`.

The [model comparison](../src/model_comparison.py) uses the windows
3900–3950 Å and 3950–4000 Å. In each window, ΔAIC is the AIC of the Gaussian
plus linear continuum minus the AIC of the linear continuum alone.

| `type` | Spectra | Criterion |
|---|---:|---|
| `True` | 108 | ΔAIC < 0 in both windows |
| `uncertain` | 81 | ΔAIC < 100 in both windows and ΔAIC ≥ 0 in at least one |
| `False` | 0 | ΔAIC ≥ 100 in at least one window |
| `False1` | 1 | Fit failed for observation `10750-58199-496` |

Treat `type` as a string when reading the CSV. The failed fit gives no classification.
