"""Use case: dose planning, the inverse of simulation.

Two questions are answered, both exactly (the models are linear in dose, see
``domain.dose_finding``):

* ``plan_hold_window``  - after ONE dose (or one infusion), what dose keeps
  plasma magnesium inside the window for ``hold_h`` hours?
* ``plan_steady_state`` - for repeated dosing every ``interval_h`` hours, what
  dose per administration keeps the whole steady-state interval inside the window?

Everything is computed for 1 mg of elemental magnesium and then scaled.
"""

from __future__ import annotations

import math

import numpy as np

from ...domain.dose_finding import DoseRange, dose_range_for_window, earliest_feasible_start
from ...domain.metrics import hours_in_window
from ...domain.reference_data import THERAPEUTIC_WINDOW, TherapeuticWindow
from ...domain.routes import RouteKind
from ...domain.simulation import drug_rise
from ...domain.steady_state import steady_state_rise
from ..results import DosePlan
from ..scenario import DosingRegimen
from ..subjects import PKSubject

_START_SEARCH_STEP_H = 0.5
_LATEST_START_H = 48.0
_TAIL_AFTER_HOLD_H = 12.0
_REPEATS_SHOWN = 3


def _unit_rise(subject: PKSubject, regimen: DosingRegimen, route: RouteKind, infusion_h: float, t):
    unit = regimen.per_mg(infusion_h)
    return drug_rise(subject.model, unit.administration_for(route), np.asarray(t, dtype=float))


def _round_inside(value: float, low: float, high: float) -> float:
    """Whole-mg dose, kept inside [low, high] when that range allows it."""
    dose = float(round(value))
    if dose < low:
        dose = float(math.ceil(low))
    if dose > high:
        dose = float(math.floor(high))
    return dose if low <= dose <= high else value


def _recommend(rng: DoseRange) -> float:
    if rng.feasible:
        return _round_inside(rng.centered, rng.minimum, rng.maximum)
    return float(round(rng.centered))


def _scaled(unit: np.ndarray, dose: float, baseline: float) -> np.ndarray:
    return baseline + dose * unit


def plan_hold_window(
    subject: PKSubject,
    regimen: DosingRegimen,
    route: RouteKind,
    start_h: float,
    hold_h: float,
    window: TherapeuticWindow = THERAPEUTIC_WINDOW,
) -> DosePlan:
    """Dose that keeps the concentration inside the window from ``start_h`` to ``start_h + hold_h``.

    For the IV infusion route the infusion runs until the end of the hold
    period (a continuous infusion), so the answer is also given as a rate.
    """
    if not hold_h > 0 or start_h < 0:
        raise ValueError("hold_h must be > 0 and start_h >= 0")
    end_h = start_h + hold_h
    is_infusion = route is RouteKind.IV_INFUSION
    infusion_h = end_h if is_infusion else regimen.infusion_duration_h
    baseline = subject.baseline_mmol_l

    def span_rise(start: float) -> np.ndarray:
        s_end = start + hold_h
        span_t = np.linspace(start, s_end, int(min(max(hold_h * 20, 50), 3000)) + 1)
        return _unit_rise(subject, regimen, route, s_end if is_infusion else regimen.infusion_duration_h, span_t)

    rng = dose_range_for_window(span_rise(start_h), baseline, window)

    earliest = None
    if not rng.feasible:
        starts = np.arange(0.0, _LATEST_START_H + 1e-9, _START_SEARCH_STEP_H)
        earliest = earliest_feasible_start(span_rise, starts, baseline, window)

    dose = _recommend(rng)
    t = np.linspace(0.0, end_h + _TAIL_AFTER_HOLD_H, int(min((end_h + _TAIL_AFTER_HOLD_H) * 10, 3000)) + 1)
    t = np.unique(np.concatenate([t, [start_h, end_h]]))
    unit = _unit_rise(subject, regimen, route, infusion_h, t)
    in_span = (t >= start_h) & (t <= end_h)

    return DosePlan(
        goal="hold", subject_label=subject.label, route=route,
        feasible=rng.feasible, reason=rng.reason,
        min_dose_mg=rng.minimum, max_dose_mg=rng.maximum, recommended_mg=dose,
        infusion_duration_h=infusion_h if is_infusion else None,
        rate_mg_per_h=dose / infusion_h if is_infusion and dose > 0 else None,
        span_start_h=start_h, span_end_h=end_h,
        hours_in_window=hours_in_window(t[in_span], _scaled(unit, dose, baseline)[in_span], window),
        time_h=t, concentration=_scaled(unit, dose, baseline),
        concentration_at_min=_scaled(unit, rng.minimum, baseline) if rng.feasible and rng.minimum > 0 else None,
        concentration_at_max=_scaled(unit, rng.maximum, baseline) if rng.feasible and math.isfinite(rng.maximum) else None,
        earliest_start_h=earliest,
    )


def plan_steady_state(
    subject: PKSubject,
    regimen: DosingRegimen,
    route: RouteKind,
    interval_h: float,
    window: TherapeuticWindow = THERAPEUTIC_WINDOW,
) -> DosePlan:
    """Dose per administration that keeps the steady-state profile inside the window the whole interval."""
    if not interval_h > 0:
        raise ValueError("interval_h must be > 0")
    unit_admin = regimen.per_mg().administration_for(route)
    grid = np.linspace(0.0, interval_h, int(min(max(interval_h * 20, 100), 2000)) + 1)
    unit = steady_state_rise(subject.model, unit_admin, interval_h, grid)
    baseline = subject.baseline_mmol_l

    rng = dose_range_for_window(unit, baseline, window)
    dose = _recommend(rng)
    is_infusion = route is RouteKind.IV_INFUSION
    c_one = _scaled(unit, dose, baseline)

    # Show a few repeats of the periodic steady-state profile.
    t = np.concatenate([grid + k * interval_h for k in range(_REPEATS_SHOWN)])
    tile = lambda arr: np.tile(arr, _REPEATS_SHOWN)  # noqa: E731
    return DosePlan(
        goal="steady_state", subject_label=subject.label, route=route,
        feasible=rng.feasible, reason=rng.reason,
        min_dose_mg=rng.minimum, max_dose_mg=rng.maximum, recommended_mg=dose,
        infusion_duration_h=regimen.infusion_duration_h if is_infusion else None,
        rate_mg_per_h=dose / regimen.infusion_duration_h if is_infusion and dose > 0 else None,
        span_start_h=0.0, span_end_h=interval_h,
        hours_in_window=hours_in_window(grid, c_one, window),
        time_h=t, concentration=tile(c_one),
        concentration_at_min=tile(_scaled(unit, rng.minimum, baseline)) if rng.feasible and rng.minimum > 0 else None,
        concentration_at_max=tile(_scaled(unit, rng.maximum, baseline)) if rng.feasible and math.isfinite(rng.maximum) else None,
        earliest_start_h=None, interval_h=interval_h,
    )
