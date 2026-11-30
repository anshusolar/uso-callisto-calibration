# Scientific and Numerical Validation

## 1. Validation scope

The USO e-CALLISTO calibration software has been
validated using archival solar radio observations
from Udaipur Solar Observatory.

The reference observing date is 2024-02-10.

All observational data originate from the existing
e-CALLISTO archive.

No new physical observations or laboratory calibration
measurements were performed for this validation.

## 2. Reference dataset

| Parameter | Configuration 02 | Configuration 03 | Total |
|---|---:|---:|---:|
| Observations | 41 | 43 | 84 |
| Native channels per observation | 200 | 200 | - |
| Retained channels per observation | 192 | 193 | - |
| Retained file-channel records | 7872 | 8299 | 16171 |

The total number of retained frequency-time
measurements is 58,207,323.

## 3. Data completeness

| Parameter | Value |
|---|---:|
| Native measurements | 60,471,400 |
| Retained measurements | 58,207,323 |
| Excluded measurements | 2,264,077 |
| Nominal temporal samples | 302,400 |
| Available temporal samples | 302,357 |
| Missing temporal samples | 43 |

Approximately 96.256 percent of native measurements
are retained after frequency-channel selection.

Temporal completeness is approximately 99.986 percent.

Missing samples are not reconstructed.

## 4. Structural validation

Structural validation includes:

- Native FITS data dimensions.
- Digital encoding.
- Instrument configuration identification.
- Frequency-grid compatibility.
- Frequency-channel selection.
- Temporal coordinate monotonicity.
- Temporal cadence qualification.
- Output array dimensions.
- Required output fields.
- Metadata consistency.
- Source-file provenance.

## 5. Numerical validation

The standalone calibration implementation was
compared against the notebook-derived scientific
calibration products.

Independent numerical reconstruction was also
performed directly from the native FITS observations.

The tested transformations include:

- Digital counts to relative linear power.
- Empirical background estimation.
- Signed background subtraction.
- Fractional excess.
- Background-normalized power.
- Empirical reference-normalized power.
- Background contrast.

## 6. Final regression results

| Validation metric | Result |
|---|---:|
| Reference observations processed | 84/84 |
| Regression records passed | 3024/3024 |
| Element-wise comparison operations | 990,340,393 |
| Failed comparison elements | 0 |
| Background estimator channel records | 16,171 |

The element-wise comparison count includes repeated
comparisons across different calibration products
and validation operations.

It must not be interpreted as the number of
independent observational measurements.

## 7. Scientific caution profiles

| Parameter | File-channel records |
|---|---:|
| Reference caution | 6593 |
| Background-estimator caution | 8299 |
| Combined caution | 9775 |

The combined caution profile applies to
35,185,155 retained frequency-time measurements.

This corresponds to approximately 60.448 percent
of the retained scientific measurements.

The remaining 23,022,168 measurements have no
adopted combined caution flag.

Absence of a caution flag does not guarantee
that a measurement is free from interference
or other instrumental effects.

Caution flags do not automatically remove data.

## 8. Command-line interface validation

The command-line interface was tested for:

- Software information and version reporting.
- Single-file inspection.
- Single-file calibration.
- Batch calibration.
- Unsupported configuration rejection.
- Invalid FITS input rejection.
- Invalid temporal sampling rejection.
- Reference dataset membership verification.
- Explicit provisional processing authorization.
- Output overwrite protection.
- Mixed successful and failed batch processing.
- Rejection of unsupported absolute calibration requests.

## 9. Source-file provenance

Reference dataset membership is established
using SHA-256 checksums of the original FITS files.

Byte-identical copies of validated reference
observations retain their reference membership.

Compatible observations outside the reference
population require explicit provisional authorization.

## 10. Regression corrections

Historical validation identified differences in
metadata timestamps, frequency-axis assumptions
and background-estimator representation.

These differences were investigated and documented.

The final accepted regression results incorporate
the corresponding validation corrections.

The original historical reports were preserved.

## 11. Validation limitations

The current validation demonstrates numerical
reproducibility within the qualified reference dataset.

It does not establish:

- Absolute solar flux accuracy in SFU.
- Independently measured instrumental bandpass.
- Absolute receiver gain calibration.
- Archive-wide scientific applicability.
- Observation-specific quality classification.
- Independent external scientific validation.
- Compatibility with every operating system.

The reference population was also used to construct
the empirical normalization reference.

Consequently, the reference dataset is not an
independent external scientific holdout dataset.

## 12. Supporting validation records

Supporting validation records are maintained in
the validation directory of the software repository.

These include regression results, scientific
applicability limitations and environment information.

Independent installation testing of the distributable
software package has been completed on Ubuntu Linux.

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

The two expected metadata differences per observation were
original_FITS_path and processing_UTC. No other metadata
differences were found.

## 13. Validation conclusion

The software provides a numerically reproducible
relative-calibration framework for qualified
USO e-CALLISTO observations.

Further scientific validation is required before
extending its applicability beyond the established
reference population.
