import numpy as np
import pytest

from mg_pk_model.domain.metrics import auc, compute_metrics, summarize_population, time_to_threshold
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