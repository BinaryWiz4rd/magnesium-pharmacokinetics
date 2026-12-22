import pytest

from mg_pk_model.application.scenario import Scenario
from mg_pk_model.application.use_cases import PopulationRequest, compare_models, run_population_simulation, simulate_renal_wasting
from mg_pk_model.domain.routes import ModelType as M, RouteKind as R

GOLDEN = {  # (cmax, tmax, auc)
    (M.ONE_COMPARTMENT, R.IV_BOLUS): (1.4377685367502278, 0.0, 57.847348735283745),
    (M.ONE_COMPARTMENT, R.IV_INFUSION): (1.4109059423864692, 4.040080160320641, 57.44716279693928),
    (M.ONE_COMPARTMENT, R.ORAL_CITRATE): (0.9492666848638204, 4.13627254509018, 43.92960236189892),
    (M.ONE_COMPARTMENT, R.ORAL_OXIDE): (0.8660062365025039, 8.27254509018036, 41.34298363093355),
    (M.TWO_COMPARTMENT, R.IV_BOLUS): (2.3194213418755694, 0.0, 57.82832271811279),
    (M.TWO_COMPARTMENT, R.IV_INFUSION): (1.5857901029883728, 3.943887775551102, 57.44035255017644),
    (M.TWO_COMPARTMENT, R.ORAL_CITRATE): (0.9786971218203806, 1.6352705410821644, 43.92716343526976),
    (M.TWO_COMPARTMENT, R.ORAL_OXIDE): (0.8665367370646059, 4.617234468937876, 41.34299498782681),
}


@pytest.mark.parametrize("key", GOLDEN, ids=lambda k: f"{k[0].value}-{k[1].value}")
def test_default_metrics_match_original_implementation(key):
    m = compare_models(Scenario()).curve(*key).metrics
    assert (m.cmax, m.tmax, m.auc) == pytest.approx(GOLDEN[key], rel=1e-9)


def test_monte_carlo_matches_original_for_seed_42():
    r = run_population_simulation(PopulationRequest(Scenario(), M.TWO_COMPARTMENT, R.ORAL_CITRATE, n_patients=100, seed=42))
    assert r.percentiles[50][-1] == pytest.approx(0.8800222683161651, rel=1e-9)
    assert r.curves.max(axis=1).mean() == pytest.approx(0.9797623523696062, rel=1e-9)


def test_renal_wasting_matches_original_for_gitelman():
    res = simulate_renal_wasting(R.IV_INFUSION, 300.0, 70.0, 4.0)
    gitelman = next(p for p in res.profiles if p.condition.name == "Gitelman Syndrome").curve
    assert gitelman.concentration[-1] == pytest.approx(0.5761585151255626, rel=1e-9)
    assert gitelman.metrics.cmax == pytest.approx(0.9486188377742935, rel=1e-9)