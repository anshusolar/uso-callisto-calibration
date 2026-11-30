"""
USO e-CALLISTO relative calibration software.

Supported observational products
--------------------------------
L1   : Native digital measurements
L2a  : Nominal relative linear power
L2b  : Background-subtracted relative power
L2c  : Fractional background excess

Absolute solar flux density is not established.

Reference-quality profiles originate from the validated
84-file observational dataset of 2024-02-10.

The module does not claim archive-wide physical calibration,
observation-specific RFI classification or absolute UTC accuracy.
"""

from pathlib import Path
from datetime import datetime, timezone

import hashlib
import json
import os
import re
import tempfile

import numpy as np

from astropy.io import fits


__version__ = "0.2.0"


# ============================================================
# 1. Exceptions
# ============================================================

class CalibrationError(RuntimeError):
    """Base calibration exception."""


class SpecificationError(CalibrationError):
    """Invalid or incompatible calibration specification."""


class UnsupportedObservationError(CalibrationError):
    """Observation outside the supported input contract."""


class NumericalCalibrationError(CalibrationError):
    """Invalid numerical calibration result."""


# ============================================================
# 2. Utilities
# ============================================================

def sha256_file(path):

    digest = hashlib.sha256()

    with open(path, "rb") as handle:

        for block in iter(
            lambda: handle.read(1024 * 1024),
            b""
        ):

            digest.update(block)

    return digest.hexdigest()


def frequency_hash(frequency):

    array = np.ascontiguousarray(
        frequency,
        dtype="<f8"
    ).reshape(-1)

    return hashlib.sha256(
        array.tobytes()
    ).hexdigest()


def read_json(path):

    with open(
        path,
        encoding="utf-8"
    ) as handle:

        return json.load(handle)


def require(condition, message, exception=CalibrationError):

    if not bool(condition):

        raise exception(message)


def normalize_unit(value):

    if value is None:

        return None

    return str(value).strip()


# ============================================================
# 3. Calibration specification loading
# ============================================================

