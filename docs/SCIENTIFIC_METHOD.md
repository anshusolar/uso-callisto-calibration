# Scientific Calibration Methodology

## 1. Scope

The software implements a reproducible relative-calibration
framework for qualified USO e-CALLISTO solar radio observations.

The methodology has been numerically validated using
84 observations acquired on 2024-02-10.

## 2. Instrument configurations

| Parameter | Configuration 02 | Configuration 03 |
|---|---:|---:|
| Reference observations | 41 | 43 |
| Frequency range (MHz) | 45-247 | 10-81.938 |
| Native channels | 200 | 200 |
| Retained channels | 192 | 193 |
| Excluded channels | 8 | 7 |
| Nominal cadence (s) | 0.25 | 0.25 |
| Nominal samples per file | 3600 | 3600 |

Configuration identification uses instrument information,
frequency-grid compatibility and configuration metadata.

## 3. Native data qualification

The input FITS observations are checked for:

- Supported instrument configuration.
- Compatible frequency grid.
- Native digital encoding.
- Valid data dimensions.
- Monotonic temporal coordinates.
- Nominal temporal cadence.
- Reference dataset membership.

Shortened observations are retained when they satisfy
the adopted temporal qualification criteria.

Missing samples are not reconstructed.

## 4. Frequency-channel selection

The validated configuration profiles define retained
and excluded frequency-channel indices.

The native frequency ordering is preserved.

Configuration 02 contains two observed frequency segments:

- 45.000-83.188 MHz.
- 118.625-247.000 MHz.

Configuration 03 contains one observed frequency segment:

- 10.000-81.938 MHz.

The unobserved frequency gap in configuration 02 is
approximately 35.437 MHz.

No interpolation across this gap is performed.

## 5. Digital counts to relative linear power

The nominal detector-response conversion is

    P(f,t) = 10^[kappa * (D(f,t) - D_ref) / 10]

where:

- D(f,t) is the native digital intensity.
- D_ref = 128 is the adopted reference digit.
- kappa is the nominal detector conversion in dB per digit.
- P(f,t) is dimensionless relative linear power.

The adopted nominal conversion is

    kappa = 2500 / (256 * 25.4)

          = 0.384473425197 dB per digit

This conversion uses nominal detector characteristics.

It does not constitute a measured absolute receiver
gain calibration.

## 6. Empirical background estimation

The background is estimated independently for each
retained frequency channel within each observation.

    B(f) = percentile[P(f,t), q]

Percentiles are evaluated along the temporal axis using
linear percentile interpolation.

The adopted percentiles are:

| Configuration | Background estimator |
|---|---|
| 02 | 10th percentile |
| 03 | 25th percentile |

These estimators were selected through the scientific
background-estimation investigation.

The empirical background is not necessarily equivalent
to the physical quiet-Sun or receiver background.

## 7. Background-subtracted relative power

The signed excess relative power is

    Delta_P(f,t) = P(f,t) - B(f)

Negative values are retained.

They are not automatically clipped or interpreted as
negative physical solar flux.

## 8. Fractional excess

The fractional excess is

    E(f,t) = [P(f,t) - B(f)] / B(f)

This is a dimensionless measure of enhancement or
depression relative to the empirical background.

## 9. Background-normalized power

The background-normalized power is

    N_B(f,t) = P(f,t) / B(f)

Therefore,

    N_B(f,t) = 1 + E(f,t)

## 10. Empirical reference-spectrum normalization

The empirical reference spectrum R(f) is constructed
from the 10th percentile of per-file median relative
power across the qualified reference observations.

The normalized power is

    N_R(f,t) = P(f,t) / R(f)

The reference spectrum is configuration dependent.

The distributed reference preserves the historical numerical
representation derived from stored float32 relative-power products.
It is not an independently measured calibration reference.

It is an empirical normalization reference and must
not be interpreted as a measured physical bandpass.

## 11. Background contrast

The background contrast is

    C_dB(f,t) = 10 * log10[P(f,t) / B(f)]

This quantity is expressed in decibels.

## 12. Scientific quality flags

The software preserves reference-derived indicators
of scientific caution.

These include:

- Reference quality classification.
- Reference caution.
- Background-estimator caution.
- Combined caution.
- Frequency-segment identification.

The combined caution flag is the logical OR of
reference caution and background-estimator caution.

Caution flags do not automatically exclude measurements.

They must be considered during scientific interpretation.

The quality profiles are derived from the reference
population and are not independently recomputed for
each new observation.

## 13. Absolute solar flux calibration

For an appropriately characterized receiving system,
the conditional excess solar flux can be expressed as

    S_excess = 0.2761298 * T_bg * E / A_eff

where:

- S_excess is the excess solar flux in SFU.
- T_bg is the equivalent background temperature in K.
- E is the fractional excess.
- A_eff is the effective collecting area in square metres.

This conditional expression assumes:

- A single-polarization receiver observing unpolarized emission,
  or an appropriately accounted-for polarization response.
- Stable and linear receiver response.
- Consistent reference-plane definitions for T_bg and A_eff.
- Direction-dependent effective collecting area toward the Sun.
- Consistent effective bandwidth for background and excess measurements.
- An equivalent background temperature corresponding to the
  empirical power baseline used to calculate E.

The coefficient is a physical unit-conversion factor, not an
instrument-specific calibration coefficient.

One solar flux unit is

    1 SFU = 10^(-22) W m^(-2) Hz^(-1)

The available archival evidence does not establish
the required physical calibration quantities with
sufficient confidence.

Consequently, absolute solar flux calibration is
not implemented in the released calibration products.

Conditional flux estimates must not be interpreted
as independently calibrated solar flux measurements.

## 14. Numerical validation

The standalone calibration implementation has been
tested against the qualified reference dataset.

| Validation parameter | Result |
|---|---:|
| Reference observations | 84 |
| Retained scientific measurements | 58,207,323 |
| Numerical and structural regression records | 3,024 |
| Failed regression elements | 0 |

These results establish numerical reproducibility
within the validated reference scope.

They do not establish absolute radiometric accuracy
or independent archive-wide applicability.

## 15. Applicability

The software distinguishes between validated reference
observations and provisionally compatible observations.

Reference membership is established using the
SHA-256 checksum of the original source file.

Observations outside the validated reference population
require explicit provisional authorization.

Further independent validation is required before
extending scientific applicability to the full archive.
