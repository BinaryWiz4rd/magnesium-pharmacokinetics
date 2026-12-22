"""visual themes"""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from typing import Iterator

import matplotlib as mpl

from ...domain.routes import RouteKind

_R = RouteKind


@dataclass(frozen=True)
class PlotTheme:
    # axes
    axes_facecolor: str
    text_color: str
    spine_color: str
    spine_width: float
    grid_color: str
    grid_alpha: float
    grid_style: str
    font_weight: str
    transparent_figure: bool
    legend_frame: bool
    # therapeutic window
    window_color: str
    window_alpha: float
    # series colours (light = 1-compartment, dark = 2-compartment)
    colors_1c: dict
    colors_2c: dict
    one_comp_alpha: float
    # population
    population_curve_color: str
    population_band_color: str
    population_median_color: str
    # renal conditions, in catalogue order
    condition_colors: tuple[str, ...]

    # --- optional refinements (defaults reproduce the original look) -------------
    figure_facecolor: str | None = None          # opaque figure background
    font_family: tuple[str, ...] | None = None   # None = matplotlib default
    font_size: float = 10.0
    grid_axis: str = "both"                      # "y" = horizontal rules only
    legend_below: bool = False                   # legend under the axes, no frame
    # (1C, 2C) colours for the side-by-side comparison; None = use colors_1c/2c
    model_colors: tuple[str, str] | None = None
    route_linestyles: dict | None = None         # None = built-in defaults
    line_width_single: float = 3.5               # 1C chart
    line_width_1c: float = 2.5                   # 1C curves in the comparison
    line_width_2c: float = 2.5                   # 2C curves in the comparison
    line_width_median: float = 3.0               # population median
    direct_labels: bool = False                  # label renal curves at their end

    def rc(self) -> dict:
        """matplotlib rcParams for this theme (applied only inside ``theme_context``)."""
        params: dict = {"font.size": self.font_size, "axes.unicode_minus": True}
        if self.font_family:
            params["font.family"] = "sans-serif"
            params["font.sans-serif"] = list(self.font_family)
        return params


@contextmanager
def theme_context(theme: PlotTheme) -> Iterator[None]:
    """Apply a theme's fonts to every artist created *and drawn* inside the block.

    Tick labels are created lazily at draw time, so the figure must be rendered
    (e.g. by ``st.pyplot``) while this context is still open.
    """
    with mpl.rc_context(theme.rc()):
        yield


_INK, _MID, _SOFT = "#1F1F1F", "#6B6B6B", "#9A9A9A"

DASHBOARD_THEME = PlotTheme(
    axes_facecolor="#FFFFFF", text_color="#4A4A4A", spine_color="#9A9A9A", spine_width=0.8,
    grid_color="#E4E4E4", grid_alpha=1.0, grid_style="-", font_weight="normal",
    transparent_figure=False, legend_frame=False,
    window_color="#000000", window_alpha=0.07,
    colors_1c={_R.IV_BOLUS: _INK, _R.IV_INFUSION: "#4D4D4D", _R.ORAL_CITRATE: _MID, _R.ORAL_OXIDE: _SOFT},
    colors_2c={_R.IV_BOLUS: _INK, _R.IV_INFUSION: "#4D4D4D", _R.ORAL_CITRATE: _MID, _R.ORAL_OXIDE: _SOFT},
    one_comp_alpha=1.0,
    population_curve_color="#B5B5B5", population_band_color="#8A8A8A", population_median_color=_INK,
    condition_colors=("#8C8C8C", _INK, "#4D4D4D", "#6B6B6B", "#9A9A9A"),
    figure_facecolor="#FFFFFF",
    font_family=("IBM Plex Sans", "Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"),
    font_size=10.0, grid_axis="y", legend_below=True,
    model_colors=("#9A9A9A", _INK),   # 1C light, 2C dark
    route_linestyles={_R.IV_BOLUS: "--", _R.IV_INFUSION: "-.", _R.ORAL_CITRATE: "-", _R.ORAL_OXIDE: ":"},
    line_width_single=2.2, line_width_1c=1.8, line_width_2c=2.4, line_width_median=2.2,
    direct_labels=True,
)

PUBLICATION_THEME = PlotTheme(
    axes_facecolor="#FFFFFF", text_color="#222222", spine_color="#888888", spine_width=1.0,
    grid_color="#999999", grid_alpha=0.3, grid_style="-", font_weight="normal",
    transparent_figure=False, legend_frame=True,
    window_color="green", window_alpha=0.12,
    colors_1c={_R.IV_BOLUS: "#E53935", _R.IV_INFUSION: "#FB8C00", _R.ORAL_CITRATE: "#1E88E5", _R.ORAL_OXIDE: "#8E24AA"},
    colors_2c={_R.IV_BOLUS: "#B71C1C", _R.IV_INFUSION: "#E65100", _R.ORAL_CITRATE: "#0D47A1", _R.ORAL_OXIDE: "#4A148C"},
    one_comp_alpha=0.75,
    population_curve_color="#9575CD", population_band_color="#B39DDB", population_median_color="#4527A0",
    condition_colors=("#1E88E5", "#E53935", "#8E24AA", "#FB8C00", "#43A047"),
)