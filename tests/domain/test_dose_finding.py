import math

import numpy as np
import pytest

from mg_pk_model.domain.dose_finding import dose_range_for_window, earliest_feasible_start
from mg_pk_model.domain.reference_data import TherapeuticWindow

WINDOW = TherapeuticWindow(0.85, 1.10)
T = np.linspace(0.0, 24.0, 481)
DECAY = np.exp(-0.1 * T)          # response to one unit of dose: starts at 1, decays


def test_range_puts_the_curve_exactly_on_both_edges():
    rng = dose_range_for_window(DECAY, 0.5, WINDOW)
    # lower edge binds at the end of the span, upper edge at the start
    assert 0.5 + rng.maximum * DECAY.max() == pytest.approx(WINDOW.high)
    assert 0.5 + rng.minimum * DECAY.min() == pytest.approx(WINDOW.low)


def test_feasible_when_the_swing_fits_and_centered_dose_is_inside():
    rng = dose_range_for_window(DECAY[:50], 0.5, WINDOW)       # first ~2.5 h: barely decays
    assert rng.feasible and rng.minimum <= rng.centered <= rng.maximum


def test_infeasible_when_the_swing_exceeds_the_window():
    rng = dose_range_for_window(DECAY, 0.5, WINDOW)            # decays by 90% over 24 h
    assert not rng.feasible and "swings" in rng.reason


def test_dose_cannot_help_when_the_curve_has_not_risen():
    rng = dose_range_for_window(np.zeros(10), 0.5, WINDOW)
    assert not rng.feasible


def test_baseline_at_the_floor_means_no_lower_limit():
    rng = dose_range_for_window(DECAY, 0.85, WINDOW)
    assert rng.minimum == 0.0 and rng.feasible


def test_baseline_above_the_ceiling_is_reported():
    rng = dose_range_for_window(DECAY, 1.5, WINDOW)
    assert not rng.feasible and "above" in rng.reason


def test_curve_starting_at_baseline_is_centered_on_the_peak():
    ramp = 1.0 - np.exp(-0.2 * T)                              # u(0) = 0, like an infusion or oral dose
    rng = dose_range_for_window(ramp, 0.85, WINDOW)
    assert 0.85 + rng.centered * ramp.max() == pytest.approx((WINDOW.low + WINDOW.high) / 2.0)


def test_unbounded_above_when_the_response_is_zero_but_floor_is_met():
    rng = dose_range_for_window(np.zeros(5), 0.9, WINDOW)
    assert math.isinf(rng.maximum)


def test_earliest_feasible_start_finds_the_first_workable_start():
    def span(start):
        t = np.linspace(start, start + 4.0, 41)
        return 1.0 - np.exp(-0.3 * t)                          # saturating ramp: flat enough only once it has levelled off
    start = earliest_feasible_start(span, np.arange(0.0, 20.0, 0.5), 0.5, WINDOW)
    assert start is not None and start > 0
    assert dose_range_for_window(span(start), 0.5, WINDOW).feasible
    assert not dose_range_for_window(span(start - 0.5), 0.5, WINDOW).feasible


def test_earliest_feasible_start_returns_none_when_nothing_works():
    assert earliest_feasible_start(lambda s: np.exp(-np.linspace(0, 50, 20)), [0.0, 1.0], 0.1, WINDOW) is None
