"""Inherited renal magnesium-wasting conditions"""

from __future__ import annotations

from dataclasses import dataclass

from .models.two_compartment import TwoCompartmentModel
from .parameters import TwoCompartmentParams
from .reference_data import TWO_COMPARTMENT_REFERENCE, TwoCompartmentReference
from .validation import require_positive

# Healthy systemic clearance per kg (L/h/kg) used by the renal-wasting analysis.
HEALTHY_CLEARANCE_L_PER_H_PER_KG = 0.0115


@dataclass(frozen=True)
class RenalCondition:
    name: str
    baseline_mmol_l: float       # disease-specific plasma Mg baseline
    clearance_factor: float      # multiplier on healthy clearance (fractional excretion factor)

    def __post_init__(self) -> None:
        require_positive("baseline_mmol_l", self.baseline_mmol_l)
        require_positive("clearance_factor", self.clearance_factor)

    def two_compartment_model(
        self,
        weight_kg: float,
        distribution: TwoCompartmentReference = TWO_COMPARTMENT_REFERENCE,
        clearance_scale: float = 1.0,
    ) -> TwoCompartmentModel:
        """``clearance_scale`` carries kidney function (see ``domain.kidney``); 1.0 = reference eGFR."""
        return TwoCompartmentModel(
            TwoCompartmentParams(
                central_volume_l=distribution.central_volume_l_per_kg * weight_kg,
                peripheral_volume_l=distribution.peripheral_volume_l_per_kg * weight_kg,
                intercompartmental_clearance_l_per_h=distribution.intercompartmental_clearance_l_per_h_per_kg * weight_kg,
                clearance_l_per_h=HEALTHY_CLEARANCE_L_PER_H_PER_KG * weight_kg * self.clearance_factor * clearance_scale,
            )
        )


HEALTHY = RenalCondition("Healthy", baseline_mmol_l=0.85, clearance_factor=1.0)
GITELMAN = RenalCondition("Gitelman Syndrome", baseline_mmol_l=0.55, clearance_factor=2.5)
BARTTER_4 = RenalCondition("Bartter Syndrome Type 4", baseline_mmol_l=0.45, clearance_factor=7.0)
EAST_SESAME = RenalCondition("EAST/SeSAME Syndrome", baseline_mmol_l=0.50, clearance_factor=5.0)
CNNM2 = RenalCondition("CNNM2-Related", baseline_mmol_l=0.40, clearance_factor=6.0)

RENAL_CONDITIONS: tuple[RenalCondition, ...] = (HEALTHY, GITELMAN, BARTTER_4, EAST_SESAME, CNNM2)