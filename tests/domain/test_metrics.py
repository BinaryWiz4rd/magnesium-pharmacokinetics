import numpy as np
import pytest

from mg_pk_model.domain.metrics import auc, compute_metrics, hours_in_window, summarize_population, time_to_threshold
from mg_pk_model.domain.reference_data import TherapeuticWindow


def test_compute_metrics_on_triangle():
    t = np.array([0.0, 1.0, 2.0])
    m = compute_metrics(t, np.array([0.0, 2.0, 0.0]))
    assert (m.cmax, m.tmax, m.auc) == (2.0, 1.0, 2.0)


def test_time_to_threshold_hit_and_miss():
    t, c = np.array([0.0, 1.0, 2.0]), np.array([0.1, 0.6, 0.4])
    assert time_to_threshold(t, c, 0.5) == 1.0
    assert time_to_threshold(t, c, 0.9) is None


def test_auc_supports_2d_input():
    t = np.linspace(0, 1, 11)
    assert auc(np.vstack([t, 2 * t]), t, axis=1) == pytest.approx([0.5, 1.0])


def test_population_summary():
    t = np.array([0.0, 1.0])
    curves = np.array([[0.9, 1.0], [0.5, 2.0]])
    s = summarize_population(t, curves, TherapeuticWindow(0.85, 1.10))
    assert s.percent_in_window == pytest.approx(50.0)
    assert s.median_cmax == pytest.approx(1.5)


def test_hours_in_window_counts_partial_intervals_by_half():
    t = np.array([0.0, 1.0, 2.0, 3.0])
    c = np.array([0.5, 0.9, 1.0, 1.5])            # outside, in, in, outside
    assert hours_in_window(t, c, TherapeuticWindow(0.85, 1.10)) == pytest.approx(0.5 + 1.0 + 0.5)


def test_hours_in_window_is_zero_when_never_inside():
    t = np.linspace(0.0, 10.0, 11)
    assert hours_in_window(t, np.full(11, 2.0), TherapeuticWindow(0.85, 1.10)) == 0.0