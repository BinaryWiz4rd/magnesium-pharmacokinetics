from pathlib import Path

import pytest

pytest.importorskip("streamlit")
pytest.importorskip("matplotlib")
pytest.importorskip("plotly")

from streamlit.testing.v1 import AppTest

from mg_pk_model.domain.routes import RouteKind
from mg_pk_model.interfaces.web.tabs.monte_carlo import _ROUTES

APP = Path(__file__).resolve().parents[2] / "streamlit_app.py"
TABS = ["Guide", "One compartment", "Two compartment", "Population", "Renal wasting"]


@pytest.fixture
def app():
    return AppTest.from_file(str(APP), default_timeout=60).run()


def _slider(app, label):
    return [s for s in app.slider if s.label == label][0]


def test_dashboard_renders_without_errors(app):
    assert not app.exception
    assert [t.label for t in app.tabs] == TABS


def test_guide_is_the_first_tab_and_explains_the_tool(app):
    text = " ".join(m.value for m in app.tabs[0].markdown)
    assert "What this tool does" in text and "How to use it" in text


def test_every_data_tab_shows_a_table_and_a_reading_note(app):
    for name in ("One compartment", "Two compartment", "Renal wasting"):
        tab = next(t for t in app.tabs if t.label == name)
        assert len(tab.table) == 1, name
        assert any("Reading this result" in m.value for m in tab.markdown), name


def test_every_chart_tab_shows_an_interactive_chart(app):
    for name in ("One compartment", "Two compartment", "Population", "Renal wasting"):
        tab = next(t for t in app.tabs if t.label == name)
        assert len(tab.get("plotly_chart")) == 1, name


def test_sidebar_change_updates_results_and_reset_restores_defaults(app):
    default_peak = app.tabs[1].table[0].value.iloc[0, 0]
    _slider(app, "Dose, elemental Mg (mg)").set_value(1000.0).run()
    assert app.tabs[1].table[0].value.iloc[0, 0] != default_peak

    [b for b in app.button if b.label == "Reset to defaults"][0].click().run()
    assert _slider(app, "Dose, elemental Mg (mg)").value == 500.0
    assert app.tabs[1].table[0].value.iloc[0, 0] == default_peak
    assert not app.exception


@pytest.mark.parametrize("route", list(RouteKind), ids=lambda r: r.value)
def test_every_renal_route_runs(app, route):
    [s for s in app.selectbox if s.label == "Administration route"][0].set_value(route)
    app.run()
    assert not app.exception
    assert len(next(t for t in app.tabs if t.label == "Renal wasting").table) == 1


@pytest.mark.parametrize("model_route", _ROUTES, ids=lambda mr: f"{mr[0].value}-{mr[1].value}")
def test_every_monte_carlo_route_runs(app, model_route):
    [s for s in app.selectbox if s.label == "Route / model"][0].set_value(model_route)
    app.run()
    [b for b in app.button if b.label == "Run simulation"][0].click()
    app.run()
    assert not app.exception