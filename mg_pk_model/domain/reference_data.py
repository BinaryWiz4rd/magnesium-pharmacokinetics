"""Literature-derived constants and modelling assumptions.

Every value that used to live in string-keyed dictionaries (and was copied into
the dashboard, the Monte Carlo module and the renal module) is defined exactly
once here as a typed, immutable object.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike, NDArray


@dataclass(frozen=True)
class TherapeuticWindow:
    """Target plasma concentration range (mmol/L)."""

    low: float
    high: float

    def __post_init__(self) -> None:
        if not self.low < self.high:
            raise ValueError("therapeutic window requires low < high")

    def contains(self, concentration: ArrayLike) -> NDArray[np.bool_]:
        c = np.asarray(concentration)
        return (c >= self.low) & (c <= self.high)


@dataclass(frozen=True)
class OralFormulation:
    """Absorption characteristics of an oral magnesium salt."""

    name: str
    bioavailability: float          # fraction of elemental Mg reaching plasma
    absorption_rate_per_h: float    # first-order ka (1/h)


@dataclass(frozen=True)
class TwoCompartmentReference:
    """Reference 2-compartment distribution parameters, per kg body weight."""

    central_volume_l_per_kg: float = 0.20
    peripheral_volume_l_per_kg: float = 0.30
    intercompartmental_clearance_l_per_h_per_kg: float = 0.12


# --- physiology ---------------------------------------------------------------
BASELINE_MMOL_L = 0.85
THERAPEUTIC_WINDOW = TherapeuticWindow(low=0.85, high=1.10)
TOTAL_VOLUME_L_PER_KG = 0.50
TWO_COMPARTMENT_REFERENCE = TwoCompartmentReference()

# --- formulations -------------------------------------------------------------
MAGNESIUM_CITRATE = OralFormulation("Magnesium citrate", bioavailability=0.31, absorption_rate_per_h=0.90)
MAGNESIUM_OXIDE = OralFormulation("Magnesium oxide", bioavailability=0.055, absorption_rate_per_h=0.35)

# --- default "reference patient" and dosing assumptions -----------------------
DEFAULT_WEIGHT_KG = 70.0
DEFAULT_HALF_LIFE_H = 30.0
DEFAULT_IV_DOSE_MG = 500.0
DEFAULT_ORAL_DOSE_MG = 300.0
DEFAULT_INFUSION_DURATION_H = 4.0

# Largest single dose the simulator offers (mg elemental Mg).  The planner flags answers above it.
MAX_SIMULATED_DOSE_MG = 1000.0