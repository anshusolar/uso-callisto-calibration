# Scientific Limitations and Applicability

## 1. Validated reference population

The current software version has been numerically
validated using 84 USO e-CALLISTO observations
acquired on 2024-02-10.

The validation covers two specific instrument
configuration profiles.

Applicability to the entire e-CALLISTO archive
has not been established.

## 2. Absolute flux calibration

The software does not provide validated absolute
solar flux measurements in SFU.

Absolute calibration requires sufficient knowledge of:

- Direction-dependent antenna effective collecting area.
- Equivalent system and background temperatures.
- Receiver response and gain stability.
- Polarization response.
- Effective observing bandwidth.
- Appropriate physical calibration references.

These quantities could not be sufficiently constrained
using the available archival evidence.

Conditional physical flux estimates are not equivalent
to independently validated absolute flux measurements.

## 3. Nominal detector response

Digital counts are converted into relative linear
power using nominal detector characteristics.

The adopted conversion coefficient is not an
independently measured instrument-specific calibration.

Possible departures from the nominal detector response
remain a source of systematic uncertainty.

## 4. Empirical reference spectrum

The empirical reference spectrum is derived from
the qualified reference observations.

It may contain contributions from:

- Instrumental frequency response.
- Solar radio emission.
- Galactic background emission.
- Terrestrial radio interference.
- Receiver noise.

It must not be interpreted as a measured physical
instrumental bandpass.

## 5. Background estimation

The background is estimated independently for each
retained frequency channel.

Configuration 02 uses the 10th percentile.

Configuration 03 uses the 25th percentile.

These empirical estimators may be affected by
persistent emission, long-duration enhancements,
interference and instrumental variability.

Background subtraction may suppress persistent
solar emission.

## 6. Scientific caution profiles

Scientific quality profiles are derived from the
validated reference population.

They are not independently recomputed for each
new observation.

The adopted combined caution profile applies to:

| Configuration | Retained channels | Caution channels |
|---|---:|---:|
| 02 | 192 | 36 |
| 03 | 193 | 193 |

Caution flags indicate limitations requiring
careful scientific interpretation.

They do not automatically invalidate or exclude
the corresponding measurements.

Absence of a caution flag does not guarantee
interference-free measurements.

## 7. Radio-frequency interference

The calibration software does not guarantee
complete removal of radio-frequency interference.

Relative power enhancements must not automatically
be classified as solar radio emission.

Independent event identification and interference
assessment remain necessary.

## 8. Frequency coverage

The software preserves the validated native
frequency sampling and ordering.

Configuration 02 contains an unobserved frequency
gap between approximately 83.188 and 118.625 MHz.

No interpolation across this gap is performed.

Excluded native channels are not reconstructed.

## 9. Temporal sampling

The nominal temporal cadence is 0.25 seconds.

Qualified shortened observations are retained.

Missing temporal samples are not reconstructed.

The software does not independently establish
absolute instrumental timing accuracy.

## 10. Receiver saturation and nonlinearity

Nominal detector-response conversion does not
correct unknown receiver compression, saturation
or other nonlinear instrumental effects.

Independent physical characterization is required
to quantify these effects reliably.

## 11. Provisional processing

Compatible observations outside the validated
reference population may be processed using
explicit provisional authorization.

Such processing does not establish scientific
validity for those observations.

The provisional status is recorded in the
command-line processing metadata.

## 12. Independent scientific validation

The reference population was used to construct
the empirical normalization reference.

It is therefore not an independent external
scientific holdout dataset.

Additional observing dates and independently
characterized reference measurements are needed
to establish broader scientific applicability.

## 13. Uncertainty interpretation

Numerical regression tolerances describe
computational agreement.

They must not be interpreted as physical
calibration uncertainties.

Conditional physical parameter scenarios are
not statistical confidence intervals.

A complete absolute radiometric uncertainty
budget has not been established.

## 14. Software compatibility

The current package targets Python 3.12.

Independent Python-environment installation tests have passed
on the same Ubuntu Linux computer, including installation
from the tagged GitHub release.

Cross-platform and independent-computer compatibility
testing remain pending.

## 15. Recommended scientific usage

The software is intended for reproducible
relative-calibration analysis of qualified
USO e-CALLISTO dynamic spectra.

Potential applications include:

- Relative solar radio burst morphology.
- Frequency-time structure analysis.
- Relative enhancement measurements.
- Empirical background-subtracted spectroscopy.
- Qualified dynamic spectrum visualization.

Users must consider the adopted scientific
caution profiles and calibration limitations.

The software must not be used to claim validated
absolute solar flux measurements in SFU.
