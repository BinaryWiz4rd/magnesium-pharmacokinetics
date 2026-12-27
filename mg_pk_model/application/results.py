"""Output DTOs returned by the use cases"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Mapping

import numpy as np
from numpy.typing import NDArray

from ..domain.metrics import PKMetrics, PopulationSummary
from ..domain.parameters import HybridConstants, OneCompartmentParams, TwoCompartmentParams
from ..domain.reference_data import MAX_SIMULATED_DOSE_MG
from ..domain.renal import RenalCondition
from ..domain.steady_state import SteadyState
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

@dataclass(frozen=True)
class RepeatedDosingResult:
    subject_label: str
    route: RouteKind
    interval_h: float
    n_doses: int
    time_h: Array
    concentration: Array
    first_dose_only: Array             # same grid, if only the first dose had been given
    dose_times_h: Array
    peaks: Array                       # one per dosing interval
    troughs: Array                     # concentration just before the next dose
    hours_in_window: float             # over the dosed period (first dose to the end of the last interval)
    dosed_hours: float
    steady_state: SteadyState

    @property
    def percent_in_window(self) -> float:
        return 100.0 * self.hours_in_window / self.dosed_hours


@dataclass(frozen=True)
class DosePlan:
    """Answer to 'what dose keeps the patient inside the window?'."""

    goal: str                          # "hold" or "steady_state"
    subject_label: str
    route: RouteKind
    feasible: bool
    reason: str | None
    min_dose_mg: float                 # smallest dose that keeps the lower bound
    max_dose_mg: float                 # largest dose that keeps the upper bound (inf = unconstrained)
    recommended_mg: float              # centered between the bounds, rounded to whole mg
    infusion_duration_h: float | None
    rate_mg_per_h: float | None        # recommended dose / infusion duration (infusion routes)
    span_start_h: float                # the stretch of time that must stay inside the window
    span_end_h: float
    hours_in_window: float             # of that stretch, at the recommended dose
    time_h: Array
    concentration: Array               # at the recommended dose
    concentration_at_min: Array | None
    concentration_at_max: Array | None
    earliest_start_h: float | None     # for "hold": first start time that would be feasible
    interval_h: float | None = None    # for "steady_state"

    @property
    def above_simulated_range(self) -> bool:
        """True when the answer is a dose larger than the simulator's own dose range."""
        return self.recommended_mg > MAX_SIMULATED_DOSE_MG

    @property
    def span_hours(self) -> float:
        return self.span_end_h - self.span_start_h

    @property
    def percent_in_window(self) -> float:
        return 100.0 * self.hours_in_window / self.span_hours if self.span_hours > 0 else 0.0