"""Two-compartment model (central + peripheral) with bi-exponential solutions."""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

from ..administration import IVBolus, IVInfusion, OralDose
from ..parameters import HybridConstants, TwoCompartmentParams
from .base import Concentration, Times, separate_from, time_since


@dataclass(frozen=True)
class TwoCompartmentModel:
    params: TwoCompartmentParams
    _h: HybridConstants = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        # Hybrid constants depend only on params: compute once per model.
        object.__setattr__(self, "_h", self.params.hybrid_constants())

    @property
    def terminal_rate_per_h(self) -> float:
        return self._h.beta

    def iv_bolus(self, t: Times, dose: IVBolus) -> Concentration:
        h = self._h
        scale = dose.dose_mmol / self.params.central_volume_l
        return scale * (h.coef_a * np.exp(-h.alpha * t) + h.coef_b * np.exp(-h.beta * t))

    def iv_infusion(self, t: Times, dose: IVInfusion) -> Concentration:
        h, t_inf = self._h, dose.duration_h
        scale = (dose.dose_mmol / t_inf) / self.params.central_volume_l

        # Accumulated amount in each exponential component at the end of infusion.
        end_a = (h.coef_a / h.alpha) * (1.0 - math.exp(-h.alpha * t_inf))
        end_b = (h.coef_b / h.beta) * (1.0 - math.exp(-h.beta * t_inf))

        during = scale * (
            (h.coef_a / h.alpha) * (1.0 - np.exp(-h.alpha * t))
            + (h.coef_b / h.beta) * (1.0 - np.exp(-h.beta * t))
        )
        dt = time_since(t, t_inf)
        after = scale * (end_a * np.exp(-h.alpha * dt) + end_b * np.exp(-h.beta * dt))
        return np.where(t <= t_inf, during, after)

    def oral(self, t: Times, dose: OralDose) -> Concentration:
        h = self._h
        ka = separate_from(dose.absorption_rate_per_h, h.alpha, h.beta)

        p_coef = (h.k21 - h.alpha) / ((ka - h.alpha) * (h.beta - h.alpha))
        q_coef = (h.k21 - h.beta) / ((ka - h.beta) * (h.alpha - h.beta))
        r_coef = -(p_coef + q_coef)  # guarantees C(0) = 0

        scale = dose.bioavailability * dose.dose_mmol * ka / self.params.central_volume_l
        return scale * (
            p_coef * np.exp(-h.alpha * t)
            + q_coef * np.exp(-h.beta * t)
            + r_coef * np.exp(-ka * t)
        )