"""visual themes"""

from __future__ import annotations

from dataclasses import dataclass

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


DASHBOARD_THEME = PlotTheme(
    axes_facecolor="#FFFFFF", text_color="#8D6E63", spine_color="#D7CCC8", spine_width=2.0,
    grid_color="#EFEBE9", grid_alpha=0.5, grid_style="--", font_weight="bold",
    transparent_figure=True, legend_frame=True,
    window_color="#FFF59D", window_alpha=0.4,
    colors_1c={_R.IV_BOLUS: "#FF8A80", _R.IV_INFUSION: "#FFD180", _R.ORAL_CITRATE: "#80D8FF", _R.ORAL_OXIDE: "#B388FF"},
    colors_2c={_R.IV_BOLUS: "#D50000", _R.IV_INFUSION: "#FF6D00", _R.ORAL_CITRATE: "#0091EA", _R.ORAL_OXIDE: "#6200EA"},
    one_comp_alpha=0.7,
    population_curve_color="#B39DDB", population_band_color="#CE93D8", population_median_color="#6A1B9A",
    condition_colors=("#80D8FF", "#FF8A80", "#B388FF", "#FFD180", "#81C784"),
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