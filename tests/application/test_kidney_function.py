import pytest

from mg_pk_model.application.scenario import PatientProfile, Scenario
from mg_pk_model.application.subjects import condition_subject, healthy_subject
from mg_pk_model.application.use_cases import (
    PopulationRequest, compare_models, run_population_simulation, simulate_renal_wasting,
)
from mg_pk_model.domain.renal import GITELMAN, HEALTHY
from mg_pk_model.domain.routes import ModelType as M, RouteKind as R


def _scenario(egfr):
    return Scenario(PatientProfile(egfr_ml_min=egfr))


def test_default_egfr_leaves_the_profile_untouched():
    p = PatientProfile()
    assert p.clearance_factor == 1.0 and p.effective_half_life_h == p.half_life_h


def test_low_egfr_lengthens_half_life_and_raises_exposure_in_both_models():
    normal, impaired = compare_models(_scenario(100.0)), compare_models(_scenario(30.0))
    for model in M:
        for route in R:
            assert impaired.curve(model, route).metrics.auc > normal.curve(model, route).metrics.auc
    assert impaired.beta_half_life_h > normal.beta_half_life_h


def test_egfr_does_not_change_the_first_instants_of_an_iv_bolus():
    normal, impaired = compare_models(_scenario(100.0)), compare_models(_scenario(30.0))
    c0 = lambda c: c.curve(M.ONE_COMPARTMENT, R.IV_BOLUS).concentration[0]  # noqa: E731
    assert c0(impaired) == pytest.approx(c0(normal))


def test_egfr_shifts_the_population_median_the_same_way():
    req = lambda egfr: PopulationRequest(_scenario(egfr), M.ONE_COMPARTMENT, R.IV_BOLUS, n_patients=100, seed=1)  # noqa: E731
    assert run_population_simulation(req(30.0)).summary.median_auc > run_population_simulation(req(100.0)).summary.median_auc


def test_renal_wasting_responds_to_egfr_and_defaults_to_no_change():
    base = simulate_renal_wasting(R.IV_BOLUS, 300.0, 70.0, 4.0)
    same = simulate_renal_wasting(R.IV_BOLUS, 300.0, 70.0, 4.0, egfr_ml_min=100.0)
    low = simulate_renal_wasting(R.IV_BOLUS, 300.0, 70.0, 4.0, egfr_ml_min=30.0)
    for a, b, c in zip(base.profiles, same.profiles, low.profiles):
        assert a.curve.metrics.auc == b.curve.metrics.auc
        assert c.curve.metrics.auc > a.curve.metrics.auc


def test_condition_subject_carries_its_own_baseline_and_a_slower_clearance_with_low_egfr():
    normal, low = condition_subject(GITELMAN, 70.0, 100.0), condition_subject(GITELMAN, 70.0, 30.0)
    assert normal.baseline_mmol_l == GITELMAN.baseline_mmol_l
    assert low.terminal_half_life_h > normal.terminal_half_life_h


def test_healthy_subject_picks_the_requested_model():
    sc = Scenario()
    assert healthy_subject(sc, M.ONE_COMPARTMENT).model_type is M.ONE_COMPARTMENT
    two = healthy_subject(sc, M.TWO_COMPARTMENT)
    assert two.baseline_mmol_l == sc.patient.baseline_mmol_l
    # the healthy condition of the renal catalogue and the healthy subject agree on the baseline
    assert HEALTHY.baseline_mmol_l == two.baseline_mmol_l
