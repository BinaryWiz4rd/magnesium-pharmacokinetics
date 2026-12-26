"""Interactive Plotly charts: they build for every scenario and carry what the UI promises."""

import re

import pytest

pytest.importorskip("plotly")

from mg_pk_model.application.scenario import Scenario
from mg_pk_model.application.use_cases import (
    PopulationRequest, compare_models, run_population_simulation, simulate_renal_wasting,
)
from mg_pk_model.domain.routes import ModelType, RouteKind
from mg_pk_model.interfaces.labels import ROUTE_LABELS
from mg_pk_model.interfaces.web import charts


@pytest.fixture(scope="module")
def comparison():
    return compare_models(Scenario())


def _lines(fig):
    return [t for t in fig.data if t.x is not None and any(v is not None for v in t.x)]


def test_one_compartment_chart_has_a_series_per_route_plus_the_window_entry(comparison):
    fig = charts.one_compartment_chart(comparison, ROUTE_LABELS)
    assert [t.name for t in fig.data[:4]] == [ROUTE_LABELS[r] for r in RouteKind]
    assert fig.data[-1].name.startswith("Therapeutic window")
    assert len(fig.layout.shapes) == 1                      # the band itself


def test_model_comparison_chart_has_both_models_for_every_route(comparison):
    fig = charts.model_comparison_chart(comparison)
    names = [t.name for t in _lines(fig)]
    assert len(names) == 8 and sum("1-comp" in n for n in names) == 4 and sum("2-comp" in n for n in names) == 4
    assert len(fig.layout.shapes) == 2                      # one band per panel


def test_population_chart_shows_median_and_percentile_band():
    result = run_population_simulation(
        PopulationRequest(Scenario(), ModelType.ONE_COMPARTMENT, RouteKind.IV_BOLUS, n_patients=50)
    )
    fig = charts.population_chart(result, "title")
    names = [t.name for t in fig.data]
    assert "Median" in names and "5th\u201395th percentile" in names
    assert fig.layout.title.text == "title"


def test_renal_chart_has_one_curve_per_condition():
    result = simulate_renal_wasting(RouteKind.IV_BOLUS, 300.0, 70.0, 4.0)
    fig = charts.renal_wasting_chart(result, "title")
    assert [t.name for t in fig.data[: len(result.profiles)]] == [p.condition.name for p in result.profiles]


def test_hover_is_unified_and_names_each_series(comparison):
    fig = charts.one_compartment_chart(comparison, ROUTE_LABELS)
    assert fig.layout.hovermode == "x unified"
    assert all("<extra>" not in (t.hovertemplate or "") for t in fig.data)   # name stays in the tooltip


def test_route_colours_are_distinct_and_not_grey():
    colours = list(charts.ROUTE_COLORS.values())
    assert len(set(colours)) == 4
    for c in colours:
        r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5))
        assert max(r, g, b) - min(r, g, b) > 40, c


def test_routes_also_differ_in_dash_pattern():
    assert len(set(charts.ROUTE_DASH.values())) == len(RouteKind)