def load_specification(
    specification_path,
    contract_path
):

    specification_path = Path(
        specification_path
    ).resolve()

    contract_path = Path(
        contract_path
    ).resolve()

    specification = read_json(
        specification_path
    )

    contract = read_json(
        contract_path
    )

    specification_sha256 = sha256_file(
        specification_path
    )

    require(

        specification.get("schema_version")
        == "1.0.0",

        "Unsupported specification schema.",

        SpecificationError
    )

    require(

        specification.get("specification_version")
        == "1.1.0",

        "Unsupported specification version.",

        SpecificationError
    )

    require(

        contract.get("contract_version")
        == "1.1.0",

        "Unsupported contract version.",

        SpecificationError
    )

    require(

        contract["specification_filename"]
        == specification_path.name,

        "Specification filename mismatch.",

        SpecificationError
    )

    require(

        contract["specification_SHA256"]
        == specification_sha256,

        "Specification checksum mismatch.",

        SpecificationError
    )

    require(

        specification["absolute_calibration_policy"][
            "available"
        ] is False,

        "Absolute calibration is not supported.",

        SpecificationError
    )

    require(

        specification["absolute_calibration_policy"][
            "coefficient"
        ] is None,

        "Unexpected absolute calibration coefficient.",

        SpecificationError
    )

    require(

        specification["absolute_calibration_policy"][
            "observational_SFU_output_permitted"
        ] is False,

        "Observational SFU output is prohibited.",

        SpecificationError
    )

    require(

        specification["background_estimation"][
            "percentile_method"
        ] == "linear",

        "Unsupported percentile method.",

        SpecificationError
    )

    profiles = specification[
        "configuration_profiles"
    ]

    require(

        set(profiles) == {"02", "03"},

        "Unexpected configuration profile population.",

        SpecificationError
    )

    for config, profile in profiles.items():

        native_frequency = np.asarray(

            profile["native_frequency_MHz"],

            dtype=np.float64
        )

        science_frequency = np.asarray(

            profile["science_frequency_MHz"],

            dtype=np.float64
        )

        retained = np.asarray(

            profile["original_channel_indices"],

            dtype=np.int64
        )

        excluded = np.asarray(

            profile["excluded_channel_indices"],

            dtype=np.int64
        )

        require(

            len(native_frequency) == 200,

            "Invalid native channel count.",

            SpecificationError
        )

        require(

            np.isfinite(native_frequency).all(),

            "Nonfinite specification frequencies.",

            SpecificationError
        )

        require(

            frequency_hash(native_frequency)

            == profile["native_frequency_SHA256"],

            "Native frequency checksum mismatch.",

            SpecificationError
        )

        require(

            frequency_hash(science_frequency)

            == profile["science_frequency_SHA256"],

            "Science frequency checksum mismatch.",

            SpecificationError
        )

        require(

            np.array_equal(

                np.sort(
                    np.concatenate(
                        [retained, excluded]
                    )
                ),

                np.arange(200)
            ),

            "Invalid native channel partition.",

            SpecificationError
        )

        require(

            np.array_equal(

                native_frequency[retained],

                science_frequency
            ),

            "Invalid science-channel mapping.",

            SpecificationError
        )

        require(

            len(np.unique(science_frequency))
            == len(science_frequency),

            "Repeated science frequencies.",

            SpecificationError
        )

        require(

            profile["configuration_suffix"] == config,

            "Configuration identity mismatch.",

            SpecificationError
        )

        require(

            len(retained)

            == profile["science_frequency_channels"],

            "Invalid retained channel count.",

            SpecificationError
        )

        for key in [

            "frequency_segment_id",

            "reference_quality",

            "reference_caution",

            "background_estimator_caution"
        ]:

            require(

                len(profile[key]) == len(retained),

                f"Invalid profile array: {key}",

                SpecificationError
            )

        require(

            np.isclose(

                profile["nominal_db_per_digit"],

                specification["detector_conversion"][
                    "nominal_db_per_digit"
                ],

                rtol=0,

                atol=1e-7
            ),

            "Detector slope mismatch.",

            SpecificationError
        )

        require(

            profile["reference_digit"]

            == specification["detector_conversion"][
                "reference_digit"
            ],

            "Reference digit mismatch.",

            SpecificationError
        )

        empirical_reference = np.asarray(

            profile["empirical_reference_power"],

            dtype=np.float64
        )

        require(

            empirical_reference.shape == (len(retained),),

            "Invalid empirical reference geometry.",

            SpecificationError
        )

        require(

            np.isfinite(empirical_reference).all()

            and np.all(empirical_reference > 0),

            "Invalid empirical reference power.",

            SpecificationError
        )

        require(

            frequency_hash(empirical_reference)

            == profile["empirical_reference_power_SHA256"],

            "Empirical reference checksum mismatch.",

            SpecificationError
        )

        require(

            profile["empirical_reference_is_provisional"]

            is True,

            "Invalid empirical reference qualification.",

            SpecificationError
        )

        require(

            profile["empirical_reference_is_physical_bandpass"]

            is False,

            "Physical bandpass calibration is not established.",

            SpecificationError
        )

        expected_percentile = {

            "02": 10.0,

            "03": 25.0

        }[config]

        require(

            profile["background_percentile"]

            == expected_percentile,

            "Unexpected background percentile.",

            SpecificationError
        )

    return {

        "specification": specification,

        "contract": contract,

        "specification_path": str(specification_path),

        "specification_SHA256": specification_sha256,

        "contract_path": str(contract_path),

        "contract_SHA256": sha256_file(contract_path)
    }


# ============================================================
# 4. Native FITS reader
# ============================================================

