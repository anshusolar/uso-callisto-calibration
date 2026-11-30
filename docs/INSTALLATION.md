# Installation Guide

## 1. System requirements

- Python 3.12
- pip
- Git for installation from GitHub
- Internet access for downloading dependencies

The current development environment uses:

- Python 3.12.2
- NumPy 1.26.4
- Astropy 6.1.3
- Matplotlib 3.9.2 (optional plotting dependency)

## 2. Create an independent Python environment

Using Conda:

```bash
conda create -n uso-callisto python=3.12 -y
conda activate uso-callisto
```

Alternatively, using Python 3.12:

```bash
python3.12 -m venv uso-callisto-env
source uso-callisto-env/bin/activate
```

## 3. Install from local source

Navigate to the software package directory:

```bash
cd ~/uso-callisto-calibration
python -m pip install .
```

For optional plotting support:

```bash
python -m pip install ".[plot]"
```

## 4. Install from GitHub

Authorized access to the private repository is required.

Install the validated release tag:

```bash
python -m pip install \
    "uso-callisto-calibration[plot] @ git+https://github.com/anshusolar/uso-callisto-calibration.git@v0.1.0-rc1"
```

## 5. Verify installation

```bash
uso-callisto --version
uso-callisto info
python -m pip check
```

For GitHub installations, inspect the recorded installation provenance:

```bash
python -c 'from importlib.metadata import distribution; print(distribution("uso-callisto-calibration").read_text("direct_url.json"))'
```

The validated rc1 commit is:

`9b005b834b44921baf67aa4088a9d17291030867`

## 6. Inspect an observation

```bash
uso-callisto inspect observation.fit.gz
```

## 7. Calibrate an observation

```bash
uso-callisto calibrate observation.fit.gz --output calibrated/
```

## 8. Batch processing

```bash
uso-callisto batch observations/ --output calibrated/
```

## 9. Scientific restrictions

The software currently supports relative calibration.

Absolute solar flux calibration in SFU is unavailable.

Compatible observations outside the validated reference
population require explicit provisional authorization.

## 10. Uninstallation

```bash
python -m pip uninstall uso-callisto-calibration
```

## 11. Platform compatibility

The development environment is Ubuntu Linux.

Independent local and tagged GitHub installation tests
have passed in separate Conda environments on the same
Ubuntu computer.

Windows, macOS, other Linux distributions and independent
computers have not been tested.

The package currently requires Python 3.12.
