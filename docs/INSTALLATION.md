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

## 4. Install from GitHub

This option will become available after repository upload
and appropriate access configuration.

```bash
python -m pip install "git+https://github.com/anshusolar/uso-callisto-calibration.git"
```

## 5. Verify installation

```bash
uso-callisto --version
uso-callisto info
python -m pip check
```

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

Independent installation testing and compatibility
verification on other operating systems are pending.