def read_native_fits(path):

    path = Path(path).resolve()

    require(

        path.is_file(),

        f"Input FITS file does not exist: {path}",

        UnsupportedObservationError
    )

    with fits.open(

        path,

        memmap=False,

        do_not_scale_image_data=True

    ) as hdul:

        require(

            len(hdul) >= 2,

            "Required FITS extensions unavailable.",

            UnsupportedObservationError
        )

        header = hdul[0].header.copy()

        digital = np.asarray(
            hdul[0].data
        ).copy()

        require(

            digital.ndim == 2,

            "Expected a two-dimensional dynamic spectrum.",

            UnsupportedObservationError
        )

        require(

            int(header.get("BITPIX", 0)) == 8,

            "Unsupported native BITPIX.",

            UnsupportedObservationError
        )

        require(

            float(header.get("BSCALE", 1.0)) == 1.0

            and

            float(header.get("BZERO", 0.0)) == 0.0,

            "Unsupported native FITS scaling.",

            UnsupportedObservationError
        )

        require(

            digital.dtype == np.dtype("uint8"),

            "Expected native unsigned 8-bit measurements.",

            UnsupportedObservationError
        )

        frequency = np.asarray(

            hdul[1].data["FREQUENCY"][0],

            dtype=np.float64

        ).reshape(-1).copy()

        time = np.asarray(

            hdul[1].data["TIME"][0],

            dtype=np.float64

        ).reshape(-1).copy()

        frequency_unit = normalize_unit(

            hdul[1].columns["FREQUENCY"].unit
        )

        time_unit = normalize_unit(

            hdul[1].columns["TIME"].unit
        )

    require(

        digital.shape == (len(frequency), len(time)),

        "Native data and coordinate dimensions disagree.",

        UnsupportedObservationError
    )

    require(

        len(frequency) == 200,

        "Expected 200 native frequency channels.",

        UnsupportedObservationError
    )

    require(

        np.isfinite(frequency).all(),

        "Nonfinite native frequency coordinates.",

        UnsupportedObservationError
    )

    require(

        np.isfinite(time).all(),

        "Nonfinite native time coordinates.",

        UnsupportedObservationError
    )

    require(

        2 <= len(time) <= 3600,

        "Unsupported native time sample population.",

        UnsupportedObservationError
    )

    require(

        np.all(np.diff(time) > 0),

        "Nonmonotonic native time coordinates.",

        UnsupportedObservationError
    )

    return {

        "path": path,

        "filename": path.name,

        "digital_intensity": digital,

        "frequency_MHz": frequency,

        "time": time,

        "header": header,

        "instrument": str(
            header.get("INSTRUME", "")
        ).strip(),

        "BUNIT": normalize_unit(
            header.get("BUNIT")
        ),

        "frequency_column_unit": frequency_unit,

        "time_column_unit": time_unit,

        "source_sha256": sha256_file(path)
    }


# ============================================================
# 5. Configuration identification
# ============================================================

def identify_configuration(
    observation,
    specification_bundle,
    configuration_suffix=None
):

    profiles = specification_bundle[
        "specification"
    ]["configuration_profiles"]

    filename = observation["filename"]

    match = re.search(

        r"_(\d{2})\.fit(?:s)?(?:\.gz)?$",

        filename,

        flags=re.IGNORECASE
    )

    filename_suffix = (

        match.group(1)

        if match else None
    )

    if configuration_suffix is not None:

        configuration_suffix = str(
            configuration_suffix
        ).zfill(2)

        if filename_suffix is not None:

            require(

                configuration_suffix == filename_suffix,

                "Explicit and filename configurations disagree.",

                UnsupportedObservationError
            )

    else:

        configuration_suffix = filename_suffix

    observed_frequency = observation[
        "frequency_MHz"
    ]

    observed_hash = frequency_hash(
        observed_frequency
    )

    matches = []

    for config, profile in profiles.items():

        if configuration_suffix is not None:

            if config != configuration_suffix:

                continue

        if observation["instrument"] != profile["instrument"]:

            continue

        if observed_hash != profile["native_frequency_SHA256"]:

            continue

        if not np.array_equal(

            observed_frequency,

            np.asarray(
                profile["native_frequency_MHz"],
                dtype=np.float64
            )
        ):

            continue

        matches.append(config)

    require(

        len(matches) == 1,

        "No unique validated instrument/configuration/grid match.",

        UnsupportedObservationError
    )

    config = matches[0]

    profile = profiles[config]

    require(

        observation["BUNIT"] == profile["native_BUNIT"],

        "Unsupported native intensity unit.",

        UnsupportedObservationError
    )

    require(

        observation["frequency_column_unit"]

        == profile["frequency_column_unit"],

        "Unsupported frequency coordinate unit.",

        UnsupportedObservationError
    )

    require(

        observation["time_column_unit"]

        == profile["time_column_unit"],

        "Unsupported time coordinate unit.",

        UnsupportedObservationError
    )

    return config, profile


# ============================================================
# 6. Temporal qualification
# ============================================================

def qualify_time_axis(
    time,
    nominal_cadence=0.25,
    cadence_tolerance=0.001,
    nominal_samples=3600
):

    time = np.asarray(
        time,
        dtype=np.float64
    )

    differences = np.diff(time)

    require(

        np.isfinite(time).all()

        and np.all(differences > 0),

        "Invalid time coordinates.",

        UnsupportedObservationError
    )

    regular = np.allclose(

        differences,

        nominal_cadence,

        rtol=0,

        atol=cadence_tolerance
    )

    require(

        regular,

        "Irregular internal cadence is not supported.",

        UnsupportedObservationError
    )

    return {

        "time_samples": int(len(time)),

        "nominal_time_samples": int(nominal_samples),

        "nominal_cadence_seconds":
            float(nominal_cadence),

        "median_cadence_seconds":
            float(np.median(differences)),

        "cadence_tolerance_seconds":
            float(cadence_tolerance),

        "regular_internal_cadence": bool(regular),

        "shortened_observation":
            bool(len(time) < nominal_samples),

        "temporal_completeness_percent":

            float(
                100.0 * len(time) / nominal_samples
            ),

        "missing_samples_reconstructed": False,

        "absolute_UTC_accuracy_verified": False
    }


