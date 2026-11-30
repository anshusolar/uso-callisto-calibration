# USO e-CALLISTO Calibration

**Version:** 0.1.0

**Status:** Private release candidate

**Validated release tag:** `v0.1.0-rc1`

A reproducible Python software package for the relative
calibration of e-CALLISTO solar radio dynamic spectra from
Udaipur Solar Observatory (USO), Physical Research Laboratory
(PRL), India.

## Overview

The software converts native e-CALLISTO digital measurements
into scientifically qualified relative-calibration products
using a standardized and numerically validated methodology.

The package operates independently of the original
development Jupyter Notebook.

## Features

- Native e-CALLISTO FITS and compressed FITS input.
- Instrument configuration identification.
- Frequency-channel selection and qualification.
- Digital counts to relative linear power conversion.
- Empirical background estimation and subtraction.
- Fractional excess calculation.
- Empirical reference-spectrum normalization.
- Background contrast in decibels.
- Frequency-dependent scientific quality flags.
- Single-file and batch processing.
- Calibration metadata and source-file provenance.
- Compressed NumPy data products.
- Standalone examples for PNG and SVG visualization.

## Requirements

- Python 3.12
- NumPy 1.26.4
- Astropy 6.1.3
- Matplotlib 3.9.2 (optional visualization dependency)

## Installation

### From a local source directory

```bash
python -m pip install .
```

### From GitHub

Authorized access to the private GitHub repository is required.

Install the validated release tag with optional plotting support:

```bash
python -m pip install \
    "uso-callisto-calibration[plot] @ git+https://github.com/anshusolar/uso-callisto-calibration.git@v0.1.0-rc1"
```

## Quick start

Check the installed software:

```bash
uso-callisto --version
uso-callisto info
```

Inspect an observation:

```bash
uso-callisto inspect observation.fit.gz
```

Calibrate a validated reference observation:

```bash
uso-callisto calibrate observation.fit.gz \
    --output calibrated/
```

Process a directory of validated reference observations:

```bash
uso-callisto batch observations/ \
    --output calibrated/
```

For compatible observations outside the validated reference
population, provisional processing must be explicitly authorized:

```bash
uso-callisto calibrate observation.fit.gz \
    --output calibrated/ \
    --allow-provisional
```

Provisional processing does not establish scientific validity
for observations outside the reference population.

## Calibration products

| Product | Definition |
|---|---|
| Digital intensity | Original retained digital counts |
| Relative linear power | Nominal detector-response conversion |
| Background power | Empirically estimated background |
| Excess relative power | Background-subtracted relative power |
| Fractional excess | Excess power divided by background power |
| Background-normalized power | Relative power divided by background power |
| Empirical normalized power | Relative power divided by empirical reference power |
| Background contrast | Logarithmic background-normalized power |
| Quality flags | Reference-derived scientific caution indicators |

## Validated reference dataset

Reference observing date: 2024-02-10

| Parameter | Value |
|---|---:|
| Total observations | 84 |
| Configuration 02 observations | 41 |
| Configuration 03 observations | 43 |
| Retained scientific measurements | 58,207,323 |
| Numerical and structural regression records | 3,024 |
| Failed regression elements | 0 |

The validation establishes numerical reproducibility for
the qualified reference dataset.

It does not establish absolute radiometric accuracy or
archive-wide scientific applicability.

## Software distribution validation

| Software distribution test | Result |
|---|---|
| Automated unit tests | 7/7 passed |
| Repository checksums for rc1 | 32/32 passed |
| Checksum manifest completeness | 100 percent |
| Installed protected scientific artifacts | 6/6 identical |
| Tagged release batch calibration | 2/2 passed |
| Exact non-metadata field comparisons | 44/44 passed |
| Unexpected metadata differences | 0 |
| Tagged installation provenance | Verified |

The tagged installation was tested in an independent
Python environment on the same Ubuntu computer.

The numerical and metadata comparisons cover two
selected reference observations, one per configuration.
They do not constitute independent external scientific
validation of the full archive.

## Scientific limitations

- Absolute solar flux calibration in SFU is unavailable.
- The detector conversion uses a nominal response model.
- The empirical reference spectrum is not a measured
  physical instrumental bandpass.
- Quality profiles are derived from the reference population.
- Archive-wide applicability has not been established.
- Frequency gaps are not interpolated.
- Missing temporal samples are not reconstructed.
- Provisional observations require independent scientific review.

## Documentation

- [Installation guide](docs/INSTALLATION.md)
- [User guide](docs/USER_GUIDE.md)
- [Scientific methodology](docs/SCIENTIFIC_METHOD.md)
- [Calibrated data products](docs/DATA_PRODUCTS.md)
- [Scientific validation](docs/VALIDATION.md)
- [Scientific limitations](docs/LIMITATIONS.md)
- [Data and software provenance](docs/PROVENANCE.md)
- [Changelog](docs/CHANGELOG.md)

## Development

Developed in the context of solar radio instrumentation
and calibration research at Udaipur Solar Observatory,
Physical Research Laboratory, India.

## Citation

Publication and software DOI information will be provided
following the formal scientific and software release.

## License

Pending author and institutional approval.

This development release candidate is not yet approved
for public redistribution.
