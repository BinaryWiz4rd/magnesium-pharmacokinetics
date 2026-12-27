import math

import numpy as np
import pytest

from mg_pk_model.application.scenario import DosingRegimen, Scenario
from mg_pk_model.application.subjects import condition_subject, healthy_subject
from mg_pk_model.application.use_cases import MAX_DOSES, plan_hold_window, plan_steady_state, simulate_repeated_dosing
from mg_pk_model.domain.reference_data import THERAPEUTIC_WINDOW as WINDOW
from mg_pk_model.domain.renal import BARTTER_4, GITELMAN
from mg_pk_model.domain.routes import ModelType as M, RouteKind as R
from mg_pk_model.domain.simulation import simulate_repeated

SCENARIO = Scenario()
HEALTHY = healthy_subject(SCENARIO, M.TWO_COMPARTMENT)
SICK = condition_subject(GITELMAN, 70.0, 100.0)
REGIMEN = SCENARIO.dosing


def _admin(route):
    return REGIMEN.administration_for(route)


# ------------------------------------------------------------------ repeated dosing
@pytest.mark.parametrize("route", list(R), ids=lambda r: r.value)
def test_repeated_dosing_curve_matches_direct_superposition(route):
    res = simulate_repeated_dosing(HEALTHY, route, _admin(route), 8.0, 6)
    direct = simulate_repeated(HEALTHY.model, _admin(route), res.time_h, HEALTHY.baseline_mmol_l, 8.0, 6)
    np.testing.assert_allclose(res.concentration, direct)
    assert len(res.peaks) == len(res.troughs) == len(res.dose_times_h) == 6


def test_doses_and_troughs_sit_on_grid_points():
    res = simulate_repeated_dosing(HEALTHY, R.ORAL_CITRATE, _admin(R.ORAL_CITRATE), 7.0, 5)
    for k, trough in enumerate(res.troughs, start=1):
        idx = int(np.argmin(np.abs(res.time_h - 7.0 * k)))
        assert res.time_h[idx] == pytest.approx(7.0 * k) and res.concentration[idx] == pytest.approx(trough)