# ============================================================
# 7. Science-channel selection
# ============================================================

def select_science_channels(
    observation,
    profile
):

    retained = np.asarray(

        profile["original_channel_indices"],

        dtype=np.int64
    )

    excluded = np.asarray(

        profile["excluded_channel_indices"],

        dtype=np.int64
    )

    digital = observation[
        "digital_intensity"
    ][retained, :].copy()

    frequency = observation[
        "frequency_MHz"
    ][retained].copy()

    require(

        np.array_equal(

            frequency,

            np.asarray(
                profile["science_frequency_MHz"],
                dtype=np.float64
            )
        ),

        "Science frequency mapping mismatch.",

        NumericalCalibrationError
    )

    return {

        "digital_intensity": digital,

        "frequency_MHz": frequency,

        "time": observation["time"].copy(),

        "original_channel_indices": retained,

        "excluded_channel_indices": excluded,

        "original_shape": np.asarray(

            observation["digital_intensity"].shape,

            dtype=np.int64
        )
    }


# ============================================================
# 8. Nominal detector conversion
# ============================================================

def digital_to_relative_power(
    digital,
    kappa,
    reference_digit=128.0
):

    digital = np.asarray(

        digital,

        dtype=np.float64
    )

    require(

        np.isfinite(digital).all(),

        "Nonfinite digital measurements.",

        NumericalCalibrationError
    )

    require(

        np.all((digital >= 0) & (digital <= 255)),

        "Digital measurements outside native range.",

        NumericalCalibrationError
    )

    require(

        np.isfinite(kappa) and kappa > 0,

        "Invalid nominal detector slope.",

        NumericalCalibrationError
    )

    require(

        np.isfinite(reference_digit),

        "Invalid detector reference digit.",

        NumericalCalibrationError
    )

    power = np.power(

        10.0,

        kappa * (digital - reference_digit) / 10.0
    )

    require(

        np.isfinite(power).all()

        and np.all(power > 0),

        "Invalid relative linear power.",

        NumericalCalibrationError
    )

    return power


# ============================================================
# 9. Empirical background estimation
# ============================================================

def estimate_background(
    relative_power,
    percentile,
    method="linear"
):

    power = np.asarray(

        relative_power,

        dtype=np.float64
    )

    require(

        power.ndim == 2,

        "Expected frequency-by-time relative power.",

        NumericalCalibrationError
    )

    require(

        np.isfinite(power).all()

        and np.all(power > 0),

        "Invalid input to background estimator.",

        NumericalCalibrationError
    )

    require(

        0 <= percentile <= 100,

        "Invalid background percentile.",

        NumericalCalibrationError
    )

    require(

        method == "linear",

        "Unsupported percentile interpolation method.",

        NumericalCalibrationError
    )

    background = np.percentile(

        power,

        percentile,

        axis=1,

        method=method
    )

    require(

        np.isfinite(background).all()

        and np.all(background > 0),

        "Background must be finite and positive.",

        NumericalCalibrationError
    )

    return background


# ============================================================
# 10. Relative calibration products
# ============================================================

def calculate_relative_products(
    relative_power,
    background
):

    power = np.asarray(

        relative_power,

        dtype=np.float64
    )

    background = np.asarray(

        background,

        dtype=np.float64
    )

    require(

        power.ndim == 2

        and background.shape == (power.shape[0],),

        "Incompatible power and background dimensions.",

        NumericalCalibrationError
    )

    require(

        np.isfinite(power).all()

        and np.all(power > 0)

        and np.isfinite(background).all()

        and np.all(background > 0),

        "Invalid relative calibration inputs.",

        NumericalCalibrationError
    )

    background_2d = background[:, None]

    excess = power - background_2d

    fractional = excess / background_2d

    normalized = power / background_2d

    contrast = 10.0 * np.log10(normalized)

    products = {

        "excess_relative_power": excess,

        "fractional_excess": fractional,

        "background_normalized_power": normalized,

        "background_contrast_dB": contrast
    }

    require(

        all(

            np.isfinite(array).all()

            for array in products.values()
        ),

        "Nonfinite relative calibration products.",

        NumericalCalibrationError
    )

    return products


