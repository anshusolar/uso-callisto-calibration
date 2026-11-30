"""Inspect a calibrated USO e-CALLISTO NPZ product."""

import argparse
import json
from pathlib import Path

import numpy as np


def main():

    parser = argparse.ArgumentParser(
        description="Read a calibrated USO e-CALLISTO product."
    )

    parser.add_argument("input", type=Path)
    args = parser.parse_args()

    with np.load(args.input, allow_pickle=False) as data:

        print("\nUSO e-CALLISTO calibrated product")
        print("=" * 60)

        print(f"Filename: {args.input.name}")

        print("\nAvailable data fields:")
        print("-" * 60)

        for key in data.files:
            array = data[key]
            print(
                f"{key:35s} "
                f"{str(array.shape):18s} "
                f"{array.dtype}"
            )

        frequency = data["frequency_MHz"]
        time = data["time"]
        power = data["relative_linear_power"]
        caution = data["combined_caution"]

        print("\nObservation summary")
        print("-" * 60)

        print(f"Frequency channels: {frequency.size}")
        print(f"Temporal samples: {time.size}")
        print(f"Frequency minimum: {frequency.min():.3f} MHz")
        print(f"Frequency maximum: {frequency.max():.3f} MHz")
        print(f"Duration: {time[-1] - time[0]:.3f} s")
        print(f"Dynamic spectrum shape: {power.shape}")
        print(f"Combined caution channels: {caution.sum()}")

        metadata = json.loads(data["metadata_json"].item())

        print("\nCalibration metadata")
        print("-" * 60)

        print(json.dumps(metadata, indent=2))

        print("\nScientific note:")
        print("Relative calibration only.")
        print("Validated absolute SFU calibration is unavailable.")


if __name__ == "__main__":
    main()