def test_peaks_and_troughs_climb_toward_the_steady_state_levels():
    res = simulate_repeated_dosing(HEALTHY, R.ORAL_CITRATE, _admin(R.ORAL_CITRATE), 8.0, MAX_DOSES)
    ss = res.steady_state
    assert np.all(np.diff(res.peaks) > 0) and np.all(np.diff(res.troughs) > 0)
    assert res.peaks[-1] < ss.cmax and res.troughs[-1] < ss.trough
    assert res.peaks[0] == pytest.approx(res.first_dose_only[: len(res.time_h) // (MAX_DOSES + 1)].max())


def test_many_doses_converge_to_the_steady_state():
    res = simulate_repeated_dosing(HEALTHY, R.IV_BOLUS, _admin(R.IV_BOLUS), 24.0, MAX_DOSES)
    assert res.peaks[-1] / res.steady_state.cmax > 0.97 or res.peaks[-1] == pytest.approx(res.steady_state.cmax, rel=0.05)


def test_dose_count_is_validated():
    for bad in (0, MAX_DOSES + 1):
        with pytest.raises(ValueError):
            simulate_repeated_dosing(HEALTHY, R.IV_BOLUS, _admin(R.IV_BOLUS), 8.0, bad)


def test_kidney_function_increases_accumulation():
    sc = Scenario(patient=SCENARIO.patient.__class__(egfr_ml_min=30.0))
    low = healthy_subject(sc)
    a = simulate_repeated_dosing(HEALTHY, R.ORAL_CITRATE, _admin(R.ORAL_CITRATE), 12.0, 6).steady_state
    b = simulate_repeated_dosing(low, R.ORAL_CITRATE, _admin(R.ORAL_CITRATE), 12.0, 6).steady_state
    assert b.cmax > a.cmax and b.peak_accumulation > a.peak_accumulation


# ------------------------------------------------------------------ dose planning: round trips
def _hours_inside(subject, route, dose, plan_t, start, end):
    reg = DosingRegimen.uniform(dose, plan_infusion_h(route, end))
    from mg_pk_model.domain.simulation import simulate
    c = simulate(subject.model, reg.administration_for(route), plan_t, subject.baseline_mmol_l)
    mask = (plan_t >= start) & (plan_t <= end)
    return c[mask]


def plan_infusion_h(route, end):
    return end if route is R.IV_INFUSION else REGIMEN.infusion_duration_h


@pytest.mark.parametrize("route", list(R), ids=lambda r: r.value)
def test_hold_plan_for_a_healthy_adult_stays_inside_the_window_when_simulated(route):
    plan = plan_hold_window(HEALTHY, REGIMEN, route, start_h=1.0, hold_h=12.0)
    assert plan.feasible
    seg = _hours_inside(HEALTHY, route, plan.recommended_mg, plan.time_h, 1.0, 13.0)
    assert seg.min() >= WINDOW.low - 1e-6 and seg.max() <= WINDOW.high + 1e-6
    assert plan.percent_in_window == pytest.approx(100.0, abs=0.5)
    assert plan.min_dose_mg <= plan.recommended_mg <= plan.max_dose_mg


def test_doses_just_outside_the_range_break_the_window():
    plan = plan_hold_window(HEALTHY, REGIMEN, R.IV_BOLUS, start_h=0.0, hold_h=6.0)
    over = _hours_inside(HEALTHY, R.IV_BOLUS, plan.max_dose_mg * 1.05, plan.time_h, 0.0, 6.0)
    assert over.max() > WINDOW.high


def test_infusion_hold_returns_a_rate_that_matches_dose_over_duration():
    plan = plan_hold_window(HEALTHY, REGIMEN, R.IV_INFUSION, start_h=2.0, hold_h=10.0)
    assert plan.infusion_duration_h == pytest.approx(12.0)
    assert plan.rate_mg_per_h == pytest.approx(plan.recommended_mg / 12.0)
    assert plan_hold_window(HEALTHY, REGIMEN, R.IV_BOLUS, 2.0, 10.0).rate_mg_per_h is None


def test_hold_plan_reports_infeasible_and_suggests_a_later_start_for_an_infusion():
    early = plan_hold_window(SICK, REGIMEN, R.IV_INFUSION, start_h=0.0, hold_h=12.0)
    assert not early.feasible and early.earliest_start_h is not None and early.earliest_start_h > 0
    later = plan_hold_window(SICK, REGIMEN, R.IV_INFUSION, start_h=early.earliest_start_h, hold_h=12.0)
    assert later.feasible


def test_a_condition_that_wastes_magnesium_needs_a_larger_dose_than_a_healthy_adult():
    healthy = plan_steady_state(HEALTHY, REGIMEN, R.ORAL_CITRATE, 24.0)
    bartter = plan_steady_state(condition_subject(BARTTER_4, 70.0, 100.0), REGIMEN, R.ORAL_CITRATE, 24.0)
    assert not bartter.feasible or bartter.recommended_mg > healthy.recommended_mg


@pytest.mark.parametrize("route", list(R), ids=lambda r: r.value)
def test_steady_state_plan_round_trips_through_the_steady_state_solver(route):
    plan = plan_steady_state(HEALTHY, REGIMEN, route, 8.0)
    assert plan.feasible
    from mg_pk_model.domain.steady_state import compute_steady_state
    scaled = DosingRegimen.uniform(plan.recommended_mg, REGIMEN.infusion_duration_h).administration_for(route)
    ss = compute_steady_state(HEALTHY.model, scaled, 8.0, HEALTHY.baseline_mmol_l, WINDOW)
    assert ss.cmax <= WINDOW.high + 1e-6 and ss.concentration.min() >= WINDOW.low - 1e-6
    assert plan.hours_in_window == pytest.approx(8.0, rel=1e-2)


def test_steady_state_plan_for_a_condition_shows_the_narrow_target():
    plan = plan_steady_state(SICK, REGIMEN, R.IV_INFUSION, 6.0)
    assert plan.interval_h == 6.0 and plan.time_h[-1] == pytest.approx(3 * 6.0)
    if plan.feasible:
        assert plan.min_dose_mg > 0 and math.isfinite(plan.max_dose_mg)


def test_absurd_answers_are_flagged_as_outside_the_simulated_range():
    plan = plan_steady_state(SICK, REGIMEN, R.ORAL_OXIDE, 12.0)
    assert plan.above_simulated_range


def test_invalid_plan_inputs_are_rejected():
    with pytest.raises(ValueError):
        plan_hold_window(HEALTHY, REGIMEN, R.IV_BOLUS, start_h=0.0, hold_h=0.0)
    with pytest.raises(ValueError):
        plan_steady_state(HEALTHY, REGIMEN, R.IV_BOLUS, 0.0)
