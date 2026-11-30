# Calibrated Data Products

## 1. Output format

The calibration software generates compressed NumPy
NPZ files containing calibrated dynamic spectra,
coordinate arrays, scientific quality flags and metadata.

The output filename follows the convention:

    <original_basename>_relative_calibrated.npz

The original FITS filename extensions are removed.

Each calibrated product contains 23 output fields.

## 2. Array dimensions

The principal dynamic spectrum arrays have dimensions:

    (N_frequency, N_time)

where:

- N_frequency is the number of retained frequency channels.
- N_time is the number of available temporal samples.

| Configuration | Frequency channels | Nominal time samples |
|---|---:|---:|
| 02 | 192 | 3600 |
| 03 | 193 | 3600 |

Shortened observations may contain fewer temporal samples.

The original frequency ordering is preserved.

## 3. Data dictionary

| Field | Description | Unit |
|---|---|---|
| digital_intensity | Retained native digital measurements | Counts |
| frequency_MHz | Retained frequency coordinates | MHz |
| time | Native temporal coordinates | s |
| original_channel_indices | Retained native channel indices | Index |
| excluded_channel_indices | Excluded native channel indices | Index |
| original_shape | Original dynamic spectrum dimensions | Shape |
| relative_linear_power | Nominal detector-response conversion | Dimensionless |
| background_power | Empirical per-channel background | Relative power |
| excess_relative_power | Signed background-subtracted power | Relative power |
| fractional_excess | Excess power divided by background | Dimensionless |
| empirical_normalized_power | Power divided by empirical reference | Dimensionless |
| background_contrast_dB | Logarithmic background contrast | dB |
| frequency_segment_id | Observed frequency-segment identifier | Label |
| reference_quality | Empirical reference quality classification | Label |
| reference_caution | Reference-derived caution indicator | Boolean |
| background_estimator_caution | Background-estimator caution indicator | Boolean |
| combined_caution | Combined scientific caution indicator | Boolean |
| background_estimator | Adopted background estimator | Label |
| nominal_db_per_digit | Nominal detector conversion coefficient | dB/count |
| reference_digit | Adopted reference digital intensity | Counts |
| metadata_json | Processing and scientific provenance | JSON |
| background_normalized_power | Power divided by empirical background | Dimensionless |
| empirical_reference_power | Configuration-specific empirical reference | Relative power |

## 4. Dynamic spectrum arrays

The following fields represent two-dimensional
frequency-time measurements:

- digital_intensity
- relative_linear_power
- excess_relative_power
- fractional_excess
- empirical_normalized_power
- background_normalized_power
- background_contrast_dB

These arrays preserve the retained frequency-time sampling.

## 5. Frequency-dependent arrays

The following fields describe individual retained
frequency channels:

- frequency_MHz
- background_power
- empirical_reference_power
- frequency_segment_id
- reference_quality
- reference_caution
- background_estimator_caution
- combined_caution
- original_channel_indices

The excluded_channel_indices field separately records
the excluded native channels.

The time array has shape (N_time,). Frequency-dependent
arrays have shape (N_frequency,). The background estimator,
nominal detector coefficient, reference digit and metadata
are stored as scalar fields.

Relative power quantities are dimensionless quantities on
the adopted detector-reference scale, not physical power in watts.

## 6. Calibration equations

    P = 10^[kappa * (D - D_ref) / 10]

    Delta_P = P - B

    E = (P - B) / B

    N_B = P / B

    N_R = P / R

    C_dB = 10 * log10(P / B)

where:

- D is the digital intensity.
- P is the relative linear power.
- B is the empirical background.
- R is the empirical reference spectrum.
- E is the fractional excess.
- N_B is the background-normalized power.
- N_R is the empirical reference-normalized power.
- C_dB is the background contrast.

## 7. Scientific quality flags

The combined caution flag is defined as

    combined_caution =
        reference_caution OR background_estimator_caution

A caution flag indicates a requirement for careful
scientific interpretation.

It does not automatically invalidate or remove data.

The quality profiles originate from the validated
reference population and are not independently
recomputed for every observation.

## 8. Frequency gaps

Configuration 02 contains an unobserved frequency gap
between approximately 83.188 and 118.625 MHz.

Dynamic spectrum visualization must treat the two
observed frequency segments separately.

No interpolation or artificial spectral measurements
should be introduced across this gap.

## 9. Reading a calibrated product

```python
import numpy as np
import json

filename = "calibrated_spectrum.npz"

with np.load(filename, allow_pickle=False) as data:

    print("Available fields:")
    print(data.files)

    frequency = data["frequency_MHz"]
    time = data["time"]

    power = data["relative_linear_power"]
    excess_power = data["excess_relative_power"]
    fractional_excess = data["fractional_excess"]

    caution = data["combined_caution"]

    metadata = json.loads(data["metadata_json"].item())

    print("Spectrum shape:", power.shape)
    print("Frequency channels:", frequency.size)
    print("Temporal samples:", time.size)
    print("Caution channels:", caution.sum())

    print(json.dumps(metadata, indent=2))
```

Replace the example filename with the actual generated
calibrated NPZ filename.

## 10. Provenance

The metadata records calibration configuration,
software information, source-file identification,
temporal qualification and scientific applicability.

The command-line interface additionally records
reference dataset membership and provisional
processing authorization.

## 11. Absolute flux calibration

The current calibrated products do not contain
validated absolute solar flux measurements in SFU.

Relative power, fractional excess and empirical
normalization must not be labelled as absolute flux.

## 12. Future output formats

Calibrated FITS export and command-line visualization
are planned extensions to the software package.