# ============================================================
# 11. Frozen reference-quality profiles
# ============================================================



def calculate_empirical_normalization(
    relative_power,
    empirical_reference
):

    power = np.asarray(
        relative_power,
        dtype=np.float64
    )

    reference = np.asarray(
        empirical_reference,
        dtype=np.float64
    )

    require(

        power.ndim == 2

        and reference.shape == (power.shape[0],),

        "Invalid empirical normalization geometry.",

        NumericalCalibrationError
    )

    require(

        np.isfinite(power).all()

        and np.all(power > 0)

        and np.isfinite(reference).all()

        and np.all(reference > 0),

        "Invalid empirical normalization operands.",

        NumericalCalibrationError
    )

    normalized = power / reference[:, None]

    require(

        np.isfinite(normalized).all()

        and np.all(normalized > 0),

        "Invalid empirical normalized power.",

        NumericalCalibrationError
    )

    return normalized


def build_quality_products(profile):

    reference_caution = np.asarray(

        profile["reference_caution"],

        dtype=bool
    )

    estimator_caution = np.asarray(

        profile["background_estimator_caution"],

        dtype=bool
    )

    combined_caution = (

        reference_caution | estimator_caution
    )

    return {

        "frequency_segment_id": np.asarray(

            profile["frequency_segment_id"],

            dtype=str
        ),

        "reference_quality": np.asarray(

            profile["reference_quality"],

            dtype=str
        ),

        "reference_caution": reference_caution,

        "background_estimator_caution":
            estimator_caution,

        "combined_caution": combined_caution
    }


# ============================================================
# 12. Main calibration function
# ============================================================

