"""Package launcher for the accepted standalone CLI."""

from pathlib import Path
import subprocess
import sys


def main():
    cli_path = (
        Path(__file__).resolve().parent
        / "source"
        / "uso_callisto_cli.py"
    )

    completed = subprocess.run(
        [
            sys.executable,
            str(cli_path),
            *sys.argv[1:]
        ],
        check=False
    )

    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
