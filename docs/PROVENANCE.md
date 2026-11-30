# Scientific Data and Software Provenance

## 1. Observational data source

The observational data originate from the public
e-CALLISTO solar radio archive.

Archive:

https://soleil.i4ds.ch/solarradio/data/

Observatory:

Udaipur Solar Observatory (USO)
Physical Research Laboratory (PRL), India.

## 2. Reference dataset

- Observing date: 2024-02-10.
- Configuration 02: 41 observations.
- Configuration 03: 43 observations.
- Total reference observations: 84.

No new physical observations or laboratory measurements
were performed for the calibration investigation.

## 3. Scientific development

The calibration methodology was developed through
a systematic Jupyter Notebook investigation.

The standalone software implements the adopted
relative-calibration methodology independently
of the original development notebook.

## 4. Calibration configuration artifacts

The software includes the following configuration files:

- uso_callisto_calibration_v1_1.json
- pipeline_input_output_contract_v1_1.json
- empirical_reference_spectrum.csv
- validated_reference_sources.json

These files define the adopted calibration parameters,
scientific data contract, empirical reference spectra
and validated reference dataset membership.

## 5. Software components

| Component | Version |
|---|---|
| Python package | 0.1.0 |
| Calibration core | 0.2.0 |
| Command-line interface | 0.1.0 |
| Calibration specification | 1.1.0 |
| Input-output contract | 1.1.0 |

Component versions are maintained independently
to support scientific and computational traceability.

## 6. Source-file identification

Validated reference observations are identified
using SHA-256 checksums of their original FITS files.

Reference membership is based on file content,
rather than filename or local storage location alone.

## 7. Empirical reference spectrum

The empirical reference spectrum is derived from
the qualified reference observing population.

It is distributed as a calibration configuration
artifact for reproducible relative normalization.

It is not a measured physical instrumental bandpass.

## 8. Processing provenance

Calibrated products record relevant processing
information, including:

- Source-file identification.
- Source-file SHA-256 checksum.
- Calibration configuration.
- Software component versions.
- Calibration specification identification.
- Temporal qualification.
- Reference dataset membership.
- Provisional processing status.
- Scientific applicability limitations.

## 9. Validation provenance

Supporting validation records are maintained
in the validation directory.

These records document numerical regression,
scientific limitations and the validated
development environment.

Historical validation corrections are retained
as part of the scientific development record.

## 10. Reproducibility

The software is designed to reproduce the adopted
relative-calibration transformations independently
of the original development notebook.

Absolute radiometric calibration has not been established.

## 11. Distribution

The private software repository is:

https://github.com/anshusolar/uso-callisto-calibration

Validated release tag: `v0.1.0-rc1`

Validated Git commit:

`9b005b834b44921baf67aa4088a9d17291030867`

Installation provenance was verified using direct_url.json.
All six protected scientific artifacts installed from this
release were byte-identical to the local repository copies.

The rc1 repository checksum manifest covered 32 files,
excluding the checksum manifest itself.

Public release, licensing and software DOI
registration remain pending.

## 12. Citation

Formal software and scientific publication citations
will be provided following the approved release.
