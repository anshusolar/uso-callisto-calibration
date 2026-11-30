"""Basic installation and interface tests."""

import hashlib
import importlib.metadata
import json
import subprocess
import sys
import unittest
from pathlib import Path

import uso_callisto


class TestPackage(unittest.TestCase):

    def test_package_import(self):
        self.assertIsNotNone(uso_callisto.__file__)

    def test_package_version(self):
        version = importlib.metadata.version(
            "uso-callisto-calibration"
        )
        self.assertEqual(version, "0.1.0")

    def test_configuration_files(self):

        root = Path(uso_callisto.__file__).resolve().parent
        config = root / "configuration"

        required = [
            "uso_callisto_calibration_v1_1.json",
            "pipeline_input_output_contract_v1_1.json",
            "empirical_reference_spectrum.csv",
            "validated_reference_sources.json",
        ]

        for filename in required:
            with self.subTest(filename=filename):
                path = config / filename
                self.assertTrue(path.is_file())
                self.assertGreater(path.stat().st_size, 0)

    def test_cli_version(self):

        result = subprocess.run(
            [sys.executable, "-m", "uso_callisto", "--version"],
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("0.1.0", result.stdout)

    def test_cli_help(self):

        result = subprocess.run(
            [sys.executable, "-m", "uso_callisto", "--help"],
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stderr)

        for command in ["info", "inspect", "calibrate", "batch"]:
            self.assertIn(command, result.stdout)

    def test_cli_information(self):

        result = subprocess.run(
            [sys.executable, "-m", "uso_callisto", "info"],
            capture_output=True,
            text=True,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.strip())

    def test_missing_input_rejected(self):

        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "uso_callisto",
                "inspect",
                "nonexistent_test_observation.fit.gz",
            ],
            capture_output=True,
            text=True,
        )

        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
