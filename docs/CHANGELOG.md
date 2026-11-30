# Changelog

All significant changes to the USO e-CALLISTO
calibration software will be documented here.

## Version 0.1.0 - Development release candidate

### Added

- Independent Python calibration package.
- Native FITS and compressed FITS input support.
- Instrument configuration identification.
- Frequency-channel qualification.
- Nominal detector-response conversion.
- Relative linear power calculation.
- Empirical background estimation.
- Signed background subtraction.
- Fractional excess calculation.
- Empirical reference-spectrum normalization.
- Background-normalized power calculation.
- Background contrast calculation.
- Scientific caution profiles.
- Single-file calibration interface.
- Batch calibration interface.
- Compressed NPZ output.
- Source-file SHA-256 provenance.
- Reference dataset membership verification.
- Explicit provisional processing authorization.
- Output overwrite protection.

### Validation

- Reference observing date: 2024-02-10.
- Reference observations: 84.
- Retained scientific measurements: 58,207,323.
- Passed regression records: 3,024.
- Failed regression elements: 0.

### Known limitations

- Absolute solar flux calibration is unavailable.
- Archive-wide scientific applicability is unverified.
- Python compatibility is currently restricted to 3.12.
- Independent installation testing remains pending.

### Planned extensions

- Calibrated FITS output.
- Command-line dynamic spectrum visualization.
- Additional scientific validation datasets.
- Expanded platform compatibility.
- Versioned scientific software releases.
- Software DOI and publication citation.

### Release status

Development release candidate.

Public redistribution remains subject to author
and institutional approval.
