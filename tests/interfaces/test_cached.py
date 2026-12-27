"""The Streamlit cache layer returns the same answers and recomputes only when inputs change."""

import importlib

import numpy as np
import pytest

pytest.importorskip("streamlit")
pytest.importorskip("matplotlib")
pytest.importorskip("plotly")

from streamlit.testing.v1 import AppTest

import mg_pk_model.application.use_cases as use_cases
from mg_pk_model.application.scenario import PatientProfile, Scenario
from mg_pk_model.application.use_cases import PopulationRequest
from mg_pk_model.domain.routes import ModelType, RouteKind
from mg_pk_model.interfaces.web import cached


@pytest.fixture
def counting(monkeypatch):
    """Reload ``cached`` around counting stand-ins for the use cases; restore it afterwards."""
    calls = {"compare": 0, "population": 0}
    real_compare, real_population = use_cases.compare_models, use_cases.run_population_simulation

    def compare(scenario):
        calls["compare"] += 1
        return real_compare(scenario)

    def population(request):
        calls["population"] += 1
        return real_population(request)

    monkeypatch.setattr(use_cases, "compare_models", compare)
    monkeypatch.setattr(use_cases, "run_population_simulation", population)
    module = importlib.reload(cached)
    module.compare_models.clear()
    module.run_population_simulation.clear()
    yield module, calls
    monkeypatch.undo()
    importlib.reload(cached)


def _in_app(body):
    """Run ``body(module, calls)`` inside a Streamlit script run.

    ``st.cache_data`` does nothing outside a running app in some Streamlit versions, so the
    cache is only exercised honestly from inside one.
    """
    def script(body, module, calls):
        body(module, calls)

    app = AppTest.from_function(script, args=(body, *_STATE["args"]), default_timeout=60).run()
    assert not app.exception, app.exception


_STATE: dict = {}


def test_equal_scenarios_hit_the_cache_and_a_changed_one_recomputes(counting):
    _STATE["args"] = counting

    def body(module, calls):
        from mg_pk_model.application.scenario import PatientProfile, Scenario
        module.compare_models(Scenario())
        module.compare_models(Scenario())            # a new but equal object
        assert calls["compare"] == 1, calls
        module.compare_models(Scenario(patient=PatientProfile(egfr_ml_min=40.0)))
        assert calls["compare"] == 2, calls

    _in_app(body)


def test_population_runs_are_reproduced_from_the_cache(counting):
    _STATE["args"] = counting

    def body(module, calls):
        from mg_pk_model.application.scenario import Scenario
        from mg_pk_model.application.use_cases import PopulationRequest
        from mg_pk_model.domain.routes import ModelType, RouteKind
        make = lambda seed: PopulationRequest(Scenario(), ModelType.ONE_COMPARTMENT, RouteKind.IV_BOLUS, n_patients=50, seed=seed)  # noqa: E731
        a = module.run_population_simulation(make(3))
        b = module.run_population_simulation(make(3))
        assert calls["population"] == 1 and a.summary == b.summary, calls
        module.run_population_simulation(make(4))
        assert calls["population"] == 2, calls

    _in_app(body)


def test_cached_results_equal_uncached_results():
    scenario = Scenario()
    direct = use_cases.compare_models(scenario)
    via_cache = cached.compare_models(scenario)
    for model in ModelType:
        for route in RouteKind:
            np.testing.assert_allclose(
                direct.curve(model, route).concentration, via_cache.curve(model, route).concentration
            )
