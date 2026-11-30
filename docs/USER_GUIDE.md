# User Guide

## 1. Introduction

The USO e-CALLISTO calibration package processes compatible
solar radio dynamic spectra independently of the original
development Jupyter Notebook.

## 2. Check the software version

```bash
uso-callisto --version
```

## 3. Display calibration information

```bash
uso-callisto info
```

This reports the software version, supported configurations,
reference dataset and calibration applicability.

## 4. Inspect an input FITS file

```bash
uso-callisto inspect observation.fit.gz
```

Inspection reports the instrument configuration, data
dimensions and reference dataset membership.

Successful inspection does not guarantee that the input
passes every calibration qualification test.

## 5. Calibrate a single observation

```bash
uso-callisto calibrate observation.fit.gz --output calibrated/
```

The calibrated product is saved as a compressed NPZ file.

For example:

`INDIA-UDAIPUR_20240210_020000_02.fit.gz`

generates:

`INDIA-UDAIPUR_20240210_020000_02_relative_calibrated.npz`

## 6. Calibrate multiple observations

```bash
uso-callisto batch observations/ --output calibrated/
```

The software processes compatible FITS files and generates
a batch processing manifest.

To include nested directories:

```bash
uso-callisto batch observations/ --output calibrated/ --recursive
```

A batch may contain both successful and failed observations.
Inspect the manifest for individual processing outcomes.

## 7. Process observations outside the reference dataset

```bash
uso-callisto calibrate observation.fit.gz \
    --output calibrated/ \
    --allow-provisional
```

This option authorizes provisional processing of compatible
observations outside the validated reference dataset.

It does not establish independent scientific validity.

Provisional batch processing is also supported:

```bash
uso-callisto batch observations/ --output calibrated/ --allow-provisional
```

## 8. Replace an existing output

```bash
uso-callisto calibrate observation.fit.gz \
    --output calibrated/ \
    --overwrite
```

Existing outputs are protected against accidental replacement
unless overwrite permission is explicitly provided.

## 9. Read a calibrated product in Python

```python
import numpy as np

with np.load("calibrated_spectrum.npz", allow_pickle=False) as data:
    frequency = data["frequency_MHz"]
    time = data["time"]
    power = data["relative_linear_power"]
    excess_power = data["excess_relative_power"]
    fractional_excess = data["fractional_excess"]
    caution = data["combined_caution"]

    print(data.files)
    print(power.shape)
```

Replace the example filename with the actual generated
NPZ filename.

## 10. Scientific interpretation

The calibrated products represent relative power,
background-subtracted power and normalized quantities.

They are not absolute solar flux measurements in SFU.

Scientific caution flags must be considered when interpreting
the calibrated dynamic spectra.

Caution flags do not automatically exclude measurements.
Quality profiles are reference-derived rather than independently
estimated for every new observation.

## 11. Visualization

From the source repository, with optional plotting dependencies installed:

```bash
python examples/plot_calibrated_spectrum.py \
    calibrated/INDIA-UDAIPUR_20240210_020000_02_relative_calibrated.npz \
    --product fractional_excess \
    --output figures/
```

The example generates PNG and SVG figures. Replace the input
path with the actual calibrated product location.

This example is not yet an integrated uso-callisto plot command.

## 12. Planned extensions

- Calibrated FITS export.
- Command-line dynamic spectrum visualization.
- Additional independently validated observing datasets.
- Absolute flux calibration, conditional on sufficient
  physical calibration evidence.
