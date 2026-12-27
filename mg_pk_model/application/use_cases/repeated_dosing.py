"""Use case: repeated dosing, accumulation and steady state."""

from __future__ import annotations

import math

import numpy as np

from ...domain.administration import Administration
from ...domain.metrics import hours_in_window
from ...domain.reference_data import THERAPEUTIC_WINDOW, TherapeuticWindow
from ...domain.routes import RouteKind
from ...domain.simulation import drug_rise, simulate_repeated
from ...domain.steady_state import compute_steady_state
from ..results import RepeatedDosingResult
from ..subjects import PKSubject

MAX_DOSES = 28


def simulate_repeated_dosing(
    subject: PKSubject,
    route: RouteKind,
    administration: Administration,
    interval_h: float,
    n_doses: int,
    window: TherapeuticWindow = THERAPEUTIC_WINDOW,
) -> RepeatedDosingResult:
    """Give ``n_doses`` identical doses every ``interval_h`` hours.

    The curve runs one interval past the last dose so its decline is visible.
    The grid is built from whole dosing intervals, so every dose time and every
    pre-dose trough lies exactly on a grid point.
    """
    if not 1 <= n_doses <= MAX_DOSES:
        raise ValueError(f"n_doses must be between 1 and {MAX_DOSES}, got {n_doses!r}")
    per_interval = int(min(max(math.ceil(interval_h * 10), 40), 200))
    t = np.arange((n_doses + 1) * per_interval + 1) * (interval_h / per_interval)

    c = simulate_repeated(subject.model, administration, t, subject.baseline_mmol_l, interval_h, n_doses)
    first = subject.baseline_mmol_l + drug_rise(subject.model, administration, t)

    blocks = c[:-1].reshape(n_doses + 1, per_interval)[:n_doses]
    peaks = np.maximum(blocks.max(axis=1), c[per_interval :: per_interval][:n_doses])
    troughs = c[per_interval :: per_interval][:n_doses]

    dosed_hours = n_doses * interval_h
    dosed = t <= dosed_hours + 1e-9
    return RepeatedDosingResult(
        subject_label=subject.label,
        route=route,
        interval_h=interval_h,
        n_doses=n_doses,
        time_h=t,
        concentration=c,
        first_dose_only=first,
        dose_times_h=np.arange(n_doses) * interval_h,
        peaks=peaks,
        troughs=troughs,
        hours_in_window=hours_in_window(t[dosed], c[dosed], window),
        dosed_hours=dosed_hours,
        steady_state=compute_steady_state(
            subject.model, administration, interval_h, subject.baseline_mmol_l, window
        ),
    )