def calibrate_fits(

    fits_path,

    specification_path,

    contract_path,

    configuration_suffix=None
):

    bundle = load_specification(

        specification_path,

        contract_path
    )

    observation = read_native_fits(
        fits_path
    )

    config, profile = identify_configuration(

        observation,

        bundle,

        configuration_suffix
    )

    temporal_quality = qualify_time_axis(

        observation["time"],

        nominal_cadence=profile[
            "nominal_cadence_seconds"
        ],

        nominal_samples=profile[
            "nominal_time_samples"
        ]
    )

    science = select_science_channels(

        observation,

        profile
    )

    kappa = float(
        profile["nominal_db_per_digit"]
    )

    reference_digit = float(
        profile["reference_digit"]
    )

    percentile = float(
        profile["background_percentile"]
    )

    power = digital_to_relative_power(

        science["digital_intensity"],

        kappa,

        reference_digit
    )

    background = estimate_background(

        power,

        percentile,

        method=bundle["specification"][
            "background_estimation"
        ]["percentile_method"]
    )

    relative_products = calculate_relative_products(

        power,

        background
    )

    empirical_reference = np.asarray(

        profile["empirical_reference_power"],

        dtype=np.float64
    )

    empirical_normalized = calculate_empirical_normalization(

        power,

        empirical_reference
    )

    quality_products = build_quality_products(
        profile
    )

    header = observation["header"]

    metadata = {

        "software_name":
            "uso_callisto_calibration",

        "software_version":
            __version__,

        "processing_UTC":

            datetime.now(
                timezone.utc
            ).isoformat(),

        "source_filename":
            observation["filename"],

        "original_FITS_path":
            str(observation["path"]),

        "original_FITS_sha256":
            observation["source_sha256"],

        "instrument":
            observation["instrument"],

        "configuration_suffix":
            config,

        "profile_id":
            profile["profile_id"],

        "specification_version":
            bundle["specification"][
                "specification_version"
            ],

        "specification_SHA256":
            bundle["specification_SHA256"],

        "contract_SHA256":
            bundle["contract_SHA256"],

        "native_frequency_SHA256":
            profile["native_frequency_SHA256"],

        "science_frequency_SHA256":
            profile["science_frequency_SHA256"],

        "DATE-OBS":
            header.get("DATE-OBS"),

        "TIME-OBS":
            header.get("TIME-OBS"),

        "TIMESYS":
            header.get("TIMESYS"),

        "frequency_unit_assumed":
            profile["frequency_unit_assumed"],

        "time_unit_assumed":
            profile["time_unit_assumed"],

        "nominal_db_per_digit":
            kappa,

        "reference_digit":
            reference_digit,

        "background_estimator":
            profile["background_estimator"],

        "background_percentile":
            percentile,

        "background_percentile_method":
            "linear",

        "background_recomputed_per_observation":
            True,

        "background_isolated_quiet_sun":
            False,

        "calculation_dtype":
            "float64",

        "empirical_normalization_applied":
            True,

        "empirical_reference_definition":
            profile["empirical_reference_definition"],

        "empirical_reference_estimator":
            profile["empirical_reference_estimator"],

        "empirical_reference_power_SHA256":
            profile["empirical_reference_power_SHA256"],

        "empirical_reference_source_SHA256":
            profile["empirical_reference_source_SHA256"],

        "empirical_reference_source_stage":
            profile["empirical_reference_source_stage"],

        "empirical_reference_observing_date":
            profile["empirical_reference_observing_date"],

        "empirical_reference_source_files":
            profile["empirical_reference_source_files"],

        "empirical_reference_is_provisional":
            True,

        "empirical_reference_is_physical_bandpass":
            False,

        "empirical_reference_recomputed_per_observation":
            False,

        "archive_wide_empirical_reference_validated":
            False,

        "empirical_normalized_power_definition":
            "P/R_emp",

        "background_normalized_power_definition":
            "P/B",

        "historical_bitwise_reproducibility_claimed":
            False,

        "reference_quality_origin":
            profile["reference_quality_origin"],

        "reference_quality_scope":
            profile["reference_quality_scope"],

        "reference_quality_recomputed":
            False,

        "archive_wide_quality_validated":
            False,

        "physical_detector_response_verified":
            False,

        "temporal_quality":
            temporal_quality,

        "frequency_interpolation_performed":
            False,

        "time_interpolation_performed":
            False,

        "negative_excess_preserved":
            True,

        "calibration_level":
            "L2c",

        "relative_calibration_available":
            True,

        "absolute_calibration_available":
            False,

        "absolute_calibration_coefficient":
            None,

        "observational_SFU_output":
            False,

        "processing_status":
            "Corrected core implementation; full regression pending"
    }

    result = {

        **science,

        "relative_linear_power": power,

        "background_power": background,

        **relative_products,

        "empirical_reference_power":
            empirical_reference,

        "empirical_normalized_power":
            empirical_normalized,

        **quality_products,

        "background_estimator": np.asarray(

            profile["background_estimator"]
        ),

        "nominal_db_per_digit": np.asarray(kappa),

        "reference_digit": np.asarray(reference_digit),

        "metadata_json": np.asarray(

            json.dumps(

                metadata,

                sort_keys=True,

                allow_nan=False
            )
        )
    }

    mandatory_fields = {

        item["output_field"]

        for item in bundle["contract"]["output_fields"]

        if item["mandatory"]
    }

    require(

        mandatory_fields.issubset(result),

        "Mandatory output contract fields missing.",

        NumericalCalibrationError
    )

    require(

        sha256_file(observation["path"])

        == observation["source_sha256"],

        "Source FITS changed during processing.",

        CalibrationError
    )

    return result


# ============================================================
# 13. Atomic NPZ writer
# ============================================================

def save_calibrated_npz(
    result,
    output_path,
    overwrite=False
):

    output_path = Path(
        output_path
    ).resolve()

    require(

        output_path.suffix.lower() == ".npz",

        "Output path must have an .npz extension."
    )

    output_path.parent.mkdir(

        parents=True,

        exist_ok=True
    )

    if output_path.exists() and not overwrite:

        raise FileExistsError(output_path)

    temporary_path = None

    try:

        with tempfile.NamedTemporaryFile(

            dir=output_path.parent,

            suffix=".npz",

            delete=False

        ) as handle:

            temporary_path = Path(handle.name)

        np.savez_compressed(

            temporary_path,

            **result
        )

        with np.load(

            temporary_path,

            allow_pickle=False

        ) as check:

            require(

                set(check.files) == set(result),

                "NPZ serialization schema mismatch."
            )

            for key in result:

                require(

                    np.array_equal(

                        check[key],

                        np.asarray(result[key])
                    ),

                    f"NPZ serialization mismatch: {key}"
                )

        if overwrite:

            os.replace(
                temporary_path,
                output_path
            )

        else:

            # Atomic creation without replacing an existing file.
            os.link(
                temporary_path,
                output_path
            )

            temporary_path.unlink()

    finally:

        if temporary_path is not None:

            if temporary_path.exists():

                temporary_path.unlink()

    return {

        "output_path": str(output_path),

        "output_sha256": sha256_file(output_path),

        "output_bytes": output_path.stat().st_size
    }
