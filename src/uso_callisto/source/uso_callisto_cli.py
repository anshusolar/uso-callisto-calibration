
"""Standalone USO e-CALLISTO relative-calibration CLI."""

from pathlib import Path

import argparse
import hashlib
import json
import os
import sys
import tempfile

import numpy as np

import uso_callisto_calibration as core


CLI_VERSION = "0.1.0"

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "configuration"

FITS_SUFFIXES = (
    ".fit",
    ".fits",
    ".fit.gz",
    ".fits.gz"
)

MANIFEST_SHA256 = "74dc820ad5eb5568f7beab3ab6bc5e1792303b6463ab6879a7d2261d266eca0f"


class CLIError(RuntimeError):
    pass


def sha256_file(path):

    digest = hashlib.sha256()

    with open(path, "rb") as handle:

        for block in iter(
            lambda: handle.read(1024 * 1024),
            b""
        ):

            digest.update(block)

    return digest.hexdigest()


def json_safe(value):

    if isinstance(value, np.generic):
        return json_safe(value.item())

    if isinstance(value, np.ndarray):
        return json_safe(value.tolist())

    if isinstance(value, Path):
        return str(value)

    if isinstance(value, dict):

        return {
            str(key): json_safe(child)
            for key, child in value.items()
        }

    if isinstance(value, (tuple, list)):

        return [
            json_safe(child)
            for child in value
        ]

    return value


def emit(content):

    print(
        json.dumps(
            json_safe(content),
            indent=4,
            allow_nan=False
        )
    )


