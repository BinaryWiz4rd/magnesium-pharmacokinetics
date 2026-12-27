"""Contract every structural PK model fulfils (Strategy pattern).

A model answers one question: by how much does plasma concentration rise above
baseline at times ``t`` after this administration?
"""

from __future__ import annotations

from typing import Protocol

import numpy as np
from numpy.typing import NDArray

from ..administration import IVBolus, IVInfusion, OralDose

Times = NDArray[np.float64]
Concentration = NDArray[np.float64]

# ka == (an elimination/distribution rate constant).
_RATE_COLLISION_TOL = 1e-6
_RATE_COLLISION_SHIFT = 1e-5


class CompartmentModel(Protocol):
    @property
    def terminal_rate_per_h(self) -> float:
        """Rate constant of the slowest decay (sets accumulation and time to steady state)."""
        ...

    def iv_bolus(self, t: Times, dose: IVBolus) -> Concentration: ...

    def iv_infusion(self, t: Times, dose: IVInfusion) -> Concentration: ...

    def oral(self, t: Times, dose: OralDose) -> Concentration: ...


def separate_from(rate: float, *others: float) -> float:
    """Nudge ``rate`` off any value in ``others`` it (almost) coincides with."""
    for other in others:
        if abs(rate - other) < _RATE_COLLISION_TOL:
            rate = other + _RATE_COLLISION_SHIFT
    return rate


def time_since(t: Times, start: float) -> Times:
    """``max(t - start, 0)`` - lets us evaluate post-infusion terms without overflow."""
    return np.maximum(t - start, 0.0)