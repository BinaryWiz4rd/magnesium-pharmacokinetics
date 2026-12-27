"""Steady state of repeated dosing (accumulation, peak and trough).

Because the models are linear, the steady-state profile within one dosing
interval is the sum of the single-dose responses of ALL earlier doses.  That
infinite sum converges geometrically, so it is truncated once the oldest dose
has decayed to a negligible fraction (``_DECAY_TO_NEGLIGIBLE`` e-folds).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from .administration import Administration
from .metrics import auc, hours_in_window
from .models import CompartmentModel
from .models.base import Times
from .reference_data import TherapeuticWindow
from .simulation import drug_rise

_DECAY_TO_NEGLIGIBLE = 16.0     # e-folds of the slowest decay: exp(-16) ~ 1e-7
_MAX_PRIOR_DOSES = 20000


@dataclass(frozen=True)
class SteadyState:
    """Profile and summary of one dosing interval once the regimen has stabilised."""

    interval_h: float
    time_h: NDArray[np.float64]            # 0 .. interval_h, measured from the dose
    concentration: NDArray[np.float64]     # baseline + drug rise
    baseline_mmol_l: float
    cmax: float
    tmax_h: float
    trough: float                          # just before the next dose
    average: float                         # AUC over the interval / interval
    peak_accumulation: float               # steady-state peak rise / first-dose peak rise
    trough_accumulation: float | None      # steady-state trough rise / first-dose rise at the same time (None if ~0)
    hours_in_window: float
    time_to_90_percent_h: float            # time for the accumulation to reach 90% of steady state

    @property
    def fluctuation(self) -> float:
        """Peak-trough swing relative to the average rise above baseline (0 = flat)."""
        avg_rise = self.average - self.baseline_mmol_l
        return (self.cmax - self.trough) / avg_rise if avg_rise > 0 else math.inf


def _grid(interval_h: float) -> Times:
    points = int(min(max(interval_h * 20, 100), 2000))
    return np.linspace(0.0, interval_h, points + 1)


def prior_dose_count(terminal_rate_per_h: float, interval_h: float) -> int:
    """How many earlier doses still matter at steady state."""
    return int(min(math.ceil(_DECAY_TO_NEGLIGIBLE / (terminal_rate_per_h * interval_h)), _MAX_PRIOR_DOSES)) + 1


def steady_state_rise(
    model: CompartmentModel, administration: Administration, interval_h: float, t: Times
) -> NDArray[np.float64]:
    """Drug rise at times ``t`` (inside one interval) once all earlier doses are included."""
    k = np.arange(prior_dose_count(model.terminal_rate_per_h, interval_h))
    # Chunked so very short intervals do not build a huge 2-D array at once.
    total = np.zeros_like(t, dtype=float)
    for chunk in np.array_split(k, max(1, len(k) // 2000 + 1)):
        total += drug_rise(model, administration, t[None, :] + chunk[:, None] * interval_h).sum(axis=0)
    return total


def compute_steady_state(
    model: CompartmentModel,
    administration: Administration,
    interval_h: float,
    baseline_mmol_l: float,
    window: TherapeuticWindow,
) -> SteadyState:
    if not interval_h > 0:
        raise ValueError(f"interval_h must be > 0, got {interval_h!r}")
    t = _grid(interval_h)
    rise = steady_state_rise(model, administration, interval_h, t)
    first = drug_rise(model, administration, t)
    c = baseline_mmol_l + rise
    peak_idx = int(np.argmax(c))
    trough_rise, first_at_end = float(rise[-1]), float(first[-1])
    return SteadyState(
        interval_h=interval_h,
        time_h=t,
        concentration=c,
        baseline_mmol_l=baseline_mmol_l,
        cmax=float(c[peak_idx]),
        tmax_h=float(t[peak_idx]),
        trough=float(c[-1]),
        average=float(auc(c, t) / interval_h),
        peak_accumulation=float(rise.max() / first.max()) if first.max() > 0 else math.inf,
        trough_accumulation=trough_rise / first_at_end if first_at_end > 1e-9 else None,
        hours_in_window=hours_in_window(t, c, window),
        time_to_90_percent_h=math.log(10.0) / model.terminal_rate_per_h,
    )
