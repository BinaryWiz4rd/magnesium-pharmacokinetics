"""Who is being simulated: a model plus the baseline it sits on.

Repeated dosing and dose planning work for any subject, whether the healthy
reference person (1- or 2-compartment) or a person with an inherited renal
magnesium-wasting condition (2-compartment), without knowing which.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from ..domain.kidney import clearance_factor
from ..domain.models import CompartmentModel
from ..domain.reference_data import TWO_COMPARTMENT_REFERENCE, TwoCompartmentReference
from ..domain.renal import RenalCondition
from ..domain.routes import ModelType
from .factories import build_one_compartment, build_two_compartment
from .scenario import Scenario


@dataclass(frozen=True)
class PKSubject:
    label: str
    model: CompartmentModel
    baseline_mmol_l: float
    model_type: ModelType

    @property
    def terminal_half_life_h(self) -> float:
        return math.log(2.0) / self.model.terminal_rate_per_h


def healthy_subject(scenario: Scenario, model_type: ModelType = ModelType.TWO_COMPARTMENT) -> PKSubject:
    """The healthy reference person described by the scenario (kidney function included)."""
    one = model_type is ModelType.ONE_COMPARTMENT
    return PKSubject(
        label="Healthy adult",
        model=build_one_compartment(scenario) if one else build_two_compartment(scenario),
        baseline_mmol_l=scenario.patient.baseline_mmol_l,
        model_type=model_type,
    )


def condition_subject(
    condition: RenalCondition,
    weight_kg: float,
    egfr_ml_min: float,
    distribution: TwoCompartmentReference = TWO_COMPARTMENT_REFERENCE,
) -> PKSubject:
    """A person with an inherited renal-wasting condition (always two-compartment)."""
    return PKSubject(
        label=condition.name,
        model=condition.two_compartment_model(
            weight_kg, distribution, clearance_scale=clearance_factor(egfr_ml_min)
        ),
        baseline_mmol_l=condition.baseline_mmol_l,
        model_type=ModelType.TWO_COMPARTMENT,
    )
