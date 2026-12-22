import numpy as np
import pytest

from mg_pk_model.application.scenario import DosingRegimen, PatientProfile, Scenario
from mg_pk_model.application.use_cases import PopulationRequest, compare_models, run_population_simulation, simulate_renal_wasting
from mg_pk_model.domain.renal import RENAL_CONDITIONS
from mg_pk_model.domain.routes import ModelType as M, RouteKind as R


def test_compare_models_returns_every_model_route_pair():
    c = compare_models(Scenario())
    assert len(c.curves) == len(M) * len(R)
    assert c.beta_half_life_h > 0


def test_citrate_bioavailability_override_raises_oral_exposure():
    base = compare_models(Scenario()).curve(M.ONE_COMPARTMENT, R.ORAL_CITRATE).metrics.cmax
    hi = compare_models(Scenario(dosing=DosingRegimen().with_citrate_bioavailability(0.5)))
    assert hi.curve(M.ONE_COMPARTMENT, R.ORAL_CITRATE).metrics.cmax > base


def test_population_every_model_route_combination_runs_and_is_reproducible():
    for m in M:
        for r in R:
            req = PopulationRequest(Scenario(), m, r, n_patients=30, seed=7)
            a, b = run_population_simulation(req), run_population_simulation(req)
            assert a.curves.shape == (30, 500)
            np.testing.assert_array_equal(a.curves, b.curves)
            assert a.percentiles[5][-1] <= a.percentiles[50][-1] <= a.percentiles[95][-1]


def test_population_rejects_empty_request():
    with pytest.raises(ValueError):
        run_population_simulation(PopulationRequest(Scenario(), M.ONE_COMPARTMENT, R.IV_BOLUS, n_patients=0))


def test_renal_wasting_ranks_conditions_by_clearance():
    res = simulate_renal_wasting(R.IV_BOLUS, 300.0, 70.0, 4.0)
    assert [p.condition for p in res.profiles] == list(RENAL_CONDITIONS)
    finals = {p.condition.name: p.curve.concentration[-1] for p in res.profiles}
    assert finals["Healthy"] > finals["Gitelman Syndrome"] > finals["Bartter Syndrome Type 4"]


def test_heavier_patient_has_lower_bolus_peak():
    light = compare_models(Scenario(PatientProfile(weight_kg=50.0)))
    heavy = compare_models(Scenario(PatientProfile(weight_kg=100.0)))
    assert heavy.curve(M.ONE_COMPARTMENT, R.IV_BOLUS).metrics.cmax < light.curve(M.ONE_COMPARTMENT, R.IV_BOLUS).metrics.cmax