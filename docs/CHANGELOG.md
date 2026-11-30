# Changelog

All significant changes to the USO e-CALLISTO
calibration software will be documented here.

## Unreleased documentation updates

- Updated installation and usage instructions.
- Recorded tagged GitHub installation validation.
- Clarified scientific assumptions and data-product definitions.
- Added documentation navigation links.
- No changes to the protected scientific algorithms or configuration.

## Version 0.1.0 - Private release candidate rc1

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
- Cross-platform and independent-computer testing remain pending.

### Planned extensions

- Calibrated FITS output.
- Command-line dynamic spectrum visualization.
- Additional scientific validation datasets.
- Expanded platform compatibility.
- Further versioned scientific software releases.
- Software DOI and publication citation.

### Release status

Private GitHub pre-release `v0.1.0-rc1`, created 2026-11-30.

- Tagged installation provenance verified.
- Repository checksums: 32/32 passed.
- Installed scientific artifacts: 6/6 identical.
- Tagged calibration: 2/2 observations processed.
- Exact non-metadata field comparisons: 44/44 passed.
- Unexpected metadata differences: zero.

Public redistribution remains subject to author
and institutional approval.
