"""One-compartment, first-order elimination model."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from ..administration import IVBolus, IVInfusion, OralDose
from ..parameters import OneCompartmentParams
from .base import Concentration, Times, separate_from, time_since


@dataclass(frozen=True)
class OneCompartmentModel:
    params: OneCompartmentParams

    @property
    def terminal_rate_per_h(self) -> float:
        return self.params.elimination_rate_per_h

    def iv_bolus(self, t: Times, dose: IVBolus) -> Concentration:
        p = self.params
        return (dose.dose_mmol / p.volume_l) * np.exp(-p.elimination_rate_per_h * t)

    def iv_infusion(self, t: Times, dose: IVInfusion) -> Concentration:
        p = self.params
        k, v, t_inf = p.elimination_rate_per_h, p.volume_l, dose.duration_h
        css = (dose.dose_mmol / t_inf) / (k * v)
        during = css * (1.0 - np.exp(-k * t))
        at_end = css * (1.0 - math.exp(-k * t_inf))
        after = at_end * np.exp(-k * time_since(t, t_inf))
        return np.where(t <= t_inf, during, after)

    def oral(self, t: Times, dose: OralDose) -> Concentration:
        p = self.params
        k = p.elimination_rate_per_h
        ka = separate_from(dose.absorption_rate_per_h, k)
        coef = (dose.bioavailability * dose.dose_mmol * ka) / (p.volume_l * (ka - k))
        return coef * (np.exp(-k * t) - np.exp(-ka * t))