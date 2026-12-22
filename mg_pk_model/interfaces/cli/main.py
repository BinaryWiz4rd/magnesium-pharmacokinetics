"""entry point for command line interface:
    prints a 1C-vs-2C metrics report and saves a comparison plot"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Sequence

from ...application.scenario import Scenario
from ...application.use_cases import compare_models
from ..plotting import PUBLICATION_THEME, model_comparison_figure
from .report import format_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mg-pk", description="Magnesium pharmacokinetics: 1-compartment vs 2-compartment simulation."
    )
    parser.add_argument("-o", "--output", type=Path, default=Path("pk_simulation_plot.png"),
                        help="where to save the comparison plot (default: %(default)s)")
    parser.add_argument("--no-plot", action="store_true", help="print metrics only; do not write a plot")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    comparison = compare_models(Scenario())
    print(format_report(comparison))

    if not args.no_plot:
        fig = model_comparison_figure(
            comparison, PUBLICATION_THEME, sharey=False, figsize=(14, 6),
            suptitle="Magnesium PK: 1-Compartment vs 2-Compartment",
        )
        fig.savefig(args.output, dpi=300)
        print(f"\nPlot saved as '{args.output}'")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())