"""Output DTOs returned by the use cases"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Mapping

import numpy as np
from numpy.typing import NDArray

from ..domain.metrics import PKMetrics, PopulationSummary
from ..domain.parameters import HybridConstants, OneCompartmentParams, TwoCompartmentParams
from ..domain.renal import RenalCondition
from ..domain.routes import ModelType, RouteKind

Array = NDArray[np.float64]


@dataclass(frozen=True)
class ConcentrationCurve:
    time_h: Array
    concentration: Array
    metrics: PKMetrics


@dataclass(frozen=True)
class ModelComparison:
    time_h: Array
    curves: Mapping[tuple[ModelType, RouteKind], ConcentrationCurve]
    one_compartment: OneCompartmentParams
    two_compartment: TwoCompartmentParams
    hybrid: HybridConstants

    def curve(self, model: ModelType, route: RouteKind) -> ConcentrationCurve:
        return self.curves[(model, route)]

    @property
    def beta_half_life_h(self) -> float:
        beta = self.hybrid.beta
        return math.log(2.0) / beta if beta > 0 else math.inf


@dataclass(frozen=True)
class PopulationResult:
    model_type: ModelType
    route: RouteKind
    n_patients: int
    time_h: Array
    curves: Array                      # (n_patients, n_times)
    percentiles: Mapping[int, Array]   # percentile -> concentration over time
    summary: PopulationSummary


@dataclass(frozen=True)
class RenalProfile:
    condition: RenalCondition
    curve: ConcentrationCurve


@dataclass(frozen=True)
class RenalWastingResult:
    route: RouteKind
    dose_mg: float
    profiles: tuple[RenalProfile, ...]