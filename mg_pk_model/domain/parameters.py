"""pharmacokinetic parameter sets"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import NamedTuple

from .validation import require_positive


@dataclass(frozen=True)
class OneCompartmentParams:
    volume_l: float
    elimination_rate_per_h: float

    def __post_init__(self) -> None:
        require_positive("volume_l", self.volume_l)
        require_positive("elimination_rate_per_h", self.elimination_rate_per_h)

    @property
    def clearance_l_per_h(self) -> float:
        return self.elimination_rate_per_h * self.volume_l

    @classmethod
    def from_half_life(cls, volume_l: float, half_life_h: float) -> "OneCompartmentParams":
        require_positive("half_life_h", half_life_h)
        return cls(volume_l=volume_l, elimination_rate_per_h=math.log(2.0) / half_life_h)


class HybridConstants(NamedTuple):
    """Macro-constants of the bi-exponential 2-compartment solution (alpha > beta)."""

    alpha: float    # fast distribution phase (1/h)
    beta: float     # slow elimination phase (1/h)
    coef_a: float   # fraction of the dose decaying with alpha
    coef_b: float   # fraction of the dose decaying with beta
    k21: float      # peripheral -> central rate (1/h)


@dataclass(frozen=True)
class TwoCompartmentParams:
    central_volume_l: float
    peripheral_volume_l: float
    intercompartmental_clearance_l_per_h: float
    clearance_l_per_h: float  # elimination from the central compartment

    def __post_init__(self) -> None:
        require_positive("central_volume_l", self.central_volume_l)
        require_positive("peripheral_volume_l", self.peripheral_volume_l)
        require_positive("intercompartmental_clearance_l_per_h", self.intercompartmental_clearance_l_per_h)
        require_positive("clearance_l_per_h", self.clearance_l_per_h)

    @property
    def k10(self) -> float:
        return self.clearance_l_per_h / self.central_volume_l

    @property
    def k12(self) -> float:
        return self.intercompartmental_clearance_l_per_h / self.central_volume_l

    @property
    def k21(self) -> float:
        return self.intercompartmental_clearance_l_per_h / self.peripheral_volume_l

    def hybrid_constants(self) -> HybridConstants:
        k10, k12, k21 = self.k10, self.k12, self.k21
        total = k10 + k12 + k21
        disc = math.sqrt(max(total ** 2 - 4.0 * k21 * k10, 0.0))
        alpha = (total + disc) / 2.0
        beta = (total - disc) / 2.0
        gap = alpha - beta
        denom = gap if abs(gap) > 1e-12 else 1e-12
        return HybridConstants(
            alpha=alpha,
            beta=beta,
            coef_a=(alpha - k21) / denom,
            coef_b=(k21 - beta) / denom,
            k21=k21,
        )

    @classmethod
    def from_terminal_rate(
        cls,
        central_volume_l: float,
        peripheral_volume_l: float,
        intercompartmental_clearance_l_per_h: float,
        elimination_rate_per_h: float,
    ) -> "TwoCompartmentParams":
        """Clearance derived from the total volume: ``CL = k_el * (V1 + V2)``."""
        return cls(
            central_volume_l,
            peripheral_volume_l,
            intercompartmental_clearance_l_per_h,
            clearance_l_per_h=elimination_rate_per_h * (central_volume_l + peripheral_volume_l),
        )