def atomic_json(path, content, overwrite=False):

    path = Path(path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    serialized = json.dumps(
        json_safe(content),
        indent=4,
        allow_nan=False
    )

    descriptor, temporary_name = tempfile.mkstemp(
        dir=path.parent,
        suffix=".tmp"
    )

    temporary = Path(temporary_name)

    try:

        with os.fdopen(
            descriptor,
            "w",
            encoding="utf-8"
        ) as handle:

            handle.write(serialized)

        if overwrite:

            os.replace(temporary, path)

        else:

            os.link(temporary, path)

    finally:

        temporary.unlink(missing_ok=True)


def load_context():

    spec = CONFIG / "uso_callisto_calibration_v1_1.json"

    contract = CONFIG / "pipeline_input_output_contract_v1_1.json"

    manifest_path = (
        CONFIG
        / "validated_reference_sources.json"
    )

    if sha256_file(manifest_path) != MANIFEST_SHA256:

        raise CLIError(
            "Reference-source manifest checksum mismatch."
        )

    manifest = json.loads(
        manifest_path.read_text(encoding="utf-8")
    )

    if sha256_file(spec) != manifest["specification_SHA256"]:

        raise CLIError("Specification checksum mismatch.")

    if sha256_file(contract) != manifest["contract_SHA256"]:

        raise CLIError("Contract checksum mismatch.")

    if sha256_file(core.__file__) != manifest["module_SHA256"]:

        raise CLIError("Calibration module checksum mismatch.")

    reference_csv = CONFIG / "empirical_reference_spectrum.csv"

    if (
        sha256_file(reference_csv)
        != manifest["empirical_reference_source_SHA256"]
    ):

        raise CLIError(
            "Empirical reference source checksum mismatch."
        )

    if core.__version__ != manifest["software_version"]:

        raise CLIError("Calibration module version mismatch.")

    bundle = core.load_specification(
        spec,
        contract
    )

    sources = manifest["sources"]

    members = {
        item["native_FITS_sha256"]: item
        for item in sources
    }

    if len(sources) != 84 or len(members) != 84:

        raise CLIError(
            "Invalid reference-source manifest population."
        )

    if manifest["absolute_calibration_available"]:

        raise CLIError(
            "Unsupported absolute calibration declaration."
        )

    return {

        "spec": spec,

        "contract": contract,

        "bundle": bundle,

        "manifest": manifest,

        "members": members
    }


def source_membership(path, context):

    source_hash = sha256_file(path)

    member = context["members"].get(source_hash)

    return {

        "source_SHA256": source_hash,

        "reference_dataset_member": member is not None,

        "reference_manifest_entry": member,

        "reference_dataset_date": "2024-02-10",

        "archive_wide_applicability_verified": False,

        "absolute_calibration_available": False
    }


def inspect_file(path, context):

    path = Path(path).resolve()

    membership = source_membership(
        path,
        context
    )

    observation = core.read_native_fits(path)

    configuration = core.identify_configuration(
        observation,
        context["bundle"]
    )

    # Convert the configuration result into a printable
    # representation without assuming a specific return type.

    if isinstance(configuration, dict):

        config_summary = {

            "configuration_suffix":

                configuration.get("configuration_suffix"),

            "profile_id":

                configuration.get("profile_id")
        }

    else:

        config_summary = json_safe(configuration)

    if sha256_file(path) != membership["source_SHA256"]:

        raise CLIError(
            "Source file changed during inspection."
        )

    return {

        "source_path": str(path),

        "configuration": config_summary,

        "native_shape":

            list(observation["digital_intensity"].shape),

        "frequency_channels":

            len(observation["frequency_MHz"]),

        "time_samples":

            len(observation["time"]),

        "supported_configuration": True,

        **membership,

        "provisional_permission_required":

            not membership["reference_dataset_member"]
    }


def output_filename(path):

    name = Path(path).name

    for suffix in FITS_SUFFIXES[::-1]:

        if name.lower().endswith(suffix):

            name = name[:-len(suffix)]

            break

    return name + "_relative_calibrated.npz"


def calibrate_one(
    path,
    output_directory,
    context,
    allow_provisional=False,
    overwrite=False
):

    path = Path(path).resolve()

    membership = source_membership(
        path,
        context
    )

    is_member = membership[
        "reference_dataset_member"
    ]

    if not is_member and not allow_provisional:

        raise CLIError(
            "Source is outside the validated reference dataset. "
            "Use --allow-provisional only for a compatible "
            "observation with explicitly qualified applicability."
        )

    destination = (

        Path(output_directory).resolve()

        / output_filename(path)
    )

    if destination.exists() and not overwrite:

        raise FileExistsError(
            f"Output already exists: {destination}"
        )

    result = core.calibrate_fits(

        path,

        context["spec"],

        context["contract"]
    )

    if sha256_file(path) != membership["source_SHA256"]:

        raise CLIError(
            "Source file changed during calibration."
        )

    metadata = json.loads(

        np.asarray(
            result["metadata_json"]
        ).item()
    )

    metadata["CLI_provenance"] = {

        "CLI_version": CLI_VERSION,

        "source_SHA256": membership["source_SHA256"],

        "reference_dataset_member": is_member,

        "reference_manifest_entry":

            membership["reference_manifest_entry"],

        "reference_manifest_SHA256": MANIFEST_SHA256,

        "provisional_use_authorized":

            bool(allow_provisional and not is_member),

        "reference_applicability":

            "validated_reference_dataset"
            if is_member
            else "provisional_compatible_observation",

        "quality_profiles_observation_specific": False,

        "archive_wide_applicability_verified": False,

        "physical_bandpass_established": False,

        "absolute_calibration_available": False,

        "absolute_calibration_coefficient": None
    }

    result["metadata_json"] = np.asarray(

        json.dumps(

            json_safe(metadata),

            allow_nan=False
        )
    )

    destination.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    core.save_calibrated_npz(

        result,

        destination,

        overwrite=overwrite
    )

    return {

        "source_path": str(path),

        "source_SHA256": membership["source_SHA256"],

        "output_path": str(destination),

        "output_SHA256": sha256_file(destination),

        "reference_dataset_member": is_member,

        "provisional_use":

            not is_member,

        "absolute_calibration_available": False,

        "status": "success"
    }


def discover_fits(directory, recursive=False):

    directory = Path(directory).resolve()

    if not directory.is_dir():

        raise CLIError(
            f"Input directory does not exist: {directory}"
        )

    iterator = (

        directory.rglob("*")

        if recursive

        else directory.glob("*")
    )

    return sorted(

        path

        for path in iterator

        if path.is_file()

        and path.name.lower().endswith(FITS_SUFFIXES)
    )


def calibrate_batch(args, context):

    files = discover_fits(

        args.input_directory,

        recursive=args.recursive
    )

    if not files:

        raise CLIError("No supported FITS files discovered.")

    output_directory = Path(args.output).resolve()

    manifest_path = (

        output_directory

        / "batch_processing_manifest.json"
    )

    if manifest_path.exists() and not args.overwrite:

        raise FileExistsError(
            f"Batch manifest already exists: {manifest_path}"
        )

    # Detect flattened-output filename collisions before
    # processing any files.

    names = [

        output_filename(path)

        for path in files
    ]

    if len(names) != len(set(names)):

        raise CLIError(
            "Multiple source files map to the same output name."
        )

    records = []

    for path in files:

        try:

            record = calibrate_one(

                path,

                output_directory,

                context,

                allow_provisional=args.allow_provisional,

                overwrite=args.overwrite
            )

        except Exception as exc:

            record = {

                "source_path": str(path),

                "status": "failed",

                "exception_type": type(exc).__name__,

                "exception_message": str(exc)
            }

        records.append(record)

    succeeded = sum(

        item["status"] == "success"

        for item in records
    )

    failed = len(records) - succeeded

    report = {

        "CLI_version": CLI_VERSION,

        "input_directory":

            str(Path(args.input_directory).resolve()),

        "output_directory": str(output_directory),

        "files_discovered": len(files),

        "files_processed": len(records),

        "successful_files": succeeded,

        "failed_files": failed,

        "allow_provisional": args.allow_provisional,

        "absolute_calibration_available": False,

        "records": records
    }

    atomic_json(

        manifest_path,

        report,

        overwrite=args.overwrite
    )

    emit({

        "files_discovered": len(files),

        "successful_files": succeeded,

        "failed_files": failed,

        "manifest_path": str(manifest_path)
    })

    return 0 if failed == 0 else 1


def add_processing_options(parser):

    parser.add_argument(

        "--output",

        required=True,

        help="Output directory."
    )

    parser.add_argument(

        "--allow-provisional",

        action="store_true",

        help=(
            "Permit compatible sources outside the "
            "validated reference dataset."
        )
    )

    parser.add_argument(

        "--overwrite",

        action="store_true",

        help="Explicitly permit output replacement."
    )


def build_parser():

    parser = argparse.ArgumentParser(

        description=(
            "USO e-CALLISTO relative-calibration pipeline. "
            "Absolute flux calibration is unavailable."
        )
    )

    parser.add_argument(

        "--version",

        action="version",

        version=f"USO CALLISTO CLI {CLI_VERSION}"
    )

    commands = parser.add_subparsers(

        dest="command",

        required=True
    )

    commands.add_parser(

        "info",

        help="Display software and scientific scope."
    )

    inspect = commands.add_parser(

        "inspect",

        help="Inspect FITS compatibility and provenance."
    )

    inspect.add_argument("input_file")

    calibrate = commands.add_parser(

        "calibrate",

        help="Calibrate one FITS observation."
    )

    calibrate.add_argument("input_file")

    add_processing_options(calibrate)

    batch = commands.add_parser(

        "batch",

        help="Calibrate a directory of FITS observations."
    )

    batch.add_argument("input_directory")

    batch.add_argument(

        "--recursive",

        action="store_true"
    )

    add_processing_options(batch)

    return parser


def main(argv=None):

    parser = build_parser()

    args = parser.parse_args(argv)

    try:

        context = load_context()

        if args.command == "info":

            emit({

                "CLI_version": CLI_VERSION,

                "core_version": core.__version__,

                "specification_version":

                    context["bundle"]["specification"][
                        "specification_version"
                    ],

                "contract_version":

                    context["bundle"]["contract"][
                        "contract_version"
                    ],

                "validated_reference_files":

                    len(context["members"]),

                "supported_configurations": ["02", "03"],

                "relative_calibration_available": True,

                "absolute_calibration_available": False,

                "physical_bandpass_established": False,

                "archive_wide_applicability_verified": False,

                "quality_profiles_observation_specific": False
            })

            return 0

        if args.command == "inspect":

            emit(

                inspect_file(

                    args.input_file,

                    context
                )
            )

            return 0

        if args.command == "calibrate":

            emit(

                calibrate_one(

                    args.input_file,

                    args.output,

                    context,

                    allow_provisional=args.allow_provisional,

                    overwrite=args.overwrite
                )
            )

            return 0

        if args.command == "batch":

            return calibrate_batch(

                args,

                context
            )

        raise CLIError("Unsupported command.")

    except Exception as exc:

        print(

            f"{type(exc).__name__}: {exc}",

            file=sys.stderr
        )

        return 1


if __name__ == "__main__":

    raise SystemExit(main())
