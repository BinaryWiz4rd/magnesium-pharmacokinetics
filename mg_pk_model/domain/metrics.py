"""pharmacokinetic summary metrics"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from .reference_data import TherapeuticWindow

_trapezoid = getattr(np, "trapezoid", None) or np.trapz


def auc(concentration: NDArray, t: NDArray, axis: int = -1):
    """area under the curve by the trapezoidal rule (works for 1-D and 2-D input)."""
    return _trapezoid(concentration, t, axis=axis)


@dataclass(frozen=True)
class PKMetrics:
    cmax: float
    tmax: float
    auc: float


def compute_metrics(t: NDArray, concentration: NDArray) -> PKMetrics:
    idx = int(np.argmax(concentration))
    return PKMetrics(
        cmax=float(concentration[idx]),
        tmax=float(t[idx]),
        auc=float(auc(concentration, t)),
    )


def time_to_threshold(t: NDArray, concentration: NDArray, threshold: float) -> float | None:
    """First time the concentration reaches ``threshold``; ``None`` if it never does."""
    reached = np.flatnonzero(concentration >= threshold)
    return float(t[reached[0]]) if reached.size else None


def hours_in_window(t: NDArray, concentration: NDArray, window: TherapeuticWindow) -> float:
    """Total time (h) spent inside ``window``, estimated on the time grid.    """
    inside = window.contains(concentration).astype(float)
    return float(np.sum(np.diff(t) * (inside[:-1] + inside[1:]) / 2.0))


@dataclass(frozen=True)
class PopulationSummary:
    median_cmax: float
    cmax_p5: float
    cmax_p95: float
    median_auc: float
    percent_in_window: float


def summarize_population(t: NDArray, curves: NDArray, window: TherapeuticWindow) -> PopulationSummary:
    """Summarise an ``(n_patients, n_times)`` array of concentration curves."""
    cmax = curves.max(axis=1)
    return PopulationSummary(
        median_cmax=float(np.median(cmax)),
        cmax_p5=float(np.percentile(cmax, 5)),
        cmax_p95=float(np.percentile(cmax, 95)),
        median_auc=float(np.median(auc(curves, t, axis=1))),
        percent_in_window=float(np.mean(window.contains(curves)) * 100.0),
    )