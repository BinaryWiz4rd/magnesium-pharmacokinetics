from pathlib import Path

import pytest

pytest.importorskip("streamlit")
pytest.importorskip("matplotlib")

from streamlit.testing.v1 import AppTest

from mg_pk_model.interfaces.web.tabs.monte_carlo import _ROUTES

APP = Path(__file__).resolve().parents[2] / "streamlit_app.py"


@pytest.fixture
def app():
    return AppTest.from_file(str(APP), default_timeout=60).run()


def test_dashboard_renders_without_errors(app):
    assert not app.exception
    assert [t.label for t in app.tabs][:3] == ["1-Compartment", "2-Compartment", "Monte Carlo"]


@pytest.mark.parametrize("model_route", _ROUTES, ids=lambda mr: f"{mr[0].value}-{mr[1].value}")
def test_every_monte_carlo_route_runs(app, model_route):
    [s for s in app.selectbox if s.label == "Route / model"][0].set_value(model_route)
    app.run()
    [b for b in app.button if b.label == "Run simulation"][0].click()
    app.run()
    assert not app.exception