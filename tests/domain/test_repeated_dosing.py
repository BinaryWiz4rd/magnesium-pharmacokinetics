"""Superposition, steady state and accumulation of repeated dosing."""

import math

import numpy as np
import pytest

from mg_pk_model.domain.administration import IVBolus, IVInfusion, OralDose
from mg_pk_model.domain.models import OneCompartmentModel, TwoCompartmentModel
from mg_pk_model.domain.parameters import OneCompartmentParams, TwoCompartmentParams
from mg_pk_model.domain.reference_data import TherapeuticWindow
from mg_pk_model.domain.simulation import repeated_rise, simulate, simulate_repeated
from mg_pk_model.domain.steady_state import compute_steady_state

WINDOW = TherapeuticWindow(0.85, 1.10)
ONE = OneCompartmentModel(OneCompartmentParams.from_half_life(35.0, 30.0))
TWO = TwoCompartmentModel(TwoCompartmentParams(14.0, 21.0, 8.4, ONE.params.clearance_l_per_h))
ADMINS = {"bolus": IVBolus(20.0), "infusion": IVInfusion(20.0, 4.0), "oral": OralDose(20.0, 0.31, 0.9)}
MODELS = [pytest.param(ONE, id="1C"), pytest.param(TWO, id="2C")]


@pytest.mark.parametrize("model", MODELS)
@pytest.mark.parametrize("kind", ADMINS)
def test_one_dose_equals_the_single_dose_response(model, kind):
    t = np.linspace(0.0, 48.0, 400)
    np.testing.assert_allclose(
        simulate_repeated(model, ADMINS[kind], t, 0.85, 8.0, 1), simulate(model, ADMINS[kind], t, 0.85)
    )


@pytest.mark.parametrize("model", MODELS)
@pytest.mark.parametrize("kind", ADMINS)
def test_repeated_rise_is_the_sum_of_shifted_single_doses(model, kind):
    t = np.linspace(0.0, 60.0, 601)
    expected = sum(
        np.where(t >= s, simulate(model, ADMINS[kind], np.maximum(t - s, 0.0), 0.0), 0.0) for s in (0.0, 12.0, 24.0)
    )
    np.testing.assert_allclose(repeated_rise(model, ADMINS[kind], t, 12.0, 3), expected)


def test_a_dose_has_no_effect_before_it_is_given():
    t = np.array([0.0, 5.0, 12.0])
    first_only = repeated_rise(ONE, ADMINS["bolus"], t, 12.0, 1)
    two_doses = repeated_rise(ONE, ADMINS["bolus"], t, 12.0, 2)
    np.testing.assert_allclose(first_only[:2], two_doses[:2])
    assert two_doses[2] > first_only[2]


def test_invalid_regimens_are_rejected():
    t = np.linspace(0.0, 10.0, 11)
    with pytest.raises(ValueError):
        repeated_rise(ONE, ADMINS["bolus"], t, 8.0, 0)
    with pytest.raises(ValueError):
        repeated_rise(ONE, ADMINS["bolus"], t, 0.0, 3)


@pytest.mark.parametrize("model", MODELS)
@pytest.mark.parametrize("kind", ADMINS)
def test_steady_state_matches_a_long_simulation(model, kind):
    tau = 8.0
    ss = compute_steady_state(model, ADMINS[kind], tau, 0.85, WINDOW)
    t = np.linspace(299 * tau, 300 * tau, len(ss.time_h))
    np.testing.assert_allclose(simulate_repeated(model, ADMINS[kind], t, 0.85, tau, 300), ss.concentration, atol=1e-5)


def test_one_compartment_bolus_accumulation_matches_the_textbook_formula():
    tau, k = 8.0, ONE.params.elimination_rate_per_h
    ss = compute_steady_state(ONE, ADMINS["bolus"], tau, 0.0, WINDOW)
    assert ss.peak_accumulation == pytest.approx(1.0 / (1.0 - math.exp(-k * tau)), rel=1e-5)


def test_steady_state_average_equals_dose_over_clearance_times_interval():
    tau = 12.0
    for kind, fraction in (("bolus", 1.0), ("infusion", 1.0), ("oral", 0.31)):
        ss = compute_steady_state(TWO, ADMINS[kind], tau, 0.0, WINDOW)
        assert ss.average == pytest.approx(fraction * 20.0 / (ONE.params.clearance_l_per_h * tau), rel=1e-4)


def test_shorter_interval_accumulates_more_and_swings_less():
    short = compute_steady_state(ONE, ADMINS["bolus"], 4.0, 0.85, WINDOW)
    long_ = compute_steady_state(ONE, ADMINS["bolus"], 24.0, 0.85, WINDOW)
    assert short.peak_accumulation > long_.peak_accumulation
    assert short.fluctuation < long_.fluctuation


def test_time_to_steady_state_follows_the_terminal_half_life():
    ss = compute_steady_state(ONE, ADMINS["bolus"], 8.0, 0.85, WINDOW)
    assert ss.time_to_90_percent_h == pytest.approx(30.0 * math.log2(10.0), rel=1e-9)


def test_invalid_interval_is_rejected():
    with pytest.raises(ValueError):
        compute_steady_state(ONE, ADMINS["bolus"], 0.0, 0.85, WINDOW)
