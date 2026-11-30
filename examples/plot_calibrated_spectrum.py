"""Plot a calibrated USO e-CALLISTO dynamic spectrum."""

import argparse
from pathlib import Path

import numpy as np

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.colors import Normalize


PRODUCTS = {
    "digital_intensity": (
        "Digital intensity",
        "Digital counts",
    ),
    "relative_linear_power": (
        "Relative linear power",
        "Relative power",
    ),
    "excess_relative_power": (
        "Excess relative power",
        "Relative power",
    ),
    "fractional_excess": (
        "Fractional excess",
        "Fractional excess",
    ),
    "background_normalized_power": (
        "Background-normalized power",
        "P / B",
    ),
    "empirical_normalized_power": (
        "Empirical reference-normalized power",
        "P / R",
    ),
    "background_contrast_dB": (
        "Background contrast",
        "Contrast (dB)",
    ),
}


def main():

    parser = argparse.ArgumentParser(
        description="Plot a calibrated USO e-CALLISTO spectrum."
    )

    parser.add_argument("input", type=Path)

    parser.add_argument(
        "--product",
        choices=PRODUCTS.keys(),
        default="fractional_excess",
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=Path("figures"),
    )

    parser.add_argument(
        "--cmap",
        default="viridis",
    )

    parser.add_argument(
        "--vmin",
        type=float,
        default=None,
    )

    parser.add_argument(
        "--vmax",
        type=float,
        default=None,
    )

    args = parser.parse_args()

    args.output.mkdir(parents=True, exist_ok=True)

    with np.load(args.input, allow_pickle=False) as data:

        frequency = data["frequency_MHz"].copy()
        time = data["time"].copy()

        spectrum = data[args.product].astype(float)

        segments = data["frequency_segment_id"].copy()

    if spectrum.shape != (frequency.size, time.size):
        raise ValueError("Unexpected dynamic spectrum shape.")

    elapsed_time = time - time[0]

    finite = spectrum[np.isfinite(spectrum)]

    if finite.size == 0:
        raise ValueError("No finite measurements available.")

    vmin = (
        args.vmin
        if args.vmin is not None
        else np.percentile(finite, 2)
    )

    vmax = (
        args.vmax
        if args.vmax is not None
        else np.percentile(finite, 98)
    )

    if vmax < vmin:
        raise ValueError("vmax must be greater than vmin.")

    if vmax == vmin:
        vmax = vmin + max(abs(vmin) * 1e-6, 1e-12)

    norm = Normalize(vmin=vmin, vmax=vmax)

    title, colorbar_label = PRODUCTS[args.product]

    fig, ax = plt.subplots(figsize=(12, 6))

    ax.set_facecolor("0.90")

    mesh = None

    # Plot each observed frequency segment independently.
    # This prevents interpolation across unobserved gaps.

    for segment in np.unique(segments):

        indices = np.flatnonzero(segments == segment)

        order = np.argsort(frequency[indices])
        indices = indices[order]

        mesh = ax.pcolormesh(
            elapsed_time,
            frequency[indices],
            spectrum[indices, :],
            shading="nearest",
            cmap=args.cmap,
            norm=norm,
            rasterized=True,
        )

    ax.set_xlabel("Elapsed time (s)")
    ax.set_ylabel("Frequency (MHz)")

    ax.set_title(
        f"USO e-CALLISTO | {title}\n"
        f"{args.input.stem}"
    )

    colorbar = fig.colorbar(mesh, ax=ax)
    colorbar.set_label(colorbar_label)

    fig.tight_layout()

    basename = args.output / (
        f"{args.input.stem}_{args.product}"
    )

    png_path = basename.with_suffix(".png")
    svg_path = basename.with_suffix(".svg")

    fig.savefig(
        png_path,
        dpi=300,
        bbox_inches="tight",
    )

    fig.savefig(
        svg_path,
        bbox_inches="tight",
    )

    plt.close(fig)

    print("Dynamic spectrum saved:")
    print(png_path)
    print(svg_path)

    print(f"Display minimum: {vmin:.6g}")
    print(f"Display maximum: {vmax:.6g}")

    print("Relative calibration only; not absolute SFU.")


if __name__ == "__main__":
    main()
