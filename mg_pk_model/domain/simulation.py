"""domain service: baseline + model response for any administration, single or repeated"""

from __future__ import annotations

import numpy as np

from .administration import Administration, IVBolus, IVInfusion, OralDose
from .models import CompartmentModel
from .models.base import Concentration, Times, time_since


def drug_rise(model: CompartmentModel, administration: Administration, t: Times) -> Concentration:
    """Drug-derived concentration (mmol/L) above baseline after ONE administration at t = 0."""
    match administration:
        case IVBolus():
            return model.iv_bolus(t, administration)
        case IVInfusion():
            return model.iv_infusion(t, administration)
        case OralDose():
            return model.oral(t, administration)
        case _:
            raise TypeError(f"unsupported administration: {type(administration).__name__}")


def simulate(
    model: CompartmentModel,
    administration: Administration,
    t: Times,
    baseline_mmol_l: float,
) -> Concentration:
    """Plasma concentration (mmol/L) = endogenous baseline + drug-derived component."""
    return baseline_mmol_l + drug_rise(model, administration, t)


def repeated_rise(
    model: CompartmentModel,
    administration: Administration,
    t: Times,
    interval_h: float,
    n_doses: int,
) -> Concentration:
    """Drug-derived concentration after ``n_doses`` identical doses, one every ``interval_h``.

    The models are linear (first-order), so the response to several doses is the
    sum of the single-dose responses, each shifted to its own start time
    (superposition).  A dose has no effect before it is given.
    """
    if n_doses < 1:
        raise ValueError(f"n_doses must be >= 1, got {n_doses!r}")
    if not interval_h > 0:
        raise ValueError(f"interval_h must be > 0, got {interval_h!r}")
    t = np.asarray(t, dtype=float)
    total = np.zeros_like(t)
    for k in range(n_doses):
        start = k * interval_h
        total += np.where(t >= start, drug_rise(model, administration, time_since(t, start)), 0.0)
    return total


def simulate_repeated(
    model: CompartmentModel,
    administration: Administration,
    t: Times,
    baseline_mmol_l: float,
    interval_h: float,
    n_doses: int,
) -> Concentration:
    """Plasma concentration for repeated dosing: baseline + superposed single-dose responses."""
    return baseline_mmol_l + repeated_rise(model, administration, t, interval_h, n_doses)