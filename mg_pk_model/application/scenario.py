"""Input DTOs: everything a user can vary, with reference defaults"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np
from numpy.typing import NDArray

from ..domain.administration import Administration, IVBolus, IVInfusion, OralDose
from ..domain.kidney import REFERENCE_EGFR_ML_MIN, clearance_factor
from ..domain.reference_data import (
    BASELINE_MMOL_L,
    DEFAULT_HALF_LIFE_H,
    DEFAULT_INFUSION_DURATION_H,
    DEFAULT_IV_DOSE_MG,
    DEFAULT_ORAL_DOSE_MG,
    DEFAULT_WEIGHT_KG,
    MAGNESIUM_CITRATE,
    MAGNESIUM_OXIDE,
    TWO_COMPARTMENT_REFERENCE,
    OralFormulation,
    TwoCompartmentReference,
)
from ..domain.routes import RouteKind
from ..domain.units import mg_to_mmol


@dataclass(frozen=True)
class PatientProfile:
    weight_kg: float = DEFAULT_WEIGHT_KG
    half_life_h: float = DEFAULT_HALF_LIFE_H
    baseline_mmol_l: float = BASELINE_MMOL_L
    egfr_ml_min: float = REFERENCE_EGFR_ML_MIN   # kidney function; the reference value changes nothing

    @property
    def clearance_factor(self) -> float:
        """Multiplier on clearance from kidney function (1.0 at the reference eGFR)."""
        return clearance_factor(self.egfr_ml_min)

    @property
    def effective_half_life_h(self) -> float:
        """Half-life after kidney function is applied (``half_life_h`` is the value at normal eGFR)."""
        return self.half_life_h / self.clearance_factor


@dataclass(frozen=True)
class DosingRegimen:
    iv_dose_mg: float = DEFAULT_IV_DOSE_MG
    infusion_duration_h: float = DEFAULT_INFUSION_DURATION_H
    citrate_dose_mg: float = DEFAULT_ORAL_DOSE_MG
    oxide_dose_mg: float = DEFAULT_ORAL_DOSE_MG
    citrate: OralFormulation = MAGNESIUM_CITRATE
    oxide: OralFormulation = MAGNESIUM_OXIDE

    @classmethod
    def uniform(cls, dose_mg: float, infusion_duration_h: float = DEFAULT_INFUSION_DURATION_H) -> "DosingRegimen":
        """The same elemental-magnesium dose on every route."""
        return cls(
            iv_dose_mg=dose_mg, citrate_dose_mg=dose_mg, oxide_dose_mg=dose_mg,
            infusion_duration_h=infusion_duration_h,
        )

    def formulation_for(self, route: RouteKind) -> OralFormulation:
        match route:
            case RouteKind.ORAL_CITRATE:
                return self.citrate
            case RouteKind.ORAL_OXIDE:
                return self.oxide
        raise ValueError(f"{route.value} is not an oral route")

    def dose_mg_for(self, route: RouteKind) -> float:
        match route:
            case RouteKind.IV_BOLUS | RouteKind.IV_INFUSION:
                return self.iv_dose_mg
            case RouteKind.ORAL_CITRATE:
                return self.citrate_dose_mg
            case RouteKind.ORAL_OXIDE:
                return self.oxide_dose_mg
        raise ValueError(f"unknown route: {route!r}")

    def administration_for(
        self, route: RouteKind, *, formulation: OralFormulation | None = None
    ) -> Administration:
        """Build the domain administration for a route.

        ``formulation`` overrides the regimen's own for oral routes (used to give
        each virtual patient their individual bioavailability and ka).
        """
        dose_mmol = mg_to_mmol(self.dose_mg_for(route))
        match route:
            case RouteKind.IV_BOLUS:
                return IVBolus(dose_mmol)
            case RouteKind.IV_INFUSION:
                return IVInfusion(dose_mmol, self.infusion_duration_h)
            case RouteKind.ORAL_CITRATE | RouteKind.ORAL_OXIDE:
                f = formulation or self.formulation_for(route)
                return OralDose(dose_mmol, f.bioavailability, f.absorption_rate_per_h)
        raise ValueError(f"unknown route: {route!r}")

    def per_mg(self, infusion_duration_h: float | None = None) -> "DosingRegimen":
        """Same formulations, but 1 mg of elemental Mg on every route (for dose-finding)."""
        return replace(
            self, iv_dose_mg=1.0, citrate_dose_mg=1.0, oxide_dose_mg=1.0,
            infusion_duration_h=self.infusion_duration_h if infusion_duration_h is None else infusion_duration_h,
        )

    def with_citrate_bioavailability(self, bioavailability: float) -> "DosingRegimen":
        return replace(self, citrate=replace(self.citrate, bioavailability=bioavailability))


@dataclass(frozen=True)
class Scenario:
    patient: PatientProfile = field(default_factory=PatientProfile)
    dosing: DosingRegimen = field(default_factory=DosingRegimen)
    distribution: TwoCompartmentReference = TWO_COMPARTMENT_REFERENCE


def make_time_grid(duration_h: float = 48.0, points: int = 500) -> NDArray[np.float64]:
    return np.linspace(0.0, duration_h, points)