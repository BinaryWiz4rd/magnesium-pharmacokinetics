import re

import pytest

pytest.importorskip("matplotlib")

from matplotlib.colors import to_rgb

from mg_pk_model.application.scenario import Scenario
from mg_pk_model.application.use_cases import (
    PopulationRequest, compare_models, run_population_simulation, simulate_renal_wasting,
)
from mg_pk_model.domain.routes import ModelType, RouteKind
from mg_pk_model.interfaces.labels import ROUTE_LABELS
from mg_pk_model.interfaces.plotting import (
    DASHBOARD_THEME, PUBLICATION_THEME, model_comparison_figure, one_compartment_figure,
    population_figure, renal_wasting_figure, theme_context,
)

THEMES = [DASHBOARD_THEME, PUBLICATION_THEME]


@pytest.mark.parametrize("theme", THEMES, ids=["dashboard", "publication"])
def test_every_figure_builds_and_draws(theme):
    comparison = compare_models(Scenario())
    pop = run_population_simulation(
        PopulationRequest(Scenario(), ModelType.TWO_COMPARTMENT, RouteKind.ORAL_CITRATE, n_patients=20)
    )
    renal = simulate_renal_wasting(RouteKind.IV_BOLUS, 300.0, 70.0, 4.0)
    with theme_context(theme):
        figures = [
            one_compartment_figure(comparison, ROUTE_LABELS, theme),
            model_comparison_figure(comparison, theme),
            population_figure(pop, "title", theme),
            renal_wasting_figure(renal, "title", theme),
        ]
        for fig in figures:
            fig.canvas.draw()   # tick labels and layout are resolved at draw time


def _is_grey(colour: str) -> bool:
    r, g, b = to_rgb(colour)
    return abs(r - g) < 1e-6 and abs(g - b) < 1e-6


def test_dashboard_theme_is_monochrome():
    values = [DASHBOARD_THEME.axes_facecolor, DASHBOARD_THEME.text_color, DASHBOARD_THEME.spine_color,
              DASHBOARD_THEME.grid_color, DASHBOARD_THEME.window_color, DASHBOARD_THEME.figure_facecolor,
              DASHBOARD_THEME.population_curve_color, DASHBOARD_THEME.population_band_color,
              DASHBOARD_THEME.population_median_color, *DASHBOARD_THEME.condition_colors,
              *DASHBOARD_THEME.model_colors, *DASHBOARD_THEME.colors_1c.values(), *DASHBOARD_THEME.colors_2c.values()]
    assert all(_is_grey(v) for v in values), [v for v in values if not _is_grey(v)]


def test_dashboard_routes_differ_by_line_style_not_only_shade():
    styles = DASHBOARD_THEME.route_linestyles
    assert len(set(styles.values())) == len(RouteKind)